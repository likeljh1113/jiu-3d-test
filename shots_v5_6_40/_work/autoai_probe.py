import sys, os, json
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.environ['TMPDIR'] = '/workspace/.tmp/v5640-chrome'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5640 import sync_playwright, start_server, Session
ROOT='/workspace/work/jiu-3d-ghp-v5636'; OUT=ROOT+'/shots_v5_6_40/raw'; PORT=8991
res={}; checks=[]
def ck(n,ok,d=None): checks.append((n,bool(ok),d)); print(('PASS ' if ok else 'FAIL ')+n, '' if d is None else str(d)[:260], flush=True)
with sync_playwright() as p:
    httpd=start_server(PORT,ROOT); s=Session(p,port=PORT,viewport=(1280,720)); pg=s.pg
    try:
        s.boot('autoai40')
        pg.evaluate("()=>window.__JIU3D__.switchMap('catacomb')")
        pg.wait_for_timeout(3200)
        a0=pg.evaluate("()=>window.__JIU3D__.autoAi()")
        res['a0']=a0
        ck('AI01_attached', bool(a0) and a0.get('attached') and a0.get('mapKey'), {'mapKey':a0.get('mapKey') if a0 else None,'mapVer':a0.get('mapVer') if a0 else None,'attach': ((a0 or {}).get('attach') or {}).get('res')})
        # AUTO ON
        pg.evaluate("()=>{ window.__JIU3D__.debugNoSpawn(false); window.__JIU3D__.setAuto(true); return 1; }")
        pg.wait_for_timeout(6000)
        a1=pg.evaluate("()=>window.__JIU3D__.autoAi()")
        res['a1']=a1
        ck('AI02_step_runs_auto_on', bool(a1['last']) and a1['last'].get('autoOn') and a1['last'].get('units',0) > 0 and not a1['last'].get('idle'), {'last':a1['last']})
        ck('AI03_mode_focus_default', a1.get('mode')=='focus', a1.get('mode'))
        # free mode: set CMD mode? use toggle API: A.toggleAuto cycles leader->free->off: call toggleAuto twice → free
        pg.evaluate("()=>{ window.__JIU3D__.toggleAuto(); return 1; }"); pg.wait_for_timeout(500)
        a2=pg.evaluate("()=>({ai: window.__JIU3D__.autoAi(), cmd: window.__JIU3D__.cmd()})")
        res['a2']=a2
        ck('AI04_mode_free_when_cmd_free', (a2['ai'].get('mode')=='free') == (a2['cmd'].get('autoMode')=='free'), {'aiMode':a2['ai'].get('mode'),'cmdMode':a2['cmd'].get('autoMode')})
        pg.wait_for_timeout(1500)
        a3=pg.evaluate("()=>window.__JIU3D__.autoAi()")
        ck('AI05_step_in_free', bool(a3['last']) and a3['last'].get('mode')=='free' and a3['last'].get('autoOn'), (a3['last'] or {}).get('mode'))
        # OFF dormancy: toggle until off
        for i in range(3):
            st=pg.evaluate("()=>({auto: !!window.__JIU3D__.state&&window.JIU3D?null:null, cmd: window.__JIU3D__.cmd()})")
            if st['cmd'].get('autoMode')=='off': break
            pg.evaluate("()=>{ window.__JIU3D__.toggleAuto(); return 1; }"); pg.wait_for_timeout(400)
        pg.wait_for_timeout(1200)
        a4=pg.evaluate("()=>window.__JIU3D__.autoAi()")
        res['a4']=a4
        ck('AI06_off_dormant', bool(a4['last']) and a4['last'].get('autoOn')==False and a4['last'].get('idle')==True, {'last':a4['last']})
        # heatmap storage present? (모듈이 부팅 시 heat 로드; 저장은 끼임 누적 시)
        hs=pg.evaluate("()=>({key: localStorage.getItem('jiu_auto_ai_heat_v1')? JSON.parse(localStorage.getItem('jiu_auto_ai_heat_v1')).ver : null, raw: (localStorage.getItem('jiu_auto_ai_heat_v1')||'').length})")
        res['heat']=hs
        ck('AI07_heatmap_storage_key', hs['raw']==0 or hs['key'] is not None, hs)
        res['errs']=s.errs[:10]; res['bad']=s.bad[:10]
        ck('AI08_console_0', len(s.errs)==0, s.errs[:3]); ck('AI09_404_0', len(s.bad)==0, s.bad[:3])
        pg.screenshot(path=OUT+'/autoai_shot.png', timeout=30000)
    finally:
        s.close(); httpd.shutdown()
print(json.dumps(res, ensure_ascii=False)[:1800])
json.dump(res, open(os.path.dirname(os.path.abspath(__file__))+'/autoai_probe.json','w'), ensure_ascii=False, indent=1)
