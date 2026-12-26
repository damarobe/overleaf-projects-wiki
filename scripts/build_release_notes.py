#!/usr/bin/env python3
"""Publish an audit trail for projects indexed beyond the original 400."""
from pathlib import Path
import json, csv, re
ROOT=Path(__file__).resolve().parents[1]
records=json.loads((ROOT/'data/projects.json').read_text(encoding='utf-8'))
prev=set((ROOT/'data/previous_400_ids.txt').read_text(encoding='utf-8').split())
new=sorted((p for p in records if p['id'] not in prev),key=lambda p:p.get('updated',''),reverse=True)
n=len(new)
lines=['# Wiki update — projects 401 onward','','This update builds on the original **400-project** catalog. New entries are retrieved from the connected Overleaf owned-project listing using text filters, deduplicated by the 24-character Overleaf ID.','','- Previous project count: **400**',f'- Newly added: **{n}**',f'- Unique projects in this release: **{len(records)}**',f'- Unindexed against the account total of 855: **{max(0,855-len(records))}**','','> Search filters cannot certify exhaustive discovery because Overleaf provides only 10 matching results per listing call without an offset or cursor. Descriptions are derived from project titles and are not independently verified abstracts.','','## Newly added records (groups of 10)','']
for i in range(0,n,10):
    lines.extend([f'### Added batch {(i//10)+1:02d} ({len(new[i:i+10])})','','| # | Project | Last modified |','|---:|---|---|'])
    for j,p in enumerate(new[i:i+10],i+1):
        title=p['title'].replace('|','\\|')
        lines.append(f'| {j} | [{title}]({p["url"]}) | {p.get("updated", "")[:10]} |')
    lines.append('')
(ROOT/'NEW_THIS_UPDATE.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
readme=ROOT/'README.md'
s=readme.read_text(encoding='utf-8')
s=re.sub(r'\b\d+ verified Overleaf projects',f'{len(records)} verified Overleaf projects',s)
s=re.sub(r'\bthe other \d+ projects',f'the other {max(0,855-len(records))} projects',s)
s=re.sub(r'\b\d+ verified\*\* projects \(including \d+ added in the latest update\)',f'{len(records)} verified** projects (including {n} added in the latest update)',s)
s=s.replace('including 100 added in the latest update',f'including {n} added in the latest update')
readme.write_text(s,encoding='utf-8')
print(f'Updated audit and README for {len(records)} projects ({n} additions)')
