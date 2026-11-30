"""Extract readable text from the local source snapshots and keep their provenance."""
import gzip
import hashlib
import json
from pathlib import Path
from urllib.parse import urldefrag
from bs4 import BeautifulSoup

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'parts/text-archive'
def lines(path):
    if not path.exists():
        return []
    return [json.loads(l) for l in path.open() if l.strip()]
def main():
    candidates={}
    for group, manifests in {'classic':['sources.jsonl','museum.jsonl','records.jsonl'],'wiki-modern':['sources.jsonl'],
        'regional-releases':['press-sources.jsonl','records.jsonl'],'specialist':['records.jsonl'],'classic-cards':['cards.jsonl'],'editions':['records.jsonl']}.items():
        base=ROOT/'parts'/group
        for manifest in manifests:
            for r in lines(base/manifest):
                local=r.get('source_local_path') or r.get('local_path')
                url=r.get('source_url')
                if not local or not local.endswith('.html.gz') or not url or not (base/local).is_file(): continue
                f=base/local
                if f not in candidates:
                    candidates[f]=(urldefrag(url)[0],r.get('source_title') or r.get('title') or r.get('name') or '',r.get('publisher') or r.get('source_type') or '',r.get('revision_url'))
    data=[]; (OUT/'texts').mkdir(parents=True,exist_ok=True)
    for f,(url,title,publisher,rev) in sorted(candidates.items()):
        soup=BeautifulSoup(gzip.decompress(f.read_bytes()),'lxml')
        for element in soup.select('script, style, nav, header, footer, noscript, .mw-editsection, .noprint, .navbox, .toc'):
            element.decompose()
        host=url.split('/')[2]
        if 'wikipedia.' in host:
            block=soup.select_one('.mw-parser-output')
        elif 'newsroom.bmwgroup.' in host:
            block=soup.select_one('.imported-article') or soup.select_one('article.div_text_companyprofile') or soup.select_one('article')
        elif 'bmwgroup-classic.com' in host and soup.select_one('.grp-product-description'):
            block=soup.select_one('.grp-product-description')
        else:
            block=soup.select_one('main, article, #content, [role=main]') or soup.body
        if not block:continue
        # Table rows remain distinct, retaining labels, qualifiers and the source's units.
        words=[]
        for el in block.select('p, h1, h2, h3, h4, tr, li, dt, dd, .cmp-text__wrapper'):
            if el.find_parent(['tr','p','li','dd']) is not None:continue
            text=' '.join(el.stripped_strings)
            if len(text)>1 and (not words or text!=words[-1]):words.append(text)
        if len(''.join(words))<80: continue
        h=hashlib.sha256(str(f.relative_to(ROOT)).encode()).hexdigest()[:16]
        target=OUT/'texts'/(h+'.txt')
        title=title or (soup.title.get_text(' ',strip=True) if soup.title else f.name)
        body=title+'\n'+url+'\n'+(rev+'\n' if rev else '')+'\n'+'\n\n'.join(words)+'\n'
        target.write_text(body,encoding='utf-8')
        data.append({'title':title,'source_url':url,'revision_url':rev,'publisher':publisher or host,'local_text':target.relative_to(ROOT).as_posix(),
            'snapshot_path':f.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(body.encode()).hexdigest()})
    (OUT/'texts.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in data),encoding='utf-8')
    print(len(data),'text snapshots')
if __name__=='__main__':main()
