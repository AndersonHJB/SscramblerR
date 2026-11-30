"""Cross-check the image manifests and every on-disk image, then write a verification summary."""
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import shutil
import subprocess

from collect import ROOT, dimensions


def rows(name):
    with (ROOT/name).open() as f:
        return [json.loads(line) for line in f if line.strip()]


def keyed(items):
    result={r['commons_pageid']:r for r in items}
    if len(result)!=len(items):
        raise ValueError('Duplicate Commons page ID in manifest')
    return result


def main():
    metadata=keyed(rows('file_metadata.jsonl'))
    index=keyed(rows('file_index.jsonl'))
    selected=keyed(rows('records.jsonl'))
    archived=keyed(rows('preview_files.jsonl'))
    categories=rows('categories.jsonl')
    if metadata.keys()!=index.keys() or metadata.keys()!=archived.keys():
        raise ValueError('File index, credit metadata and preview manifest have different IDs')
    if not selected.keys()<=metadata.keys():
        raise ValueError('Unknown selected photo ID')
    paths=[]
    issues=[]
    counts=Counter()
    for pid in sorted(metadata):
        entry=archived[pid]
        counts[entry['status']]+=1
        report=metadata[pid]
        for key in ('name','source_url','creator','license','original_url'):
            if not report[key] or report[key]!=entry[key]:
                issues.append({'pageid':pid,'issue':'Missing or inconsistent '+key})
        if entry['status']=='error':
            issues.append({'pageid':pid,'issue':entry.get('error','Unknown download error')})
            continue
        if pid in selected:
            for key in ('local_path','sha256','local_bytes'):
                if selected[pid][key]!=entry[key]:
                    issues.append({'pageid':pid,'issue':'Inconsistent selection '+key})
        path=ROOT/entry['local_path']
        try:
            data=path.read_bytes()
            if not (len(data)==entry['local_bytes'] and hashlib.sha256(data).hexdigest()==entry['sha256']
                    and dimensions(data)==(entry['width_px'],entry['height_px']) and data.endswith(b'\xff\xd9')):
                issues.append({'pageid':pid,'issue':'JPEG size, shape, trailer or digest mismatch'})
            paths.append(path)
        except (OSError,ValueError) as exc:
            issues.append({'pageid':pid,'issue':str(exc)})
    on_disk=set((ROOT/'photos').glob('*.jpg')) | set((ROOT/'previews').glob('*/*.jpg'))
    if set(paths)!=on_disk or len(paths)!=len(on_disk):
        issues.append({'issue':'Unreferenced, missing or multiply referenced JPEG path'})
    tool=shutil.which('magick')
    if tool:
        for n in range(0,len(paths),30):
            batch=paths[n:n+30]
            result=subprocess.run([tool,'-regard-warnings',*map(str,batch),'-resize','1x1','null:'],capture_output=True)
            if result.returncode:
                for path in batch:
                    detail=subprocess.run([tool,'-regard-warnings',str(path),'-resize','1x1','null:'],capture_output=True)
                    if detail.returncode:
                        issues.append({'path':str(path.relative_to(ROOT)),'issue':detail.stderr.decode(errors='replace')[:400]})
    summary=dict(checked_utc=datetime.now(timezone.utc).isoformat(),candidate_files=len(metadata),
                 selected_photos=len(selected),source_categories=len(categories),
                 categories_with_selected_photos=sum(bool(r['saved_pageids']) for r in categories),
                 file_statuses=dict(counts),files_checked=len(paths),total_image_bytes=sum(p.stat().st_size for p in paths),
                 hash='SHA-256',geometry_check='JPEG SOF header',
                 full_decode_tool='ImageMagick resize to 1x1' if tool else None,
                 missing_creator=sum(not r.get('creator') for r in metadata.values()),
                 missing_license=sum(not r.get('license') for r in metadata.values()),
                 issues=issues)
    (ROOT/'verification.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(summary,ensure_ascii=False))
    if issues: raise SystemExit(1)


if __name__=='__main__':
    main()
