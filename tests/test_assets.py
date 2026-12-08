import json
import re
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import iching as m
import animation_plan as a
import render_svg as r

class Assets(unittest.TestCase):
    def test_skill_header(self):
        content=(ROOT/'SKILL.md').read_text(encoding='utf-8')
        self.assertTrue(content.startswith('---\n'))
        fm=content.split('---\n',2)[1]
        name=re.search(r'^name: (.+)$',fm,re.M).group(1)
        desc=re.search(r'^description: (.+)$',fm,re.M).group(1)
        self.assertEqual(name,ROOT.name); self.assertRegex(name,r'^[a-z0-9]+(?:-[a-z0-9]+)*$'); self.assertLessEqual(len(name),64); self.assertTrue(1<=len(desc)<=1024)
        for f in ('scripts/iching.py','scripts/render_svg.py','scripts/animation_plan.py','references/DEFINITIONS.md','SOURCE_MANIFEST.md','LICENSE'):
            self.assertTrue((ROOT/f).is_file())
    def test_catalog_asset(self):
        cat=json.loads((ROOT/'assets/catalog.json').read_text(encoding='utf-8'))
        self.assertEqual(cat['result'],[m.record(v) for v in range(64)])
    def test_svg_assets(self):
        for mode in r.MODES:
            s=r.render(mode); tree=ET.fromstring(s)
            self.assertEqual(tree.tag,'{http://www.w3.org/2000/svg}svg')
            self.assertEqual((ROOT/'assets'/f'{mode}.svg').read_text(encoding='utf-8'),s)
            self.assertNotIn('<script',s)
            self.assertNotIn('http://',s.replace('http://www.w3.org/2000/svg',''))
    def test_timeline(self):
        data=a.plan(); self.assertEqual(data,json.loads((ROOT/'assets/animation-plan.json').read_text(encoding='utf-8')))
        self.assertEqual([c['chapter'] for c in data['chapters']],['生成','方圆','错综','互变','序卦','消息','八宫'])
        for c in data['chapters']:
            ts=[e['at_ms'] for e in c['events']]; self.assertEqual(ts,sorted(set(ts))); self.assertLess(ts[-1],c['duration_ms'])
        for i in (1,4,6): self.assertEqual({e['value'] for e in data['chapters'][i]['events']},set(range(64)))
