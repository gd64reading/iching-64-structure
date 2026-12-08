#!/usr/bin/env python3
"""Deterministic hexagram algebra; bottom line is the most significant bit."""
import argparse
import json
import math
import re
import sys
from pathlib import Path

VERSION = '0.1.2-candidate'
TRI = ('坤','艮','坎','巽','震','离','兑','乾')  # integer 0..7, bottom first
KW_NAMES = '乾 坤 屯 蒙 需 讼 师 比 小畜 履 泰 否 同人 大有 谦 豫 随 蛊 临 观 噬嗑 贲 剥 复 无妄 大畜 颐 大过 坎 离 咸 恒 遯 大壮 晋 明夷 家人 睽 蹇 解 损 益 夬 姤 萃 升 困 井 革 鼎 震 艮 渐 归妹 丰 旅 巽 兑 涣 节 中孚 小过 既济 未济'.split()
# Traditional upper/lower trigram lookup, in received King Wen order.
KW_UL = '乾乾 坤坤 坎震 艮坎 坎乾 乾坎 坤坎 坎坤 巽乾 乾兑 坤乾 乾坤 乾离 离乾 坤艮 震坤 兑震 艮巽 坤兑 巽坤 离震 艮离 艮坤 坤震 乾震 艮乾 艮震 兑巽 坎坎 离离 兑艮 震巽 乾艮 震乾 离坤 坤离 巽离 离兑 坎艮 震坎 艮兑 巽震 兑乾 乾巽 兑坤 坤巽 兑坎 坎巽 兑离 离巽 震震 艮艮 巽艮 震兑 震离 离艮 巽巽 兑兑 巽坎 坎兑 巽兑 震艮 坎离 离坎'.split()
KW = tuple(TRI.index(p[1])*8+TRI.index(p[0]) for p in KW_UL)
KW_INDEX = {v:i+1 for i,v in enumerate(KW)}
BY_NAME = dict(zip(KW_NAMES, KW))
ALIASES = dict(zip('訟 履 無妄 蠱 噬嗑 賁 剝 復 大畜 頤 遁 晉 歸妹 渙 兌 既濟 未濟 隨 謙 豫 臨 觀 損 恆 漸 小過'.split(), '讼 履 无妄 蛊 噬嗑 贲 剥 复 大畜 颐 遯 晋 归妹 涣 兑 既济 未济 随 谦 豫 临 观 损 恒 渐 小过'.split()))
ALIASES.update({'乾为天':'乾','乾為天':'乾','坤为地':'坤','坤為地':'坤','遁':'遯','訟':'讼','師':'师','節':'节','離':'离','豐':'丰','歸妹':'归妹','解':'解','無妄':'无妄','无妄':'无妄','明夷':'明夷','小過':'小过','大過':'大过','萃':'萃','升':'升','井':'井','遯':'遯','乾卦':'乾','大壯':'大壮'})
PALACE_NAMES = '乾 震 坎 艮 坤 巽 离 兑'.split()
STAGES = '本宫 一世 二世 三世 四世 五世 游魂 归魂'.split()
SHI = (6,1,2,3,4,5,4,3)
ELEMENT = dict(zip('乾 震 坎 艮 坤 巽 离 兑'.split(),'金 木 水 土 土 木 火 金'.split()))

def check(v):
    if type(v) is not int or not 0 <= v <= 63: raise ValueError('hexagram value must be an integer 0..63')
    return v

def bits(v): return tuple(int(x) for x in f'{check(v):06b}')
def encode(seq):
    seq = tuple(seq)
    if len(seq)!=6 or any(type(x) is not int or x not in (0,1) for x in seq): raise ValueError('exactly six integer bits, bottom to top')
    return int(''.join(map(str,seq)),2)
def parse(s):
    if not isinstance(s,str): return check(s)
    if s.startswith('kw:') and re.fullmatch(r'[0-9]+',s[3:]):
        n=int(s[3:]);
        if 1<=n<=64: return KW[n-1]
    elif s.startswith('v:') and re.fullmatch(r'[0-9]+',s[2:]): return check(int(s[2:]))
    elif s.startswith('b:') and re.fullmatch(r'[01]{6}',s[2:]): return int(s[2:],2)
    elif s.startswith('u:') and len(s[2:])==1 and 0x4dc0<=ord(s[2:])<=0x4dff: return KW[ord(s[2:])-0x4dc0]
    elif s in BY_NAME or s in ALIASES: return BY_NAME[ALIASES.get(s,s)]
    raise ValueError('use a hexagram name, kw:1..64, v:0..63, b:000000..111111 or u:䷀')
def cuo(v): return check(v)^63
def zong(v): return encode(bits(v)[::-1])
def hu(v):
    b=bits(v); return encode(b[1:4]+b[2:5])
def change(v, lines):
    v=check(v); lines=tuple(lines)
    if any(type(p) is not int or not 1<=p<=6 for p in lines) or len(set(lines))!=len(lines): raise ValueError('distinct line positions 1..6, bottom to top')
    for p in lines: v ^= 1 << (6-p)
    return v
def distance(a,b): return bin(check(a)^check(b)).count('1')
def moving_lines(a,b): return [i for i,(x,y) in enumerate(zip(bits(a),bits(b)),1) if x!=y]
def cast(values):
    values=tuple(values)
    if len(values)!=6 or any(type(x) is not int or x not in (6,7,8,9) for x in values): raise ValueError('six values 6/7/8/9, bottom to top')
    v=encode(x%2 for x in values); p=[i for i,x in enumerate(values,1) if x in (6,9)]; return v,change(v,p),p

def basic(v):
    b=bits(v); k=KW_INDEX[v]; return {'value':v,'bits':''.join(map(str,b)),'lines_bottom_to_top':list(b),'kw':k,'name':KW_NAMES[k-1],'unicode':chr(0x4dc0+k-1),'lower':TRI[v>>3],'upper':TRI[v&7],'yang_count':sum(b),'xiantian_index_0':63-v}
def orbit(v):
    path=[]; v=check(v)
    while v not in path: path.append(v); v=hu(v)
    i=path.index(v); return {'transient':path[:i],'cycle':path[i:],'path_until_repeat':path+[v]}
def palace(p):
    if p not in PALACE_NAMES: raise ValueError('unknown palace')
    t=TRI.index(p); base=t*9; vals=[base]
    for i in range(1,6): vals.append(change(vals[-1],[i]))
    vals.append(change(vals[-1],[4])); vals.append((base&56)|(vals[-1]&7))
    return [dict(basic(v),palace=p,stage=STAGES[i],shi=SHI[i],ying=(SHI[i]+2)%6+1,palace_element=ELEMENT[p]) for i,v in enumerate(vals)]
PALACES={p:palace(p) for p in PALACE_NAMES}
PALACE_BY_V={r['value']:{k:r[k] for k in ('palace','stage','shi','ying','palace_element')} for group in PALACES.values() for r in group}

def square(v): check(v); return {'row_0_top':v>>3,'col_0_left':v&7}
def circle(v):
    i=63-check(v); degree=90+(i+.5)*5.625 if i<32 else 90-(i-32+.5)*5.625
    return {'angle_deg_ccw_from_right':degree%360,'south_at_top':True}
def record(v): return dict(basic(v),**PALACE_BY_V[v],square=square(v),circle=circle(v))
def inspect(v): return {'hexagram':record(v),'cuo':record(cuo(v)),'zong':record(zong(v)),'hu':record(hu(v)),'hu_orbit':orbit(v),'single_line_neighbors':[{'line':i,'hexagram':record(change(v,[i]))} for i in range(1,7)]}
def sequence(order):
    if order not in ('king-wen','xiantian'): raise ValueError('order must be king-wen or xiantian')
    return [record(v) for v in (KW if order=='king-wen' else range(63,-1,-1))]
def pairs():
    return [{'first':basic(a),'second':basic(b),'primary_relation':'zong' if zong(a)==b else 'cuo','is_cuo':cuo(a)==b,'is_zong':zong(a)==b} for a,b in zip(KW[::2],KW[1::2])]
def generation(): return [{'depth':n,'states':[format(v,f'0{n}b') if n else '' for v in range((1<<n)-1,-1,-1)]} for n in range(7)]
def messages():
    vals=[sum(1<<(5-i) for i in range(n)) for n in range(1,7)] + [(1<<(6-n))-1 for n in range(1,7)]
    return [dict(basic(v),branch=b,traditional_month=m,central_solar_term=q) for v,b,m,q in zip(vals,'子丑寅卯辰巳午未申酉戌亥',(11,12,1,2,3,4,5,6,7,8,9,10),'冬至 大寒 雨水 春分 谷雨 小满 夏至 大暑 处暑 秋分 霜降 小雪'.split())]
def graph(): return {'vertices':[basic(v) for v in range(64)],'edges':[{'a':v,'b':w,'line':i} for v in range(64) for i in range(1,7) for w in [change(v,[i])] if v<w]}
def layouts(): return {'square': [record(v) for v in range(64)],'circle': [record(v) for v in range(63,-1,-1)],'circle_note':'half-slot positions flanking south/north axes; opposite values are complements'}
def compare(a,b): return {'from':record(a),'to':record(b),'hamming_distance':distance(a,b),'moving_lines':moving_lines(a,b),'shortest_path':[record(change(a,moving_lines(a,b)[:i])) for i in range(distance(a,b)+1)]}

def cli(argv=None):
    p=argparse.ArgumentParser(description=__doc__); sp=p.add_subparsers(dest='cmd',required=True)
    for cmd in ('inspect','orbit','neighbors'):
        t=sp.add_parser(cmd); t.add_argument('hexagram',type=parse)
    t=sp.add_parser('change'); t.add_argument('hexagram',type=parse); t.add_argument('--lines',nargs='*',type=int,required=True)
    t=sp.add_parser('compare'); t.add_argument('a',type=parse); t.add_argument('b',type=parse)
    t=sp.add_parser('cast'); t.add_argument('values',nargs=6,type=int)
    t=sp.add_parser('sequence'); t.add_argument('order',choices=['king-wen','xiantian'])
    t=sp.add_parser('palaces'); t.add_argument('--palace',choices=PALACE_NAMES)
    for cmd in ('generate','layouts','pairs','messages','graph','catalog'): sp.add_parser(cmd)
    a=p.parse_args(argv)
    if a.cmd=='inspect': out=inspect(a.hexagram)
    elif a.cmd=='orbit': out=orbit(a.hexagram)
    elif a.cmd=='neighbors': out=inspect(a.hexagram)['single_line_neighbors']
    elif a.cmd=='change': out=compare(a.hexagram,change(a.hexagram,a.lines))
    elif a.cmd=='compare': out=compare(a.a,a.b)
    elif a.cmd=='cast': x,y,lines=cast(a.values); out=dict(compare(x,y),input_bottom_to_top=a.values)
    elif a.cmd=='sequence': out=sequence(a.order)
    elif a.cmd=='palaces': out=PALACES[a.palace] if a.palace else PALACES
    else: out={'generate':generation,'layouts':layouts,'pairs':pairs,'messages':messages,'graph':graph,'catalog':lambda:[record(v) for v in range(64)]}[a.cmd]()
    print(json.dumps({'schema_version':'1','skill_version':VERSION,'operation':a.cmd,'result':out},ensure_ascii=False,indent=2))

if __name__=='__main__':
    try:
        if hasattr(sys.stdout,'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
        cli()
    except ValueError as e:
        print(f'ERROR: {e}',file=sys.stderr); sys.exit(2)
