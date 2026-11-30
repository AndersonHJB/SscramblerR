"""Rebuild the offline indexes from the public-source snapshots in parts/. Python 3 standard library."""
import csv
import hashlib
import json
import re
import sqlite3
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
from urllib.parse import unquote, urlparse
from ancillary import DOC_COLUMNS, FAMILY_COLUMNS, NAME_COLUMNS, documents, families, family_photos, published_names
from registrations import add_tables

ROOT = Path(__file__).resolve().parents[1]
PARTS = ROOT / "parts"
OUT = ROOT / "data"
OUT.mkdir(exist_ok=True)
GROUPS = {
    "classic":"经典 Mini", "modern":"现代 MINI", "global":"MINI 全球官网",
    "museum":"英国汽车博物馆补录", "editions":"MINI USA 特别版", "china":"MINI 中国官网",
    "china-history":"中国大陆年款目录", "japan":"日本 CarSensor 年款目录",
    "japan-editions":"日本市场特别版", "regional-releases":"地区发布资料", "us-epa":"美国 EPA 年款配置",
    "specialist":"概念车、赛车与独立改装", "club-gallery":"车主俱乐部衍生车图册",
    "community":"社交平台作品与线索", "classic-related":"经典平台衍生车", "wiki-modern":"现代 MINI 百科资料",
    "japan-specifications":"日本原厂图册规格", "local-variants":"意大利及韩国市场补录",
    "australia-gvg":"澳大利亚政府车辆目录", "canada":"加拿大政府年款配置", "france":"法国 ADEME 车辆目录", "cup-racing":"单一品牌杯赛车", "us-manual-dimensions":"美国原厂手册尺寸补录",
}
MEDIA_GROUPS={
    "commons":"Wikimedia Commons", "classic_photo":"经典 Mini 照片", "classic_brochure":"经典宣传册",
    "historic_racing":"FIA 认证图", "museum":"博物馆藏车", "press":"BMW 新闻图片", "editions":"MINI USA 特别版图",
    "china":"MINI 中国官网", "china-history":"太平洋汽车", "china-gallery":"汽车之家车型图库",
    "japan":"日本 CarSensor", "club-gallery":"车主俱乐部图库","specialist":"赛事、展车与改装","cup-racing":"杯赛原厂与车队图片",
    "community":"社交平台封面", "japan-editions":"日本市场特别版","regional-releases":"区域官方发布",
    "classic-cards":"BMW Group Classic 车型卡", "regional-originals":"BMW 地区发布原图",
    "us-manual-dimensions":"美国车主手册尺寸图",
}
MODEL_COLUMNS=["id","collection","name","category","family","chassis","year_or_period","market","publisher","source_url","specific_url","dimensions_source_url","length_mm","width_mm","width_with_mirrors_mm","height_mm","wheelbase_mm","dimensions_as_reported","description_as_published","local_text","source_notes","source_file","source_line"]
MEDIA_COLUMNS=["id","collection","title","labels","source_url","original_url","credit","license","license_url","upstream_urls","local_path","preview_path","width_px","height_px","sha256","source_file","source_line"]
CODE = re.compile(r"\b[RFJU](?:5[023456789]|6[01567]|0[15]|25)\b", re.I)
JP = {"ミニエースマン":"Aceman","ミニクラブマン":"Clubman","ミニクロスオーバー":"Countryman / Crossover","ミニカントリーマン":"Countryman","ミニクーペ":"Coupé","ミニコンバーチブル":"Convertible","ミニペースマン":"Paceman","ミニロードスター":"Roadster"}
def j(val):return json.dumps(val,ensure_ascii=False,separators=(",",":"))
def val(v):return "" if v is None else (j(v) if isinstance(v,(list,dict)) else str(v))
def rows(path):
    if not path.is_file():return
    with path.open(encoding="utf-8-sig") as f:
        for i,line in enumerate(f,1):
            if line.strip():yield i,json.loads(line)
def write_csv(path,columns,items):
    with path.open("w",newline="",encoding="utf-8-sig") as f:
        w=csv.DictWriter(f,fieldnames=columns,extrasaction="ignore");w.writeheader();w.writerows(items)
def website(u):
    return urlparse(u).netloc.removeprefix("www.") if isinstance(u,str) else ""
def relative(part,path):
    if not isinstance(path,str) or not path:return ""
    f=part/path
    if f.is_file():return f.relative_to(ROOT).as_posix()
    return ""
def value_mm(text, default_unit=None):
    # Ranges and values qualified by model/body stay in the original field.
    v=str(text).strip()
    if default_unit=='mm' and re.fullmatch(r'\d{1,2}\.\d{3}',v):v=v.replace('.','')
    def parse(s,unit):
        d=Decimal(s.replace(',','')) * {'m':1000,'cm':10,'mm':1}[unit]
        return int(d) if d>0 and d==d.to_integral_value() else None
    if default_unit and re.fullmatch(r'\d+(?:\.\d+)?',v):return parse(v,default_unit)
    v=re.sub(r'^\d+(?:\.\d+)?\s*(?:in|inch|inches|ft)\.?\s*\(([^()]+)\)$',r'\1',v,flags=re.I)
    m=re.fullmatch(r'(\d[\d,]*(?:\.\d+)?)\s*(mm|cm|m)(?:\s*\(\d+(?:\.\d+)?\s*in\))?',v,re.I)
    if m:return parse(m[1],m[2].lower())
def dimensions(d):
    out={}
    if not isinstance(d,dict):return out
    names={'length':'length_mm','全長':'length_mm','width':'width_mm','全幅':'width_mm',
           'width excluding mirrors':'width_mm','width excluding door mirrors':'width_mm','width_without_mirrors':'width_mm','width including mirrors':'width_with_mirrors_mm','width including door mirrors':'width_with_mirrors_mm',
           'width_with_mirrors':'width_with_mirrors_mm','width_including_mirrors':'width_with_mirrors_mm','height':'height_mm','height (unladen)':'height_mm','全高':'height_mm',
           'wheelbase':'wheelbase_mm','wheel base':'wheelbase_mm','ホイールベース':'wheelbase_mm','轴距':'wheelbase_mm'}
    for k,v in d.items():
        key=re.sub(r'\s*/\s*','/',k.lower().strip())
        if key in ['全長×全幅×全高','length/width/height'] or ('车身尺寸' in key and '长' in key):
            raw=str(v).strip()
            if key=='length/width/height':parts=[n.strip().replace('.','') for n in re.sub(r'\s*mm$','',raw).split('/')];unit='mm'
            else:parts=raw.replace(' mm','').split('×');unit='mm' if raw.endswith('mm') else None
            if len(parts)==3:
                for col,part in zip(['length_mm','width_mm','height_mm'],parts):
                    fixed=value_mm(part,unit)
                    if fixed:out[col]=fixed
            continue
        if key=='original dimensions':
            for n,dim in re.findall(r'(\d+)\s*mm\s*\(([lwh])\)',str(v),re.I):out[{'l':'length_mm','w':'width_mm','h':'height_mm'}[dim.lower()]]=int(n)
            continue
        unit=d.get('unit') if d.get('unit') in ['mm','cm','m'] else None
        m=re.search(r'(?:_|\s*\()(mm|cm|m)\)?$',key)
        if m:unit=m[1];key=key[:m.start()]
        if key not in names:continue
        # X-raid publishes 2.900 mm as 2900 mm, using a German thousands separator.
        raw=re.sub(r'^([1-9])\.(\d{3})\s*mm$',r'\1\2 mm',str(v).strip())
        fixed=value_mm(raw,unit)
        if fixed:out[names[key]]=fixed
    return out

def build():
    evidence=[];media=[];raw_by_id={};med_seen={};by_path={};by_source=defaultdict(list)
    def add_media(part,group,title,im,origin,line,tags=None):
        if not isinstance(im,dict):return
        loc=relative(part,im.get('local_path') or im.get('filename'))
        if not loc:return
        src=im.get('source_url') or im.get('asset_page') or im.get('source_page')
        if not src:return
        original=im.get('original_url') or im.get('original_image_url') or im.get('image_url') or im.get('asset_url') or im.get('download_url')
        # Keep citations that differ for the same photograph, even when the bytes are identical.
        key=(loc,src)
        if key in med_seen:return med_seen[key]
        mid=f"P{len(media)+1:05d}";med_seen[key]=mid
        if isinstance(tags,list):tags=' · '.join(map(str,tags))
        credit=next((val(im.get(k)) for k in ('creator','artist','attribution','provider_credit_field','credit','publisher') if im.get(k)),'')
        if group=='press' and not credit:credit='BMW Group；逐图署名见原页'
        if group=='classic_brochure' and not credit:credit='Autoarkiv；各册出版者见扫描件'
        lic=im.get('license') or im.get('rights') or im.get('copyright','')
        entry=dict(id=mid,collection=MEDIA_GROUPS.get(group,group),title=title or Path(loc).name,labels=val(tags),source_url=src,original_url=original,
                   credit=credit,license=val(lic),license_url=im.get('license_url') or im.get('rights_url') or '',upstream_urls=val(im.get('source_credit_urls')),
                   local_path=loc,preview_path=relative(part,im.get('preview_path')),width_px=im.get('width_px') or im.get('local_width_px') or im.get('width'),height_px=im.get('height_px') or im.get('local_height_px') or im.get('height'),sha256=im.get('sha256') or hashlib.sha256((ROOT/loc).read_bytes()).hexdigest(),
                   source_file=origin.relative_to(ROOT).as_posix(),source_line=line)
        by_path[loc]=mid;by_source[src].append(mid);media.append(entry);return mid
    # Preserve repository file-page metadata, including upstream photographer links, for each preview.
    p=PARTS/'images';meta={r['commons_pageid']:r for _,r in rows(p/'file_metadata.jsonl')}
    full=p/'preview_files.jsonl'
    sources=[p/'records.jsonl',full if full.exists() else p/'preview_progress.jsonl']
    for f in sources:
        for i,r in rows(f):
            m=meta.get(r.get('commons_pageid'),{});mix={**m,**{k:v for k,v in r.items() if v is not None and v!=''}}
            add_media(p,'commons',mix.get('name'),mix,f,i,mix.get('category_labels'))
    p=PARTS/'classic'
    for fname,group in [('images.jsonl','classic_photo'),('brochures.jsonl','classic_brochure'),('fia-images.jsonl','historic_racing')]:
        f=p/fname
        for i,r in rows(f):
            name=r.get('title') or (unquote(r['source_url']).split('/')[-1].replace('-',' ') if r.get('source_url') else '')
            add_media(p,group,name,r,f,i,r.get('album'))
    mf=p/'museum.jsonl'
    for i,r in rows(mf):
        if r.get('museum_image'):
            im={'rights':'英国汽车博物馆标示馆藏图片版权，未核实开放许可',**r['museum_image']}
            add_media(p,'museum',r['name'],im,mf,i)
    mf=p/'sources.jsonl'
    for i,r in rows(mf):
        if Path(r.get('local_path','')).suffix.lower() in ['.jpg','.jpeg','.png']:
            add_media(p,'classic_brochure',r['title'],{**r,'original_url':r['source_url'],'rights':'Rover 原版宣传册，2000 Mini Register 收藏；未核实开放许可'},mf,i)
    for group,fname in [('modern','press-images.jsonl'),('china-history','images.jsonl'),('japan','images.jsonl'),('china-gallery','images.jsonl')]:
        p=PARTS/group;f=p/fname
        for i,r in rows(f):
            if group=='modern':
                add_media(p,'press',r.get('title'),r,f,i,r.get('scope'))
            elif group=='china-history':
                refs=r.get('source_models') or [];im={**r,'source_url':refs[0]['source_url'] if refs else '', 'publisher':'太平洋汽车／原图权利人'}
                add_media(p,group,' / '.join(dict.fromkeys(a['source_model_name'] for a in refs)),im,f,i,r.get('image_scope'))
            else:add_media(p,group,r['name'],r.get('asset'),f,i,r.get('section'))
    p=PARTS/'classic-cards';f=p/'cards.jsonl'
    for i,r in rows(f):
        im=r.get('image')
        if im:add_media(p,'classic-cards',r['name'],im,f,i,[r['name'],im.get('scope') or '原厂车型卡图片'])
    inputs=[(k,k,'records.jsonl') for k in GROUPS if k not in ['classic-related','japan-specifications']]
    inputs += [('classic','classic-related','related-vehicles.jsonl'),('japan-editions','japan-specifications','brochure-specs.jsonl')]
    for part,collection,filename in inputs:
        p=PARTS/part;f=p/filename
        for i,r in rows(f):
            n=r['name'];src=r['source_url'];assets=r.get('images') or []
            if isinstance(assets,dict):assets=[assets]
            nested_ids=[]
            for item in assets:
                aid=add_media(p,part,n,item,f,i,r.get('category'))
                if aid:nested_ids.append(aid)
            if r.get('category')=='publisher photo':continue
            id_=f"{collection}-{i:05d}"
            dims=r.get('dimensions') or {};specsrc=(r.get('dimensions_source_url') or r.get('dimension_source_url') or r.get('specs_source_url') or dims.get('source_url') or src) if dims else ''
            year=next((val(r[k]) for k in ('year','period_jp','model_year','release_date','date','specification_as_of','announcement_date') if r.get(k)), '')
            chassis=val(r.get('chassis') or (r.get('code') if part=='china' else ''))
            if not chassis and part=='australia-gvg':
                published=r.get('model_series_as_published') or ''
                if CODE.fullmatch(published):chassis=published
            fam=val(r.get('family'))
            if part=='japan':
                label=r.get('family') or n
                fam=JP.get(label,('Rover Mini' if '/rover/' in src else 'MINI Hatch' if label=='ミニ' else label))
            pub=val(r.get('publisher') or r.get('source') or ('CarSensor / Recruit' if part=='japan' else '') or website(src))
            sourcefile=f.relative_to(ROOT).as_posix();specific=r.get('detail_url') or r.get('model_url') or r.get('source_page') or ''
            ent=dict(id=id_,collection=GROUPS[collection],name=n,category=val(r.get('category') or ('manufacturer_brochure_specification' if collection=='japan-specifications' else '')),family=fam,chassis=chassis,year_or_period=year,
                     market=val(r.get('market') or r.get('country_heading') or r.get('country')),publisher=pub,source_url=src,specific_url=specific,
                     dimensions_source_url=specsrc,dimensions_as_reported=j(dims) if dims else '',source_notes=val(r.get('source_anomaly') or r.get('dimension_note') or r.get('dimension_notes') or r.get('source_note') or r.get('notes') or r.get('dimension_scope')),source_file=sourcefile,source_line=i,**dimensions(dims))
            ids=list(nested_ids);path=relative(p,r.get('image'))
            if path and path in by_path:ids.append(by_path[path])
            for imagepage in r.get('image_pages',[]):
                if isinstance(imagepage,str):ids+=by_source.get(imagepage,[])
            if part in ('classic','museum') and r.get('category') in ('museum_vehicle','museum vehicle','motorsport_homologation'):ids+=by_source.get(src,[])
            if part=='classic' and r.get('category')=='manufacturer_catalogue':ids+=by_source.get(src,[])
            if part=='japan' and r.get('category')=='generation':ids+=by_source.get(src,[])
            ent['media_ids']=list(dict.fromkeys(ids))
            evidence.append(ent);raw_by_id[id_]=r
    # Files added by the regional source collectors use each collection's own media manifest.
    for part,filename in [('regional-releases','press-images.jsonl'),('regional-releases','press-originals.jsonl'),('regional-releases','national-images.jsonl'),('japan-editions','images.jsonl'),('cup-racing','images.jsonl'),('us-manual-dimensions','images.jsonl')]:
        p=PARTS/part;f=p/filename
        for i,r in rows(f):
            if filename in ['press-images.jsonl','press-originals.jsonl']:
                im={**r,'source_url':r.get('asset_page_url') or r['source_url'],'publisher':'BMW Group','rights':r.get('rights') or 'BMW Group 新闻图库，单图权利与使用条件见来源页'}
                mid=add_media(p,'regional-originals' if filename=='press-originals.jsonl' else part,r.get('gallery_caption') or r.get('publisher_filename'),im,f,i)
                if mid:by_source[r['source_url']].append(mid)
            elif part=='japan-editions':
                im={**r,'publisher':'MINI Japan','original_url':r['source_url']+'#page='+str(r['source_pdf_pages'][0]),'preview_path':'browser-previews/'+Path(r['local_path']).stem+'.jpg'}
                title=r['brochure_title']+' · PDF p. '+', '.join(map(str,r['source_pdf_pages']))
                add_media(p,part,title,im,f,i,r.get('caption_scope'))
            elif part=='cup-racing':
                add_media(p,part,r.get('name') or r.get('title'),r,f,i)
            elif part=='us-manual-dimensions':
                containing_pdf=unquote(urlparse(r['source_url']).path).rsplit('/',1)[-1]
                title=containing_pdf+' · PDF p. '+str(r['observations'][0]['pdf_page'])
                add_media(p,part,title,{**r,'original_url':r['source_url']},f,i,'美国原厂工程尺寸图')
            else:
                im={**r,'publisher':'MINI 官方区域网站','rights':r.get('rights') or '官网图片，未核实开放许可'}
                add_media(p,part,r.get('caption') or unquote(urlparse(r.get('asset_url','')).path.rsplit('/',1)[-1]),im,f,i)
    # Model pages and local asset paths are safe exact joins within the same collection.
    for row in evidence:
        r=raw_by_id[row['id']];part=(ROOT/row['source_file']).parent
        paths=[x for x in [r.get('image'),r.get('local_image'),r.get('image_path'),r.get('local_figure'),r.get('source_local_path'),*(r.get('photo_paths') or [])] if isinstance(x,str)]
        paths.extend(p['local_path'] for p in r.get('photos_from_captions',[]) if p.get('local_path'))
        for path in paths:
            key=relative(part,path)
            if key in by_path:row['media_ids'].append(by_path[key])
        if part.name=='regional-releases':row['media_ids'].extend(by_source.get(r['source_url'],[]))
        row['media_ids']=list(dict.fromkeys(row['media_ids']))
    return evidence,media,raw_by_id

# Associate Chinese configuration IDs only with image pages exposing the same ID.
def link_china(evidence,media,raw):
    index=defaultdict(list)
    for pic in media:
        if pic['collection']!=MEDIA_GROUPS['china-gallery']:continue
        m=re.search(r'/imgs-\d+-(\d+)-',pic['source_url'])
        if m:index[m[1]].append(pic['id'])
    for row in evidence:
        if row['collection']==GROUPS['china-history'] and website(row['source_url']).endswith('autohome.com.cn'):
            ids=index.get(str(raw[row['id']].get('model_id')),[])
            row['media_ids']=list(dict.fromkeys(row['media_ids']+ids))

def create_db(evidence,media,raw,refs,pdfs,texts,names,family_links):
    db_tmp=OUT/'mini.tmp.sqlite';db_tmp.unlink(missing_ok=True)
    db=sqlite3.connect(db_tmp)
    numeric={'length_mm','width_mm','width_with_mirrors_mm','height_mm','wheelbase_mm','width_px','height_px','source_line'}
    for table,fields,records in [('models',MODEL_COLUMNS,evidence),('media',MEDIA_COLUMNS,media)]:
        defs=[f'{k} '+('INTEGER' if k in numeric else 'TEXT')+(' PRIMARY KEY' if k=='id' else '') for k in fields]
        if table=='models':defs.append('source_data_json TEXT')
        db.execute(f"CREATE TABLE {table} ({','.join(defs)})")
        vals=[tuple(r.get(k) for k in fields)+((j(raw[r['id']]),) if table=='models' else ()) for r in records]
        db.executemany(f"INSERT INTO {table} VALUES ({','.join('?' for _ in defs)})",vals)
        for col in ['name','family','chassis'] if table=='models' else ['sha256','source_url','local_path']:
            db.execute(f'CREATE INDEX {table}_{col} ON {table}({col})')
    db.execute('CREATE TABLE model_media(model_id TEXT REFERENCES models(id), media_id TEXT REFERENCES media(id), PRIMARY KEY(model_id,media_id))')
    db.executemany('INSERT INTO model_media VALUES (?,?)',[(r['id'],mid) for r in evidence for mid in r['media_ids']])
    for table,columns,data in [('families',FAMILY_COLUMNS,refs),('documents',DOC_COLUMNS,pdfs)]:
        db.execute(f"CREATE TABLE {table} ({','.join(k+' TEXT' for k in columns)})")
        db.executemany(f"INSERT INTO {table} VALUES ({','.join('?' for k in columns)})",[tuple(r.get(k) for k in columns) for r in data])
    db.execute('CREATE TABLE family_media (family_evidence_id TEXT REFERENCES models(id), media_id TEXT REFERENCES media(id), source_categories TEXT, PRIMARY KEY(family_evidence_id, media_id))')
    db.executemany('INSERT INTO family_media VALUES (?,?,?)',[(r['family_evidence_id'],r['media_id'],r['source_categories']) for r in family_links])
    add_tables(db,ROOT,OUT/'registrations.js')
    db.execute('CREATE VIEW dimensions AS SELECT * FROM models WHERE dimensions_as_reported != \'\'')
    db.execute('CREATE TABLE source_texts (local_text TEXT PRIMARY KEY, source_url TEXT, title TEXT, publisher TEXT, sha256 TEXT, content TEXT)')
    db.executemany('INSERT INTO source_texts VALUES (?,?,?,?,?,?)',[(r['local_text'],r['source_url'],r['title'],r['publisher'],r['sha256'],(ROOT/r['local_text']).read_text(encoding='utf-8')) for r in texts])
    db.execute('CREATE TABLE published_names (id TEXT PRIMARY KEY, name TEXT, aliases_as_written TEXT, evidence_count INTEGER)')
    db.execute('CREATE TABLE name_evidence (name_id TEXT REFERENCES published_names(id), model_id TEXT REFERENCES models(id), PRIMARY KEY(name_id,model_id))')
    db.executemany('INSERT INTO published_names VALUES (?,?,?,?)',[(r['id'],r['name'],r['as_written'],r['evidence_count']) for r in names])
    db.executemany('INSERT INTO name_evidence VALUES (?,?)',[(r['id'],mid) for r in names for mid in r['evidence_ids'].split(' | ')])
    db.commit()
    assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
    assert db.execute('PRAGMA foreign_key_check').fetchall()==[]
    db.close();db_tmp.replace(OUT/'mini.sqlite')

def assemble():
    evidence,media,raw=build();link_china(evidence,media,raw)
    local_texts=[r for _,r in rows(PARTS/'text-archive/texts.jsonl')]
    for _,r in rows(PARTS/'japan-press/texts.jsonl'):
        loc=relative(PARTS/'japan-press',r['local_path'])
        if loc:local_texts.append(dict(title=r['name'],source_url=r['source_url'],document_url=r.get('document_url'),publisher=r['publisher'],
                 local_text=loc,sha256=r['sha256'],scope=r['text_scope'],snapshot_path=''))
    source_text={u.split('#')[0]:t['local_text'] for t in local_texts for u in [t['source_url'],t.get('document_url')] if u}
    catalogue_text={r['source_url']:r.get('description_as_published','') for _,r in rows(PARTS/'classic-cards/cards.jsonl')}
    for row in evidence:
        r=raw[row['id']]
        row['local_text']=source_text.get(row['source_url'].split('#')[0]) or source_text.get(r.get('source_pdf_url'),'')
        row['description_as_published']=val(r.get('description_as_published') or r.get('description') or catalogue_text.get(row['source_url'],''))
    write_csv(OUT/'models.csv',MODEL_COLUMNS,evidence)
    write_csv(OUT/'dimensions.csv',MODEL_COLUMNS,[row for row in evidence if row['dimensions_as_reported']])
    write_csv(OUT/'media.csv',MEDIA_COLUMNS,media)
    linked_media={p['id']:p for p in media}
    edges=({'model_id':r['id'],'model_name':r['name'],'media_id':mid,'photo_title':linked_media[mid]['title'],
            'local_path':linked_media[mid]['local_path'],'media_source_url':linked_media[mid]['source_url']} for r in evidence for mid in r['media_ids'])
    write_csv(OUT/'model_media.csv',['model_id','model_name','media_id','photo_title','local_path','media_source_url'],edges)
    refs=families(evidence,raw);pdfs=documents(ROOT)
    family_links=family_photos(refs,media)
    write_csv(OUT/'family_media.csv',['family_evidence_id','family','chassis','media_id','photo_title','source_categories','photo_source_url'],family_links)
    names=published_names(evidence)
    write_csv(OUT/'names.csv',NAME_COLUMNS,names)
    write_csv(OUT/'families.csv',FAMILY_COLUMNS,refs)
    write_csv(OUT/'documents.csv',DOC_COLUMNS,pdfs)
    create_db(evidence,media,raw,refs,pdfs,local_texts,names,family_links)
    # Browsers block fetch() on local folders; a local script keeps the catalogue fully offline.
    mdcols=['id','collection','name','category','family','chassis','year_or_period','market','publisher','source_url','specific_url','dimensions_source_url','length_mm','width_mm','width_with_mirrors_mm','height_mm','wheelbase_mm','dimensions_as_reported','description_as_published','media_ids','source_file','source_line']
    piccols=['id','collection','title','labels','source_url','original_url','credit','license','license_url','upstream_urls','local_path','preview_path','width_px','height_px']
    payload={'models':[[r.get(k) for k in mdcols] for r in evidence], 'modelKeys':mdcols,
             'media':[[r.get(k) for k in piccols] for r in media], 'mediaKeys':piccols,'families':refs,'documents':pdfs,'texts':local_texts}
    write_csv(OUT/'texts.csv',['title','source_url','document_url','revision_url','publisher','scope','local_text','snapshot_path','sha256'],local_texts)
    (OUT/'browse.js').write_text('window.MINI_ARCHIVE='+j(payload)+';\n',encoding='utf-8')
    (OUT/'details.js').write_text('window.MINI_DETAILS='+j(raw)+';\n',encoding='utf-8')
    stats={'snapshot':'2026-11-25','models':len(evidence),'with_dimensions':sum(bool(r['dimensions_as_reported']) for r in evidence),
           'complete_lwh_mm':sum(all(r.get(k) for k in ('length_mm','width_mm','height_mm')) for r in evidence),
           'media_entries':len(media),'image_paths':len({r['local_path'] for r in media}),'image_hashes':len({r['sha256'] for r in media}),
           'family_reference_rows':len(refs),'published_name_strings':len(names),'indexed_pdf_files':len(pdfs),'offline_text_files':len(local_texts),
           'model_collections':dict(Counter(r['collection'] for r in evidence)),'media_collections':dict(Counter(r['collection'] for r in media))}
    (OUT/'summary.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in stats.items() if not isinstance(v,dict)},ensure_ascii=False))
if __name__=='__main__':assemble()
