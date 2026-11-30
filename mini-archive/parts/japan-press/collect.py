"""Save the public Japanese releases cited by both regional source catalogues."""
import hashlib
import json
import subprocess
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def read(folder):
    return [json.loads(l) for l in (ROOT.parent/folder).open()]
def main():
    (ROOT/'documents').mkdir(exist_ok=True)
    sources=defaultdict(list)
    for r in read('japan-editions/records.jsonl'):
        if r.get('source_pdf_url'):
            sources[r['source_pdf_url']].append((r['name'],r['source_url']))
    for r in read('regional-releases/japan-press-index.jsonl'):
        sources[r['public_press_pdf_url']].append((r['source_title'],r['source_url']))
    def get(pair):
        url,refs=pair;slug=hashlib.sha256(url.encode()).hexdigest()[:18];f=ROOT/'documents'/(slug+'.pdf')
        temp=f.with_suffix('.part')
        if not f.is_file():
            res=subprocess.run(['curl','-fsSL','--compressed','--max-time','40','--retry','1',url,'-o',str(temp)],capture_output=True)
            if res.returncode==0 and temp.is_file() and temp.read_bytes().startswith(b'%PDF-') and not subprocess.run(['pdfinfo',str(temp)],capture_output=True).returncode:
                temp.replace(f)
            temp.unlink(missing_ok=True)
            time.sleep(.4)
        r={'name':' / '.join(dict.fromkeys(n for n,u in refs)), 'document_url':url,'source_url':refs[-1][1],'cited_pages':list(dict.fromkeys(u for n,u in refs)),'publisher':'BMW Group Japan / MINI Japan'}
        if f.is_file():r.update(local_path=f.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(f.read_bytes()).hexdigest(),bytes=f.stat().st_size)
        else:r.update(status='source link only')
        return r
    with ThreadPoolExecutor(2) as ex,(ROOT/'documents.jsonl').open('w') as output:
        for r in ex.map(get,sources.items()): print(json.dumps(r,ensure_ascii=False),file=output,flush=True)
    print(len(sources),'referenced official bulletins;',len(list((ROOT/'documents').glob('*.pdf'))),'saved')
if __name__=='__main__':main()
