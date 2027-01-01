import sys, os, json
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.environ['TMPDIR'] = '/workspace/.tmp/v5641-chrome'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5641 import sync_playwright, start_server, Session
ROOT='/workspace/work/jiu-3d-ghp-v5636'; OUT=ROOT+'/shots_v5_6_41/raw'; PORT=9023
os.makedirs(OUT, exist_ok=True)
HIDE = "()=>{ try { const t=document.getElementById('toast'); if(t) t.style.opacity='0'; const a=document.getElementById('autoToast'); if(a) a.classList.remove('show'); } catch(e){} return 1; }"
res={}
with sync_playwright() as p:
    httpd=start_server(PORT,ROOT); s=Session(p,port=PORT,viewport=(1104,864)); pg=s.pg
    try:
        s.boot('feat41')
        pg.evaluate(HIDE); pg.wait_for_timeout(200)
        pg.screenshot(path=OUT+'/f0_dock_1104.png', timeout=30000)
        # 1) karina leader + summons
        res['leader']=pg.evaluate("()=>{ try { return window.__JIU3D__.v5626.setLeaderKey('karina'); } catch(e) { return String(e); } }")
        pg.wait_for_timeout(2500)
        res['summon']=pg.evaluate("()=>window.__JIU3D__.v5641.summon()")
        res['leaderInfo']=pg.evaluate("()=>{ try { return window.__JIU3D__.leader(); } catch(e){ return String(e); } }")
        pg.evaluate(HIDE); pg.wait_for_timeout(150)
        pg.screenshot(path=OUT+'/f1_summon.png', timeout=30000)
        pg.wait_for_timeout(1500)
        res['summon2']=pg.evaluate("()=>window.__JIU3D__.v5641.summon()")
        # 2) gear wheel buttons
        res['give']=pg.evaluate("()=>window.__JIU3D__.v5641.giveGear('rare','weapon')")
        res['give2']=pg.evaluate("()=>window.__JIU3D__.v5641.giveGear('epic','armor')")
        res['equip']=pg.evaluate("(id)=>window.__JIU3D__.v5641.equip(id,'karina')", res['give']['id'])
        res['equip2']=pg.evaluate("(id)=>window.__JIU3D__.v5641.equip(id,'karina')", res['give2']['id'])
        pg.evaluate("()=>{ try{ window.__JIU3D__.debugOpenWheel(); }catch(e){} return 1; }")
        pg.wait_for_timeout(700)
        res['gear0']=pg.evaluate("()=>window.__JIU3D__.v5641.gearUI()")
        # click first slot
        pg.evaluate("()=>{ const sl=document.querySelector('#gearWheel .gw-slot:not(.empty)'); if(sl) sl.click(); return 1; }")
        pg.wait_for_timeout(500)
        res['gear1']=pg.evaluate("()=>window.__JIU3D__.v5641.gearUI()")
        pg.evaluate(HIDE); pg.wait_for_timeout(120)
        pg.screenshot(path=OUT+'/f2_gear_detail.png', timeout=30000)
        # swap picker
        pg.evaluate("()=>{ const b=document.querySelector('#gearWheel .gw-swap'); if(b) b.click(); return 1; }")
        pg.wait_for_timeout(500)
        res['gear2']=pg.evaluate("()=>window.__JIU3D__.v5641.gearUI()")
        pg.screenshot(path=OUT+'/f3_gear_swap.png', timeout=30000)
        pg.evaluate("()=>{ const b=document.querySelector('#v5641Swap [data-gw=\"swap-close\"]'); if(b) b.click(); return 1; }")
        pg.wait_for_timeout(300)
        # unequip click
        pg.evaluate("()=>{ const b=document.querySelector('#gwDetail [data-gw=\"unequip\"]'); if(b) b.click(); return 1; }")
        pg.wait_for_timeout(500)
        res['gear3']=pg.evaluate("()=>({ ui: window.__JIU3D__.v5641.gearUI(), last: window.__JIU3D__.state.lastV5641Unequip||null })")
        res['summonAfter']=pg.evaluate("()=>window.__JIU3D__.v5641.summon()")
        res['cast']={}
        res['cast']['blizzard']=pg.evaluate("()=>window.__JIU3D__.v5641.castSkill('karina','blizzard')")
        pg.wait_for_timeout(300)
        res['knightId']=pg.evaluate("()=>{ try { return (window.__JIU3D__.v5641.jobs().classes||{}) && Object.keys(window.__JIU3D__.v5641.jobs().classes)[0]; } catch(e){ return null; } }")
        res['cast']['cleave']=pg.evaluate("(id)=>window.__JIU3D__.v5641.castSkill(id,'cleave')", res['knightId'])
        pg.wait_for_timeout(300)
        res['cast']['crush']=pg.evaluate("(id)=>window.__JIU3D__.v5641.castSkill(id,'armor_crush')", res['knightId'])
        pg.wait_for_timeout(300)
        res['cast']['dash']=pg.evaluate("(id)=>window.__JIU3D__.v5641.castSkill(id,'dash_slash')", res['knightId'])
        pg.wait_for_timeout(200)
        pg.evaluate("()=>{ try{ window.__JIU3D__.debugCloseAll(); }catch(e){} return 1; }")
        pg.wait_for_timeout(400)
        # 3) AUTO 4-way swipe (touch style pointer events)
        res['auto']={}
        auto_box = pg.evaluate("()=>{ const r=document.getElementById('btnAuto').getBoundingClientRect(); return {x:r.left+r.width/2, y:r.top+r.height/2, w:r.width, h:r.height}; }")
        res['auto_box']=auto_box
        def swipe(dx, dy):
            arg=dict(auto_box); arg['dx']=dx; arg['dy']=dy
            pg.evaluate("(p)=>{ const el=document.getElementById('btnAuto'); const pe=(t,x,y)=>el.dispatchEvent(new PointerEvent(t,{bubbles:true,cancelable:true,clientX:x,clientY:y,pointerId:7,pointerType:'touch',isPrimary:true,button:0})); pe('pointerdown', p.x, p.y); pe('pointermove', p.x+p.dx*0.5, p.y+p.dy*0.5); pe('pointermove', p.x+p.dx, p.y+p.dy); window.__v5641guide=(document.getElementById('v5641AutoGuide')||{}).className||null; pe('pointerup', p.x+p.dx, p.y+p.dy); return 1; }", arg)
            pg.wait_for_timeout(600)
            return pg.evaluate("()=>window.__JIU3D__.v5641.autoSwipe()")
        # set auto to leader first
        pg.evaluate("()=>{ window.__JIU3D__.v5641.runAutoDir('left'); return 1; }"); pg.wait_for_timeout(400)
        res['auto']['start']=pg.evaluate("()=>window.__JIU3D__.v5641.autoSwipe()")
        res['auto']['right']=swipe(70,0)
        res['auto']['left']=swipe(-70,0)
        res['auto']['up']=swipe(0,-70)
        pg.wait_for_timeout(400); res['auto']['afterUp']=pg.evaluate("()=>window.__JIU3D__.v5641.autoSwipe()")
        res['auto']['left2']=swipe(-70,0)
        pg.wait_for_timeout(300); res['auto']['stateAfterLeft2']=pg.evaluate("()=>({map: window.__JIU3D__.state.map, auto: window.__JIU3D__.v5641.autoSwipe()})")
        res['auto']['down']=swipe(0,70)
        pg.wait_for_timeout(1500)
        res['auto']['afterDown']=pg.evaluate("()=>({map: window.__JIU3D__.state.map, st: window.__JIU3D__.v5641.autoSwipe(), last: window.__JIU3D__.state.lastAutoSwipe, ret: window.__JIU3D__.state._lastTownReturn||null})")
        res['errs']=s.errs[:10]; res['bad']=s.bad[:10]
    finally:
        s.close(); httpd.shutdown(); httpd.server_close()
print(json.dumps(res, ensure_ascii=False)[:4000])
json.dump(res, open(os.path.dirname(os.path.abspath(__file__))+'/probe_feat.json','w'), ensure_ascii=False, indent=1)
