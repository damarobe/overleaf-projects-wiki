#!/usr/bin/env python3
"""Export metadata to an editable CSV, then re-import it with import_overleaf.py."""
import csv
import json
from pathlib import Path
import argparse
ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--output',default='projects-edit.csv')
a=p.parse_args()
projects=json.loads((ROOT/'data/projects.json').read_text(encoding='utf-8'))
columns=['id','title','url','updated','category','tags','summary']
with open(a.output,'w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=columns)
    w.writeheader()
    for p in projects:
        w.writerow({c:(', '.join(p.get('tags',[])) if c=='tags' else p.get(c,'')) for c in columns})
print(f'Exported {len(projects)} records to {a.output}')
