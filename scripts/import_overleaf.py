#!/usr/bin/env python3
"""Import Overleaf project metadata CSVs or bulk downloads into the wiki.

Reads only a small amount of text needed for metadata. No manuscript contents are
committed by this tool. Abstract extraction is opt-in.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data/projects.json'
OVERLEAF_RE = re.compile(r'^https://(?:www\.)?overleaf\.com/project/([a-f0-9]{24})(?:[/?#].*)?$',re.I)


def clean_latex(text: str) -> str:
    text = re.sub(r'(?m)^\s*%(?!\s*\\).+$',' ',text)
    text = re.sub(r'\\(?:cite|ref|label|footnote|texttt|textit|textbf|emph|underline)(?:\[[^]]*\])?\{([^{}]*)\}',r'\1',text)
    text = re.sub(r'\\[a-zA-Z@]+\*?(?:\[[^\]]*\])?', ' ', text)
    text = re.sub(r'[{}$~]',' ',text).replace('\\&','&').replace('\\%','%')
    return ' '.join(text.split()).strip(' .')


def balanced_argument(source: str, cmd='title') -> str:
    match = re.search(r'\\'+re.escape(cmd)+r'(?:\[[^\]]*\])?\s*\{',source)
    if not match: return ''
    start = match.end(); depth=1
    for pos in range(start,len(source)):
        ch=source[pos]
        if ch=='{' and (pos == 0 or source[pos-1] != '\\'): depth+=1
        elif ch=='}' and (pos == 0 or source[pos-1] != '\\'):
            depth-=1
            if depth==0: return source[start:pos]
    return ''


def abstract_text(source: str) -> str:
    match = re.search(r'\\begin\{abstract\}(.*?)\\end\{abstract\}',source,re.S|re.I)
    if match:
        return clean_latex(match.group(1))[:650]
    return ''


def normalize(title: str) -> str:
    return ' '.join(re.sub(r'[^a-z0-9]+',' ',title.lower()).split())


def category_and_tags(title: str):
    s=title.lower()
    groups=[
        ('Research datasets and benchmarks',['dataset','benchmark']),
        ('Robotics and autonomy',['robot','autonomous','navigation','drone','uav','manipulator']),
        ('Forest biogeochemistry',['lithium','silicon','sulfur','arsenic','nickel','thallium','copper','mercury','element cycling','forest chemistry','speciation','biogeochemistry']),
        ('3D forest perception',['tree reconstruction','point cloud','forest reconstruction','volumetric reconstruction','tree segmentation','dbh','lidar','3d tree']),
        ('Smart forestry',['forest','forestry','timber','wood','wildfire','biomass','tree','vegetation']),
        ('Medical imaging and health AI',['mri','pet','alzheimer','dementia','medical','brain','neurodegenerative','healthcare','clinical','eeg']),
        ('Computer vision',['defect','image','visual','detection','segmentation','hyperspectral','computer vision']),
        ('Networks and graphs',['graph','network','topology']),
    ]
    for group, words in groups:
        if any(word in s for word in words):
            hits=[w for w in words if w in s]
            return group, hits[:5]
    return 'Other research',[]


def record(title: str, url: str='', updated: str='', summary: str='', category: str='', tags=None, rid: str='', source='Imported metadata', summary_source='title-derived'):
    title=clean_latex(title).lstrip(': ').strip()[:500]
    if not title: return None
    if url and not OVERLEAF_RE.match(url):
        raise ValueError(f'Only Overleaf project URLs are permitted: {url}')
    if not rid and url: rid=OVERLEAF_RE.match(url).group(1)
    if not rid: rid='import-'+hashlib.sha256(normalize(title).encode()).hexdigest()[:16]
    inferred_cat,inferred_tags=category_and_tags(title)
    category=category or inferred_cat
    tags=tags or inferred_tags
    summary=summary.strip() if summary else f'Research project: {title.rstrip(".")}. '
    return {'id':rid,'title':title,'url':url,'updated':updated,'category':category,'tags':tags,'summary':summary.strip(), 'summary_source':summary_source,'source':source}


def from_csv(path: Path):
    with path.open('r',encoding='utf-8-sig',newline='') as f:
        for row in csv.DictReader(f):
            title=(row.get('title') or row.get('name') or row.get('project_name') or '').strip()
            if not title: continue
            url=(row.get('url') or row.get('overleaf_url') or '').strip()
            updated=(row.get('updated') or row.get('lastUpdated') or row.get('last_updated') or '').strip()
            tags=[s.strip() for s in (row.get('tags') or '').replace(';',',').split(',') if s.strip()]
            summary=(row.get('summary') or row.get('description') or '').strip()
            yield record(title,url,updated,summary,(row.get('category') or '').strip(),tags,(row.get('id') or '').strip(),source='CSV import',summary_source='user-supplied' if summary else 'title-derived')


def extract_text_files(z: zipfile.ZipFile):
    names = z.infolist()
    if len(names)>20000: raise ValueError('Too many files in ZIP; split into smaller exports')
    for entry in names:
        if entry.is_dir() or entry.file_size>2_000_000: continue
        path=Path(entry.filename)
        if any(p == '..' for p in path.parts): continue
        if path.suffix.lower() not in ('.tex','.zip'): continue
        raw=z.read(entry)
        if path.suffix.lower()=='.zip':
            try:
                with zipfile.ZipFile(io.BytesIO(raw)) as nested:
                    texts=[(n,t) for n,t in extract_text_files(nested) if n.lower().endswith('.tex')]
                    name=path.stem
                    if texts: yield name+'/_nested.tex', '\n'.join(t for _,t in texts[:30])[:3_000_000]
            except (zipfile.BadZipFile,RuntimeError,ValueError):
                pass
        else:
            yield entry.filename, raw.decode('utf-8-sig',errors='replace')


def records_from_tex_groups(groups, include_abstracts=False):
    for name, files in groups.items():
        files=sorted(files,key=lambda x:(Path(x[0]).name.lower() not in ('main.tex','paper.tex','manuscript.tex'),len(x[0])))
        title=''; abstract=''
        for _,raw in files[:80]:
            if not title: title=clean_latex(balanced_argument(raw))
            if include_abstracts and not abstract: abstract=abstract_text(raw)
            if title and (abstract or not include_abstracts): break
        title=title or Path(name).name.replace('_',' ').replace('-',' ').strip()
        if not title: continue
        yield record(title,summary=abstract if include_abstracts else '',source='Overleaf source export',summary_source='abstract-extract' if abstract else 'title-derived')


def from_zip(path, include_abstracts=False):
    with zipfile.ZipFile(path) as z:
        texts=list(extract_text_files(z))
    groups={}
    root_files=[(n,t) for n,t in texts if len(Path(n).parts)==1]
    # Typical single-project ZIP: main.tex at root plus sections/*.tex.
    if root_files:
        groups={path.stem:texts}
    else:
        for name,text in texts:
            group=Path(name).parts[0]
            groups.setdefault(group,[]).append((name,text))
        # Multi-project exports sometimes have a common outer folder. Split
        # only when multiple second-level folders contain a main or title.
        if len(groups)==1:
            parent=next(iter(groups))
            files=groups[parent]
            candidates={}
            for n,t in files:
                parts=Path(n).parts
                if len(parts)>2:
                    candidates.setdefault(parts[1],[]).append((n,t))
            valid=[name for name, entries in candidates.items() if any(
                Path(n).name.lower() in ('main.tex','paper.tex','manuscript.tex') or balanced_argument(t)
                for n,t in entries)]
            if len(valid)>1:
                groups={name:candidates[name] for name in valid}
    yield from records_from_tex_groups(groups,include_abstracts)


def from_dir(path, include_abstracts=False):
    groups={}
    for f in path.rglob('*.tex'):
        if not f.is_file() or f.stat().st_size>2_000_000: continue
        relative=f.relative_to(path)
        group=relative.parts[0] if len(relative.parts)>1 else '_single_project'
        groups.setdefault(group,[]).append((str(relative),f.read_text(encoding='utf-8',errors='replace')))
    yield from records_from_tex_groups(groups,include_abstracts)


def merge(current, new):
    by_id={p['id']:p for p in current}
    by_title={normalize(p['title']):p for p in current}
    count_new=count_updated=0
    for entry in new:
        if not entry: continue
        prev=by_id.get(entry['id'])
        if not prev:
            same_title=by_title.get(normalize(entry['title']))
            # Distinct known Overleaf IDs are different projects, even if the
            # titles match (common with copies and versioned submissions).
            # A ZIP source export has only a synthetic ID, so title matching
            # remains useful for attaching its metadata to a known record.
            if same_title and (entry['id'].startswith('import-') or same_title['id'].startswith('import-')):
                prev=same_title
        if prev:
            # Preserve human/connector metadata unless new information is better.
            if entry.get('url') and not prev.get('url'): prev['url']=entry['url']
            if entry.get('updated') and entry['updated']>prev.get('updated',''): prev['updated']=entry['updated']
            if entry.get('summary_source') in ('user-supplied','abstract-extract') and prev.get('summary_source')=='title-derived':
                prev['summary']=entry['summary'];prev['summary_source']=entry['summary_source']
            if entry.get('tags') and not prev.get('tags'): prev['tags']=entry['tags']
            if prev['id'].startswith('import-') and not entry['id'].startswith('import-'):
                del by_id[prev['id']];prev['id']=entry['id'];by_id[prev['id']]=prev
            count_updated+=1
        else:
            current.append(entry);by_id[entry['id']]=entry;by_title[normalize(entry['title'])]=entry;count_new+=1
    return count_new,count_updated


def main():
    p=argparse.ArgumentParser(description=__doc__)
    src=p.add_mutually_exclusive_group(required=True)
    src.add_argument('--csv',type=Path,help='CSV with title, url, category, updated, summary, tags columns')
    src.add_argument('--zip',type=Path,help='Overleaf exported ZIP of one or more projects')
    src.add_argument('--dir',type=Path,help='Folder with subfolders containing .tex files')
    p.add_argument('--include-abstracts',action='store_true',help='Opt-in to copying abstract excerpts to wiki metadata (review privacy before publishing)')
    p.add_argument('--dry-run',action='store_true',help='Report what would change without editing the catalog')
    args=p.parse_args()
    current=json.loads(DATA.read_text(encoding='utf-8'))
    if args.csv: entries=list(from_csv(args.csv))
    elif args.zip: entries=list(from_zip(args.zip,args.include_abstracts))
    else: entries=list(from_dir(args.dir,args.include_abstracts))
    new,updated=merge(current,entries)
    current.sort(key=lambda i:(i.get('updated') or '',i['title']),reverse=True)
    if not args.dry_run:
        DATA.write_text(json.dumps(current,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    missing=sum(not x.get('url') for x in current)
    print(f'{"Dry run: " if args.dry_run else ""}{len(entries)} incoming records; {new} new, {updated} matched/updated. Catalog: {len(current)}. Missing Overleaf URLs: {missing}.')
    if missing:
        print('To add missing Overleaf links, import a CSV containing title,url (or edit data/projects.json).')

if __name__=='__main__':
    main()
