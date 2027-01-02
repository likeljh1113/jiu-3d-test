import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness5651 import start_server, Session, ROOT
from playwright.sync_api import sync_playwright
out = {}
srv = start_server(8998)
with sync_playwright() as pw:
    s = Session(pw, port=8998, viewport=(960, 540), dsf=1)
    try:
        s.boot('func3'); ev = s.ev
        s.pg.wait_for_timeout(1200)
        # ── A) GCD 1.0초 + 등급 우선순위 ──
        out['gcd'] = ev("""(()=>{const A=window.__JIU3D__; const o={grants:[],learns:[]};
          A.v5651.freeze(true); A.debugNoSpawn(false);
          A.v5647.leader.applySea({});
          const sea=A.v5646.info().seaCid;
          for (const bk of ['book_fireball','book_s_new_chain_lightning','book_meteor','book_s_sea_grace_ray']) { o.grants.push([bk, A.v5646.grantBook(bk,1)]); o.learns.push([bk, A.v5646.learn(sea, bk)]); }
          o.cfg=A.v5644.skillCfgOf(sea); o.slots=A.v5646.info().seaSlots;
          A.v5644.tpUV(0.5,0.60); A.v5651.sim(30,0.05); A.debugFillSpawns(); A.v5651.sim(60,0.05);
          A.setAuto(false);
          const e=1; // ensure enemy exists
          o.enemies=A.v5651.state().enemies;
          // 1) 첫 캐스트: 생존기(은혜의 빛줄기) GCD 무시 즉시
          const p1=A.v5651.probeCast(sea,{clearGcd:true}); o.c1=p1;
          // 2) 즉시 재시도: GCD 무시 스킬 없으면 스킬 0 (평타만)
          const g1=A.state.lastGcdCast;
          const p2=A.v5651.probeCast(sea); o.c2={castSkill:p2.castSkill, skillId:p2.skillId, skillName:p2.skillName, swung:p2.swung, gcdUntil:p2.gcdUntil, gameT:p2.gameT};
          // 3) 0.5초 뒤: 아직 GCD → 스킬 0
          A.v5651.sim(10,0.05); const p3=A.v5651.probeCast(sea); o.c3={castSkill:p3.castSkill, skillId:p3.skillId, skillName:p3.skillName, gcdUntil:p3.gcdUntil, gameT:p3.gameT};
          // 4) 1.05초 뒤: GCD 해제 → 최고 등급(전설) 발동
          A.v5651.sim(11,0.05); const p4=A.v5651.probeCast(sea); o.c4={castSkill:p4.castSkill, skillId:p4.skillId, skillName:p4.skillName, gcdUntil:p4.gcdUntil, gameT:p4.gameT};
          // 5) 즉시 재시도 → GCD 걸려 스킬 0
          const p5=A.v5651.probeCast(sea); o.c5={castSkill:p5.castSkill, skillId:p5.skillId, skillName:p5.skillName};
          // 6) 1.05초 뒤 → 다음 등급
          A.v5651.sim(21,0.05); const p6=A.v5651.probeCast(sea); o.c6={castSkill:p6.castSkill, skillId:p6.skillId, skillName:p6.skillName, gcdUntil:p6.gcdUntil, gameT:p6.gameT};
          o.log=(A.state.v5651CastLog||[]).map(c=>({t:c.at, id:c.skillId, nm:c.skillName, rank:c.rank, surv:c.surv, ign:c.ignoredGcd, until:c.gcdUntil}));
          o.last=A.state.lastGcdCast||null;
          return o;})()""")
        # ── B) 5속성 3D 정령 ──
        out['elem'] = ev("""(async()=>{const A=window.__JIU3D__; const o={sp:[]};
          A.setAuto(false);
          const sea=A.v5646.info().seaCid;
          o.learnSpirit=A.v5646.learn(sea,'book_s_spirit_summon');
          o.load=await A.v5646.loadSpiritModel();
          for (const el of ['fire','bolt','frost','holy','dark']) {
            // v5646 setElement 는 fire/lightning/frost/holy/dark 키 사용
            const elKey = (el==='bolt') ? 'lightning' : el;
            A.v5646.setElement(sea, elKey);
            const fs=A.v5646.forceSpirit(sea);
            const sps=A.v5646.spirits()||[];
            const cur=sps.filter(s=>s.el===elKey)[0]||null;
            o.sp.push({el:elKey, fs:fs, sp:cur?{el:cur.el, kind:cur.kind, model:cur.model||null, alive:cur.alive}:null});
            await new Promise(r=>setTimeout(r,120));
          }
          o.models={}; for (const k of ['elem_fire','elem_bolt','elem_frost','elem_holy','elem_dark']) o.models[k]=!!(A.state.loaded&&A.state.loaded[k]);
          o.modcfg=(function(){const M=window.__JIU3D__; return null;})();
          o.tint=(A.v5646.tint()?Object.keys(A.v5646.tint().params||{}).length:null);
          return o;})()""")
        # ── C) 그래픽 품질 runtime ──
        out['gfx'] = ev("""(()=>{const A=window.__JIU3D__; const o={};
          for (const q of ['sleep','standard','high','auto']) { A.v5651.gfx.set(q); o[q]=A.v5651.gfx.runtime(); }
          A.v5651.gfx.set('auto');
          return o;})()""")
        # ── D) 여정 휠 잠금 UI ──
        out['wheel'] = ev("""(()=>{const A=window.__JIU3D__; const o={locked:[], unvisited:[]};
          A.debugSetLevel(1); A.v5638.openRumor();
          const n=(A.v5638.rumorWheel()||{}).count||0; o.count=n;
          for (let i=0;i<n;i++){ A.v5638.goRumor(i); const card=document.getElementById('rwCard'); const txt=(card?card.innerText:'').replace(/\\s+/g,' ').slice(0,160); const btn=document.querySelector('#rumorWheel .jw-act'); const cur=A.v5638.rumorWheel().current||{}; if (/🔒/.test(txt)) o.locked.push({i:i, txt:txt, disabled: !!(btn&&btn.disabled)}); }
          o.lockedN=o.locked.length;
          if (o.locked.length) { A.v5638.goRumor(o.locked[0].i); const before=A.state.lastV5651Lock||null; A.v5638.rumorAct('fight', true); o.actBlocked={lastAct:A.v5638.rumorWheel().lastAct||null, lock:A.state.lastV5651Lock||null}; }
          A.v5638.closeRumor();
          return o;})()""")
        # ── E) 대륙 포탈 최소 레벨 잠금 (①②③) ──
        out['portal'] = ev("""(()=>{const A=window.__JIU3D__; const o={};
          A.debugSetLevel(1); A.v5651.freeze(true);
          const P=(A.v5621().portals||[]); o.portals=P.map(p=>({id:p.id,target:p.target,kind:p.kind,u:p.u,v:p.v,r:p.r}));
          // arm: 포탈에서 먼 지점에서 1프레임
          A.v5644.tpUV(0.5,0.60); A.v5651.sim(2,0.05);
          const tg=P.filter(p=>p.target)[0];
          if (tg) { A.v5644.tpUV(tg.u, tg.v); A.v5651.sim(3,0.05); o.afterMap=A.state.map; o.lock=A.state.lastV5651Lock||null; o.armed=!!A.state.contPortalArmed; }
          else o.noTargetPortal=true;
          // 여정바 잠금
          A.v5644.jrSet({zoneId:'gw_center', mapKey:'highway', kind:'hunt', goal:5, cur:0, done:false, claimed:false});
          o.jrTap=A.v5644.jrTap();
          return o;})()""")
        out['errs']=list(s.errs)[:8]; out['bad']=list(s.bad)[:8]; out['errors']=ev("(window.__errors||[]).slice(0,8)")
    finally:
        s.close()
json.dump(out, open('t_func3_out.json','w'), ensure_ascii=False, indent=1)
print('DONE')
