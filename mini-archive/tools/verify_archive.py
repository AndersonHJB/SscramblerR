"""Verify local bytes, dimensions, provenance joins and government audit counts."""
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlparse
import csv
import hashlib
import json
import sqlite3
import subprocess
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'data'
def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):
            h.update(chunk)
    return h.hexdigest()
def table(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def require(condition,note):
    if not condition:errors.append(note)
def valid_url(value):
    u=urlparse(value or '')
    return u.scheme in ['http','https'] and bool(u.netloc)
def verify_photo(item):
    path,entries=item;notes=[]
    try:
        image=ROOT/path
        actual=digest(image)
        with Image.open(image) as im:
            im.load()
            w,h=im.size
        for r in entries:
            if actual!=r['sha256']:notes.append('image SHA-256: '+path)
            if r['width_px'] and r['height_px'] and (w,h)!=(int(r['width_px']),int(r['height_px'])):notes.append('image dimensions: '+path+f' actual={w}x{h} listed='+str((r['width_px'],r['height_px'])))
        return notes
    except Exception as e:return [path+' '+str(e)]
def verify_pdf(r):
    f=ROOT/r['local_path']
    try:
        assert digest(f)==r['sha256'],'incorrect SHA-256'
        proc=subprocess.run(['pdfinfo',str(f)],capture_output=True)
        assert proc.returncode==0,'pdfinfo read failure'
        return []
    except Exception as e:return [str(f)+' '+str(e)]
errors=[]
models=table(OUT/'models.csv');media=table(OUT/'media.csv');documents=table(OUT/'documents.csv')
grouped=defaultdict(list);src_cache={}
for r in models:
    src=r['source_file']
    if src not in src_cache:
        src_cache[src]=[json.loads(l) for l in (ROOT/src).open(encoding='utf-8') if l.strip()]
    orig=src_cache[src][int(r['source_line'])-1]
    require(r['name']==orig.get('name') and orig.get('source_url')==r['source_url'],'model raw record mismatch '+r['id'])
    require(valid_url(r['source_url']),'model source URL '+r['id'])
    if r['dimensions_as_reported']:
        require(bool(r['dimensions_source_url']) and json.loads(r['dimensions_as_reported'])==orig.get('dimensions'),'dimensions raw mismatch '+r['id'])
for r in media:
    require(valid_url(r['source_url']),'media source '+r['id'])
    require((ROOT/r['source_file']).is_file(),'media original source manifest '+r['id'])
    if r['original_url']:require(valid_url(r['original_url']),'media upstream '+r['id'])
    grouped[r['local_path']].append(r)
for r in documents:
    require(valid_url(r['source_url']) and valid_url(r['document_url']),'document URL '+r['local_path'])
with ThreadPoolExecutor(4) as ex:
    for result in ex.map(verify_photo,grouped.items()):errors.extend(result)
    for result in ex.map(verify_pdf,documents):errors.extend(result)
for t in table(OUT/'texts.csv'):
    require(valid_url(t['source_url']) and digest(ROOT/t['local_text'])==t['sha256'],'text provenance or digest '+t['local_text'])
img_files={p.relative_to(ROOT).as_posix() for p in (ROOT/'parts').rglob('*') if p.suffix.lower() in {'.jpg','.jpeg','.png','.gif','.webp','.jp2','.avif'} and p.is_file()}
previews={r['preview_path'] for r in media if r['preview_path']}
for p in previews:
    try:
        with Image.open(ROOT/p) as im:im.load()
    except Exception as e:errors.append('preview '+p+' '+str(e))
pdf_files={p.relative_to(ROOT).as_posix() for p in (ROOT/'parts').rglob('*.pdf')}
unindexed_images=sorted(img_files-set(grouped)-previews)
unindexed_pdfs=sorted(pdf_files-{r['local_path'] for r in documents})
require(not unindexed_images,'unindexed images: '+str(len(unindexed_images)))
require(not unindexed_pdfs,'unindexed PDFs: '+str(len(unindexed_pdfs)))
with sqlite3.connect(OUT/'mini.sqlite') as db:
    result=db.execute('pragma integrity_check').fetchone()[0]
    fk=db.execute('pragma foreign_key_check').fetchall()
    require(result=='ok' and not fk,'SQLite integrity/foreign keys')
    sizes={t:db.execute('select count(*) from '+t).fetchone()[0] for t in ['models','media','model_media','families','family_media','published_names','name_evidence','documents','source_texts','registrations','registration_sources']}
    require(sizes['models']==len(models) and sizes['media']==len(media) and sizes['documents']==len(documents),'SQL vs CSV mismatch')
    require(sizes['model_media']==len(table(OUT/'model_media.csv')),'model_media does not match CSV')
    require(sizes['family_media']==len(table(OUT/'family_media.csv')),'family_media does not match CSV')
    reg_lwh=db.execute('select count(*) from registrations where length_mm > 0 and width_mm > 0 and height_mm > 0').fetchone()[0]
    require(reg_lwh==4366,'RDW count with complete dimensions')
    commons_audit=json.loads((ROOT/'parts/images/verification.json').read_text())
    commons_rows=[r for r in media if r['collection']=='Wikimedia Commons']
    require(len(commons_rows)==commons_audit['candidate_files'] and all(r['credit'] and r['license'] and r['original_url'] for r in commons_rows),'Commons index, origin or rights')
    survey=[json.loads(line) for line in (ROOT/'parts/china-gallery/gallery-checks.jsonl').open()]
    directory_ids={str(json.loads(line)['model_id']) for line in (ROOT/'parts/china-history/autohome-models.jsonl').open()}
    require(len(survey)==len(directory_ids) and {r['model_id'] for r in survey}==directory_ids,'mainland gallery coverage')
    local_by_trim=Counter()
    for row in db.execute("""SELECT m.source_data_json,p.source_url FROM model_media j
                            JOIN models m ON m.id=j.model_id JOIN media p ON p.id=j.media_id
                            WHERE p.collection='汽车之家车型图库'"""):
        model_id=str(json.loads(row[0])['model_id'])
        require('-'+model_id+'-' in row[1],'gallery image associated with a different trim '+model_id)
        local_by_trim[model_id]+=1
    require(all(local_by_trim[r['model_id']]==r.get('saved_assets',0) for r in survey),'gallery model-image associations')
    manuals_with_figure=db.execute("""SELECT count(DISTINCT model_id) FROM model_media j
        JOIN media p ON p.id=j.media_id WHERE p.collection='美国车主手册尺寸图'""").fetchone()[0]
    require(manuals_with_figure==sum(bool(r.get('local_figure')) for r in src_cache['parts/us-manual-dimensions/records.jsonl']),'US manual figure associations')
groups=Counter(r['collection'] for r in models)
doc_publication_sizes=Counter(r['collection'] for r in documents)
result={'as_of':'2026-11-25','ok':not errors,'sqlite_integrity':result,'foreign_key_violations':len(fk),'sqlite_table_counts':sizes,
        'model_records_checked_against_own_source_line':len(models),'distinct_local_images_decoded_and_hashed':len(grouped),'additional_browser_format_previews_decoded':len(previews),
        'pdfs_opened_and_hashed':len(documents),'pdf_collections':doc_publication_sizes,'registration_combinations_with_lwh':reg_lwh,
        'commons_images_with_credit_rights_original':len(commons_rows),'autohome_configurations_checked':len(survey),'autohome_configurations_with_saved_pictures':len(local_by_trim),
        'autohome_validated_image_associations':sum(local_by_trim.values()),'us_manual_records_linked_to_engineering_figures':manuals_with_figure,
        'unindexed_images':unindexed_images,'unindexed_pdfs':unindexed_pdfs,'issues':errors}
(OUT/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k not in ['pdf_collections','unindexed_images','unindexed_pdfs','issues']},ensure_ascii=False))
for error in errors[:15]:print(error)
raise SystemExit(0 if not errors else 1)
