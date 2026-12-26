#!/usr/bin/env python3
"""Merge only verified Overleaf owned-project listing records onto 500-project baseline."""
from pathlib import Path
import sys, csv, json, re
sys.path.insert(0,str(Path(__file__).parent))
from import_overleaf import record
ROOT=Path(__file__).resolve().parents[1]
path=ROOT/'data/projects.json'
base=json.loads((ROOT/'data/prior_500_projects.json').read_text(encoding='utf-8'))
old={p['id']:p for p in json.loads(path.read_text(encoding='utf-8'))}
baseids={p['id'] for p in base}
if not baseids.issubset(old):raise SystemExit('Missing baseline project!')
new_ids=set()
with (ROOT/'data/newly_verified.tsv').open('r',encoding='utf-8',newline='') as f:
    for r in csv.DictReader(f,delimiter='\t'):
        id=r['id'].strip(); title=r['title'].strip(); updated=r['updated'].strip()
        if not re.fullmatch('[a-f0-9]{24}',id):raise ValueError(id)
        if not title:raise ValueError('Missing title '+id)
        item=record(title,f'https://www.overleaf.com/project/{id}',updated,rid=id,source='Overleaf connected search: '+r['query'])
        if id not in old:old[id]=item;new_ids.add(id)
        elif id not in baseids and old[id]['title']!=item['title']:
            old[id]=item
out=sorted(old.values(),key=lambda x:(x.get('updated',''),x['title']),reverse=True)
path.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
assert baseids.issubset({p['id'] for p in out})
print('unique:',len(out),'new vs baseline:',len(out)-len(baseids),'added this merge:',len(new_ids))
