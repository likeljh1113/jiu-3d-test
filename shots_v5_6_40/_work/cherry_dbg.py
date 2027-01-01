import sys, os, json
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.environ['TMPDIR'] = '/workspace/.tmp/v5640-chrome'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5640 import sync_playwright, start_server, Session
ROOT='/workspace/work/jiu-3d-ghp-v5636'; OUT=ROOT+'/shots_v5_6_40/raw'; PORT=8979
with sync_playwright() as p:
    httpd=start_server(PORT,ROOT); s=Session(p,port=PORT,viewport=(1280,720)); pg=s.pg
    try:
        s.boot('cherry40f')
        pg.evaluate("()=>window.__JIU3D__.switchMap('cherry_path')"); pg.wait_for_timeout(3200)
        pg.evaluate("()=>{ try{ window.__JIU3D__.v5639.teleportUV(0.48, 0.46); }catch(e){} return 1; }"); pg.wait_for_timeout(1500)
        pg.evaluate("()=>{ window.__JIU3D__.debugNoSpawn(false); window.__JIU3D__.setAuto(true); return 1; }")
        hitinfo=None
        for k in range(16):
            pg.wait_for_timeout(1600)
            pg.screenshot(path=OUT+'/c_dbg.png', timeout=30000)
            # probe a grid of screen points for hits on large transparent planes near top area
            r = pg.evaluate("""()=>{ const A=window.__JIU3D__; const d=A._dbg335(); const T=window.THREE; if(!d||!T) return 'nodbg'; const rc=new T.Raycaster(); const out=[];
              const pts=[[690,90],[700,120],[680,60],[950,300],[110,60],[660,40]];
              for (const [px,py] of pts){ const ndc=new T.Vector2((px/1280)*2-1, -(py/720)*2+1); rc.setFromCamera(ndc, d.camera); const hits=rc.intersectObjects(d.scene.children, true).slice(0,4);
                for (const h of hits){ const o=h.object; const m=o.material||{}; out.push({px,py, dist:+h.distance.toFixed(2), type:o.type, name:o.name||'', geo:o.geometry?o.geometry.type:null, col:m.color?('#'+m.color.getHexString()):null, op:m.opacity!=null?+m.opacity.toFixed(2):null, map:!!m.map, sc:+o.scale.x.toFixed(2), ro:o.renderOrder, pos:[+o.position.x.toFixed(2),+o.position.y.toFixed(2),+o.position.z.toFixed(2)], vis:o.visible, parentType:o.parent?o.parent.type:'' }); }
              }
              return out; }""")
            if isinstance(r, list) and r:
                # store interesting (transparent or big)
                cand=[x for x in r if (x.get('op') is not None and x['op']<0.98) or x.get('map')]
                if cand: hitinfo={'k':k,'hits':r[:12]}; print('HIT k',k, json.dumps(r[:10], ensure_ascii=False)[:1500], flush=True); break
        print('done', json.dumps(hitinfo, ensure_ascii=False)[:300])
    finally:
        s.close(); httpd.shutdown()
