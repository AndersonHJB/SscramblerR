"""Archive the MINI USA PDFs listed in the adjacent modern source index and mark relevant pages."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict
from hashlib import sha256
from urllib.parse import unquote
import json,re,subprocess,tempfile

HERE=Path(__file__).resolve().parent
MODERN=HERE.parent/'modern'
def read(path):
    return [json.loads(l) for l in path.open() if l.strip()]
def run(cmd):
    return subprocess.run(cmd,capture_output=True)
def fetch(item):
    url,entries=item
    slug=sha256(url.encode()).hexdigest()[:16]
    local=HERE/'pdf'/f'{slug}.pdf'
    path=MODERN/previous[url]['local_pdf'] if url in previous else local
    record={'source_url':url,'catalogue_url':entries[0]['source_url'],'listed_for':[{k:v for k,v in x.items() if k in ('listed_year','listed_title','listed_under')} for x in entries],'publisher':'MINI USA / BMW AG'}
    if not path.exists():
        tmp=path.with_suffix('.part')
        urls=[url]
        if '%2520' in url:
            urls.append(unquote(url))
        for candidate in urls:
            r=run(['curl','-fLsS','--retry','1','--max-time','130','--user-agent','MINI-Model-Archive/1.0',candidate,'-o',str(tmp)])
            if not r.returncode and tmp.is_file() and tmp.read_bytes()[:5]==b'%PDF-' and not run(['pdfinfo',str(tmp)]).returncode:
                if candidate!=url:record['download_url']=candidate
                break
        else:
            record['status']='source link only'
            tmp.unlink(missing_ok=True)
            return record
        tmp.replace(path)
    record.update(local_file=path.relative_to(HERE.parent).as_posix(),sha256=sha256(path.read_bytes()).hexdigest(),size_bytes=path.stat().st_size)
    pages=run(['pdftotext','-layout',str(path),'-']).stdout.decode('utf-8','replace').split('\f')
    selected=[]
    for i,page in enumerate(pages,1):
        if re.search(r'\bwheelbase\b|wheel base',page,re.I) and re.search(r'\b(?:width|length|height)\b',page,re.I) and re.search(r'\b(?:inches|inch|mm|in\.|in/)\b',page,re.I):
            selected.append(i)
    if url in previous:selected=sorted(set(selected)|set(previous[url]['dimension_pages']))
    if selected:
        p=HERE/'dimension-pages'/f'{slug}.txt'
        p.write_text('\n\n'.join(f'[PDF page {i}]\n'+pages[i-1].strip('\n') for i in selected),encoding='utf-8')
        record.update(dimension_pages=selected,dimension_text=p.relative_to(HERE.parent).as_posix())
    return record
if __name__=='__main__':
    groups=defaultdict(list)
    for row in read(MODERN/'us-owner-manual-index.jsonl'):groups[row['document_url']].append(row)
    previous={r['source_url']:r for r in read(MODERN/'local-owner-manuals.jsonl')}
    for k in ('pdf','dimension-pages'):(HERE/k).mkdir(exist_ok=True)
    with ThreadPoolExecutor(max_workers=3) as pool,(HERE/'files.jsonl').open('w') as f:
        for n,r in enumerate(pool.map(fetch,groups.items()),1):
            print(json.dumps(r,ensure_ascii=False),file=f,flush=True)
            if n%20==0:print(n,flush=True)
