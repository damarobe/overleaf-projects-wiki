"""Check that new connected Overleaf records extend, not replace, the baseline."""
import csv
import json
import re
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class VerifiedAdditions(unittest.TestCase):
 def test_no_dropped_baseline(self):
  baseline=set((ROOT/'data/previous_500_ids.txt').read_text(encoding='utf-8').split())
  projects=json.loads((ROOT/'data/projects.json').read_text(encoding='utf-8'))
  self.assertEqual(len(baseline),500)
  self.assertTrue(baseline.issubset({p['id'] for p in projects}))
 def test_new_records_are_source_verified(self):
  baseline=set((ROOT/'data/previous_500_ids.txt').read_text(encoding='utf-8').split())
  projects=json.loads((ROOT/'data/projects.json').read_text(encoding='utf-8'))
  added={p['id'] for p in projects}-baseline
  with (ROOT/'data/newly_verified.tsv').open('r',encoding='utf-8') as f:
   connected=list(csv.DictReader(f,delimiter='\t'))
  self.assertEqual(added,{p['id'] for p in connected}-baseline)
 def test_urls_and_timestamps_are_canonical(self):
  projects=json.loads((ROOT/'data/projects.json').read_text(encoding='utf-8'))
  for p in projects:
   self.assertRegex(p['id'],r'^[a-f0-9]{24}$')
   self.assertEqual(p['url'],f'https://www.overleaf.com/project/{p["id"]}')
   self.assertRegex(p['updated'],r'^20\d\d-\d\d-\d\dT')
