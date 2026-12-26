# Overleaf Research Wiki

**A GitHub-ready, searchable research encyclopedia for Overleaf projects.** Built as a lightweight, responsive static website with research-domain browsing, per-project pages, topic tags, update dates, and links to the original Overleaf projects.

> **Privacy-first setup:** this package contains metadata for **600 verified Overleaf projects** from a listing of **855 owned projects**. The Overleaf connector exposes only ten matching results per listing request, without a pagination argument. Distinct keyword queries were merged by project ID; the other 255 projects have **not** been cataloged. Do not treat this partial listing as an exhaustive export. Do not enable public GitHub Pages until you have reviewed every title and description. Many research projects may be unpublished or confidential. GitHub Pages is publicly reachable even when its source repository is private in supported configurations. `noindex` is **not** a privacy control.

The primary project is intended for `damarobe/overleaf-projects-wiki` but works with any GitHub username or repository name.

## What the wiki provides

- **Searchable catalog:** full-text keyword search across project titles, descriptions, categories and tags, with `/` keyboard shortcut.
- **Domain browsing:** automatically generated topic pages with counts and links.
- **Project profiles:** descriptions, keywords, last-updated metadata, related-project suggestions, and direct Overleaf links when available.
- **Chronological discovery:** sort by newest/oldest or alphabetical order.
- **Update audit:** [`NEW_THIS_UPDATE.md`](NEW_THIS_UPDATE.md) records the newly verified additions for this release.
- **GitHub documentation:** human-readable [`CATALOG.md`](CATALOG.md), [`BATCHES.md`](BATCHES.md) (groups of 10), and [`COVERAGE.md`](COVERAGE.md), also viewable inside private repositories.
- **Deployable website:** plain HTML/CSS/JavaScript served on GitHub Pages, built with Python standard library and GitHub Actions.
- **Bulk ingestion:** merge project metadata from CSV, Overleaf-export ZIPs, an unpacked directory, or **a folder of ten-project ZIP/CSV batches**.
- **No manuscript mirroring:** source `.tex`, bibliographies, PDFs and figures are **not** copied to the repository.

### Preview the website locally

Requires **Python 3.10+** (no `pip install` required):

```bash
python -m unittest discover -s tests -v
python scripts/build_wiki.py
python -m http.server --directory site 8000
```

Open <http://localhost:8000>. On some Windows installations, use `py` instead of `python`.

## Publish to GitHub

### Option A — keep the research index private (recommended initially)

1. On GitHub, create a **private** repository called `overleaf-projects-wiki` in your account.
2. Extract this ZIP locally and open the extracted root folder in a terminal.
3. Run:

```bash
git init -b main
git add .
git commit -m "Add Overleaf research wiki"
git remote add origin https://github.com/damarobe/overleaf-projects-wiki.git
git push -u origin main
```

You now have a browsable private Markdown wiki at `CATALOG.md`, even without Pages. Do not upload the `.zip` file directly as the entire repository content; upload/commit the extracted files.

If you have the GitHub CLI installed and authenticated, you can instead create and push a private repo with:

```bash
git init -b main
git add .
git commit -m "Add Overleaf research wiki"
gh repo create damarobe/overleaf-projects-wiki --private --source=. --remote=origin --push
```

### Updating an existing GitHub repository after importing new batches

If `damarobe/overleaf-projects-wiki` already exists, **do not create a second repository**. Replace the old local repository files with the contents of the new extracted package, preserving the existing `.git` directory. Include the hidden `.github/workflows/pages.yml` file. From the local Git repository, run:

```bash
git add -A
git commit -m "Expand Overleaf wiki catalog"
git push origin main
```

GitHub Pages is automatically rebuilt when `data/projects.json` or scripts change. The ZIP download is a **repository source package**, not an upload that modifies GitHub automatically.

### Option B — publish as a public searchable website

**First:** explicitly approve public disclosure of every catalog title, tag and description. A GitHub Pages site is not a private dashboard and direct Overleaf links do not grant collaborators access to the projects.

1. Push the extracted repository to GitHub as above.
2. Open **Repository → Settings → Pages**.
3. Under **Build and deployment**, select **GitHub Actions**.
4. Open **Actions → Publish Overleaf Research Wiki → Run workflow** if it has not already deployed.
5. The expected site URL (after publishing) is **<https://damarobe.github.io/overleaf-projects-wiki/>**. It is not live until you deploy it. GitHub Pages availability and visibility may depend on your repository and plan.

Each subsequent push that changes `data/`, `assets/`, `scripts/`, `tests/`, or the publishing workflow rebuilds the website. **This does not fetch Overleaf changes automatically**; import or edit your catalog first.

## Add all of your projects

### Why the connector cannot automatically enumerate all 855 records

The connected Overleaf project-list action returns a maximum of **ten** project records sorted by most-recent update. It has a text filter, **not an offset, page or cursor**. Filtering with many keywords may retrieve additional projects, but cannot prove complete coverage: projects with generic or duplicate names can remain undiscovered. The connected app also applies rate limits. Consequently the supported way to guarantee a **full** index is a user-provided dashboard export or a complete metadata CSV.

This package currently indexes **600 verified** projects (including 100 added in the latest update). The current catalog is not complete. All direct links in the verified catalog point to the original Overleaf project IDs.

### Recommended: import downloaded batches of 10 projects each

1. Open your [Overleaf Projects dashboard](https://www.overleaf.com/project).
2. Select ten projects and use the dashboard **Download** control to save a ZIP. Repeat as needed in successive sets of ten; store each ZIP in a local `exported-batches` folder. Overleaf's own documentation describes downloading multiple selected projects as a ZIP.
3. Extract this GitHub-ready package and place `exported-batches` beside `scripts` and `data` inside the extracted repository.
4. From the repository directory, run:

```bash
python scripts/import_batches.py --input-dir exported-batches --dry-run
python scripts/import_batches.py --input-dir exported-batches
python scripts/build_wiki.py
python -m unittest discover -s tests -v
```

5. Inspect the new `CATALOG.md` and `data/projects.json` before pushing the changes to GitHub. **The imported source files stay in your local ZIPs**; the generated site contains only metadata. The ZIP importer may identify a manuscript by its LaTeX `\title`, which can differ from its Overleaf dashboard name. Review the deduplication report.

**Important limitation:** the Overleaf source ZIP generally does not include an editor URL or last-updated date. Where the source project ID is unknown, the wiki records remain searchable but have no direct Overleaf link. If exact links for all 855 entries are required, import an accompanying `title,url,updated` metadata CSV. The existing verified records already have exact editor URLs.


Overleaf supports downloads of one or more projects from the **Projects** dashboard. See [Overleaf's account-data documentation](https://docs.overleaf.com/accounts-and-security/managing-your-personal-information) for export options. The importer supports multiple ZIP structures, but Overleaf exports do not necessarily include live editor URLs, access permissions or update timestamps. Keep that metadata separately in CSV if you want clickable source links and precise dates.

### Method 1 — metadata CSV (best for direct Overleaf links)

Create a CSV with the columns used by [`data/projects-example.csv`](data/projects-example.csv):

| Column | Meaning |
| --- | --- |
| `title` | Project name (required) |
| `url` | Exact project editor URL, e.g. `https://www.overleaf.com/project/<24-char-id>` |
| `updated` | ISO date or timestamp, if known |
| `category` | Research domain, optional; automatically classified otherwise |
| `tags` | Comma-separated keywords, optional |
| `summary` | A short, **public-safe** overview, optional |

Then run:

```bash
python scripts/import_overleaf.py --csv my-overleaf-projects.csv --dry-run
python scripts/import_overleaf.py --csv my-overleaf-projects.csv
python scripts/build_wiki.py
```

The importer matches existing records by project ID (or by normalized title when at least one entry has a synthetic import ID) and preserves prior metadata. Different valid Overleaf IDs remain distinct projects, even if they have identical titles. A missing `url` is allowed, but that entry will not have an **Open in Overleaf** link until you supply its URL. `id` is also an accepted CSV column.

To edit the existing catalog in Excel or any spreadsheet editor:

```bash
python scripts/export_csv.py --output my-projects.csv
# Edit my-projects.csv in your favorite spreadsheet editor.
python scripts/import_overleaf.py --csv my-projects.csv
```

If you change an existing project's `category` or tags in a CSV, edits to `data/projects.json` are currently the authoritative way to replace them; imports prioritize preservation of the existing curated metadata.

### Method 2 — downloaded Overleaf project ZIPs

Export one or more Overleaf projects in a ZIP. You can import the original archive without extracting LaTeX into the repository:

```bash
python scripts/import_overleaf.py --zip my-overleaf-export.zip --dry-run
python scripts/import_overleaf.py --zip my-overleaf-export.zip
python scripts/build_wiki.py
```

If you have one unpacked directory containing a separate folder for each project:

```bash
python scripts/import_overleaf.py --dir /path/to/overleaf-exports
```

The importer extracts a LaTeX `\title{...}` when possible and infers a research category. By default, it **does not copy abstracts**, only titles/derived metadata. To include a short abstract excerpt **after you have approved that disclosure**, add `--include-abstracts`. The importer recognizes many common ZIP layouts, but not every possible custom export format; check the reported new/updated record totals and inspect `data/projects.json` before pushing.

**Important:** a downloaded source ZIP often lacks the original Overleaf project URL. If direct links are essential, merge a CSV containing `title,url` after importing the ZIP. GitHub Actions cannot directly authenticate to your Overleaf account from this package.

## Organizing the wiki

```text
overleaf-projects-wiki/
├── data/
│   ├── projects.json                # Canonical editable metadata catalog
│   ├── projects-example.csv         # Import example
│   └── site_config.json             # Wiki title, GitHub repo, noindex flag
├── assets/
│   ├── style.css                    # Responsive dark visual design
│   └── app.js                       # Search, filtering, sorting
├── scripts/
│   ├── build_wiki.py                # Static website and Markdown builder
│   ├── import_overleaf.py           # Import ZIP, directory or CSV
│   ├── import_batches.py           # Import folder of 10-project batches
│   ├── merge_discovered_batches.py # Verified records from connector searches
│   └── export_csv.py               # Catalog to editable CSV
├── tests/
│   └── test_catalog.py              # Regression tests
├── .github/workflows/pages.yml     # Publish via GitHub Actions
├── CATALOG.md                       # GitHub-native Markdown index
├── BATCHES.md                       # 10-project review batches
├── COVERAGE.md                      # Verified count and missing records
└── README.md
```

The build generates `site/index.html`, `site/topics.html`, `site/about.html` and a page for each project in `site/projects/`. `site/` is deliberately ignored by Git, because GitHub Actions regenerates it when publishing.

### Customize appearance and branding

Edit `data/site_config.json` to change the title, subtitle, GitHub account/repository link or `noindex` flag. For public search visibility, setting `"noindex": false` is optional **after** confirming the catalog is safe to publish. Edit `assets/style.css` for colors and typography.

### Keep the index current

After importing changes locally:

```bash
python scripts/build_wiki.py
git add data/projects.json CATALOG.md
git commit -m "Update Overleaf project catalog"
git push
```

On GitHub, verify the publishing workflow completes. Project timestamps are **last updated on Overleaf** when available, not publication dates. The index is a snapshot, not an always-live sync.

## Notes on publication and licensing

- **Never** add API keys, session cookies, author email addresses, private PDFs or full manuscript source to this repository.
- Verify draft titles and descriptions before making the site public. Consider using generic summaries for confidential research.
- Open Overleaf links only if you have the permissions needed to view the projects; this directory does not change Overleaf access controls.
- Research status, journals, DOIs, collaborators, grant numbers, and associated GitHub app links are intentionally **not invented**. Add confirmed details in a future schema extension.
- A native GitHub Wiki is a separate repository from the main GitHub repo. This package implements a richer **GitHub Pages knowledge base**, plus `CATALOG.md` for native GitHub browsing.
