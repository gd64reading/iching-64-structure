#!/usr/bin/env python3
"""Seven chapter data/event timeline, not a video renderer."""
import json
import sys
import iching as m

def chapter(name,events,interval):
    return {'chapter':name,'duration_ms':len(events)*interval,'events':[dict(e,at_ms=i*interval) for i,e in enumerate(events)]}
def plan():
    return {'schema_version':'1','skill_version':m.VERSION,'time_unit':'ms','timing_note':'relative to chapter start; chosen illustrative intervals, not upstream film timing','chapters':[
        chapter('生成',[{'depth':x['depth'],'states':x['states']} for x in m.generation()],700),
        chapter('方圆',[{'value':v,'square':m.square(v),'circle':m.circle(v)} for v in range(63,-1,-1)],100),
        chapter('错综',[{'first':p['first']['value'],'second':p['second']['value'],'relation':p['primary_relation']} for p in m.pairs()],230),
        chapter('互变',[{'kind':'nuclear','value':v} for v in m.orbit(m.parse('屯'))['path_until_repeat']]+[{'kind':'single_line','value':m.change(0,range(1,i+1))} for i in range(7)],550),
        chapter('序卦',[{'kw':i+1,'value':v} for i,v in enumerate(m.KW)],140),
        chapter('消息',[{'value':r['value'],'branch':r['branch'],'yang_count':r['yang_count']} for r in m.messages()],450),
        chapter('八宫',[{'value':r['value'],'palace':p,'stage':r['stage']} for p in m.PALACE_NAMES for r in m.PALACES[p]],140)]}
if __name__=='__main__':
    if hasattr(sys.stdout,'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
    print(json.dumps(plan(),ensure_ascii=False,indent=2))
