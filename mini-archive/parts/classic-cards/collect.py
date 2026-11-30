"""Save the images and publisher text from the BMW Group Classic vehicle cards."""
import gzip
import hashlib
import io
import json
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
from PIL import Image

HERE=Path(__file__).resolve().parent
def download(url):
    proc=subprocess.run(['curl','--compressed','-fsSL','--retry','2','--max-time','35',url],capture_output=True)
    return proc.stdout if not proc.returncode else b''
def fetch(row):
    src=row['source_url'];key=hashlib.sha256(src.encode()).hexdigest()[:18]
    snap=HERE/'pages'/(key+'.html.gz')
    data=gzip.decompress(snap.read_bytes()) if snap.exists() else download(src)
    soup=BeautifulSoup(data,'lxml')
    main=soup.select_one('.grp-product-description')
    rec={'name':row['name'],'source_url':src,'publisher':'BMW Group Classic','category':'manufacturer archive card'}
    if not main:return {**rec,'status':'source link only'}
    title=main.select_one('h2')
    if not title or title.get_text(' ',strip=True)!=row['name']:
        return {**rec,'status':'unmatched page title','observed':title.get_text(' ',strip=True) if title else ''}
    snap.write_bytes(gzip.compress(data));rec['source_local_path']=snap.relative_to(HERE).as_posix()
    action=next((a for a in main.select('a[href]') if 'BMW Group Archive' in a.get_text(' ',strip=True)),None)
    if action:rec['manufacturer_archive_url']=urljoin(src,action['href'])
    desc=main.select_one('.cmp-text__wrapper')
    if desc:rec['description_as_published']=desc.get_text(' ',strip=True)
    specs={}
    for cell in main.select('.grp-product-description__table-cell'):
        k=cell.select_one('dt');v=cell.select_one('dd')
        if k and v:specs[k.get_text(' ',strip=True)]=v.get_text(' ',strip=True)
    rec['fields']=specs
    img=main.select_one('img.grp-product-description__image[src]')
    if img:
        url=urljoin(src,img['src']);photo={'name':img.get('alt') or row['name'],'source_url':src,'original_url':url,'publisher':'BMW Group Classic','rights':'BMW Group Classic 原厂车型卡插图，未标示开放许可'}
        wrapper=img.find_parent(class_='grp-product-description__image-wrapper')
        note=wrapper.select_one('.grp-ai-generated__tooltip-content') if wrapper else None
        if note:
            photo['publisher_image_note']=note.get_text(' ',strip=True)
            photo['scope']='原厂车型卡插图；图片旁标示 '+photo['publisher_image_note']
        thumb=download(url)
        try:
            with Image.open(io.BytesIO(thumb)) as im:im.load();dims=im.size;fmt=im.format
        except OSError:
            photo['status']='source link only'
        else:
            h=hashlib.sha256(thumb).hexdigest()
            file=HERE/'images'/(h[:22]+'.'+{'JPEG':'jpg','PNG':'png','WEBP':'webp'}.get(fmt,fmt.lower()))
            file.write_bytes(thumb)
            photo.update(local_path=file.relative_to(HERE).as_posix(),sha256=h,width_px=dims[0],height_px=dims[1])
        rec['image']=photo
    time.sleep(.4)
    return rec
if __name__=='__main__':
    for name in ['pages','images']:(HERE/name).mkdir(exist_ok=True)
    original=[json.loads(l) for l in (HERE.parent/'classic/bmw-classic.jsonl').open()]
    with ThreadPoolExecutor(2) as pool,(HERE/'cards.jsonl').open('w') as out:
        for r in pool.map(fetch,original):print(json.dumps(r,ensure_ascii=False),file=out,flush=True)
    print('catalogued',len(original),'publisher cards')
