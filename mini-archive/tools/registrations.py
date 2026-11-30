"""Keep government registration groups separate from model specifications."""
import csv
import json
REG_COLUMNS=['collection','name','type','variant','version','approval','body','fuel','status','period','number','length_mm','width_mm','height_mm','wheelbase_mm','source_key','source_line']
def index(root):
    parts=root/'parts'
    rdw=parts/'modern/netherlands-registration'
    uk=parts/'uk-registration'
    sources={}; rows=[]; raw=[]
    def append(source, collection, path, transform):
        identifier=path.stem
        sources[identifier]=dict(**source, file=path.relative_to(root).as_posix(), label=collection)
        with path.open(encoding='utf-8-sig',newline='') as handle:
            for line,r in enumerate(csv.DictReader(handle),2):
                item=transform(r)
                item.update(collection=collection,source_key=identifier,source_line=line)
                rows.append(item);raw.append(r)
    for q in json.loads((rdw/'queries.json').read_text()):
        def rdwrow(r):
            data=dict(name=r['handelsbenaming'],type=r['type'],variant=r['variant'],version=r['uitvoering'],approval=r['typegoedkeuringsnummer'],
                      body=r['inrichting'],period=r['earliest_first_admission']+' – '+r['latest_first_admission'],number=r['registrations'])
            for col,key in [('length_mm','lengte'),('width_mm','breedte'),('height_mm','hoogte_voertuig'),('wheelbase_mm','wielbasis')]:
                v=r[key]
                if v.isdigit() and int(v)>0:data[col]=int(v)*10
            return data
        append({'publisher':'RDW','url':q['source_url'],'portal':q['dataset_url'],'units':q['units']},
               '荷兰 · '+('乘用车' if q['csv']=='passenger.csv' else '商用车'),rdw/q['csv'],rdwrow)
    for q in json.loads((uk/'sources.json').read_text()):
        def ukrow(r):
            return dict(name=r['Model'],type=r['Make'],variant=r['GenModel'],body=r['BodyType'],fuel=r['Fuel'],status=r['LicenceStatus'],
                        period=q['last_quarter'],number=r[q['last_quarter']])
        append({'publisher':q['publisher'],'url':q['source_url'],'portal':q['landing_url']},
               '英国 · '+('大不列颠' if q['market']=='GB' else '联合王国'),uk/q['file'],ukrow)
    return rows,raw,sources
def add_tables(db, root, write_file):
    records,raw,sources=index(root)
    fields=','.join(col+(' INTEGER' if col.endswith('_mm') or col=='source_line' else ' TEXT') for col in REG_COLUMNS)
    db.execute('CREATE TABLE registrations ('+fields+', source_data_json TEXT)')
    db.execute('CREATE TABLE registration_sources (source_key TEXT PRIMARY KEY, source_url TEXT, local_file TEXT, metadata_json TEXT)')
    db.executemany('INSERT INTO registration_sources VALUES (?,?,?,?)',[(key,r['url'],r['file'],json.dumps(r,ensure_ascii=False)) for key,r in sources.items()])
    db.executemany('INSERT INTO registrations VALUES ('+','.join('?' for _ in range(len(REG_COLUMNS)+1))+')',
                   [tuple(r.get(k) for k in REG_COLUMNS)+(json.dumps(src,ensure_ascii=False),) for r,src in zip(records,raw)])
    db.execute('CREATE INDEX registrations_name ON registrations(name)')
    bundle={'keys':REG_COLUMNS,'rows':[[r.get(k) for k in REG_COLUMNS] for r in records],'sources':sources}
    write_file.write_text('window.MINI_REGISTRATION='+json.dumps(bundle,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf-8')
