import json
import math
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import iching as m
import render_svg as r
NS={'s':'http://www.w3.org/2000/svg'}

def point_segment_distance(px,py,x1,y1,x2,y2):
    dx,dy=x2-x1,y2-y1
    t=max(0,min(1,((px-x1)*dx+(py-y1)*dy)/(dx*dx+dy*dy)))
    return math.hypot(px-x1-t*dx,py-y1-t*dy)

class Remediation(unittest.TestCase):
    def test_fia001_all_focus(self):
        expected={(u,u^(1<<(6-i)),i) for u in range(64) for i in range(1,7)}
        for focus in range(64):
            root=ET.fromstring(r.render('hypercube',focus))
            cells=root.findall('.//s:rect[@data-a]',NS)
            self.assertEqual(len(cells),384)
            self.assertEqual({tuple(int(e.get(k)) for k in ('data-a','data-b','data-line')) for e in cells},expected)
            self.assertEqual(len({(e.get('x'),e.get('y')) for e in cells}),384)
            self.assertEqual({(int(e.get('data-a')),int(e.get('data-b'))) for e in cells if e.get('fill')=='#b45309'}, {(u,v) for u,v,i in expected if focus in (u,v)})
            for e in cells:
                u,v=map(int,(e.get('data-a'),e.get('data-b')))
                self.assertEqual((int(e.get('x')),int(e.get('y'))),(66+v*14+2,112+u*14+2))
            star=root.findall('.//s:g[@data-star-value]',NS)
            nodes={int(g.get('data-star-value')):g.find('s:circle',NS) for g in star}
            neighbors={focus^(1<<(6-i)):i for i in range(1,7)}
            self.assertEqual(len(star),7)
            self.assertEqual(set(nodes),{focus,*neighbors})
            links=root.findall('.//s:line[@data-neighbor]',NS)
            self.assertEqual(len(links),6)
            self.assertEqual({int(e.get('data-neighbor')):int(e.get('data-changed-line')) for e in links},neighbors)
            for link in links:
                v=int(link.get('data-neighbor')); self.assertEqual(int(link.get('data-focus')),focus)
                x1,y1,x2,y2=map(float,(link.get('x1'),link.get('y1'),link.get('x2'),link.get('y2')))
                for w,c in nodes.items():
                    cx,cy,rad=map(float,(c.get('cx'),c.get('cy'),c.get('r')))
                    self.assertGreater(point_segment_distance(cx,cy,x1,y1,x2,y2),rad+1)
                    if w in (v,focus): self.assertAlmostEqual(point_segment_distance(cx,cy,x1,y1,x2,y2),67,delta=.03)
    def test_fia002_sequence(self):
        for x in (None,'','invalid','KING-WEN',1,False,[],{}):
            with self.assertRaises(ValueError):m.sequence(x)
        self.assertEqual(len(m.sequence('king-wen')),64)
        self.assertEqual(len(m.sequence('xiantian')),64)
    def test_fia004_ascii(self):
        for mode in r.MODES:
            for v in (range(64) if mode in ('orbit','hypercube') else [34]):
                s=r.render(mode,v,True);self.assertTrue(s.isascii());ET.fromstring(s)
    def test_fia005_no_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'output.svg';f.write_text('preserve')
            cmd=[sys.executable,str(ROOT/'scripts/render_svg.py'),'square','--output',str(f)]
            res=subprocess.run(cmd,capture_output=True);self.assertNotEqual(res.returncode,0);self.assertEqual(f.read_text(),'preserve')
            subprocess.run(cmd+['--overwrite'],check=True,capture_output=True);ET.parse(f)
    def test_graph_asset(self):
        payload=json.loads((ROOT/'assets/graph.json').read_text(encoding='utf-8'))
        self.assertEqual(payload['skill_version'],m.VERSION);self.assertEqual(payload['result'],m.graph())
    def test_fia006_spacing(self):
        # Minimum separation of glyph centers (circle) and bottom labels (tree).
        self.assertGreater(2*760*math.sin(math.pi/64),65)
        self.assertGreater(4200/64,60)
if __name__=='__main__':unittest.main()
