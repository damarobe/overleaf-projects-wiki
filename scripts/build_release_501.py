#!/usr/bin/env python3
"""Generate release audit and coverage metadata for projects 501–600."""
import json,re,csv
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
projects=json.loads((ROOT/'data/projects.json').read_text(encoding='utf-8'))
prior=json.loads((ROOT/'data/prior_500_projects.json').read_text(encoding='utf-8'))
baseids={p['id'] for p in prior}
new=sorted((p for p in projects if p['id'] not in baseids),key=lambda p:p.get('updated',''),reverse=True)
n=len(new); count=len(projects)
lines=['# New Overleaf project records — 501 onward','','Original baseline: **500 verified projects**.','',f'**New records:** {n} | **Total indexed:** {count} | **Unindexed estimate:** {max(0,855-count)} of 855','', 'All records were returned by the connected Overleaf owned-project listing. Project descriptions are inferred from titles.','','## Newly discovered projects in ten-record groups','']
for i in range(0,n,10):
    lines.extend([f'### Batch {i//10+1:02d}: {i+501}–{500+min(n,i+10)}','','| # | Project | Updated |','|---:|---|---|'])
    for j,p in enumerate(new[i:i+10],i+501):lines.append(f'| {j} | [{p["title"].replace("|",chr(92)+"|")}]({p["url"]}) | {p.get("updated","")[:10]} |')
    lines.append('')
(ROOT/'NEW_THIS_UPDATE.md').write_text('\n'.join(lines)+'\n','utf-8')
coverage=['# Overleaf wiki catalog coverage','','- **Latest connected account total:** 855 owned projects (2026-12-26).',f'- **Unique indexed projects:** {count}.',f'- **Newly indexed this round:** {n}.',f'- **Not yet indexed (estimated):** {max(0,855-count)}.',f'- **Verified project links:** {sum(p.get("url","").startswith("https://www.overleaf.com/project/") for p in projects)}.', '', 'The connected Overleaf interface returns only the ten most recent projects matching a search string and provides no offset/cursor. Searches are therefore non-exhaustive; the remaining total is an estimate based on a snapshot. All descriptions not sourced from abstracts are explicitly marked title-derived.', '', 'See [NEW_THIS_UPDATE.md](NEW_THIS_UPDATE.md) for the batch audit.','']
(ROOT/'COVERAGE.md').write_text('\n'.join(coverage),'utf-8')
batch_lines=['# Overleaf project index — ten-project batches','',f'{count} indexed, {max(0,855-count)} unindexed (estimate), latest project account total 855.','']
for i in range(0,count,10):
    batch_lines.extend([f'## Batch {i//10+1:02d} ({i+1}–{min(i+10,count)})','','| # | Title | Last modified |','|---:|---|---|'])
    for j,p in enumerate(projects[i:i+10],i+1):batch_lines.append(f'| {j} | [{p["title"].replace("|",chr(92)+"|")}]({p["url"]}) | {p.get("updated","")[:10]} |')
    batch_lines.append('')
(ROOT/'BATCHES.md').write_text('\n'.join(batch_lines)+'\n','utf-8')
readme=ROOT/'README.md'
s=readme.read_text('utf-8')
s=re.sub(r'\b\d+ verified Overleaf projects',f'{count} verified Overleaf projects',s)
s=re.sub(r'\bthe other \d+ projects',f'the other {max(0,855-count)} projects',s)
s=re.sub(r'\b\d+ verified\*\* projects \(including \d+ added in the latest update\)',f'{count} verified** projects (including {n} added in the latest update)',s)
s=re.sub(r'\bincluding \d+ added in the latest update',f'including {n} added in the latest update',s)
s=s.replace('400-project','500-project').replace('the original 400','the original 500')
readme.write_text(s,'utf-8')
print('release notes updated, count',count,'new',n)
