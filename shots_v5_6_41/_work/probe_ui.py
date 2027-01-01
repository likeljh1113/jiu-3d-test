import sys, os, json
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.environ['TMPDIR'] = '/workspace/.tmp/v5641-chrome'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5641 import sync_playwright, start_server, Session
ROOT='/workspace/work/jiu-3d-ghp-v5636'; OUT=ROOT+'/shots_v5_6_41/raw'; PORT=8998
os.makedirs(OUT, exist_ok=True)
MEASURE = r"""
()=>{
  function R(e){ if(!e) return null; const r=e.getBoundingClientRect(); return {x:Math.round(r.left),y:Math.round(r.top),w:Math.round(r.width),h:Math.round(r.height),r:Math.round(r.right),b:Math.round(r.bottom)}; }
  function vis(e){ if(!e) return false; const cs=getComputedStyle(e); const r=e.getBoundingClientRect(); return cs.display!=='none' && cs.visibility!=='hidden' && +cs.opacity>0.05 && r.width>0 && r.height>0; }
  function rotOf(e){ if(!e) return null; const t=getComputedStyle(e).transform; if(!t||t==='none') return 0; const m=t.match(/matrix\(([^)]+)\)/); if(m){ const p=m[1].split(',').map(Number); return +(Math.atan2(p[1],p[0])*180/Math.PI).toFixed(2); } return t; }
  function overlap(a,b){ if(!a||!b) return null; const w=Math.min(a.r,b.r)-Math.max(a.x,b.x), h=Math.min(a.b,b.b)-Math.max(a.y,b.y); return (w>0&&h>0)? Math.round(Math.min(w,h)) : 0; }
  const out={};
  out.vw=innerWidth; out.vh=innerHeight;
  const ids=['btnPot','btnAuto','btnRumor','btnAgit'];
  out.dock={};
  ids.forEach(id=>{ const e=document.getElementById(id); const r=R(e); out.dock[id]={rect:r, visible:vis(e), label:((e&&(e.querySelector('.sr-only')||{}).textContent)||'').trim(), aria:e&&e.getAttribute('aria-label')}; });
  const ri=document.querySelector('#btnRumor .rumor-orb-ic'); out.dock.rumorIcon={ rect:R(ri), rot:rotOf(ri), svg:R(ri&&ri.querySelector('svg')), bg:ri?getComputedStyle(ri).backgroundImage.slice(0,60):null, border:ri?getComputedStyle(ri).borderTopWidth+' '+getComputedStyle(ri).borderTopColor:null };
  const pi=document.querySelector('#btnPot .mo-ic'); out.dock.potIcon={ rect:R(pi) };
  const ai=document.querySelector('#btnAgit .agit-orb-ic'); out.dock.agitIcon={ rect:R(ai) };
  ['rumorWheel','potionWheel','gearWheel'].forEach(id=>{
    const w=document.getElementById(id); if(!w) return;
    const rw={open:!w.hidden};
    const card=w.querySelector('.jw-card, #gwDetail, #gwDetailCard, .gw-detail'); const head=w.querySelector('.jw-head, .gw-head'); const hint=w.querySelector('.jw-hint');
    rw.card=R(card); rw.head=R(head); rw.hint=R(hint); rw.hintText=hint?hint.textContent.trim():null;
    const wrap=w.querySelector('.jw-ringwrap, #gwRing, .gw-ring');
    rw.ringWrap=R(wrap); rw.wrapClass=wrap?wrap.className:null;
    const nodes=Array.from(w.querySelectorAll('.jw-node')); rw.nodes=nodes.map(n=>({i:n.dataset.i, cls:n.className, rect:R(n), rot:rotOf(n), innerRot:rotOf(n.querySelector('.jw-ni, .pw-ic')), icon:R(n.querySelector('svg, .lol-ic')), badge:n.querySelector('.pw-x')?{rect:R(n.querySelector('.pw-x')), rot:rotOf(n.querySelector('.pw-x')), text:n.querySelector('.pw-x').textContent}:null}));
    if(nodes.length){ rw.cardOverlapNodes=Math.max(...nodes.map(n=>overlap(rw.card,R(n))||0)); rw.hintOverlapNodes=hint?Math.max(...nodes.map(n=>overlap(rw.hint,R(n))||0)):0; rw.badgeRots=nodes.filter(n=>n.badge).map(n=>n.badge.rot); rw.badgeOverlapIcon=Math.max(...nodes.filter(n=>n.badge).map(n=>{ const b=n.badge.rect,r=n.icon; if(!b||!r) return 0; const ix=Math.max(r.x,b.x), iy=Math.max(r.y,b.y), ax=Math.min(r.r,b.r), ay=Math.min(r.b,b.b); return (ax>ix&&ay>iy)?Math.min(ax-ix,ay-iy):0; })); }
    rw.ringOverlapCard=overlap(rw.ringWrap,rw.card)||0; rw.hintOverlapCard=overlap(rw.hint,rw.card)||0;
    out[id]=rw;
  });
  const gwslots=Array.from(document.querySelectorAll('#gearWheel .gw-slot')); out.gearSlots=gwslots.slice(0,2).map(s=>({rect:R(s), icon:R(s.querySelector('.ic'))}));
  return out;
}
"""
res={}
with sync_playwright() as p:
    for (w,h) in [(1280,720),(1104,864),(960,750)]:
        PORT2=9010+ (w+h)%7
        httpd=start_server(PORT2,ROOT); s=Session(p,port=PORT2,viewport=(w,h)); pg=s.pg
        key=f'{w}x{h}'; res[key]={}
        try:
            s.boot('ui41_'+key)
            pg.evaluate("()=>{ try{ const t=document.getElementById('toast'); if(t) t.style.opacity='0'; }catch(e){} return 1; }")
            res[key]['dock']=pg.evaluate("()=>{ const ids=['btnPot','btnAuto','btnRumor','btnAgit']; return ids.map(id=>{ const e=document.getElementById(id); const r=e.getBoundingClientRect(); const cs=getComputedStyle(e); return {id, x:Math.round(r.left), y:Math.round(r.top), w:Math.round(r.width), h:Math.round(r.height), visible: cs.display!=='none'&&cs.visibility!=='hidden'&&+cs.opacity>0.05&&r.width>0, label:((e.querySelector('.sr-only')||{}).textContent||'').trim() }; }); }")
            # rumor wheel
            pg.click('#btnRumor'); pg.wait_for_timeout(1200)
            res[key]['rumor']=pg.evaluate(MEASURE)
            pg.screenshot(path=f'{OUT}/ui_{key}_rumor.png', timeout=30000)
            pg.evaluate("()=>{ const b=document.querySelector('#rumorWheel [data-rw=\"close\"]'); if(b) b.click(); return 1; }"); pg.wait_for_timeout(300)
            # potion wheel
            pg.click('#btnPot', button='right'); pg.wait_for_timeout(900)
            res[key]['potion']=pg.evaluate(MEASURE)
            pg.screenshot(path=f'{OUT}/ui_{key}_potion.png', timeout=30000)
            pg.evaluate("()=>{ const b=document.querySelector('#potionWheel [data-pw=\"close\"]:not(.jw-shade)'); if(b) b.click(); return 1; }"); pg.wait_for_timeout(300)
            # gear wheel
            pg.evaluate("()=>{ try{ window.__JIU3D__.debugOpenWheel(); }catch(e){} return 1; }"); pg.wait_for_timeout(900)
            res[key]['gear']=pg.evaluate(MEASURE)
            pg.screenshot(path=f'{OUT}/ui_{key}_gear.png', timeout=30000)
            res[key]['errs']=s.errs[:8]; res[key]['bad']=s.bad[:8]
        finally:
            s.close(); httpd.shutdown(); httpd.server_close()
json.dump(res, open(os.path.dirname(os.path.abspath(__file__))+'/probe_ui.json','w'), ensure_ascii=False, indent=1)
for k in res:
    print('=====',k, 'errs',res[k].get('errs'), 'bad',res[k].get('bad'))
    print(' dock:', json.dumps(res[k]['dock'], ensure_ascii=False))
    for wkey in ['rumor','potion','gear']:
        m=res[k].get(wkey) or {}
        print(' ',wkey,'card',m.get('card'),'ringwrap',m.get('ringWrap'),'hint',m.get('hint'),'hintText',(m.get('hintText') or '')[:30])
        print('    nodes', len(m.get('nodes') or []), 'cardOvNodes', m.get('cardOverlapNodes'), 'hintOvNodes', m.get('hintOverlapNodes'), 'badgeRots', m.get('badgeRots'), 'badgeOvIcon', m.get('badgeOverlapIcon'), 'ringOvCard', m.get('ringOverlapCard'), 'hintOvCard', m.get('hintOverlapCard'))
        if m.get('nodes'): print('    n0', json.dumps(m['nodes'][0], ensure_ascii=False)[:300])
