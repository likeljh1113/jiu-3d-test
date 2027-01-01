import sys, os, json, time
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.environ['TMPDIR'] = '/workspace/.tmp/v5640-chrome'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5640 import sync_playwright
URL='https://likeljh1113.github.io/jiu-3d-test/'
res={'checks':[]}
def ck(n,ok,d=None):
    res['checks'].append({'n':n,'ok':bool(ok),'d':d}); print(('PASS ' if ok else 'FAIL ')+n, '' if d is None else str(d)[:240], flush=True)
with sync_playwright() as p:
    b=p.chromium.launch(headless=True, args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-dev-shm-usage','--disable-gpu-watchdog','--no-sandbox'])
    pg=b.new_page(viewport={'width':1280,'height':720})
    errs=[]; bad=[]
    pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
    pg.on('console', lambda m: errs.append('C:'+m.text[:160]) if m.type=='error' and 'Failed to load resource' not in m.text else None)
    pg.on('response', lambda r: bad.append(f'{r.status} {r.url[-70:]}') if r.status>=400 else None)
    pg.goto(URL, wait_until='domcontentloaded', timeout=90000)
    pg.wait_for_function("window.__JIU3D__ && window.__JIU3D__.state && window.__JIU3D__.state.ready === true", timeout=120000)
    pg.wait_for_timeout(1200)
    st=pg.evaluate("()=>({title:document.title, badge:(document.querySelector('.hud-badge')||{}).textContent, scr:[...document.scripts].filter(s=>/5640|auto_ai/.test(s.src)).map(s=>s.src.split('/').pop()), api: typeof window.__JIU3D__.autoAi, story: typeof window.JIU3D_WINTER_STORY})")
    res['st']=st
    ck('L01_title_5640', 'v5.6.40' in st['title'] and 'v5.6.40' in (st['badge'] or ''), {'title':st['title'],'badge':st['badge']})
    ck('L02_modules_5640', any('winter_field_v5640' in s for s in st['scr']) and any('auto_ai_15' in s for s in st['scr']) and st['api']=='function' and st['story']=='object', st['scr'])
    pg.evaluate("()=>{ try{ window.__JIU3D__.setAuto(false); window.__JIU3D__.debugNoSpawn(true);}catch(e){} return 1 }")
    pg.evaluate("()=>window.__JIU3D__.switchMap('winter_field')"); pg.wait_for_timeout(4200)
    w=pg.evaluate("()=>{ const A=window.__JIU3D__; const st=A.state; const E=window.JIU_ENV_ALIVE; return {map:st.map, meta:st.maskLoadInfo||null, env:E?E.info():null, winter:(E&&E.winterInfo)?E.winterInfo():null, zones:(window.JIU_CONTINENT.maps.winter_field.zones||[]).length, portal:(window.JIU_CONTINENT.maps.winter_field.portals||[]).map(p=>p.id)} }")
    res['winter']=w
    ck('L03_live_winter_entered', w['map']=='winter_field' and w['meta'] and abs((w['meta'].get('walkFrac') or 0)-0.9567)<0.002, {'walkFrac': (w['meta'] or {}).get('walkFrac')})
    ck('L04_live_winter_env', bool(w['env']) and w['env'].get('cur')=='winter_field' and w['env'].get('ready') is True, {'cur': (w['env'] or {}).get('cur')})
    ck('L05_live_winter_zones_portal', w['zones']==5 and 'to_fairy_forest' in w['portal'], {'zones':w['zones'],'portal':w['portal']})
    ck('L06_live_snowgrid', bool(w['winter']) and w['winter'].get('snowReady') is True and w['winter'].get('grid')==[512,288], (w['winter'] or {}).get('grid'))
    pg.evaluate("()=>window.__JIU3D__.switchMap('cherry_path')"); pg.wait_for_timeout(4200)
    c=pg.evaluate("()=>{ const A=window.__JIU3D__; const st=A.state; const E=window.JIU_ENV_ALIVE; return {map:st.map, env:E?E.info():null, bgW:st.island.bg? st.island.bg.bgW: null}; }")
    ck('L07_live_cherry_env', c['map']=='cherry_path' and c['env'] and c['env'].get('cur')=='cherry_path' and c['env'].get('ready') is True, {'cur':(c['env'] or {}).get('cur'),'bgW':c['bgW']})
    pg.evaluate("()=>window.__JIU3D__.switchMap('spider_b1')"); pg.wait_for_timeout(3200)
    sd=pg.evaluate("()=>({map: window.__JIU3D__.state.map, span: window.JIU_CONTINENT.maps.spider_b1 ? window.JIU_CONTINENT.maps.spider_b1.SPAN : (window.JIU_SPIDER.maps.spider_b1.SPAN), bgW: window.__JIU3D__.state.island.bg.bgW})")
    ck('L08_live_spider_scale', sd['span']==13.5 and sd['map']=='spider_b1', sd)
    pg.evaluate("()=>window.__JIU3D__.switchMap('gear_f4')"); pg.wait_for_timeout(3200)
    g=pg.evaluate("()=>({map: window.__JIU3D__.state.map, meta: window.__JIU3D__.state.maskLoadInfo||null})")
    ck('L09_live_gear_f4', g['map']=='gear_f4' and g['meta'] and g['meta'].get('meta') is True, (g['meta'] or {}).get('walkFrac'))
    pg.evaluate("()=>{ const b=document.getElementById('btnRumor'); if(b) b.click(); return 1 }"); pg.wait_for_timeout(1500)
    rw=pg.evaluate("()=>{ const d=document.getElementById('rumorWheel'); return {nodes:d?d.querySelectorAll('#rwRing .jw-node').length:0, hint:(document.getElementById('rwHint')||{}).textContent} }")
    ck('L10_live_rumor_filter', rw['nodes']>0 and '맞춤' in (rw['hint'] or ''), rw)
    res['errs']=errs[:10]; res['bad']=bad[:10]
    ck('L11_live_console_0', len(errs)==0, errs[:3]); ck('L12_live_404_0', len(bad)==0, bad[:3])
    b.close()
print('LIVE', sum(1 for c in res['checks'] if c['ok']), '/', len(res['checks']))
json.dump(res, open(os.path.dirname(os.path.abspath(__file__))+'/live_v5640_report.json','w'), ensure_ascii=False, indent=1)
