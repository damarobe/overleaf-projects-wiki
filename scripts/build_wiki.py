#!/usr/bin/env python3
"""Build a GitHub Pages-friendly research wiki from project metadata.

No network access or third-party dependencies. Never publishes LaTeX source.
"""
from __future__ import annotations

import argparse
import collections
from datetime import datetime, timezone
import html
import json
from pathlib import Path
import re
import shutil
import sys
import unicodedata
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
E = lambda s: html.escape(str(s or ''), quote=True)


def slugify(text: str) -> str:
    text = unicodedata.normalize('NFKD', text).encode('ascii', 'ignore').decode()
    return re.sub(r'-+', '-', re.sub(r'[^a-z0-9]+', '-', text.lower())).strip('-')[:72] or 'project'


def load_data(root: Path = ROOT):
    p = json.loads((root / 'data/projects.json').read_text(encoding='utf-8'))
    c = json.loads((root / 'data/site_config.json').read_text(encoding='utf-8'))
    if not isinstance(p, list):
        raise ValueError('projects.json must be a JSON array')
    ids = set()
    for i, item in enumerate(p):
        if not isinstance(item, dict) or not item.get('title') or not item.get('id'):
            raise ValueError(f'Item #{i}: missing title/id')
        if item['id'] in ids:
            raise ValueError(f'Duplicate id: {item["id"]}')
        ids.add(item['id'])
        if not isinstance(item.get('tags', []), list):
            raise ValueError(f'Item #{i}: tags must be a list')
        if item.get('url') and urlparse(item['url']).netloc not in ('www.overleaf.com', 'overleaf.com'):
            raise ValueError(f'Item #{i}: refusing non-Overleaf URL')
    p.sort(key=lambda i: (i.get('updated') or '', i['title']), reverse=True)
    return p, c


def project_slug(item: dict) -> str:
    return f"{slugify(item['title'])}-{slugify(item['id'])[-8:]}"


def shell(title: str, content: str, config: dict, depth: int = 0, script: bool = True) -> str:
    rel = '../' * depth
    index = f'{rel}index.html'
    topics = f'{rel}topics.html'
    about = f'{rel}about.html'
    noindex = '<meta name="robots" content="noindex,nofollow">' if config.get('noindex', True) else ''
    scripts = f'<script defer src="{rel}assets/app.js"></script>' if script else ''
    return f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="dark light">{noindex}
  <meta name="description" content="Search and explore a research project catalog linked to Overleaf.">
  <title>{E(title)} · {E(config['title'])}</title>
  <link rel="stylesheet" href="{rel}assets/style.css">{scripts}
</head>
<body>
  <a class="skip" href="#content">Skip to content</a>
  <div class="shell">
    <header class="topnav">
      <a class="brand" href="{index}" aria-label="Wiki home"><span class="brand-mark">⌘</span><span>{E(config['title'])}<small>RESEARCH KNOWLEDGE BASE</small></span></a>
      <nav aria-label="Primary navigation"><a href="{index}">Projects</a><a href="{topics}">Topics</a><a href="{about}">About</a></nav>
    </header>
    <main id="content">{content}</main>
    <footer><span>{E(config['title'])} · Metadata only · Sources remain on Overleaf</span><span>Built {datetime.now(timezone.utc).strftime('%Y-%m-%d')} · <a href="https://github.com/{E(config['github_user'])}/{E(config['github_repo'])}">GitHub repository</a></span></footer>
  </div>
</body>
</html>'''


def project_card(item: dict) -> str:
    target = f'projects/{E(project_slug(item))}.html'
    tags = ''.join(f'<span class="tag">{E(t)}</span>' for t in item.get('tags', [])[:3])
    haystack = ' '.join([item.get('title',''), item.get('summary',''), item.get('category',''), ' '.join(item.get('tags', []))]).lower()
    date = (item.get('updated') or '')[:10]
    return f'''<article class="project-card" data-category="{E(item.get('category','Other'))}" data-updated="{E(item.get('updated',''))}" data-search="{E(haystack)}" data-title="{E(item['title'].lower())}">
      <div class="card-top"><span class="kicker">{E(item.get('category','Other'))}</span><span class="date">{E(date) or 'Date unknown'}</span></div>
      <h3><a href="{target}">{E(item['title'])}</a></h3>
      <p>{E(item.get('summary','No summary available.'))}</p>
      <div class="card-bottom"><div class="tags">{tags}</div><a class="readmore" href="{target}" aria-label="Read project page">View project <span aria-hidden="true">↗</span></a></div>
    </article>'''


def index_html(projects: list[dict], config: dict) -> str:
    categories = collections.Counter(p.get('category','Other') for p in projects)
    unique_tags = set(t.lower() for p in projects for t in p.get('tags', []))
    date_text = max((p.get('updated','')[:10] for p in projects), default='—')
    options = ''.join(f'<option value="{E(c)}">{E(c)} ({n})</option>' for c,n in sorted(categories.items()))
    cards = '\n'.join(project_card(p) for p in projects)
    content = f'''
    <section class="hero"><div class="eyebrow"><span class="dot"></span> RESEARCH DIRECTORY <span class="hero-count">{len(projects)} indexed</span></div>
    <h1>Research, <em>organized.</em></h1><p class="lead">{E(config['subtitle'])}</p>
    <div class="hero-meta">Overleaf-linked project pages · Topic discovery · Instant search</div>
    <div class="snapshot-note">Snapshot coverage: <b>{len(projects)}</b> of <b>{E(config.get('last_connected_total', len(projects)))}</b> projects reported by the connected Overleaf account. Import the remaining projects to expand this wiki.</div></section>
    <section class="stats" aria-label="Catalog summary"><div><strong>{len(projects)}</strong><span>indexed projects</span></div><div><strong>{len(categories)}</strong><span>research domains</span></div><div><strong>{len(unique_tags)}</strong><span>research tags</span></div><div><strong>{E(date_text)}</strong><span>latest listed update</span></div></section>
    <section class="section" aria-labelledby="browse"><div class="section-head"><div><p class="eyebrow">EXPLORE THE CATALOG</p><h2 id="browse">Project library</h2></div><span class="result-count" id="result-count">{len(projects)} projects</span></div>
    <div class="toolbar"><label class="search-wrap"><span aria-hidden="true">⌕</span><input id="search" type="search" placeholder="Search titles, abstracts, methods, tags…" aria-label="Search projects" autocomplete="off"><kbd>/</kbd></label>
    <label class="select-wrap"><span class="visually-hidden">Filter category</span><select id="category"><option value="">All domains</option>{options}</select></label>
    <label class="select-wrap"><span class="visually-hidden">Sort projects</span><select id="sort"><option value="recent">Most recently updated</option><option value="oldest">Oldest updated</option><option value="title">Title A–Z</option></select></label>
    <button class="clear" id="clear" type="button">Reset</button></div>
    <div id="project-list" class="project-grid">{cards}</div><div id="empty" class="empty" hidden>No matching projects. Try different search terms or domains.</div></section>
    <section class="bottom-callout"><div><strong>Original manuscripts stay in Overleaf</strong><p>This wiki indexes project metadata only; it does not contain manuscript source, figures, or PDFs.</p></div><a href="about.html">How this wiki works ↗</a></section>'''
    return shell('All projects', content, config)


def page_for_project(item: dict, projects: list[dict], config: dict) -> str:
    pcat = item.get('category','Other')
    related = sorted((p for p in projects if p['id'] != item['id']), key=lambda p: (len(set(t.lower() for t in p.get('tags',[])) & set(t.lower() for t in item.get('tags',[]))) + (3 if p.get('category') == pcat else 0)), reverse=True)[:3]
    taghtml = ''.join(f'<span class="tag">{E(t)}</span>' for t in item.get('tags',[]))
    related_html = ''.join(f'<li><a href="{E(project_slug(p))}.html">{E(p["title"])}</a><span>{E(p.get("category",""))}</span></li>' for p in related)
    url = item.get('url') or ''
    link = f'<a class="primary-btn" href="{E(url)}" target="_blank" rel="noopener noreferrer">Open in Overleaf <span aria-hidden="true">↗</span></a>' if url else '<span class="muted">Overleaf URL not yet linked. Add the project URL to data/projects.json.</span>'
    metadata = f'''<dl><div><dt>Research domain</dt><dd>{E(pcat)}</dd></div><div><dt>Last updated</dt><dd>{E(item.get('updated','')[:10] or 'Unknown')}</dd></div><div><dt>Catalog ID</dt><dd class="mono">{E(item['id'])}</dd></div><div><dt>Description source</dt><dd>{'Inferred from project title' if item.get('summary_source') == 'title-derived' else 'Extracted from manuscript metadata' if item.get('summary_source') == 'abstract-extract' else E(item.get('summary_source','User-supplied'))}</dd></div></dl>'''
    content=f'''<div class="breadcrumbs"><a href="../index.html">All projects</a><span>/</span><a href="../topics.html">{E(pcat)}</a></div>
    <article class="detail"><div class="eyebrow">PROJECT RECORD · {E(pcat.upper())}</div><h1>{E(item['title'])}</h1><p class="detail-summary">{E(item.get('summary','No summary recorded.'))}</p>
    <div class="action-line">{link}<a class="secondary-btn" href="../index.html">← Back to directory</a></div>
    <div class="detail-grid"><section class="content-panel"><h2>Overview</h2><p>{E(item.get('summary','Description not yet provided.'))}</p><h3>Keywords and themes</h3><div class="tags">{taghtml or '<span class="muted">No tags added yet.</span>'}</div>
    <h3>Notes / reproducibility</h3><p class="muted">Add methods, datasets, implementation links, outputs, and selected references by editing this project’s record in <code>data/projects.json</code>. No private manuscript material is automatically copied.</p>
    <h3>Related projects</h3><ul class="related">{related_html or '<li>No related projects indexed.</li>'}</ul></section>
    <aside class="metadata"><h2>Record details</h2>{metadata}<p class="sidebar-note">Access to the original project may require Overleaf authentication. This wiki does not grant access permissions.</p></aside></div></article>'''
    return shell(item['title'], content, config, depth=1)


def topics_html(projects, config) -> str:
    by_cat = collections.defaultdict(list)
    for p in projects:
        by_cat[p.get('category','Other')].append(p)
    sections = []
    for category, items in sorted(by_cat.items(), key=lambda entry: (-len(entry[1]), entry[0])):
        lines = ''.join(f'<li><a href="projects/{E(project_slug(p))}.html">{E(p["title"])}</a><span>{E(p.get("updated", "")[:10])}</span></li>' for p in items)
        sections.append(f'<section class="topic-panel"><div class="section-head"><h2>{E(category)}</h2><span class="chip">{len(items)} projects</span></div><ul class="related">{lines}</ul></section>')
    content=f'<section class="mini-hero"><p class="eyebrow">BY RESEARCH DOMAIN</p><h1>Explore topics.</h1><p class="lead">Navigate the research catalog by field and theme.</p></section><div class="topic-grid">{"".join(sections)}</div>'
    return shell('Research topics', content, config)


def about_html(projects, config) -> str:
    text = f'''<section class="mini-hero"><p class="eyebrow">ABOUT THIS INDEX</p><h1>Research knowledge base.</h1><p class="lead">A navigable directory of Overleaf projects, with source content kept separate.</p></section>
    <div class="about-grid"><section class="content-panel"><h2>What is included</h2><p>Project titles, classification, timestamps, short descriptions, keywords, and links to the original Overleaf projects. This catalog currently contains <b>{len(projects)}</b> records.</p>
    <h2>What is not included</h2><p>Raw LaTeX, bibliographies, unpublished manuscript text, project images, and PDFs are not published by the build tool. The index is metadata-only by design.</p>
    <h2>How to update</h2><p>Edit <code>data/projects.json</code>, or use <code>python scripts/import_overleaf.py</code> to ingest a CSV or downloaded Overleaf project export. Commit the changes and the GitHub Actions workflow rebuilds the site.</p>
    <h2>Visibility</h2><p>GitHub Pages is normally public even when its source repository is private. Do not enable public Pages until every project title and description is approved for disclosure. The default noindex setting discourages search indexing but provides <strong>no</strong> access control.</p></section>
    <aside class="metadata"><h2>Data sources</h2><p>Overleaf owner project listing and optional local bulk exports or manually curated CSV metadata.</p><p><strong>Descriptions inferred from titles are not verified manuscript abstracts.</strong> Review and correct them as needed.</p><p class="sidebar-note">Metadata last regenerated {datetime.now(timezone.utc).strftime('%Y-%m-%d')} UTC.</p></aside></div>'''
    return shell('About', text, config)


def md_escape(s: str) -> str:
    return str(s or '').replace('|','\\|').replace('\n',' ').strip()


def write_markdown(projects, config, path: Path):
    lines = [f'# {config["title"]}', '', f'{len(projects)} indexed project records, grouped by research domain. Only metadata is published here.', '', '> **Privacy:** Do not publish this repository or enable GitHub Pages until the project titles and descriptions have been reviewed. The manuscript files remain on Overleaf.', '']
    by_cat = collections.defaultdict(list)
    for p in projects:
        by_cat[p.get('category','Other')].append(p)
    for category, items in sorted(by_cat.items()):
        lines += [f'## {category} ({len(items)})','', '| Project | Updated | Summary |', '|---|---|---|']
        for p in items:
            name = md_escape(p['title'])
            if p.get('url'):
                name = f'[{name}]({p["url"]})'
            lines.append(f'| {name} | {md_escape(p.get("updated", "")[:10])} | {md_escape(p.get("summary", ""))} |')
        lines.append('')
    path.write_text('\n'.join(lines)+'\n',encoding='utf-8')



def write_batches(projects, path: Path, batch_size: int = 10) -> None:
    """GitHub-readable list of projects grouped into batches of exactly 10 when possible."""
    lines=['# Overleaf project batches','','Metadata records are grouped in batches of ten for auditing. These are **catalog batches**, not proof of a complete traversal of the Overleaf dashboard. See [COVERAGE.md](COVERAGE.md) for missing records.','']
    for i in range(0,len(projects),batch_size):
        chunk=projects[i:i+batch_size]
        lines.extend([f'## Batch {i//batch_size+1:03d} ({len(chunk)} projects)','','| # | Overleaf project | Last modified (UTC) |','|---:|---|---|'])
        for j, p in enumerate(chunk,i+1):
            title=md_escape(p['title'])
            if p.get('url'):
                title=f'[{title}]({p["url"]})'
            lines.append(f'| {j} | {title} | {md_escape((p.get("updated") or "")[:10])} |')
        lines.append('')
    path.write_text('\n'.join(lines)+'\n',encoding='utf-8')


def write_coverage(projects, config: dict, path: Path) -> None:
    last_total=int(config.get('last_connected_total', len(projects)))
    indexed=len(projects)
    linked=sum(bool(p.get('url')) for p in projects)
    inferred=sum(p.get('summary_source') == 'title-derived' for p in projects)
    remaining=max(0,last_total-indexed)
    lines=[
        '# Overleaf wiki catalog coverage','',
        '> **COMPLETE** only if a verified, exhaustive Overleaf dashboard export has been imported and reconciled with the account total. Counts alone do not prove completeness.','',
        f'- **Latest connected account total:** {last_total} owned projects (2026-12-26 snapshot).',
        f'- **Unique indexed projects:** {indexed}.',
        f'- **Unaccounted-for records (estimated):** {remaining}.',
        f'- **Records with Overleaf editor links:** {linked}.',
        f'- **Title-derived descriptions:** {inferred}.','',
        'Overleaf project searches return a maximum of ten matching results, with no pagination argument. Keyword searches can overlap and omit entire classes of projects. The imported connected records are therefore **not a verified exhaustive listing**.','',
        'Use the Overleaf dashboard to manually download projects, optionally selecting ten per batch. Import ZIP/CSV exports using `python scripts/import_batches.py --input-dir exported-batches` and rerun `python scripts/build_wiki.py`. When project URLs are missing in source ZIPs, import matching `title,url,updated` metadata CSVs.','',
        'The GitHub wiki contains project metadata and pointers, not the original manuscripts, figures, PDFs, or bibliographies. Verify titles before publishing publicly.','',
        'See [BATCHES.md](BATCHES.md) for ten-record review groups and [README.md](README.md) for instructions.'
    ]
    path.write_text('\n'.join(lines)+'\n',encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', default='site', help='Output directory, relative to repository root')
    args = parser.parse_args()
    projects, config = load_data()
    out = ROOT / args.out
    if out.resolve() == ROOT.resolve():
        raise SystemExit('Refusing to overwrite the repository root')
    out.mkdir(parents=True, exist_ok=True)
    (out / 'projects').mkdir(exist_ok=True)
    shutil.copytree(ROOT/'assets',out/'assets',dirs_exist_ok=True)
    (out/'index.html').write_text(index_html(projects,config),encoding='utf-8')
    (out/'topics.html').write_text(topics_html(projects,config),encoding='utf-8')
    (out/'about.html').write_text(about_html(projects,config),encoding='utf-8')
    (out/'.nojekyll').write_text('',encoding='utf-8')
    (out/'projects.json').write_text(json.dumps(projects,ensure_ascii=False,indent=2),encoding='utf-8')
    for p in projects:
        (out/'projects'/f'{project_slug(p)}.html').write_text(page_for_project(p,projects,config),encoding='utf-8')
    write_markdown(projects,config,ROOT/'CATALOG.md')
    write_batches(projects,ROOT/'BATCHES.md')
    write_coverage(projects,config,ROOT/'COVERAGE.md')
    print(f'Built {len(projects)} project pages and {len(set(p.get("category","Other") for p in projects))} topic groups into {out}')

if __name__ == '__main__':
    main()
