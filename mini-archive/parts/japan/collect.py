"""Collect model years, grades and their specifications from CarSensor's public Japanese catalogue.
Run with Python 3, beautifulsoup4, lxml and curl. Cached responses live under the system temp folder.
"""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from tempfile import gettempdir
from urllib.parse import urljoin
import json
import re
import subprocess
import time

from bs4 import BeautifulSoup

BASE = 'https://www.carsensor.net'
OUT = Path(__file__).resolve().parent
CACHE = Path(gettempdir()) / 'mini-carsensor-public-pages'
CACHE.mkdir(exist_ok=True)
GRADE = re.compile(r'/F\d+/M\d+G\d+/$')
GENER = re.compile(r'/F\d+/$')
failures = []

def page(url):
    path = CACHE / sha256(url.encode()).hexdigest()
    if not path.exists():
        r = subprocess.run(['curl','--fail','--silent','--show-error','--location','--max-time','18','--user-agent','MINI-Model-Archive/1.0 (public catalogue research)',url],capture_output=True)
        if r.returncode:
            failures.append({'url':url,'error':r.stderr.decode().strip()})
            return BeautifulSoup('', 'lxml')
        path.write_bytes(r.stdout)
        time.sleep(.2)
    return BeautifulSoup(path.read_bytes(), 'lxml')

def text(node):
    return ' '.join(node.stripped_strings) if node else ''

def write(filename, rows):
    temp = OUT / (filename + '.tmp')
    with temp.open('w',encoding='utf-8') as out:
        for r in rows:
            out.write(json.dumps(r,ensure_ascii=False)+'\n')
    temp.replace(OUT/filename)

def model(url):
    s=page(url)
    links=s.select('a[href]')
    return sorted({urljoin(BASE,a['href']) for a in links if GENER.search(a['href']) and a['href'].startswith(url.removeprefix(BASE))})

def gen(url):
    s=page(url)
    if not s.h1: return [],[]
    family=text(s.h1).split(' ')[0]
    period=text(s.h1).removeprefix(family).strip().replace('生産モデルのカタログ','')
    dims={}
    for p in s.select('.carSizeBox p'):
        seg=list(p.stripped_strings)
        if len(seg)==2: dims[seg[0]]=seg[1]
    genrow={'name':family,'category':'generation','period_jp':period,'market':'JP','source_url':url,'dimensions':dims,'source_title':text(s.h1)}
    grades=[]
    for x in s.select('.mcCaset'):
        year=text(x.select_one('.mcCaset__title'))
        for li in x.select('.mcCasetListItem'):
            a=li.select_one('a[href]')
            if a and GRADE.search(a['href']):
                grades.append({'name':family+' '+text(a),'category':'catalogue_grade','market':'JP','grade':text(a),'family':family,'period_jp':year,'price_when_new_jp':text(li.select_one('.mcCasetListItem__price')),'source_url':url,'detail_url':urljoin(BASE,a['href'])})
    return [genrow],grades

def fetch_detail(r):
    s=page(r['detail_url'])
    specs={}
    for tr in [row for table in s.select('table.defaultTable__table')[:2] for row in table.select('tr')]:
        for th in tr.find_all('th',recursive=False):
            td=th.find_next_sibling()
            if td and td.name=='td':
                key=text(th);value=text(td)
                if key and value and not re.fullmatch(r'[-−](?:[a-zA-Z/×−-]+)?', value): specs[key]=value
    # Images from this catalogue are often stock photos of the generation.
    if specs:
        r['specs_source_url']=r['detail_url']
        r['specifications_jp']=specs
        r['dimensions']={k:v for k,v in specs.items() if k in ('全長×全幅×全高','全長×全幅×全高(mm)','ホイールベース','最低地上高','前トレッド/後トレッド','室内(全長×全幅×全高)')}
    return r

if __name__=='__main__':
    homepage=page(BASE+'/catalog/mini/')
    models={urljoin(BASE,a['href']) for a in homepage.select('a[href]') if re.fullmatch(r'/catalog/mini/\w+/',a['href'])}
    models.add(BASE+'/catalog/rover/mni/')
    with ThreadPoolExecutor(max_workers=3) as pool:
        gens=sorted({g for group in pool.map(model,sorted(models)) for g in group})
        data=list(pool.map(gen,gens))
    records=[r for gs,vs in data for r in gs]
    grades=[r for gs,vs in data for r in vs]
    assert len(records)>=10 and len(grades)>150
    write('records.jsonl',records+grades)
    print('catalogues',len(models),'generations',len(records),'listed grades',len(grades),flush=True)
    with ThreadPoolExecutor(max_workers=3) as pool:
        for n,r in enumerate(pool.map(fetch_detail,grades),1):
            if n % 100==0:
                print('grade specifications',n,flush=True)
                write('records.jsonl',records+grades)
    write('records.jsonl',records+grades)
    write('fetch-failures.jsonl',failures)
    print('failures',len(failures),flush=True)
