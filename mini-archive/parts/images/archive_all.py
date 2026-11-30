"""Archive a thumbnail of every indexed Commons file, reusing selected 960px copies."""
import concurrent.futures
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import hashlib
import http.client
import json
import queue
import threading
import time
from urllib.parse import urljoin, urlsplit
from urllib.request import getproxies

from collect import AGENT, ROOT, api, dimensions

STATE = ROOT/'preview_files.jsonl'
LOG = ROOT/'preview_progress.jsonl'
TLS = threading.local()
PAUSE = threading.Condition()
next_allowed = 0


def fetch(url):
    global next_allowed
    for attempt in range(6):
        with PAUSE:
            while next_allowed > time.monotonic():
                PAUSE.wait(timeout=next_allowed-time.monotonic())
        try:
            parsed=urlsplit(url)
            if not parsed.hostname.endswith('.wikimedia.org'):
                raise ValueError('Unexpected media host '+str(parsed.hostname))
            con=getattr(TLS,'connection',None)
            if not con or TLS.host!=parsed.hostname:
                if con:
                    con.close()
                proxy=urlsplit(getproxies().get('https',''))
                if proxy.hostname:
                    if proxy.scheme!='http':
                        raise ValueError('This downloader supports HTTP CONNECT or direct HTTPS')
                    con=http.client.HTTPSConnection(proxy.hostname,proxy.port,timeout=45)
                    con.set_tunnel(parsed.hostname,443)
                else:
                    con=http.client.HTTPSConnection(parsed.hostname,timeout=45)
                TLS.connection=con
                TLS.host=parsed.hostname
            path=parsed.path+('?'+parsed.query if parsed.query else '')
            start=time.monotonic()
            con.request('GET',path,headers={'User-Agent':AGENT,'Accept':'image/jpeg'})
            rsp=con.getresponse()
            data=rsp.read()
            if rsp.status==200:
                # Each of the two streams may use at most ~11.2 Mbps sustained bandwidth.
                time.sleep(max(0,len(data)/1_400_000-(time.monotonic()-start)))
                return data
            if 300<=rsp.status<400 and rsp.getheader('Location'):
                url=urljoin(url,rsp.getheader('Location'))
                continue
            if rsp.status in (429,500,502,503,504):
                retry=rsp.getheader('Retry-After')
                delay=2**(attempt+1)
                if retry:
                    try:delay=max(delay,float(retry))
                    except ValueError:delay=max(delay,(parsedate_to_datetime(retry)-datetime.now(timezone.utc)).total_seconds())
                with PAUSE:
                    next_allowed=max(next_allowed,time.monotonic()+delay)
                    PAUSE.notify_all()
                if attempt<5:
                    continue
            raise ValueError(f'HTTP {rsp.status} {rsp.reason}')
        except (OSError,http.client.HTTPException):
            if getattr(TLS,'connection',None):
                TLS.connection.close()
                TLS.connection=None
            if attempt==5:
                raise
            time.sleep(2**attempt)
    raise ValueError('Too many redirects or attempts')


def read_jsonl(path):
    if not path.exists():
        return {}
    result={}
    for line in path.open():
        if not line.strip():continue
        row=json.loads(line)
        result[row['commons_pageid']]=row
    return result


def base(row):
    return {k:row.get(k) for k in ('commons_pageid','name','source_url','original_url','license','license_url','creator')}


def store(row,url):
    item=base(row)
    ident=row['commons_pageid']
    rel_path=f'previews/{ident%100:02d}/{ident}.jpg'
    path=ROOT/rel_path
    try:
        data=path.read_bytes() if path.exists() else fetch(url)
        width,height=dimensions(data)
        if not width or not height or data[-2:]!=b'\xff\xd9':
            raise ValueError('Invalid or truncated JPEG')
        if not path.exists():
            path.parent.mkdir(exist_ok=True,parents=True)
            temp=path.with_suffix('.part')
            temp.write_bytes(data)
            temp.replace(path)
        item.update(status='saved_preview',local_path=rel_path,download_url=url,width_px=width,height_px=height,
                    sha256=hashlib.sha256(data).hexdigest(),local_bytes=len(data))
    except Exception as exc:
        item.update(status='error',download_url=url,error=str(exc))
    return item


def produce(items, pending, errors):
    try:
        for pos in range(0,len(items),50):
            batch=items[pos:pos+50]
            started=time.monotonic()
            pages=api(pageids='|'.join(str(row['commons_pageid']) for row in batch),
                      prop='imageinfo',iiprop='url',iiurlwidth=330)['query']['pages']
            elapsed=time.monotonic()-started
            for row in batch:
                info=pages.get(str(row['commons_pageid']),{}).get('imageinfo',[{}])[0]
                url=info.get('thumburl') or info.get('url')
                pending.put((row,url))
            if elapsed>1:
                time.sleep(5)
    except Exception as exc:
        errors.append(exc)
    finally:
        for _ in range(2):
            pending.put(None)


def main():
    files=read_jsonl(ROOT/'file_metadata.jsonl')
    selected=read_jsonl(ROOT/'records.jsonl')
    previous=read_jsonl(STATE)
    previous.update(read_jsonl(LOG))
    completed={}
    pending_rows=[]
    for pid,row in files.items():
        if pid in selected:
            keep=selected[pid]
            item=base(row)
            item.update(status='saved_selected',local_path=keep['local_path'],download_url=keep['download_url'],
                        local_bytes=keep['local_bytes'],sha256=keep['sha256'],
                        width_px=keep['local_width_px'],height_px=keep['local_height_px'])
            completed[pid]=item
        elif pid in previous and previous[pid]['status']=='saved_preview' and (ROOT/previous[pid]['local_path']).is_file():
            completed[pid]=previous[pid]
        else:
            pending_rows.append(row)
    print('archived before run',len(completed),'pending',len(pending_rows),flush=True)
    pending=queue.Queue(maxsize=200)
    errors=[]
    producer=threading.Thread(target=produce,args=(pending_rows,pending,errors),daemon=True)
    producer.start()
    lock=threading.Lock()
    begin=time.monotonic()
    with LOG.open('a',buffering=1) as out:
        def worker():
            while True:
                task=pending.get()
                if not task:
                    return
                row,url=task
                if url:
                    entry=store(row,url)
                else:
                    entry=dict(base(row),status='error',error='Commons returned no URL')
                with lock:
                    completed[row['commons_pageid']]=entry
                    out.write(json.dumps(entry,ensure_ascii=False)+'\n')
                    if len(completed)%200==0:
                        print('catalogued',len(completed),'/',len(files),'elapsed seconds',round(time.monotonic()-begin),flush=True)
        with concurrent.futures.ThreadPoolExecutor(2) as pool:
            list(pool.map(lambda _:worker(),range(2)))
    producer.join()
    if errors:
        raise errors[0]
    if set(completed)!=set(files):
        raise ValueError('Incomplete manifest')
    temp=STATE.with_suffix('.partial')
    with temp.open('w') as out:
        for pid in sorted(completed):
            completed[pid].update(base(files[pid]))
            out.write(json.dumps(completed[pid],ensure_ascii=False)+'\n')
    temp.replace(STATE)
    LOG.unlink(missing_ok=True)
    print('file manifest',len(completed),'failed',sum(r['status']=='error' for r in completed.values()),flush=True)


if __name__=='__main__':
    main()
