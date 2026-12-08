import re
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import iching as m
import render_svg as r
NS={'s':'http://www.w3.org/2000/svg'}
class AsciiSemantics(unittest.TestCase):
    def test_ascii_identity(self):
        for s in ('64 vertices / 192 undirected edges; exact adjacency, not a geometric projection','384 cells = 192 undirected edges; orange = selected adjacency','0 nodes','3 words','64 anything','384 anything','KW:64','L1 = bottom; L6 = top',''):
            self.assertEqual(r.ascii_label(s),s)
    def test_number_name_semantics(self):
        for k,name in enumerate(m.KW_NAMES,1):
            self.assertEqual(r.ascii_label(f'{k} {name}'),f'KW:{k}')
            self.assertEqual(r.ascii_label(name),f'KW:{k}')
            for other in m.KW_NAMES:
                if other!=name:
                    with self.assertRaises(ValueError):r.ascii_label(f'{k} {other}')
        for s in ('0 屯','65 屯','384 屯','03 屯','3 不存在'):
            with self.assertRaises(ValueError):r.ascii_label(s)
    def test_all_svg_ascii_text_semantics(self):
        for mode in r.MODES:
            for focus in (range(64) if mode in ('orbit','hypercube') else (34,)):
                original=ET.fromstring(r.render(mode,focus)); converted=ET.fromstring(r.render(mode,focus,True))
                for tag in ('text','title'):
                    a=original.findall('.//s:'+tag,NS);b=converted.findall('.//s:'+tag,NS)
                    self.assertEqual(len(a),len(b))
                    for x,y in zip(a,b):
                        s=x.text or '';t=y.text or ''
                        if s.isascii():self.assertEqual(t,s,(mode,focus,s,t))
                        for k in re.findall(r'\bKW:(\d+)\b',t):self.assertTrue(1<=int(k)<=64,(mode,t))
                if mode=='hypercube':
                    texts=[e.text for e in converted.findall('.//s:text',NS)]
                    self.assertIn('64 vertices / 192 undirected edges; exact adjacency, not a geometric projection',texts)
                    self.assertIn('384 cells = 192 undirected edges; orange = selected adjacency',texts)
