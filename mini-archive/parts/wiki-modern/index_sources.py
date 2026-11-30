"""Index vehicle infoboxes in public English Wikipedia article snapshots."""
import gzip
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import quote, unquote, urljoin
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parent
BASE='https://en.wikipedia.org'
WIKI='https://en.wikipedia.org/wiki/'
commons='https://commons.wikimedia.org/wiki/'
dimension_keys={'Wheelbase','Wheel base','Length','Width','Height','Ground clearance'}
def label(node):
    return ' '.join(node.stripped_strings) if node else ''
def write(name,items):
    with (ROOT/name).open('w',encoding='utf-8') as out:
        for r in items: print(json.dumps(r,ensure_ascii=False),file=out)
sources=[];records=[]
for path in sorted((ROOT/'sources').glob('*.html.gz')):
    html=gzip.decompress(path.read_bytes()).decode()
    dom=BeautifulSoup(html,'lxml')
    title=label(dom.select_one('#firstHeading')) or label(dom.title).removesuffix(' - Wikipedia')
    link=dom.select_one('link[rel=canonical]')
    url=(link.get('href') if link else None) or WIKI+quote(title.replace(' ','_'))
    revision=re.search(r'"wgRevisionId":\s*(\d+)',html)[1]
    pinned=BASE+'/w/index.php?title='+quote(title.replace(' ','_'))+'&oldid='+revision
    source={'title':title,'source_url':url,'revision_url':pinned,'local_path':path.relative_to(ROOT).as_posix(),
        'publisher':'English Wikipedia contributors','license_url':'https://creativecommons.org/licenses/by-sa/4.0/','sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
    sources.append(source)
    if 'marque' in title: continue
    for n,box in enumerate(dom.select('table.infobox'),1):
        heading=box.find_previous(['h2','h3'])
        fragment=heading.get('id') if n>1 and heading else ''
        anchor='#'+quote(fragment,safe='_():') if fragment else ''
        entries={};dimensions={};links={};pics=[]
        for tr in box.select('tr'):
            key,value=tr.find('th',recursive=False),tr.find('td',recursive=False)
            if key is None or value is None:continue
            key=label(key).replace('\xa0',' ')
            refs=[]
            for sup in value.select('sup.reference'):
                a=sup.find('a');note=dom.find(id=unquote(a['href'].split('#')[-1])) if a and a.get('href') else None
                if note:
                    for ext in note.select('.reference-text a.external[href]'):
                        refs.append(urljoin(url,ext['href']))
                sup.decompose()
            for br in value.select('br'):br.replace_with(' | ')
            v=label(value).replace('\xa0',' ')
            if v:entries[key]=v
            if key in dimension_keys:dimensions[key]=v
            if refs:links[key]=list(dict.fromkeys(refs))
        if not entries:continue
        for a in box.select('a.mw-file-description[href]'):
            dest=unquote(a['href']).split('/wiki/')[-1]
            if dest.startswith('File:'):pics.append(commons+quote(dest,safe=':,_()'))
        name=title if n==1 else title+' — '+label(heading).removesuffix('[edit]').strip()
        records.append({'name':name,'family':title,'category':'vehicle generation infobox' if n>1 else 'vehicle family infobox','year':entries.get('Production',''),
            'chassis':entries.get('Model code',''),'publisher':source['publisher'],'source_url':url+anchor,'revision_url':pinned+anchor,
            'source_local_path':source['local_path'],'source_locator':'infobox '+str(n),'fields':entries,'dimensions':dimensions,'citations_by_field':links,'image_pages':list(dict.fromkeys(pics))})
write('sources.jsonl',sources);write('records.jsonl',records)
print(len(sources),len(records),sum(bool(r['dimensions']) for r in records))
