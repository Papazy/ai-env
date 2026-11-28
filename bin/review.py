#!/usr/bin/env python3
"""Owner-only view of a pending source reference. Does not approve or copy rules."""
import argparse,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('--id',required=True);a=p.parse_args()
rows=[json.loads(l) for l in (ROOT/'adapters/private/review.jsonl').read_text().splitlines()]
r=next((r for r in rows if r['id']==a.id),None)
if r is None:raise SystemExit('Unknown review item')
sources=json.loads((ROOT/'adapters/private/review-sources.json').read_text())
s=sources[r['provenance']['source']];f=Path(s.get('snapshot_path',s['path']));data=f.read_bytes()
if hashlib.sha256(data).hexdigest()!=s['sha256']:raise SystemExit('Source changed since review indexing; re-index before interpreting the line')
n=r['provenance']['line'];lines=data.decode('utf-8','replace').splitlines()
print(json.dumps(r,indent=2))
print('PRIVATE LOCAL SOURCE — pending, possibly project-confidential')
for i in range(max(0,n-2),min(len(lines),n+1)):print(str(i+1)+' '+lines[i])
