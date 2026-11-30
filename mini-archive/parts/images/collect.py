"""Collect representative, attributed Mini photos using the public Wikimedia Commons API."""
import concurrent.futures
import hashlib
import gzip
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import struct
import tempfile
import time
import urllib.error
from urllib.parse import quote, urlencode, urljoin
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
API = 'https://commons.wikimedia.org/w/api.php'
AGENT = 'MiniCatalogResearch/1.0 (educational vehicle archive; https://github.com/Brclio)'
CACHE = Path(tempfile.gettempdir()) / 'brclio-mini-commons-v2'
CACHE.mkdir(exist_ok=True)
(ROOT / 'photos').mkdir(exist_ok=True)
CLASSIC = """Austin Mini (Mark I)
Austin Mini (Mark II)
Morris Mini (Mark I)
Morris Mini (Mark II)
Riley Elf Mk I
Riley Elf Mk II
Riley Elf Mk III
Wolseley Hornet Mk I
Wolseley Hornet Mk II
Wolseley Hornet Mk III
Innocenti Mini (ADO15)
Morris Mini K
Austin Mini Cooper (ADO50S)
Austin Mini Cooper S (ADO50S)
Morris Mini Cooper (ADO50S)
Morris Mini Cooper S (ADO50S)
Mini (Mark III)
Mini (Mark IV)
Mini (Mark V)
Mini Cooper (ADO20)
Mini 1275 GT
Mini Clubman saloon
Mini Clubman Estate
Innocenti Mini (ADO20)
Innocenti Mini Cooper (ADO20)
Leyland Authi Mini
Authi Mini Cooper
Leyland Mini (Australia)
Mini (Mark VI)
Mini (Mark VII)
Rover Mini Cabriolet
Rover Mini Lamm Cabriolet
Rover Mini Cooper
Austin Mini Moke
Morris Mini Moke
Leyland Moke (Australia)
British Leyland Moke (Portugal)
Cagiva Moke
BMC ADO34
British Leyland Mini 9X
British Leyland Mini Clubman SRV4
British Leyland Crompton
Austin Mini Countryman
Morris Mini Traveller
Austin Mini Van
BL Mini Van
Morris Mini Van
Austin Mini Pickup
BL Mini Pickup
Morris Mini Pickup
ERA Mini Turbo
Mini Cord
Innocenti Mini (Bertone)
Innocenti Mini De Tomaso
Morris Mini Clubman (Australia)
Wolseley 1000
Mini Special
Mini Anniversary Editions""".splitlines()
MODERN = """Mini Aceman
Mini Clubman (F54)
Mini Hatch (F55)
Mini Hatch (F56)
Mini Cabrio (F57)
Mini Countryman (F60)
Mini Hatch (F65)
Mini Hatch (F66)
Mini Cabrio (F67)
Mini Hatch (J01)
Mini Hatch (R50)
Mini Cabrio (R52)
Mini Cooper S (R53)
Mini Clubman (R55)
Mini Hatch (R56)
Mini Cabrio (R57)
Mini Coupé (R58)
Mini Roadster (R59)
Mini Countryman (R60)
Mini Paceman (R61)
Mini Countryman (U25)
Mini E
Mini Clubvan Concept
Mini Paul Smith Edition
Mini John Cooper Works Aceman E
Mini Rocketman Concept
Mini Superleggera Vision
Mini Vision Urbanaut Concept
Mini Beachcomber
Mini Crossover Concept
Mini Concept Tokyo
Mini John Cooper Works Buggy
Mini John Cooper Works WRC
Mini Countryman All4 Racing
Mini concept vehicles (BMW Group)
Mini John Cooper Works GP""".splitlines()
IGNORE_SUB = re.compile(r'interiors?|engine| cutaway|wheels|challenge season|by |red bull|trim by|in competition|dashboard| in .*(?:show|festival|exhibition)|on display|police|view of|diecast|automobile show',re.I)
BAD_TITLE = re.compile(r'\b(?:interior|dashboard|cockpit|rear seats?|engine bay|engine compartment|brochure|badge|logos?|speedometer|steering wheel|hubcaps?|diecast|hot wheels|dinky|matchbox|scale model|taillights?|headlights?|exhaust|door handle|gear knob|instrument cluster|VIN plate|detail|trunk|boot lid|emblem|wheel rim|grille|chassis|schematic|drawing|gearbox|brownie|key fob|keyring)\b',re.I)

def digest(s):
    return hashlib.sha256(s.encode()).hexdigest()

def get(url):
    headers={'User-Agent':AGENT}
    if url.startswith(API):headers['Accept-Encoding']='gzip'
    request = Request(url, headers=headers)
    for attempt in range(3):
        try:
            with urlopen(request, timeout=35) as res:
                data=res.read()
                return gzip.decompress(data) if res.headers.get('Content-Encoding')=='gzip' else data
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or attempt==2:
                raise
            time.sleep(max(int(e.headers.get('Retry-After') or 0), 2 ** (attempt+1)))
        except (TimeoutError, OSError):
            if attempt==2:
                raise
            time.sleep(2 ** (attempt+1))

def api(**params):
    url = API+'?'+urlencode(dict(action='query',format='json',maxlag=5,**params))
    out = CACHE / (digest(url)+'.json')
    if out.exists():
        return json.loads(out.read_bytes())
    for attempt in range(3):
        data = json.loads(get(url))
        if 'error' not in data:
            out.write_text(json.dumps(data,ensure_ascii=False))
            return data
        if data['error'].get('code') != 'maxlag':
            break
        time.sleep(5)
    raise ValueError(data.get('error'))

def visit(cat):
    files, subs = [], []
    extra={}
    while True:
        result=api(list='categorymembers',cmtitle='Category:'+cat,cmtype='file|subcat',cmlimit=500,**extra)
        for entry in result['query']['categorymembers']:
            if entry['ns']==14:
                subs.append(entry['title'][9:])
            elif entry['ns']==6 and re.search(r'\.(jpe?g)$',entry['title'],re.I) and not BAD_TITLE.search(entry['title']):
                files.append(entry)
        if 'continue' not in result:break
        extra=result['continue']
    return files,subs

def list_categories():
    groups={c:'classic' for c in CLASSIC}
    groups.update({c:'modern' for c in MODERN})
    queue=list(groups)
    inventory={}
    with concurrent.futures.ThreadPoolExecutor(1) as pool:
        while queue:
            wave=queue
            queue=[]
            for cat,(files,subs) in zip(wave,pool.map(visit,wave)):
                inventory[cat]=files
                for sub in subs:
                    if sub not in groups and sub.startswith(('Mini ','Morris ','Austin ','Innocenti ','Leyland ','BMC ','Authi ','Rover ','Wolseley ','Riley ','PML ')) and not IGNORE_SUB.search(sub):
                        groups[sub]='transition' if sub=='Mini ACV30' else groups[cat]
                        queue.append(sub)
            print('category pages',len(inventory),'queued',len(queue),flush=True)
    return groups,inventory

# File titles in these explicitly named trims/editions supplement the category representatives.
EXTRA_FILENAMES = '''1959 Austin Seven Mini.jpg
Morris Mini-Minor 1959 (621 AOK).jpg
Last Mini (2000).jpg
1962 Austin Mini 'Twini' Moke 850cc Front.jpg
1963 Austin Mini 850 AA Van.jpg
1966 Morris Mini Deluxe (8676549145).jpg
1970 Morris Mini K 1100 sedan (6109175166).jpg
1971 Authi Mini 950 (6140447618).jpg
1972 Authi Mini 1275 GT (3877744659).jpg
1972 Morris Mini Clubman GT.jpg
1973 Authi Mini 850 (6264753566).jpg
1973 Innocenti Mini 1001 20150808 105314 (20625738026).jpg
1973 Mini 850 Pick-Up (14809017631).jpg
1974 Authi Mini Cooper 1300 (4422082279).jpg
1974 Innocenti Mini Cooper 1300.jpg
1975 Innocenti Mini 1300.jpg
1979 Mini 850 Super 850cc.jpg
1980 British Leyland Mini 95 850cc Front.jpg
1981 Leyland Mini HL (25652).jpg
1981 Leyland Mini Moke Californian.jpg
1981 Leyland Mini City.jpg
1984 Innocenti Mini De Tomaso.jpg
1989 Austin Mini City E 998cc.jpg
1990 Rover Mini City E.jpg
1994 Rover Mini Mayfair Automatic 1.3.jpg
Innocenti Mini T.jpg
1976 Mini 1100 Special (15569669327).jpg
1979 Leyland Mini LE (6884648150).jpg
1980 BLMC Mini LE (7378595586).jpg
1981 Leyland Mini LE (8234612058).jpg
1994 Rover Mini Classic 35 in Charcoal Metallic, front right.jpg
Mini John Cooper Limited Edition.jpg
2014 Mini Clubvan Cooper 1.6.jpg
2014 Mini Clubvan Cooper Diesel 1.6 Front.jpg
1979 Innocenti Mini 120L.jpg
1979 Innocenti Mini 90.jpg
1981 Innocenti 90L 'Flash' front left.jpg
1988 Innocenti Mini Small 990 front.jpg
1960 Austin Seven Mini 850cc Front.jpg
1986 Austin Mini Piccadilly.jpg
1987 Mini 1000 Mayfair.jpg
1988 Austin Mini Designer.jpg
1988 Austin Mini Red Hot.jpg
1989 Austin Mini Sky Rose 2.jpg
1989 Rover Mini Thirty.jpg
1991 Rover Mini Studio 2.jpg
1993 Rover Mini Rio.jpg
1994 Rover Mini 35 1275cc Front.jpg
1994 Rover Mini Sprite.jpg
1996 Rover Mini Equinox 1.3 Front.jpg
1999 Paul Smith Rover Mini Saloon.jpg
1999 Rover Mini Cooper British Open Edition (3691257276).jpg
2000 Rover Mini Seven 1.3.jpg
2008 Mini Cooper Sidewalk Auto.jpg
2018 Mini Cooper S Seven 2.0 Front.jpg
2022 MINI Cooper S Convertible Sidewalk Edition.jpg
Austin Rover Mini 25 (Mk V) Washington DC Metro Area, USA.jpg
Mini 50 Mayfair (R56) front 20100711.jpg
Mini F56 LCI Cooper S Piccadilly Edition (1).jpg
Mini Park Lane limited edition model.jpg
Mini Racing Green 1993.jpg
Rover Mini Cooper Knightsbridge, Auto 2024, Zurich (PANA0824).jpg
Mini new Cooper S CHECKMATE option from 2005 forntsideright 2008-04-21 A.jpg'''.splitlines()

def rank_file(f):
    title=f['title'][5:]
    return (0 if re.search(r'\bfront(?: quarter| three.quarter)?\b|前方',title,re.I) else 1,
            2 if re.search(r'rear|back|hinten|arrière',title,re.I) else 0,
            0 if re.search(r'\b(?:19|20)\d\d\b',title) else 1,len(title),f['pageid'])

DETAILS = {
    4864366:'Wheel of PML Mini QED', 18029329:'Wheel detail', 22358493:'Rear badge and number plate',
    62521775:'Wheel detail', 63595007:'Mini 9X engine bay', 66343366:'Wolseley 1000 badge',
    71083404:'Rear lamp detail', 77487797:'Rear lamp detail', 81530016:'Front grille and S badge',
    81530021:'Lower grille detail', 81530580:'Showroom sign', 81530581:'MINI emblem',
    86822765:'Photograph displayed in an exhibition',
    115941146:'Luggage compartment with rear doors open', 116537139:'Interior and seats',
    147134265:'Rear model lettering',149187521:'Dashboard',174953671:'Front badge',
    175911106:'Interior and dashboard',
}

def select(inventory):
    selected={}
    for cat,items in inventory.items():
        sorted_items=sorted(items,key=rank_file)
        if not sorted_items:continue
        first=sorted_items[0]
        rear=next((x for x in sorted_items[1:] if re.search(r'\brear\b|arrière|heckansicht|後方',x['title'],re.I)),None)
        picks=[first]
        if rear:picks.append(rear)
        elif len(sorted_items)>1:picks.append(sorted_items[1])
        if any(item['pageid'] in DETAILS for item in picks):
            replacement=next((item for item in sorted_items if item not in picks and item['pageid'] not in DETAILS),None)
            if replacement:
                picks.append(replacement)
        for item in picks:
            selected[item['pageid']]=item['title']
    wanted=set(EXTRA_FILENAMES)
    for items in inventory.values():
        for item in items:
            if item['title'][5:] in wanted:
                selected[item['pageid']]=item['title']
    return selected

class PlainText(HTMLParser):
    def __init__(self):
        super().__init__(); self.parts=[]
    def handle_data(self, data):
        self.parts.append(data)
    def handle_starttag(self, tag, attrs):
        if tag=='br':self.parts.append(' ')
    def handle_endtag(self, tag):
        if tag in ('div','p','li'): self.parts.append(' ')

def plain(s):
    parser=PlainText()
    parser.feed(s); return re.sub(r'\s+',' ',''.join(parser.parts)).strip()

# English Commons file pages provide these names in prose rather than machine-readable Artist.
MANUAL_CREDITS = {
    162090: ('Jonas M. Luster', ['https://www.flickr.com/photos/jluster/14116475/']),
    301135: ('Adrian Pingstone (Arpingstone)', []),
    301136: ('Adrian Pingstone (Arpingstone)', []),
    301141: ('Minesweeper (English Wikipedia)', []),
    657321: ('sami73', ['https://www.flickr.com/photos/sami73/23553082/']),
    658525: ('Chrugail (German Wikipedia)', []),
    1463804: ('G®iffen', []),
    122848460: ('Charles01 (photograph), SteveBaker (crop and cleanup)',
                ['https://commons.wikimedia.org/wiki/File:Mini_1275GT_Wien_in_the_thaw_season.jpg']),
}

MANUAL_CAPTIONS = {
    162090: ('Photograph of Mini Cooper', '14 May 2005'),
    301135: ('1968 Riley Elf Mk3 seen at Filton Golf Club, Filton, Bristol, England.', 'October 2004'),
    301136: ('1968 Austin Mini Cooper (998 cc), at a Classics Rally, Bristol, England, in October 2003.', 'October 2003'),
    301141: ('Photo of 2004 MINI Cooper S taken on February 28, 2004', 'February 28, 2004'),
    658525: ('Mini Cooper schwarz', ''),
    1463804: ('6-wheeled Morris Mini stationcar seen at Kongens Nytorv in Copenhagen at some photo rally probably in 2005.', ''),
    122848460: ('Mini 1275GT Wien in the thaw season.jpg - cropped and cleaned up to emphasise the car.', ''),
}

class CreditLinks(HTMLParser):
    def __init__(self, base):
        super().__init__()
        self.base=base
        self.urls=[]
    def handle_starttag(self, tag, attrs):
        href=dict(attrs).get('href')
        if tag=='a' and href:
            url=urljoin(self.base,href)
            if url.startswith(('http://','https://')) and url not in self.urls:
                self.urls.append(url)

def add_credits(row):
    links=CreditLinks(row['source_url'])
    links.feed(row.get('rights_metadata',{}).get('Credit',''))
    pid=row['commons_pageid']
    if pid in MANUAL_CREDITS and (not row.get('creator') or row.get('creator_source')=='Commons file page'):
        row['creator'],extra=MANUAL_CREDITS[pid]
        row['creator_source']='Commons file page'
        links.urls.extend(u for u in extra if u not in links.urls)
    if pid in MANUAL_CAPTIONS:
        caption,date=MANUAL_CAPTIONS[pid]
        if not row.get('description'):
            row['description']=caption
            row['description_source']='Commons file page'
        if date and not row.get('date_as_reported'):
            row['date_as_reported']=date
            row['date_source']='Commons file page'
    row['source_credit_urls']=links.urls
    return row

def image_info(ids):
    return api(pageids='|'.join(map(str,ids)),prop='imageinfo',iiprop='url|extmetadata|mime|size',iiurlwidth=960,
               iiextmetadatafilter='Artist|Credit|Attribution|ImageDescription|DateTimeOriginal|LicenseShortName|LicenseUrl|UsageTerms|Restrictions|Copyrighted')['query']['pages']

def dimensions(data):
    if data[:2]!=b'\xff\xd8':raise ValueError('Not JPEG')
    pos=2
    while pos<len(data):
        if data[pos]!=255:raise ValueError('Invalid JPEG marker')
        while data[pos]==255:pos+=1
        marker=data[pos];pos+=1
        if marker in (0xd8,0xd9):continue
        n=int.from_bytes(data[pos:pos+2],'big')
        if marker in (192,193,194,195,197,198,199,201,202,203,205,206,207):
            h,w=struct.unpack('>HH',data[pos+3:pos+7]);return w,h
        pos+=n
    raise ValueError('JPEG size unknown')

def materialize(row):
    file = ROOT / row['local_path']
    data = file.read_bytes() if file.exists() else get(row['download_url'])
    w,h=dimensions(data)
    if min(w,h)<1 or data[-2:]!=b'\xff\xd9':
        raise ValueError('Invalid or truncated JPEG')
    if (w,h)!=(row['local_width_px'],row['local_height_px']):
        row['api_reported_download_size_px']=[row['local_width_px'],row['local_height_px']]
        row['local_width_px'],row['local_height_px']=w,h
    if not file.exists():file.write_bytes(data)
    row['local_bytes']=len(data)
    row['sha256']=hashlib.sha256(data).hexdigest()
    return row

def build():
    groups,inventory=list_categories()
    selected=select(inventory)
    allcats={}
    for cat,items in inventory.items():
        for item in items:
            allcats.setdefault(item['pageid'],[]).append(cat)
    file_titles={i['pageid']:i['title'] for items in inventory.values() for i in items}
    ids=sorted(selected)
    info={}
    for i in range(0,len(ids),20):
        info.update(image_info(ids[i:i+20]))
    print('files selected',len(ids),flush=True)
    candidates=[]; failures=[]
    for ident in ids:
        page=info[str(ident)]
        x=page.get('imageinfo',[{}])[0]
        meta={k:v['value'] for k,v in x.get('extmetadata',{}).items()}
        license_name=plain(meta.get('LicenseShortName',''))
        if not re.search(r'^(CC BY|CC0|Public domain|PD[- ])',license_name,re.I) or x.get('mime')!='image/jpeg':
            failures.append(dict(title=selected[ident], reason='Unselected license or MIME',license=license_name))
            continue
        cats=sorted(allcats[ident])
        artist=plain(meta.get('Artist',''))
        row=dict(name=page['title'][5:],source_url=x['descriptionurl'],original_url=x['url'],download_url=x.get('thumburl',x['url']),
                 category_labels=cats,category_source_urls=['https://commons.wikimedia.org/wiki/Category:'+quote(c.replace(' ','_'),safe='()') for c in cats],
                 eras=sorted({groups[c] for c in cats}),license=license_name,license_url=meta.get('LicenseUrl'),creator=artist,
                 credit=plain(meta.get('Credit','')),attribution=plain(meta.get('Attribution','')),
                 description=plain(meta.get('ImageDescription','')),date_as_reported=plain(meta.get('DateTimeOriginal','')),
                 rights_metadata=meta,commons_pageid=ident,original_width_px=x['width'],original_height_px=x['height'],
                 local_width_px=x.get('thumbwidth',x['width']),local_height_px=x.get('thumbheight',x['height']),
                 local_path=f'photos/{ident}.jpg')
        if ident in DETAILS:
            row['image_subject_note']=DETAILS[ident]
        candidates.append(add_credits(row))
    rows=[]
    def download(row):
        try:return materialize(row),None
        except Exception as e:return None,dict(title=row['name'],source_url=row['source_url'],reason=str(e))
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        for i,(row,err) in enumerate(pool.map(download,candidates),1):
            if row:rows.append(row)
            if err:failures.append(err)
            if i%30==0:print('downloads',i,'successful',len(rows),flush=True)
    with (ROOT/'records.jsonl').open('w') as f:
        for row in rows:f.write(json.dumps(row,ensure_ascii=False)+'\n')
    with (ROOT/'file_index.jsonl').open('w') as f:
        for ident,title in sorted(file_titles.items()):
            f.write(json.dumps(dict(commons_pageid=ident,file_title=title[5:],source_url='https://commons.wikimedia.org/wiki/'+quote(title.replace(' ','_'),safe=':()'),category_labels=sorted(allcats[ident])),ensure_ascii=False)+'\n')
    with (ROOT/'categories.jsonl').open('w') as f:
        for cat in sorted(inventory):
            images=[r['commons_pageid'] for r in rows if cat in r['category_labels']]
            f.write(json.dumps(dict(category=cat,era=groups[cat],source_url='https://commons.wikimedia.org/wiki/Category:'+quote(cat.replace(' ','_'),safe='()'),eligible_direct_files=len(inventory[cat]),saved_pageids=images),ensure_ascii=False)+'\n')
    (ROOT/'collection_issues.json').write_text(json.dumps(failures,indent=2,ensure_ascii=False)+'\n')
    print('saved',len(rows),'failed or skipped',len(failures),flush=True)

if __name__=='__main__':
    build()
