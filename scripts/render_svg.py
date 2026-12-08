#!/usr/bin/env python3
"""Offline SVG visualization; uses system fallback fonts, embeds no fonts."""
import argparse
import math
import re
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
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Noto Sans CJK SC, Noto Sans CJK TC, Microsoft YaHei, PingFang SC, WenQuanYi Zen Hei, AR PL UKai CN, sans-serif"><title>{escape(title)}</title><rect width="100%" height="100%" fill="#fff"/>'+text(W/2,34,title,24,'#142438')+text(W/2,59,sub,13)+''.join(items)+'</svg>\n'
def _render(mode,focus=34):
    a=[]
    if mode=='square':
        W,H=760,780
        for v in range(64):
            r,c=m.square(v).values(); x=70+c*88;y=110+r*86
            a.append(f'<rect x="{x-42}" y="{y-29}" width="84" height="79" rx="5" fill="{["#f1f5f9","#e2e8f0","#e8eef0","#dbe7e8"][min(r,c,7-r,7-c)]}"/>'); a.append(cell(v,x,y))
        return wrap('先天六十四卦方图','下卦定行 · 上卦定列 · 坤左上 / 乾右下',W,H,a)
    if mode=='circle':
        W,H=1760,1760; cx,cy,R=880,900,760
        def pos(v):
            t=math.radians(m.circle(v)['angle_deg_ccw_from_right']); return cx+R*math.cos(t),cy-R*math.sin(t)
        for v in range(32): a.append(line(*pos(v),*pos(m.cuo(v)),'#e2e8f0',.8))
        a.extend([text(cx,cy-75,'南 ↑',18),text(cx,cy+82,'北 ↓',18),text(cx-82,cy+4,'东',18),text(cx+82,cy+4,'西',18),text(cx,cy+4,'对径皆错',18)])
        for v in range(64):
            x,y=pos(v); a.append(cell(v,x,y,w=32))
        return wrap('先天六十四卦圆图','上南下北 · 左半乾至复 · 右半姤至坤 · 半格布局',W,H,a)
    if mode=='generation':
        W,H=4200,650
        levels=m.generation()
        def pos(d,k): return (W*(k+.5)/(2**d),100+80*d)
        for d in range(6):
            for k in range(2**d):
                for j in (0,1): a.append(line(*pos(d,k),*pos(d+1,k*2+j),'#cbd5e1',.7))
        for d,level in enumerate(levels):
            for k,b in enumerate(level['states']):
                x,y=pos(d,k); a.append(f'<circle cx="{x}" cy="{y}" r="3" fill="#334155"/>'); a.append(text(x,y+15,b or '太极',13 if d==6 else 16))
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
        # Adjacency matrix (both orientations of 192 undirected edges) plus
        # separate star: no projected line can cross an unrelated vertex.
        m.check(focus)
        W,H=1540,1120; x0,y0,step=66,112,14
        edges=m.graph()['edges']; adjacent={}
        for e in edges:
            u,v,i=e['a'],e['b'],e['line']; adjacent[u,v]=adjacent[v,u]=i
        a.append(text(500,85,'Adjacency matrix / v:0..63',16))
        a.append(f'<rect x="{x0}" y="{y0}" width="896" height="896" fill="#f1f5f9" stroke="#94a3b8"/>')
        for v in range(64):
            a.append(text(x0+(v+.5)*step,y0-5,v,9)); a.append(text(x0-14,y0+(v+.72)*step,v,10))
            if v%8==0:
                a.append(line(x0+v*step,y0,x0+v*step,y0+896,'#cbd5e1',.8)); a.append(line(x0,y0+v*step,x0+896,y0+v*step,'#cbd5e1',.8))
        a.append(f'<rect x="{x0}" y="{y0+focus*step}" width="896" height="{step}" fill="#fef3c7"/>')
        a.append(f'<rect x="{x0+focus*step}" y="{y0}" width="{step}" height="896" fill="#fef3c7"/>')
        for (u,v),i in sorted(adjacent.items()):
            hot=focus in (u,v); color='#b45309' if hot else '#475569'
            a.append(f'<rect data-a="{u}" data-b="{v}" data-line="{i}" x="{x0+v*step+2}" y="{y0+u*step+2}" width="10" height="10" fill="{color}"><title>v:{u} - v:{v}; line {i}</title></rect>')
        a.append(text(500,1040,'384 cells = 192 undirected edges; orange = selected adjacency',16))
        cx,cy,R=1250,550,205
        a.append(text(cx,120,'Direct neighbors / one changed line',19))
        neighbors=[(i,m.change(focus,[i])) for i in range(1,7)]
        def pt(i):
            t=(i-1)*math.pi/3; return cx+R*math.sin(t),cy-R*math.cos(t)
        for i,v in neighbors:
            x,y=pt(i); dx,dy=(x-cx)/R,(y-cy)/R
            # Clip to conservative node bounding circles; star segments are disjoint outside center.
            x1,y1=cx+67*dx,cy+67*dy; x2,y2=x-67*dx,y-67*dy
            a.append(f'<line data-focus="{focus}" data-neighbor="{v}" data-changed-line="{i}" x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="#b45309" stroke-width="2.5"/>')
            a.append(text((x1+x2)/2,(y1+y2)/2-5,f'L{i}',14,'#92400e'))
        for v,x,y in [(focus,cx,cy)]+[(v,*pt(i)) for i,v in neighbors]:
            a.append(f'<g data-star-value="{v}"><circle cx="{x:.2f}" cy="{y:.2f}" r="63" fill="{"#fef3c7" if v==focus else "#fff"}" stroke="#64748b"/>')
            a.append(cell(v,x,y-9,w=38)); a.append(text(x,y+43,f'v:{v} / KW:{m.basic(v)["kw"]}',12)); a.append('</g>')
        a.append(text(cx,925,'L1 = bottom; L6 = top',15)); a.append(text(cx,952,'Only the six direct neighbors are shown.',14))
        return wrap('六维超立方体 Q6 / adjacency','64 vertices / 192 undirected edges; exact adjacency, not a geometric projection',W,H,a)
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
# ASCII-only alternative for environments without a CJK font. Numeric KW and
# v identifiers are canonical; Chinese text is not required to decode glyphs.
ASCII_LABELS = {
 '先天六十四卦方图':'Earlier Heaven square', '先天六十四卦圆图':'Earlier Heaven circle',
 '下卦定行 · 上卦定列 · 坤左上 / 乾右下':'Lower trigram = row; upper = column; Kun top left / Qian bottom right',
 '上南下北 · 左半乾至复 · 右半姤至坤 · 半格布局':'South top, north bottom; Qian to Fu left, Gou to Kun right; half-slot layout',
 '南 ↑':'South (up)', '北 ↓':'North (down)', '东':'East', '西':'West', '对径皆错':'Opposite = complement',
 '加倍生成树':'Binary generation tree', '1 → 2 → 4 → 8 → 16 → 32 → 64 · 每次追加一爻':'1 > 2 > 4 > 8 > 16 > 32 > 64; append one line per level', '太极':'Root',
 '文王卦序配对':'King Wen pairs', '28 对以综为主 · 4 对以错为主；部分综对同时是错对':'28 reversal-primary, 4 complement-primary; some satisfy both', '综':'R', '错':'C',
 '终态重复显示 · 乾坤固定点 / 既济未济二周期':'Terminal repeated; Qian/Kun fixed points; Jiji/Weiji 2-cycle',
 '六维超立方体 Q6 / adjacency':'Q6 exact adjacency', '文王六十四卦序':'King Wen sequence',
 '传统序列表 · 横向逐行阅读 · 上经30 / 下经34':'Read rows left to right; upper 30 / lower 34',
 '十二消息卦':'Twelve waxing/waning hexagrams', '复起子月 · 阳爻数 1→6→0 · 传统月份对应，不是公历换算':'Fu begins Zi; yang count 1>6>0; traditional months, not Gregorian dates',
 '京房八宫':'Eight palaces', '每宫八卦 · 从本宫至归魂 · 世应相隔三位':'Eight per palace; Shi and Ying differ by three positions',
 '→':'>',
}
ASCII_LABELS.update({name:f'KW:{i+1}' for i,name in enumerate(m.KW_NAMES)})
ASCII_LABELS.update({name+'宫':roman for name,roman in zip(m.PALACE_NAMES,['Qian','Zhen','Kan','Gen','Kun','Xun','Li','Dui'])})
ASCII_LABELS.update(dict(zip(m.STAGES,['Home','1','2','3','4','5','Wandering','Returning'])))
def ascii_label(s):
    # ASCII text is already valid and must be preserved verbatim.
    if s.isascii(): return s
    if s in ASCII_LABELS: return ASCII_LABELS[s]
    if s.startswith('互卦迭代：'): return 'Nuclear orbit: '+ASCII_LABELS[s.split('：',1)[1]]
    numbered=re.fullmatch(r'([1-9][0-9]?) (.+)',s)
    if numbered:
        number,name=numbered.groups(); k=int(number)
        if 1 <= k <= 64 and name == m.KW_NAMES[k-1]: return f'KW:{k}'
        raise ValueError('invalid King Wen number/name pair: '+s)
    if re.fullmatch(r'世\d 应\d',s): return 'S'+s[1]+' Y'+s[4]
    if re.fullmatch(r'[子丑寅卯辰巳午未申酉戌亥] / \d+月',s):
        return ['Zi','Chou','Yin','Mao','Chen','Si','Wu','Wei','Shen','You','Xu','Hai']['子丑寅卯辰巳午未申酉戌亥'.index(s[0])]+' / M'+s.split(' / ')[1][:-1]
    raise ValueError('missing ASCII label: '+s)
def render(mode,focus=34,ascii_only=False):
    result=_render(mode,focus)
    if not ascii_only: return result
    # Replace only visible text/title nodes; keep coordinates, paths and metadata intact.
    def convert(match):
        tag,attrs,content=match.groups()
        if tag=='title' and ' | ' in content: content=content.split(' | ',1)[1]
        else: content=ascii_label(content)
        return '<'+tag+attrs+'>'+content+'</'+tag+'>'
    return re.sub(r'<(text|title)([^>]*)>([^<]*)</\1>',convert,result)
MODES=('generation','square','circle','pairs','orbit','hypercube','sequence','messages','palaces')
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=MODES); p.add_argument('--focus',type=m.parse,default=34)
    p.add_argument('--output',type=Path,required=True); p.add_argument('--overwrite',action='store_true',help='explicitly allow replacing an existing file')
    p.add_argument('--ascii',action='store_true',help='use ASCII labels if Chinese fonts are unavailable')
    args=p.parse_args()
    result=render(args.mode,args.focus,args.ascii)
    try:
        with args.output.open('w' if args.overwrite else 'x',encoding='utf-8') as stream: stream.write(result)
    except OSError as e: p.exit(2,f'ERROR: {e} (use --overwrite only if replacement is intended)\n')
    print(args.output)
if __name__=='__main__': main()
