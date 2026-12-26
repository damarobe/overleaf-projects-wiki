#!/usr/bin/env python3
"""Merge verified Overleaf search results into a preserved 400 project catalog.

The input is append-only TSV of records returned by Overleaf's owned-project search.
Records are identified by their source Overleaf project ID (not title similarity).
"""
from pathlib import Path
import csv, json, re, sys
sys.path.insert(0,str(Path(__file__).parent))
from import_overleaf import record
ROOT=Path(__file__).resolve().parents[1]
path=ROOT/'data/projects.json'
existing=json.loads(path.read_text(encoding='utf-8'))
old={p['id']:p for p in existing}
prev=set((ROOT/'data/previous_400_ids.txt').read_text(encoding='utf-8').split())
if not prev.issubset(old):
    raise SystemExit('Existing catalog is missing earlier projects; refusing to overwrite')
added=0; modified=0
with (ROOT/'data/newly_verified.tsv').open('r',encoding='utf-8',newline='') as f:
    for r in csv.DictReader(f,delimiter='\t'):
        id=r['id'].strip(); title=r['title'].strip(); updated=r['updated'].strip()
        if not re.fullmatch('[a-f0-9]{24}',id):raise ValueError(id)
        project=record(title,f'https://www.overleaf.com/project/{id}',updated,rid=id,source='Overleaf connected search: '+r['query'])
        if id not in old:old[id]=project;added+=1
        elif old[id]['title']!=project['title']:
            old[id]['title']=project['title'];old[id]['updated']=updated;modified+=1
out=sorted(old.values(),key=lambda x:(x.get('updated',''),x['title']),reverse=True)
path.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
assert set(prev).issubset({p['id'] for p in out})
print(f'Added {added} new projects, renamed/updated {modified}, total {len(out)}')
