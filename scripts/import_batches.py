#!/usr/bin/env python3
"""Merge exported 10-project ZIP/CSV batches into the Overleaf wiki.

Uses local files only. Does not log in, scrape Overleaf, upload manuscripts,
copy PDFs, or access the internet. Prefer Overleaf's official manual export.

Usage:
  python scripts/import_batches.py --input-dir exported-batches --dry-run
  python scripts/import_batches.py --input-dir exported-batches
  python scripts/build_wiki.py
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from import_overleaf import DATA, from_csv, from_zip, merge


def ingest(directory: Path, include_abstracts: bool=False, dry_run: bool=False):
    if not directory.is_dir():
        raise ValueError(f'No such import directory: {directory}')
    files=sorted(p for p in directory.iterdir() if p.is_file() and p.suffix.lower() in ('.csv','.zip'))
    if not files:
        raise ValueError(f'No CSV or ZIP batches found in: {directory}')
    current=json.loads(DATA.read_text(encoding='utf-8'))
    audit=[]
    for path in files:
        try:
            entries=list(from_csv(path) if path.suffix.lower()=='.csv' else from_zip(path, include_abstracts))
            new,updated=merge(current,entries)
            audit.append((path.name,len(entries),new,updated,'ok'))
        except Exception as exc:
            audit.append((path.name,0,0,0,'ERROR: '+str(exc)[:160]))
    current.sort(key=lambda i:(i.get('updated') or '',i['title']), reverse=True)
    if not dry_run:
        DATA.write_text(json.dumps(current,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    return audit,len(current),sum(not p.get('url') for p in current)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input-dir',type=Path,required=True,help='Folder containing exported ZIP and/or CSV batches')
    parser.add_argument('--include-abstracts',action='store_true',help='Opt-in to copying abstract excerpts')
    parser.add_argument('--dry-run',action='store_true',help='Do not write data/projects.json')
    args=parser.parse_args()
    audit,total,missing=ingest(args.input_dir,args.include_abstracts,args.dry_run)
    for path,read,new,updated,status in audit:
        print(f'{path}: {read} records, {new} new, {updated} updated, {status}')
    print(f'{"Dry run: " if args.dry_run else ""}{total} total indexed; {missing} missing editor URLs; {len(audit)} batch files processed.')
    if any(status!='ok' for *_,status in audit):
        raise SystemExit('Some batch files could not be imported; inspect their errors above.')

if __name__=='__main__':
    main()
