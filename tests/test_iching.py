import itertools
import json
import math
import subprocess
import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import iching as m

class Structure(unittest.TestCase):
    def test_catalog(self):
        self.assertEqual(set(m.KW),set(range(64)))
        self.assertEqual(len(m.KW_NAMES),64)
        self.assertEqual(len(set(m.KW_NAMES)),64)
        for v in range(64):
            self.assertEqual(m.encode(m.bits(v)),v)
            r=m.record(v)
            for s in (r['name'],f"kw:{r['kw']}",f'v:{v}',f"b:{r['bits']}",'u:'+r['unicode']): self.assertEqual(m.parse(s),v)
        for name,v in {'乾':63,'坤':0,'屯':34,'蒙':17,'既济':42,'未济':21,'复':32,'姤':31,'泰':56,'否':7}.items(): self.assertEqual(m.parse(name),v)
    def test_generation(self):
        levels=m.generation()
        self.assertEqual([len(x['states']) for x in levels],[1,2,4,8,16,32,64])
        for i in range(1,7): self.assertEqual(set(levels[i]['states']),{s+b for s in levels[i-1]['states'] for b in '01'})
    def test_transformations(self):
        for v in range(64):
            self.assertEqual(m.cuo(m.cuo(v)),v); self.assertEqual(m.zong(m.zong(v)),v)
            self.assertEqual(m.cuo(m.zong(v)),m.zong(m.cuo(v)))
            self.assertEqual(m.distance(v,m.cuo(v)),6)
            self.assertEqual(m.hu(m.cuo(v)),m.cuo(m.hu(v)))
            self.assertEqual(m.hu(m.zong(v)),m.zong(m.hu(v)))
        self.assertEqual(len({v for v in range(64) if m.zong(v)==v}),8)
        self.assertEqual(len({min(v,m.cuo(v)) for v in range(64)}),32)
        self.assertEqual(len({min(v,m.zong(v)) for v in range(64)}),36)
        self.assertEqual(m.basic(m.cuo(m.parse('屯')))['name'],'鼎')
        self.assertEqual(m.basic(m.zong(m.parse('屯')))['name'],'蒙')
    def test_king_wen_pairs(self):
        p=m.pairs(); self.assertEqual(len(p),32)
        self.assertTrue(all(x['is_zong'] or x['is_cuo'] for x in p))
        self.assertEqual(sum(x['primary_relation']=='zong' for x in p),28)
        self.assertEqual([(x['first']['name'],x['second']['name']) for x in p if x['primary_relation']=='cuo'],[('乾','坤'),('颐','大过'),('坎','离'),('中孚','小过')])
        self.assertEqual(sum(x['is_cuo'] and x['is_zong'] for x in p),4)
    def test_nuclear(self):
        s=set(range(64)); sizes=[len(s)]
        for _ in range(3): s={m.hu(v) for v in s}; sizes.append(len(s))
        self.assertEqual(sizes,[64,16,4,4]); self.assertEqual(s,{0,21,42,63})
        for v in range(64):
            o=m.orbit(v); self.assertLessEqual(len(o['transient']),2); self.assertIn(set(o['cycle']),[{0},{63},{21,42}])
        self.assertEqual([m.basic(v)['name'] for v in m.orbit(m.parse('屯'))['path_until_repeat']],['屯','剥','坤','坤'])
    def test_all_changes(self):
        for a,b in itertools.product(range(64),repeat=2):
            lines=m.moving_lines(a,b); self.assertEqual(m.change(a,lines),b); self.assertEqual(m.distance(a,b),len(lines))
            path=[m.change(a,lines[:i]) for i in range(len(lines)+1)]
            self.assertEqual(path[-1],b); self.assertTrue(all(m.distance(x,y)==1 for x,y in zip(path,path[1:])))
        for vals in itertools.product((6,7,8,9),repeat=6):
            a,b,p=m.cast(vals); self.assertEqual(m.change(a,p),b)
            self.assertEqual(m.bits(a),tuple(x%2 for x in vals))
            self.assertEqual(p,[i for i,x in enumerate(vals,1) if x in (6,9)])
    def test_graph(self):
        g=m.graph(); self.assertEqual(len(g['vertices']),64); self.assertEqual(len(g['edges']),192)
        deg={v:0 for v in range(64)}; seen=set()
        for e in g['edges']:
            a,b=e['a'],e['b']; self.assertEqual(m.change(a,[e['line']]),b); self.assertNotIn((a,b),seen); seen.add((a,b)); deg[a]+=1;deg[b]+=1
        self.assertEqual(set(deg.values()),{6})
    def test_layouts(self):
        self.assertEqual(len({tuple(m.square(v).values()) for v in range(64)}),64)
        self.assertEqual(tuple(m.square(0).values()),(0,0)); self.assertEqual(tuple(m.square(63).values()),(7,7))
        angles=[m.circle(v)['angle_deg_ccw_from_right'] for v in range(64)]; self.assertEqual(len(set(angles)),64)
        for v in range(64):
            a,b=angles[v],angles[m.cuo(v)]; self.assertAlmostEqual((a-b)%360,180)
            x,y=m.square(v).values(); xx,yy=m.square(m.cuo(v)).values(); self.assertEqual((x+xx,y+yy),(7,7))
    def test_messages(self):
        r=m.messages(); self.assertEqual([x['name'] for x in r],'复 临 泰 大壮 夬 乾 姤 遯 否 观 剥 坤'.split()); self.assertEqual([x['yang_count'] for x in r],[1,2,3,4,5,6,5,4,3,2,1,0])
        self.assertTrue(all(m.distance(a['value'],b['value'])==1 for a,b in zip(r,r[1:]+r[:1])))
    def test_palaces(self):
        fixtures={'乾':'乾 姤 遯 否 观 剥 晋 大有','震':'震 豫 解 恒 升 井 大过 随','坎':'坎 节 屯 既济 革 丰 明夷 师','艮':'艮 贲 大畜 损 睽 履 中孚 渐','坤':'坤 复 临 泰 大壮 夬 需 比','巽':'巽 小畜 家人 益 无妄 噬嗑 颐 蛊','离':'离 旅 鼎 未济 蒙 涣 讼 同人','兑':'兑 困 萃 咸 蹇 谦 小过 归妹'}
        allv=[]
        for p,expected in fixtures.items():
            group=m.palace(p); self.assertEqual([r['name'] for r in group],expected.split()); self.assertEqual([r['shi'] for r in group],[6,1,2,3,4,5,4,3]); self.assertTrue(all(abs(r['shi']-r['ying'])==3 for r in group)); allv.extend(r['value'] for r in group)
        self.assertEqual(len(allv),64); self.assertEqual(set(allv),set(range(64)))
    def test_invalid(self):
        for x in ('1','64','kw:0','kw:65','v:64','b:101','b:101012','bogus'):
            with self.assertRaises(ValueError): m.parse(x)
        for x in ([0],[7],[1,1],[True]):
            with self.assertRaises(ValueError): m.change(0,x)
        for v in (-1,64,True,1.0):
            with self.assertRaises(ValueError): m.bits(v)
        with self.assertRaises(ValueError): m.cast([6]*5+[5])
    def test_cli(self):
        p=ROOT/'scripts'/'iching.py'
        commands=[['inspect','屯'],['orbit','既济'],['neighbors','乾'],['change','乾','--lines','1','6'],['compare','乾','坤'],['cast','6','7','8','9','7','8'],['sequence','king-wen'],['sequence','xiantian'],['palaces'],['palaces','--palace','乾'],['generate'],['layouts'],['pairs'],['messages'],['graph'],['catalog']]
        for args in commands:
            r=subprocess.run([sys.executable,str(p),*args],capture_output=True,check=True); self.assertIn('result',json.loads(r.stdout))
        self.assertNotEqual(subprocess.run([sys.executable,str(p),'change','乾','--lines','1','1'],capture_output=True).returncode,0)
if __name__=='__main__': unittest.main(verbosity=2)
