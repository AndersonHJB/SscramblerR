"""Preserve Commons file/rights metadata for candidates, including photos without a local copy."""
import concurrent.futures
import json
from collect import ROOT, add_credits, api, list_categories, plain


def enrich_batch(ids):
    response=api(pageids='|'.join(map(str,ids)),prop='imageinfo',iiprop='url|extmetadata|mime|size',
                 iiextmetadatafilter='Artist|Credit|Attribution|ImageDescription|DateTimeOriginal|LicenseShortName|LicenseUrl|Restrictions')
    return response['query']['pages']


def main():
    groups,inventory=list_categories()
    by_id={}
    for category,items in inventory.items():
        for item in items:
            by_id.setdefault(item['pageid'],set()).add(category)
    ids=sorted(by_id)
    previous={}
    final=ROOT/'file_metadata.jsonl'
    if final.exists():
        for line in final.read_text().splitlines():
            row=json.loads(line)
            previous[row['commons_pageid']]=row
    missing=[pid for pid in ids if pid not in previous]
    batches=[missing[start:start+40] for start in range(0,len(missing),40)]
    done=0
    pending=ROOT/'file_metadata.jsonl.partial'
    with pending.open('w') as handle, concurrent.futures.ThreadPoolExecutor(1) as pool:
        for pid in ids:
            if pid in previous:
                row=previous[pid]
                row['category_labels']=sorted(by_id[pid])
                row['eras']=sorted({groups[c] for c in by_id[pid]})
                handle.write(json.dumps(add_credits(row),ensure_ascii=False)+'\n')
                done+=1
        for result in pool.map(enrich_batch,batches):
            for page in result.values():
                pid=page['pageid']
                info=page.get('imageinfo',[{}])[0]
                meta={k:v['value'] for k,v in info.get('extmetadata',{}).items()}
                row=dict(commons_pageid=pid,name=page['title'][5:],
                         source_url=info.get('descriptionurl',f'https://commons.wikimedia.org/wiki/Special:Redirect/page/{pid}'),
                         category_labels=sorted(by_id[pid]),eras=sorted({groups[c] for c in by_id[pid]}),
                         original_url=info.get('url'),original_width_px=info.get('width'),original_height_px=info.get('height'),
                         original_bytes=info.get('size'),mime=info.get('mime'),
                         creator=plain(meta.get('Artist','')),license=plain(meta.get('LicenseShortName','')),
                         license_url=meta.get('LicenseUrl'),attribution=plain(meta.get('Attribution','')),
                         date_as_reported=plain(meta.get('DateTimeOriginal','')),description=plain(meta.get('ImageDescription','')),
                         rights_metadata={k:v for k,v in meta.items() if k not in ['DateTimeOriginal','ImageDescription']})
                handle.write(json.dumps(add_credits(row),ensure_ascii=False)+'\n')
                done+=1
            if done%400==0:print('file metadata',done,'of',len(ids),flush=True)
    pending.replace(ROOT/'file_metadata.jsonl')
    print('complete',done,flush=True)


if __name__=='__main__':
    main()
