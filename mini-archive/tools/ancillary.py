"""Indexes for vehicle families and source documents associated with the evidence."""
import hashlib
import json
from pathlib import Path

FAMILY_COLUMNS = ['section', 'name', 'chassis', 'year_or_period', 'source_url', 'supporting_url', 'evidence_id']
DOC_COLUMNS = ['title', 'collection', 'document_url', 'source_url', 'local_path', 'sha256', 'source_file', 'source_line']

def families(evidence, raw):
    result = []
    chassis = set()
    for r in evidence:
        src = raw[r['id']]
        section, name, year, code = '', r['name'], r['year_or_period'], r['chassis']
        if r['collection'] == '经典 Mini':
            section = {'manufacturer_catalogue':'BMW Group Classic 原厂车型卡', 'generation':'经典 Mini 世代'}.get(r['category'])
        elif r['collection'] == '现代 MINI':
            if r['category'] == 'parts_catalogue_variant':
                code = code.split()[0]
                if code in chassis:
                    continue
                chassis.add(code)
                section, name, year = '现代 MINI 车身与底盘代号', r['family'], ''
            elif r['category'] == 'manufacturer_launch_announcement' and 'Clubvan' in name:
                if 'Clubvan' in chassis:
                    continue
                chassis.add('Clubvan')
                section, name, year = '现代 MINI 车身与底盘代号', 'Clubvan', '2012（发布）'
        if section:
            result.append(dict(section=section, name=name, chassis=code, year_or_period=year, source_url=r['source_url'],
                               supporting_url=src.get('family_reference_url') or src.get('corroborating_url') or '', evidence_id=r['id']))
    return result

def family_photos(refs, media):
    """Link representatives to generation pages using the Commons file categories."""
    import re
    from collections import defaultdict
    groups = defaultdict(list)
    chassis = re.compile(r'\b[RFJU]\d{2}\b', re.I)
    generation = re.compile(r'\bMark (VII|VI|IV|V|III|II|I)\b', re.I)
    for photo in media:
        if photo['collection'] != 'Wikimedia Commons':
            continue
        labels = photo['labels']
        title = photo['title'].casefold()
        codes = {code.upper() for code in chassis.findall(labels)}
        marks = {mark.upper() for mark in generation.findall(labels)}
        title_codes = {code.upper() for code in chassis.findall(title)}
        if codes and title_codes and codes != title_codes:
            continue
        if re.search(r'\b(grill|grille|badge|engine|dashboard|interior|wheel|bull|diecast|toy|light|lights|headlight|taillight)\b',title):
            continue
        if 'aceman' in labels.casefold().split() and title_codes == {'J05'}:
            codes = title_codes
        if 'R55' in codes and 'clubvan' in title and 'concept' not in title:
            groups['Clubvan'].append(photo)
            continue
        if len(codes) == 1 and not marks:
            groups[codes.pop()].append(photo)
        if len(marks) == 1 and not codes:
            groups['Mark '+marks.pop()].append(photo)
        if 'mini clubvan' in labels.casefold() and 'concept' not in labels.casefold():
            groups['Clubvan'].append(photo)
    links = []
    for ref in refs:
        mark = generation.search(ref['name'])
        if ref['section'] == '经典 Mini 世代' and mark:
            key = 'Mark '+mark[1].upper()
        elif ref['section'] == '现代 MINI 车身与底盘代号':
            key = ref['chassis'] or ref['name']
        else:
            continue
        choices = sorted(groups[key], key=lambda p: ('/photos/' not in p['local_path'],key.casefold() not in p['title'].casefold()))
        years = re.findall(r'\b(?:19|20)\d{2}\b',ref['year_or_period'])
        if key.startswith('Mark ') and len(years)==2:
            choices = [p for p in choices if not re.match(r'^\d{4}\b',p['title']) or years[0] <= p['title'][:4] <= years[1]]
        fronts = [p for p in choices if re.search(r'front',p['title'],re.I)]
        rears = [p for p in choices if re.search(r'rear|heckansicht',p['title'],re.I)]
        def angle_neutral_title(photo):
            return re.sub(r'frontansicht|heckansicht|front|rear|right|left','',photo['title'].casefold()).strip()
        by_title = {angle_neutral_title(p):p for p in reversed(rears)}
        front = next((p for p in fronts if angle_neutral_title(p) in by_title and '/photos/' in p['local_path']),None)
        if front is None:
            front = next(iter(fronts),None)
        rear = by_title.get(angle_neutral_title(front)) if front else None
        if rear is None:
            rear = next((p for p in rears if p != front),None)
        selected = []
        for photo in [front,rear,*choices]:
            if photo and photo['id'] not in selected:
                selected.append(photo['id'])
                links.append(dict(family_evidence_id=ref['evidence_id'],family=ref['name'],chassis=ref['chassis'],
                                  media_id=photo['id'],photo_title=photo['title'],source_categories=photo['labels'],photo_source_url=photo['source_url']))
            if len(selected) == 2:
                break
        ref['representative_images'] = selected
    return links

def documents(root):
    out, known = [], {}
    base = root/'parts'
    def add(group, title, local, url, source, owner, line, checksum=''):
        if not local or not url:
            return
        full = base/group/local
        if not full.is_file() or full.suffix.lower() != '.pdf':
            return
        key = full.relative_to(root).as_posix()
        if key in known:
            return
        known[key] = True
        out.append(dict(collection=group, title=title or full.name, document_url=url, source_url=source or url, local_path=key,
                        sha256=checksum or hashlib.sha256(full.read_bytes()).hexdigest(), source_file=owner.relative_to(root).as_posix(), source_line=line))
    for fname in ['manuals/files.jsonl','classic/fia.jsonl','classic/sources.jsonl','modern/enthusiast-documents.jsonl','modern/press-specification-files.jsonl',
                  'china/records.jsonl','specialist/records.jsonl','japan-editions/brochures.jsonl','regional-releases/press-document-files.jsonl',
                  'local-variants/documents.jsonl','cup-racing/documents.jsonl','japan-press/documents.jsonl']:
        owner=base/fname
        if not owner.is_file():
            continue
        group=owner.parent.name
        for line, data in enumerate(owner.open(),1):
            r=json.loads(data)
            if group == 'manuals':
                title=' / '.join(dict.fromkeys(x['listed_title'] for x in r['listed_for']))
                add('',title,r.get('local_file'),r.get('download_url') or r['source_url'],r['catalogue_url'],owner,line,r.get('sha256'))
            elif fname=='classic/sources.jsonl':
                add(group,r['title'],r.get('local_path'),r.get('source_url'),r.get('source_url'),owner,line,r.get('sha256'))
            elif group == 'classic':
                for doc in r.get('document_files',[]):
                    add(group,r['name']+' · '+doc['label'],doc.get('local_path'),doc.get('source_url'),r['source_url'],owner,line,doc.get('sha256'))
            elif group == 'modern':
                add(group,r.get('label') or r.get('title'),r.get('filename') or r.get('local_pdf'),r.get('pdf') or r.get('source_url'),r.get('page'),owner,line,r.get('sha256'))
            elif group == 'japan-editions':
                add(group,r.get('title') or Path(r.get('local_path') or '').stem,r.get('local_path'),r.get('source_url'),r.get('source_page'),owner,line,r.get('sha256'))
            elif group == 'regional-releases':
                add(group,r.get('title'),r.get('local_path'),r.get('asset_url'),r.get('source_url'),owner,line,r.get('sha256'))
            elif group in ['local-variants','cup-racing','japan-press']:
                add(group,r.get('name') or r.get('title'),r.get('local_path'),r.get('document_url') or r.get('source_url'),r.get('source_url'),owner,line,r.get('sha256'))
            else:
                add(group,r['name'],r.get('document_path'),r.get('document_url'),r['source_url'],owner,line,r.get('document_sha256'))
    owner=base/'modern/timeline-source.json'
    if owner.is_file():
        r=json.loads(owner.read_text())
        add('modern',r['title'],r['filename'],r['download_url'],r['source_url'],owner,1,r.get('sha256'))
    for doc in out:
        if doc['source_file']=='parts/manuals/files.jsonl':
            doc['collection']='manuals'
    return out

NAME_COLUMNS=['id','name','as_written','evidence_count','markets','chassis','periods','collections','examples_source_url','evidence_ids']
def published_names(evidence):
    import unicodedata
    groups={}
    for row in evidence:
        if row['collection']=='社交平台作品与线索':
            continue
        key=' '.join(unicodedata.normalize('NFKC',row['name']).casefold().split())
        groups.setdefault(key,[]).append(row)
    result=[]
    def join(records,field):
        return ' | '.join(dict.fromkeys(str(r[field]) for r in records if r.get(field)))
    for index,(_,records) in enumerate(sorted(groups.items()),1):
        result.append(dict(id=f'N{index:05d}',name=records[0]['name'],as_written=join(records,'name'),
                           evidence_count=len(records),markets=join(records,'market'),chassis=join(records,'chassis'),
                           periods=join(records,'year_or_period'),collections=join(records,'collection'),
                           examples_source_url=records[0]['source_url'],evidence_ids=join(records,'id')))
    return result
