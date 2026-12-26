import json
import sys
from pathlib import Path
import tempfile
import unittest
from io import BytesIO
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from build_wiki import load_data, project_slug, slugify
from import_overleaf import record, balanced_argument, abstract_text, from_zip, merge


class WikiTests(unittest.TestCase):
    def test_seed_catalog(self):
        projects,conf=load_data()
        self.assertGreaterEqual(len(projects),10)
        self.assertEqual(len(set(x['id'] for x in projects)),len(projects))
        self.assertTrue(all(x['url'].startswith('https://www.overleaf.com/project/') for x in projects if x.get('url')))

    def test_slugs_unique(self):
        p,_=load_data()
        self.assertEqual(len(set(project_slug(x) for x in p)),len(p))

    def test_tex_metadata(self):
        s=r'''\title{Graph \textbf{Intelligence} for Forests}\begin{abstract}This paper presents a new forest monitoring model.\end{abstract}'''
        self.assertIn('Graph',balanced_argument(s))
        self.assertIn('monitoring',abstract_text(s))

    def test_zip_import(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'research.zip'
            with ZipFile(path,'w') as z:
                z.writestr('Project A/main.tex',r'\title{A Study of Forest Robotics}\begin{abstract}Autonomy.\end{abstract}')
                z.writestr('Project B/manuscript.tex',r'\title{A Study of Surface Defects}')
            rows=list(from_zip(path,include_abstracts=True))
            self.assertEqual(len(rows),2)
            self.assertTrue(any('Forest Robotics' in x['title'] for x in rows))

    def test_merge_prefers_known_url(self):
        a=[record('A Test Paper',url='https://www.overleaf.com/project/6ab79475cb131a410b00f8a6')]
        b=[record('A Test Paper',summary='New summary',summary_source='abstract-extract')]
        n,u=merge(a,b)
        self.assertEqual((n,u),(0,1))
        self.assertTrue(a[0]['url'])
        self.assertEqual(a[0]['summary'],'New summary')

if __name__=='__main__': unittest.main()

# Regression: a standalone Overleaf ZIP can have sections/ and main.tex.
class ZipSingleTests(unittest.TestCase):
    def test_zip_single_project_with_sections(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'study.zip'
            with ZipFile(path,'w') as z:
                z.writestr('main.tex',r'\title{One Scientific Study}')
                z.writestr('sections/methods.tex',r'\section{Methods} Text')
            rows=list(from_zip(path))
            self.assertEqual(len(rows),1)
            self.assertEqual(rows[0]['title'],'One Scientific Study')

class BatchTests(unittest.TestCase):
    def test_keep_separate_projects_with_same_title(self):
        a=[record('Same Research Title',url='https://www.overleaf.com/project/6ab79475cb131a410b00f8a6')]
        b=[record('Same Research Title',url='https://www.overleaf.com/project/6ab7d92eec27d99ae4b903e0')]
        n,u=merge(a,b)
        self.assertEqual((n,u),(1,0))
        self.assertEqual(len(a),2)

    def test_all_connected_overleaf_records_have_unique_ids(self):
        rows,_=load_data()
        ids={p['id'] for p in rows}
        self.assertEqual(len(ids),len(rows))
        self.assertGreaterEqual(len(rows),100)
        self.assertTrue(all(len(p['id']) == 24 for p in rows))

class FolderImportTests(unittest.TestCase):
    def test_import_mixed_csv_zip_batches(self):
        import import_batches
        with tempfile.TemporaryDirectory() as d:
            tmp=Path(d)
            batchdir=tmp/'exports';batchdir.mkdir()
            (tmp/'projects.json').write_text('[]',encoding='utf-8')
            (batchdir/'batch-01.csv').write_text('title,url\nProject Alpha,https://www.overleaf.com/project/6ab79475cb131a410b00f8a6\n',encoding='utf-8')
            with ZipFile(batchdir/'batch-02.zip','w') as z:
                z.writestr('Project Beta/main.tex',r'\title{Project Beta}')
            old_data=import_batches.DATA
            try:
                import_batches.DATA=tmp/'projects.json'
                audit, count, missing=import_batches.ingest(batchdir)
            finally:
                import_batches.DATA=old_data
            self.assertEqual(len(audit),2)
            self.assertEqual(count,2)
            self.assertEqual(missing,1)
