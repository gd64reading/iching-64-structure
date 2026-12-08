#!/usr/bin/env python3
"""Offline SVG visualization; uses system fallback fonts, embeds no fonts."""
import argparse
import math
from pathlib import Path
from xml.sax.saxutils import escape
import iching as m

def text(x,y,s,size=14,fill='#334155'):
    return f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" fill="{fill}" text-anchor="middle">{escape(str(s))}</text>'
def line(x,y,x2,y2,stroke='#cbd5e1',width=1):
    return f'<line x1="{x:.2f}" y1="{y:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{stroke}" stroke-width="{width}"/>'
def glyph(v,x,y,w=38,step=5):
    parts=[]
    for i,b in enumerate(m.bits(v)):
        yy=y+(2.5-i)*step
        if b: parts.append(line(x-w/2,yy,x+w/2,yy,'#27364c',2.5))
        else: parts.extend([line(x-w/2,yy,x-w*.1,yy,'#64748b',2.5),line(x+w*.1,yy,x+w/2,yy,'#64748b',2.5)])
    return ''.join(parts)
def cell(v,x,y,label=None,w=40):
    r=m.basic(v)
    return f'<g data-value="{v}"><title>{r["name"]} | {r["bits"]} | KW {r["kw"]}</title>'+glyph(v,x,y,w)+text(x,y+29,label or r['name'],13)+'</g>'
def wrap(title,sub,W,H,items):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Noto Sans CJK SC, Microsoft YaHei, PingFang SC, sans-serif"><title>{escape(title)}</title><rect width="100%" height="100%" fill="#fff"/>'+text(W/2,34,title,24,'#142438')+text(W/2,59,sub,13)+''.join(items)+'</svg>\n'
def render(mode,focus=34):
    a=[]
    if mode=='square':
        W,H=760,780
        for v in range(64):
            r,c=m.square(v).values(); x=70+c*88;y=110+r*86
            a.append(f'<rect x="{x-42}" y="{y-29}" width="84" height="79" rx="5" fill="{["#f1f5f9","#e2e8f0","#e8eef0","#dbe7e8"][min(r,c,7-r,7-c)]}"/>'); a.append(cell(v,x,y))
        return wrap('先天六十四卦方图','下卦定行 · 上卦定列 · 坤左上 / 乾右下',W,H,a)
    if mode=='circle':
        W,H=1200,1200; cx,cy,R=600,615,490
        def pos(v):
            t=math.radians(m.circle(v)['angle_deg_ccw_from_right']); return cx+R*math.cos(t),cy-R*math.sin(t)
        for v in range(32): a.append(line(*pos(v),*pos(m.cuo(v)),'#e2e8f0',.8))
        a.extend([text(cx,cy-75,'南 ↑',18),text(cx,cy+82,'北 ↓',18),text(cx-82,cy+4,'东',18),text(cx+82,cy+4,'西',18),text(cx,cy+4,'对径皆错',18)])
        for v in range(64):
            x,y=pos(v); a.append(cell(v,x,y,w=23))
        return wrap('先天六十四卦圆图','上南下北 · 左半乾至复 · 右半姤至坤 · 半格布局',W,H,a)
    if mode=='generation':
        W,H=1800,590
        levels=m.generation()
        def pos(d,k): return (W*(k+.5)/(2**d),95+65*d)
        for d in range(6):
            for k in range(2**d):
                for j in (0,1): a.append(line(*pos(d,k),*pos(d+1,k*2+j),'#cbd5e1',.7))
        for d,level in enumerate(levels):
            for k,b in enumerate(level['states']):
                x,y=pos(d,k); a.append(f'<circle cx="{x}" cy="{y}" r="3" fill="#334155"/>'); a.append(text(x,y+15,b or '太极',7 if d==6 else 12))
        return wrap('加倍生成树','1 → 2 → 4 → 8 → 16 → 32 → 64 · 每次追加一爻',W,H,a)
    if mode=='pairs':
        W,H=1080,775
        for i,p in enumerate(m.pairs()):
            r,c=divmod(i,4);x=135+c*270;y=100+r*86
            a.extend([cell(p['first']['value'],x-50,y),cell(p['second']['value'],x+50,y),text(x,y+3,'综' if p['primary_relation']=='zong' else '错',13)])
        return wrap('文王卦序配对','28 对以综为主 · 4 对以错为主；部分综对同时是错对',W,H,a)
    if mode=='orbit':
        o=m.orbit(focus); vals=o['path_until_repeat']; W,H=max(600,len(vals)*150),250
        for i,v in enumerate(vals):
            x=(i+.5)*W/len(vals);a.append(cell(v,x,128));
            if i: a.append(text(x-W/len(vals)/2,130,'→',25))
        return wrap('互卦迭代：'+m.basic(focus)['name'],'终态重复显示 · 乾坤固定点 / 既济未济二周期',W,H,a)
    if mode=='hypercube':
        W,H=900,840; gray=[i^(i>>1) for i in range(8)]; ix={v:i for i,v in enumerate(gray)}
        def pos(v): return 80+ix[v&7]*105,110+ix[v>>3]*99
        for e in m.graph()['edges']:
            hot=focus in (e['a'],e['b']);a.append(line(*pos(e['a']),*pos(e['b']),'#b45309' if hot else '#cbd5e1',2.5 if hot else .65))
        for v in range(64):
            x,y=pos(v);a.append(f'<circle cx="{x}" cy="{y}" r="23" fill="{"#fef3c7" if v==focus else "white"}" stroke="#94a3b8"/>');a.append(cell(v,x,y-3,w=23))
        return wrap('六维超立方体 Q6：二维示意','64 顶点 / 192 边 · 高亮所选卦的六条邻边 · 非等距投影',W,H,a)
    if mode=='sequence':
        W,H=840,760
        for i,v in enumerate(m.KW):
            r,c=divmod(i,8); a.append(cell(v,53+c*104,107+r*85,f'{i+1} {m.basic(v)["name"]}'))
        return wrap('文王六十四卦序','传统序列表 · 横向逐行阅读 · 上经30 / 下经34',W,H,a)
    if mode=='messages':
        W,H=1120,430; rs=m.messages(); xs=[50+i*92 for i in range(12)]
        for i,r in enumerate(rs):
            x=xs[i]; y=290-25*r['yang_count'];a.append(line(x,290,x,y,'#b45309',5));a.append(text(x,y-12,r['yang_count'],14));a.append(cell(r['value'],x,325));a.append(text(x,381,r['branch']+' / '+str(r['traditional_month'])+'月',12))
        for i in range(11): a.append(line(xs[i],290-25*rs[i]['yang_count'],xs[i+1],290-25*rs[i+1]['yang_count'],'#b45309',1.6))
        return wrap('十二消息卦','复起子月 · 阳爻数 1→6→0 · 传统月份对应，不是公历换算',W,H,a)
    if mode=='palaces':
        W,H=1000,820
        for i,p in enumerate(m.PALACE_NAMES):
            y=126+i*83;a.append(text(38,y,p+'宫',15));
            for j,r in enumerate(m.PALACES[p]):
                x=115+j*115;a.append(cell(r['value'],x,y));a.append(text(x,y+43,f'世{r["shi"]} 应{r["ying"]}',10))
        for j,s in enumerate(m.STAGES): a.append(text(115+j*115,84,s,13))
        return wrap('京房八宫','每宫八卦 · 从本宫至归魂 · 世应相隔三位',W,H,a)
    raise ValueError('unknown visualization')
MODES=('generation','square','circle','pairs','orbit','hypercube','sequence','messages','palaces')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=MODES);p.add_argument('--focus',type=m.parse,default=34);p.add_argument('--output',type=Path,required=True); args=p.parse_args();args.output.write_text(render(args.mode,args.focus),encoding='utf-8');print(args.output)
