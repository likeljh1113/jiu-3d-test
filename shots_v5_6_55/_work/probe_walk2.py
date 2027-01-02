import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import start_server, Session
from playwright.sync_api import sync_playwright
ROOT='/workspace/work/jiu-3d-ghp-v5636'
s=open(ROOT+'/index.html',encoding='utf-8').read()
j=s.find("I.zones = [{")
k=s.find("];\n", j)
zones=json.loads(s[j+len("I.zones = "):k+1])
pts=[]
for z in zones:
    for i,a in enumerate(z['anchors']): pts.append([z['id'],'anchor'+str(i),a[0],a[1]])
    for i,c in enumerate(z['camps']): pts.append([z['id'],'camp'+str(i),c['u'],c['v']])
    pts.append([z['id'],'spawn',z['spawn'][0],z['spawn'][1]])
for nm,u,v in [('bess',0.1116,0.3902),('tom',0.0707,0.5159),('bob',0.119,0.6614),('plaza',0.173,0.4914),('boss',0.50,0.29),('portalE',0.985,0.4993),('stairs',0.6302,0.1045),('arrive0.97',0.97,0.4993)]:
    pts.append(['_', nm, u, v])
srv = start_server(8998)
with sync_playwright() as pw:
    se = Session(pw, 8998, (1280, 720), 1)
    se.boot('v5655walk')
    ev = se.ev; pg = se.pg
    pg.wait_for_timeout(1000)
    r = ev("(pts)=>pts.map(p=>{const w=window.__JIU3D__.v5652.walkOkUV('island', p[2], p[3]); return [p[0],p[1],p[2],p[3],w];})", pts)
    bad=[x for x in r if x[4] is not True]
    print('TOTAL', len(r), 'BAD', len(bad))
    for b in bad: print(' BAD', b)
    # find alternatives for ne_ruins
    cand = ev("""(pts)=>pts.filter(p=>window.__JIU3D__.v5652.walkOkUV('island',p[0],p[1])===true)""", [[round(0.70+0.005*i,3), round(0.22+0.005*jj,3)] for i in range(24) for jj in range(24)])
    print('NE good count', len(cand), cand[:40])
    se.close()
srv.shutdown()
