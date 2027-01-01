import sys, os, json
import numpy as np
from PIL import Image
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.environ['TMPDIR'] = '/workspace/.tmp/v5640-chrome'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5640 import sync_playwright, start_server, Session
ROOT='/workspace/work/jiu-3d-ghp-v5636'; OUT=ROOT+'/shots_v5_6_40/raw'; PORT=8981
def find_flat(im):
    a=np.asarray(im.convert('RGB'),dtype=np.float32)
    H,W=a.shape[:2]; cw,ch=64,40
    best=None
    for y in range(0,H-ch,ch):
        for x in range(0,W-cw,cw):
            c=a[y:y+ch,x:x+cw]
            if c.std()<9.0:
                m=c.mean(axis=(0,1))
                if m[0]-m[2]>8 and m[0]>150 and m[2]>120:   # pinkish flat
                    if best is None or c.std()<best[0]: best=(float(c.std()), x+cw//2, y+ch//2, [round(float(v),1) for v in m])
    return best
with sync_playwright() as p:
    httpd=start_server(PORT,ROOT); s=Session(p,port=PORT,viewport=(1280,720)); pg=s.pg
    try:
        s.boot('cherry40g')
        pg.evaluate("()=>window.__JIU3D__.switchMap('cherry_path')"); pg.wait_for_timeout(3200)
        pg.evaluate("()=>{ try{ window.__JIU3D__.v5639.teleportUV(0.48, 0.46); }catch(e){} return 1; }"); pg.wait_for_timeout(1500)
        pg.evaluate("()=>{ window.__JIU3D__.debugNoSpawn(false); window.__JIU3D__.setAuto(true); return 1; }")
        found=None
        for k in range(20):
            pg.wait_for_timeout(1200)
            pg.screenshot(path=OUT+'/c_dbg2.png', timeout=30000)
            b=find_flat(Image.open(OUT+'/c_dbg2.png'))
            if b and b[0]<9.0:
                found=(k,b); break
        print('FOUND', found)
        if found:
            px,py=found[1][1],found[1][2]
            r=pg.evaluate("""(pt)=>{ const A=window.__JIU3D__; const d=A._dbg335(); const T=window.THREE; const rc=new T.Raycaster(); const out=[];
              const [px,py]=pt; const ndc=new T.Vector2((px/1280)*2-1, -(py/720)*2+1); rc.setFromCamera(ndc, d.camera);
              const hits=rc.intersectObjects(d.scene.children, true).slice(0,6);
              for (const h of hits){ const o=h.object; const m=o.material||{}; out.push({dist:+h.distance.toFixed(2), type:o.type, name:o.name||'', geo:o.geometry?o.geometry.type:null, col:m.color?('#'+m.color.getHexString()):null, op:m.opacity!=null?+m.opacity.toFixed(2):null, map:!!m.map, sc:+o.scale.x.toFixed(2), ro:o.renderOrder, pos:[+o.position.x.toFixed(2),+o.position.y.toFixed(2),+o.position.z.toFixed(2)], vis:o.visible, parent:o.parent?o.parent.type:'', kids:o.children?o.children.length:0 }); }
              return out; }""", [px,py])
            print('HITS', json.dumps(r, ensure_ascii=False)[:2000])
            os.rename(OUT+'/c_dbg2.png', OUT+'/c_dbg2_hit.png')
    finally:
        s.close(); httpd.shutdown()
