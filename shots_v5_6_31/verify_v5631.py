#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.31 로컬 검증 v2 — 통합 항목 + P0(고블린 동굴 입구→보스룸 실보행 입장 · 백은 성채 킹 버그베어 HP바/미니맵 핀)."""
import sys, os, json, time, hashlib, math
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '_work'))
from harness import *
RAW = f'{ROOT}/shots_v5_6_31/raw'; os.makedirs(RAW, exist_ok=True)
M = {}
MP = f'{ROOT}/shots_v5_6_31/metrics_v5631.json'


def save():
    json.dump(M, open(MP, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def sha16(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]


with sync_playwright() as p:
    httpd = start_server(port=8993)
    s = Session(p, port=8993, viewport=(1280, 720))
    try:
        s.boot('v5631v2')
        s.ev("(()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); try{A.debugTeleportZone('mushroom');}catch(e){} return 1;})()")
        s.pg.wait_for_timeout(1200)
        M['boot'] = {'errors': list(s.errs), 'bad': list(s.bad), 'title': s.ev('document.title'), 'badge': s.ev("(document.querySelector('.hud-badge')||{}).textContent||null")}

        # ═══ 1) 기본 정보 · 자산 로드 ═══
        info = s.ev("window.__JIU3D__.v5631.info()")
        v5627 = s.ev("(()=>{const i=window.__JIU3D__.v5627.info(); return {iconVer:i.iconVer, ks:i.ksIconImg, ms:i.msSkillIconImg, icons:i.icons};})()")
        M['info'] = info; M['v5627'] = v5627
        icon_load = s.ev("""(async()=>{
          const A=window.__JIU3D__; const cat=A.v5631.catalog();
          const urls=Array.from(new Set(cat.map(s=>s.icon)));
          const out=[]; const load=u=>new Promise(res=>{const im=new Image(); im.onload=()=>res({u,w:im.naturalWidth,h:im.naturalHeight}); im.onerror=()=>res({u,w:0,h:0}); im.src=u;});
          for(const u of urls){ out.push(await load(u)); }
          return out;
        })()""")
        M['icon_load'] = icon_load
        cut_load = s.ev("""(async()=>{
          const out=[]; const load=u=>new Promise(res=>{const im=new Image(); im.onload=()=>res({key:null,u,w:im.naturalWidth,h:im.naturalHeight}); im.onerror=()=>res({key:null,u,w:0,h:0}); im.src=u;});
          for(const k of ['bella','kaien','arin']){
            const u=(window.CATHEDRAL_2D_V5614&&window.CATHEDRAL_2D_V5614.cutoutUrl&&window.CATHEDRAL_2D_V5614.cutoutUrl(k))||('assets/fullbody_2d/fb_'+k+'_cutout.webp?v=5631');
            const r=await load(u); r.key=k; out.push(r);
          }
          return out;
        })()""")
        M['cut_load'] = cut_load
        M['cut_sha'] = {k: sha16(f'{ROOT}/assets/fullbody_2d/fb_{k}_cutout.webp') for k in ['bella', 'kaien', 'arin']}
        M['src_sha'] = {k: sha16(f'/workspace/work/aden-idle-rpg/art_20270101_legend_3_capes_2d/{k}_cape_fullbody_cutout.webp') for k in ['bella', 'kaien', 'arin']}
        save()
        print('[1]', info['version'], 'catalog', info['catalog'], info['byTier'], 'iconVer', v5627['iconVer'], 'icons', sum(1 for x in icon_load if x['w'] > 0), '/', len(icon_load), 'cuts', [(c['key'], c['w'], c['h']) for c in cut_load], 'flips', sum(1 for f in info['flipbooks'] if f['loaded']), '/', len(info['flipbooks']))
        print('[1] ks icons', v5627['ks'], '| ms elin', v5627['ms'].get('elin'), '| necro', v5627['icons'].get('necro_grasp_of_dead'), v5627['icons'].get('necro_wraith_burst'), v5627['icons'].get('necro_soul_monarch'))

        # ═══ 2) D안 통합 휠 — 전 등급 스킬 도감 (기본 내 직업 필터 + 등급 탭 + 전체 도감) ═══
        s.ev("window.__JIU3D__.debugOpenWheel()"); s.pg.wait_for_timeout(500)
        s.ev("document.querySelector('#gearWheel .gw-sk[data-idx=\"0\"]').click()"); s.pg.wait_for_timeout(450)
        cs0 = s.ev("window.__JIU3D__.v5631.codexState()")
        head0 = s.ev("(document.querySelector('#v5631Codex .v5631-head')||{}).innerText||''")
        chips_txt = s.ev("Array.from(document.querySelectorAll('#v5631Codex .v5631-chip')).map(c=>c.innerText)")
        s.pg.screenshot(path=f'{RAW}/ver_wheel_codex_mine.png')
        # 전체 도감 버튼
        s.ev("document.querySelector('#v5631Codex [data-v5631-tier=\"all\"]').click()"); s.pg.wait_for_timeout(450)
        cs_all = s.ev("window.__JIU3D__.v5631.codexState()")
        s.ev("document.querySelector('#v5631Codex [data-v5631-tier=\"legend\"]').click()"); s.pg.wait_for_timeout(450)
        cs_leg = s.ev("window.__JIU3D__.v5631.codexState()")
        s.ev("document.querySelector('#v5631Codex [data-v5631-skill=\"leg_shadow_summon\"]').click()"); s.pg.wait_for_timeout(450)
        detail_gs = s.ev("(document.querySelector('#v5631Codex [data-v5631-detail]')||{}).innerText||''")
        detail_btn = s.ev("(()=>{const b=document.querySelector('#v5631Codex [data-v5631-detail] .v5631-btn'); return b?{txt:b.innerText,disabled:!!b.disabled}:null;})()")
        s.pg.screenshot(path=f'{RAW}/ver_wheel_codex_legend.png')
        # 검성(기사·검사) 은 그림자 소환 전용 안내 확인
        can_gs_sword = s.ev("window.__JIU3D__.v5631.canLearn('karina','leg_shadow_summon')")
        s.ev("document.querySelector('#v5631Codex [data-v5631-tier=\"all\"]').click()"); s.pg.wait_for_timeout(400)
        rows_all = s.ev("Array.from(document.querySelectorAll('#v5631Codex .v5631-row')).map(r=>({id:r.dataset.v5631Skill, cls:r.className, img:(r.querySelector('img')||{}).src||null, txt:r.innerText.replace(/\\n/g,' | ').slice(0,150)}))")
        meas = s.ev("window.__JIU3D__.v5629.measure()")
        M['codex'] = {'default': cs0, 'head': head0, 'chips': chips_txt, 'all': cs_all, 'legend': cs_leg, 'detailGS': detail_gs, 'detailBtnGS': detail_btn,
                      'canGS_swordSaint': can_gs_sword, 'rowsAll': rows_all,
                      'measure': {k: meas.get(k) for k in ['open', 'vw', 'vh', 'slotOverlaps', 'skillSlotOverlaps', 'detailHitsSkill', 'detailHitsSlot', 'skillHitsSlot', 'skillHitsStats', 'skillsInRing']}}
        print('[2] default', cs0, '| chips', chips_txt, '| all', cs_all['rows'], '| legend', cs_leg['rows'], '| detail btn', detail_btn, '| canGS sword', can_gs_sword)
        save()

        # ═══ 3) D안 [배우기] — 세이렌 리더 전환 → 「그림자 소환」 학습 ═══
        s.ev("(()=>{const A=window.__JIU3D__; return A.v5626.setLeaderKey('seiren');})()")
        s.pg.wait_for_timeout(1500)
        # 휠 닫고 다시 열기 (필터 «내 직업» 기본 복귀 확인)
        try: s.ev("document.querySelector('#gearWheel .gw-close').click()")
        except Exception: pass
        s.pg.wait_for_timeout(350)
        s.ev("window.__JIU3D__.debugOpenWheel()"); s.pg.wait_for_timeout(450)
        s.ev("document.querySelector('#gearWheel .gw-sk[data-idx=\"0\"]').click()"); s.pg.wait_for_timeout(450)
        cs_seiren = s.ev("window.__JIU3D__.v5631.codexState()")
        rows_seiren = s.ev("Array.from(document.querySelectorAll('#v5631Codex .v5631-row')).map(r=>r.dataset.v5631Skill)")
        s.ev("document.querySelector('#v5631Codex [data-v5631-skill=\"leg_shadow_summon\"]').click()"); s.pg.wait_for_timeout(450)
        btn_gs = s.ev("(()=>{const b=document.querySelector('#v5631Codex [data-v5631-detail] [data-v5631-learn]'); return b?{txt:b.innerText,book:b.dataset.v5631Book}:null;})()")
        s.ev("(()=>{const b=document.querySelector('#v5631Codex [data-v5631-detail] [data-v5631-learn]'); if(b) b.click(); return !!b;})()"); s.pg.wait_for_timeout(600)
        shadow_learn = s.ev("""(()=>{const A=window.__JIU3D__; return {
          leader: A.v5631.learnedOf('karina'), slots: A.v5631.slots('karina'), defs: A.v5631.defs('karina'),
          bookLeft: A.v5631.bookCount('book_shadow_raise'),
          codexRow: (document.querySelector('#v5631Codex [data-v5631-skill=\"leg_shadow_summon\"]')||{}).className || null,
          detailTxt: (document.querySelector('#v5631Codex [data-v5631-detail]')||{}).innerText || '',
          hasOldName: document.body.innerText.indexOf('그림자 비기') >= 0
        };})()""")
        s.pg.screenshot(path=f'{RAW}/ver_wheel_codex_learned.png')
        M['codex_seiren'] = {'state': cs_seiren, 'rows': rows_seiren, 'btn': btn_gs}
        M['shadow_learn'] = shadow_learn
        print('[3] seiren mine rows', len(rows_seiren), 'hasGS', 'leg_shadow_summon' in rows_seiren, '| btn', btn_gs, '| learned', shadow_learn['leader']['learned'], '| slots', [(s0['id'], s0['kind']) for s0 in shadow_learn['slots']], '| old name in DOM', shadow_learn['hasOldName'])
        save()

        # ═══ 4) [내 아이템] 가방 — 📖 스킬북 탭 ═══
        try: s.ev("document.querySelector('#gearWheel .gw-close').click()")
        except Exception: pass
        s.pg.wait_for_timeout(300)
        s.ev("window.__JIU3D__.debugOpenSheet('bag')"); s.pg.wait_for_timeout(500)
        tabs1 = s.ev("Array.from(document.querySelectorAll('#sheetTabs [data-bagtab]')).map(b=>b.innerText)")
        s.ev("document.querySelector('[data-bagtab=\"books\"]').click()"); s.pg.wait_for_timeout(500)
        bag0 = s.ev("""(()=>{const rows=Array.from(document.querySelectorAll('.v5631-brow'));
          return {tabs:Array.from(document.querySelectorAll('#sheetTabs [data-bagtab]')).map(b=>b.innerText), secs:Array.from(document.querySelectorAll('.v5631-bag-sec')).map(x=>x.innerText.replace(/\\n/g,' ')), rowCount:rows.length, wearer:(document.querySelector('#sheetBody .chip.on')||{}).innerText||null};})()""")
        s.pg.screenshot(path=f'{RAW}/ver_bag_books.png')
        M['bag0'] = bag0
        print('[4] tabs', tabs1, '| book rows', bag0['rowCount'], '| secs', bag0['secs'][:5])
        save()

        # 아린 추가 → 가방에서 아린 선택 → 연쇄 번개 배우기(UI 클릭) + 작열·메테오(API)
        s.ev("(()=>{const A=window.__JIU3D__; const V=A.v5630; const c=V.makeComp('arin'); V.setParty([c.id]); A.state.bagWearer=c.id; return c.id;})()")
        s.pg.wait_for_timeout(1600)
        s.ev("window.__JIU3D__.debugOpenSheet('bag')"); s.pg.wait_for_timeout(400)
        s.ev("document.querySelector('[data-bagtab=\"books\"]').click()"); s.pg.wait_for_timeout(500)
        chip_txt = s.ev("(()=>{const chips=Array.from(document.querySelectorAll('#sheetBody .chip')); const c=chips.find(x=>x.innerText.indexOf('아린')>=0); if(c) c.click(); return c?c.innerText:null;})()")
        s.pg.wait_for_timeout(500)
        wearer_now = s.ev("(document.querySelector('#sheetBody .chip.on')||{}).innerText||null")
        arin_id = s.ev("window.__JIU3D__.state.bagWearer")
        can_gs_arin = s.ev("(cid=>window.__JIU3D__.v5631.canLearn(cid,'leg_shadow_summon'))(window.__JIU3D__.state.bagWearer)")
        can_strike_arin = s.ev("(cid=>window.__JIU3D__.v5631.canLearn(cid,'strike'))(window.__JIU3D__.state.bagWearer)")
        clicked1 = s.ev("(()=>{const b=document.querySelector('.v5631-brow [data-v5631-book=\"book_s_new_chain_lightning\"]'); if(!b) return null; b.click(); return 1;})()")
        s.pg.wait_for_timeout(600)
        learn_scorch = s.ev("(cid=>window.__JIU3D__.v5631.learnSkill(cid, 'new_scorch'))(window.__JIU3D__.state.bagWearer)")
        learn_meteor = s.ev("(cid=>window.__JIU3D__.v5631.learnSkill(cid, 'meteor'))(window.__JIU3D__.state.bagWearer)")
        s.pg.wait_for_timeout(400)
        s.ev("(()=>{const t=document.querySelector('[data-bagtab=\"books\"]'); if(t) t.click(); return 1;})()"); s.pg.wait_for_timeout(500)
        arin_state = s.ev("(cid=>{const A=window.__JIU3D__; return {learned:A.v5631.learnedOf(cid), slots:A.v5631.slots(cid), counts:{chain:A.v5631.bookCount('book_s_new_chain_lightning'), scorch:A.v5631.bookCount('book_s_new_scorch'), meteor:A.v5631.bookCount('book_meteor')}};})(window.__JIU3D__.state.bagWearer)")
        s.pg.screenshot(path=f'{RAW}/ver_bag_learn.png')
        M['bag_learn'] = {'chip': chip_txt, 'wearerNow': wearer_now, 'clickedChain': clicked1, 'canGS_arin': can_gs_arin, 'canStrike_arin': can_strike_arin, 'learnScorch': learn_scorch, 'learnMeteor': learn_meteor, 'arin': arin_state}
        print('[4] wearer', wearer_now, '| chain ui click', clicked1, '| arin learned', arin_state['learned']['learned'], '| counts', arin_state['counts'], '| canGS arin', can_gs_arin['can'])
        print('[4] arin slots', [(s0['id'], s0['icon']) for s0 in arin_state['slots']])
        try: s.ev("document.querySelector('#sheetFoot [data-act=\"close\"]').click()")
        except Exception: pass
        s.pg.wait_for_timeout(300)
        save()

        # ═══ 5) 공용 스킬 시전 (연쇄 번개 · 작열 플립북 · 메테오) ═══
        cast_res = {}
        s.ev("""(()=>{const A=window.__JIU3D__; const V=A.v5630; const u=V.unitOf('arin'); V.freeze(true); A.v5629.killAll(); const ex=(k,x,z)=>{const r=A.v5629.spawnExact(k,x,z); return r?{id:r.id,hp:Math.round(r.hp)}:null;}; window.__castE=[ex('slime',u.x+1.2,u.z), ex('slime',u.x+1.1,u.z+1.1), ex('slime',u.x+0.4,u.z+1.6)]; return 1;})()""")
        s.pg.wait_for_timeout(250)
        cast_res['chain'] = s.ev("(cid=>window.__JIU3D__.v5631.castNow(cid, 'new_chain_lightning'))(window.__JIU3D__.state.bagWearer)")
        s.ev("""(()=>{const A=window.__JIU3D__; const u=A.v5630.unitOf('arin'); A.v5629.killAll(); A.v5629.spawnExact('slime', u.x+1.2, u.z); return 1;})()""")
        s.pg.wait_for_timeout(150)
        cast_res['scorch'] = s.ev("(cid=>{const A=window.__JIU3D__; const r=A.v5631.castNow(cid, 'new_scorch'); r.fx = A.v5630.fx().filter(f=>f.type==='flip').map(f=>({id:f.id,sheet:f.sheet,sizeWu:f.sizeWu})); return r;})(window.__JIU3D__.state.bagWearer)")
        s.pg.wait_for_timeout(200)
        s.pg.screenshot(path=f'{RAW}/ver_cast_scorch.png')
        s.ev("""(()=>{const A=window.__JIU3D__; const u=A.v5630.unitOf('arin'); A.v5629.killAll(); A.v5629.spawnExact('slime', u.x+1.2, u.z); return 1;})()""")
        s.pg.wait_for_timeout(150)
        cast_res['meteor'] = s.ev("(cid=>window.__JIU3D__.v5631.castNow(cid, 'meteor'))(window.__JIU3D__.state.bagWearer)")
        s.ev("window.__JIU3D__.v5630.freeze(false)")
        M['cast'] = cast_res
        print('[5] cast chain hits', len((cast_res['chain'].get('lastCast') or {}).get('hits', [])), '| scorch flip', cast_res['scorch'].get('fx'), '| meteor', (cast_res['meteor'].get('lastCast') or {}).get('name'), 'hits', len((cast_res['meteor'].get('lastCast') or {}).get('hits', [])))
        save()

        # ═══ 6) 그림자 소환 — 레벨 차 보정 + 소환수 실전 공격 ═══
        sc = s.ev("""(()=>{const V=window.__JIU3D__.v5631; return { up:V.shadowScale(30,20), upLv:V.shadowScale(30,25), upCap:V.shadowScale(30,10), same:V.shadowScale(20,20), down:V.shadowScale(20,24), downFloor:V.shadowScale(20,40) };})()""")
        M['shadow_scale_table'] = sc
        M['shadow_mem_kill'] = s.ev("""(()=>{const A=window.__JIU3D__; const V=A.v5631; V.clearShadowMem(); const u=A.v5630.unitOf('seiren'); const r=A.v5630.lumenKill('slime', u.x+1.0, u.z+0.2); return {kill:r, mem:V.shadowMemory()};})()""")
        s.ev("window.__JIU3D__.debugSetLevel(20, 'karina')")
        res_buff = s.ev("""(()=>{const A=window.__JIU3D__; const V=A.v5631;
          A.v5630.freeze(true); V.clearShadowUnits(); A.v5629.killAll();
          V.setShadowMem({kind:'slime', name:'슬라임', lv:10, atk:30, hpMax:100, at:Date.now(), map:A.state.map});
          const u=A.v5630.unitOf('seiren'); A.v5629.spawnExact('slime', u.x+0.9, u.z+0.1);
          const r=V.castNow('karina', 'leg_shadow_summon');
          return {lastShadow:r.lastShadow, units:V.shadowUnits()};})()""")
        M['shadow_buff'] = res_buff
        s.pg.wait_for_timeout(300); s.pg.screenshot(path=f'{RAW}/ver_shadow_summon.png')
        # 실전 공격 — 고블린 대상 stepShadow 40틱
        s.ev("""(()=>{const A=window.__JIU3D__; A.v5629.killAll(); const u=A.v5630.unitOf('seiren'); const b=A.v5629.spawnExact('goblin', u.x+1.0, u.z); window.__bossHp0 = b?Math.round(b.hp):null; return b?{id:b.id,hp:Math.round(b.hp)}:null;})()""")
        s.pg.wait_for_timeout(120)
        steps = s.ev("window.__JIU3D__.v5631.stepShadow(0.05, 40)")
        s.ev("window.__JIU3D__.v5630.freeze(false)"); s.pg.wait_for_timeout(400); s.pg.screenshot(path=f'{RAW}/ver_shadow_attack.png')
        after = s.ev("""(()=>{const A=window.__JIU3D__; const V=A.v5631; return {units:V.shadowUnits(), lastShadow:V.lastShadow(), enemies:A.v5629.enemies().slice(0,4).map(e=>({id:e.id,kind:e.variant||e.kind,hp:Math.round(e.hp)})), bossHp0:window.__bossHp0||null};})()""")
        M['shadow_attack'] = after
        # 고렙 소환 (하한 40%)
        s.ev("window.__JIU3D__.v5630.freeze(true)")
        res_hi = s.ev("""(()=>{const A=window.__JIU3D__; const V=A.v5631;
          A.v5629.killAll(); const u=A.v5630.unitOf('seiren'); A.v5629.spawnExact('goblin', u.x+0.9, u.z);
          V.setShadowMem({kind:'goblin', name:'고블린', lv:40, atk:100, hpMax:400, at:Date.now(), map:A.state.map});
          const r=V.castNow('karina', 'leg_shadow_summon');
          return {ok:r.ok, error:r.error||null, lastShadow:r.lastShadow, units:V.shadowUnits()};})()""")
        M['shadow_high'] = res_hi
        s.ev("window.__JIU3D__.v5630.freeze(false)")
        print('[6] buff', res_buff['lastShadow'] and {k: res_buff['lastShadow'][k] for k in ['casterLv', 'diff', 'levelMul', 'mul', 'effectivePct', 'stats']}, '| attack hits', [u['hits'] for u in after['units']], 'bossHp0', after['bossHp0'], 'enemy hp', after['enemies'][:1])
        print('[6] high', res_hi['lastShadow'] and {k: res_hi['lastShadow'][k] for k in ['diff', 'levelMul', 'mul', 'floorHit', 'effectivePct', 'stats']})
        save()

        # ═══ 7) ① 태초의 섬 — 고블린 동굴 입구 캠프 → 보스룸(boss_island) 포탈 «실보행 입장» ═══
        s.ev("window.__JIU3D__.v5630.freeze(false)")
        s.ev("(()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); return A.switchMap('island');})()")
        s.pg.wait_for_timeout(4500)
        s.ev("(()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); try{A.debugSetParty([]);}catch(e){} return A.v5626.setLeaderKey('seiren');})()")
        s.pg.wait_for_timeout(1200)
        camp = s.ev("window.__JIU3D__.v5631.warpUV(0.18572, 0.55577)")
        s.pg.wait_for_timeout(900)
        pt = s.ev("window.__JIU3D__.v5631.portal()")
        st0 = s.ev("(()=>{const A=window.__JIU3D__; const u=A.v5630.unitOf('seiren'); return {x:+u.x.toFixed(2), z:+u.z.toFixed(2), map:A.state.map, portal:A.v5631.portal(), wm:A.v5631.worldToMask(u.x,u.z)};})()")
        s.pg.screenshot(path=f'{RAW}/ver_portal_start_camp.png')
        am = s.ev("window.__JIU3D__.v5631.autoMoveBossRoom()")
        trail = []
        modal = None; passed = False
        t0 = time.time()
        while time.time() - t0 < 125:
            s.pg.wait_for_timeout(2000)
            cur = s.ev("""(()=>{const A=window.__JIU3D__; const u=A.v5630.unitOf('seiren'); const p=A.v5631.portal().pos; const mi=(A.v5613&&A.v5613.modalInfo)?A.v5613.modalInfo():null; return {map:A.state.map, x:u?+u.x.toFixed(2):null, z:u?+u.z.toFixed(2):null, dist:(u&&p)?+Math.hypot(u.x-p.x,u.z-p.z).toFixed(2):null, modal: mi?{type:mi.type, title:mi.title, options:mi.options}:null, switchLock:!!A.state.mapSwitching, fade:!!A.state.fadeActive};})()""")
            trail.append({**cur, 't': round(time.time() - t0, 1)})
            if cur['map'] == 'boss_island':
                passed = True; break
            if cur['modal'] and any(o.get('key') == 'enter' for o in cur['modal'].get('options') or []):
                modal = cur['modal']
                s.pg.screenshot(path=f'{RAW}/pass_portal_decision.png')
                s.ev("(()=>{const A=window.__JIU3D__; return A.v5613.clickOption('enter');})()")
                # 입장 대기
                t1 = time.time()
                while time.time() - t1 < 15:
                    s.pg.wait_for_timeout(1000)
                    m2 = s.ev("window.__JIU3D__.state.map")
                    if m2 == 'boss_island':
                        passed = True; break
                break
        s.pg.wait_for_timeout(1200)
        s.pg.screenshot(path=f'{RAW}/pass_boss_island_entry.png')
        endinfo = s.ev("(()=>{const A=window.__JIU3D__; const u=A.v5630.unitOf('seiren'); return {map:A.state.map, boss:A.v5631.bossBarInfo(), enemies:A.v5629.enemies().slice(0,3).map(e=>({kind:e.variant||e.kind,hp:Math.round(e.hp)}))};})()")
        M['portal_walk'] = {'campWarp': camp, 'start': st0, 'autoMove': am, 'trail': trail[::3][-14:], 'trailN': len(trail), 'modal': modal, 'passed': passed, 'end': endinfo, 'elapsed': round(time.time() - t0, 1)}
        print('[7] walk start', st0['x'], st0['z'], 'portal', pt['pos'], '| passed', passed, '| modal', bool(modal), '| elapsed', round(time.time() - t0, 1), '| trail last', trail[-1] if trail else None)
        save()

        # ═══ 8) ③ 백은의 성채 — NPC 이름 · 킹 버그베어 HP바/미니맵 핀 ═══
        npc_data = s.ev("""(()=>{const T=window.TOWN_NPCS_V5610.towns;
          const pick=id=>({town:id, npcs:(T[id].npcs||[]).map(n=>({id:n.id, role:n.role, name:n.name, nameplate:n.nameplate}))});
          return {island:pick('talking_island'), citadel:pick('silver_citadel')};})()""")
        M['npc_names'] = npc_data
        s.ev("(()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); return A.switchMap('silver_citadel');})()")
        s.pg.wait_for_timeout(4500)
        s.ev("(()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); try{A.debugSetParty([]);}catch(e){} return 1;})()")
        s.pg.wait_for_timeout(800)
        s.ev("(()=>{const st=document.createElement('style'); st.id='v5631capHide'; st.textContent='#miniStatus,#miniStatusComp,.ms-wrap,#hintBar,#ragHint,#storyHint{display:none !important;}'; document.head.appendChild(st); return 1;})()")
        ncit = s.ev("window.__JIU3D__.v5630.npcs().map(n=>({id:n.id, role:n.role, name:n.name, nameplate:n.nameplate}))")
        M['npc_live_citadel'] = ncit
        # ① 북서 바위 언덕 (u .14, v .19) — 킹 버그베어 HP바가 뜨면 안 됨
        s.ev("window.__JIU3D__.v5631.warpUV(0.14, 0.19)"); s.pg.wait_for_timeout(1300)
        nw = s.ev("window.__JIU3D__.v5631.bossBarInfo()")
        s.pg.wait_for_timeout(600)
        bar_nw = s.ev("(()=>{const A=window.__JIU3D__; const el=document.getElementById('bossBar'); return {cls:el.className, shown:el.className.indexOf('show')>=0, style:el.style.top||'', info:A.v5631.bossBarInfo(), mmPins:A.state.v5631BossPins||[]};})()")
        s.pg.screenshot(path=f'{RAW}/ver_citadel_nw_hill.png')
        # ② 보스 성문 앞 (to_boss_gate u .8929, v .246) — 보스 근처로 이동해서 HP바·핀 확인
        bosses = nw.get('bosses') or []
        near = None
        if bosses:
            b0 = bosses[0]
            near = s.ev("(b=>{const A=window.__JIU3D__; A.v5630.warp(b.x - 1.5, b.z + 2.2); return {x:b.x-1.5,z:b.z+2.2};})", b0)
        s.pg.wait_for_timeout(1800)
        bar_near = s.ev("(()=>{const A=window.__JIU3D__; const el=document.getElementById('bossBar'); const hp=document.getElementById('hudParty'); return {cls:el.className, shown:el.className.indexOf('show')>=0, style:el.style.top||'', info:A.v5631.bossBarInfo(), mmPins:A.state.v5631BossPins||[], hudParty: hp?{txt:hp.innerText, r:hp.getBoundingClientRect().toJSON()}:null, barRect: el.getBoundingClientRect().toJSON()};})()")
        s.pg.screenshot(path=f'{RAW}/ver_citadel_boss_gate.png')
        M['boss_bar'] = {'enemies_bosses': bosses, 'nw': bar_nw, 'near': bar_near, 'nearWarp': near}
        print('[8] citadel NPC', [(n['role'], n['name']) for n in ncit])
        print('[8] bosses', [(b['name'], b['lv'], b['x'], b['z'], b['hp']) for b in bosses])
        print('[8] NW bar shown', bar_nw['shown'], '| near shown', bar_near['shown'], 'cls', bar_near['cls'], '| overlapParty', (bar_near['info'].get('state') or {}).get('overlapPartyPct'), '| pins', bar_near['mmPins'][:2])
        save()

        # ═══ 8b) 673px(폴드8 내부 폭) — 편성 2/2 겹침 0 실측 ═══
        s.pg.set_viewport_size({'width': 673, 'height': 841})
        s.pg.wait_for_timeout(1500)
        s.ev("(()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); return 1;})()")
        bcur = s.ev("window.__JIU3D__.v5631.bossBarInfo().bosses || []")
        if bcur:
            s.ev("(b=>{const A=window.__JIU3D__; A.v5630.warp(b.x - 1.5, b.z + 2.2); return 1;})", bcur[0])
        s.pg.wait_for_timeout(1800)
        narrow = s.ev("""(()=>{const A=window.__JIU3D__; const el=document.getElementById('bossBar'); const hp=document.getElementById('hudParty'); const host=hp?hp.closest('.hud')||hp:null;
          const br=el.getBoundingClientRect(), hr=hp?hp.getBoundingClientRect():null, hlr=host?host.getBoundingClientRect():null;
          const ov=(a,b)=>{ if(!a||!b) return 0; const x0=Math.max(a.left,b.left), y0=Math.max(a.top,b.top), x1=Math.min(a.right,b.right), y1=Math.min(a.bottom,b.bottom); return (x1<=x0||y1<=y0)?0:Math.round((x1-x0)*(y1-y0)/(a.width*a.height)*1000)/10; };
          return {vw:innerWidth, vh:innerHeight, cls:el.className, shown:el.className.indexOf('show')>=0, styleTop:el.style.top||'', info:A.v5631.bossBarInfo().state||null, ovParty:ov(br,hr), ovHud:ov(br,hlr), bar:{l:Math.round(br.left),t:Math.round(br.top),w:Math.round(br.width),h:Math.round(br.height)}, party:hr?{l:Math.round(hr.left),t:Math.round(hr.top),w:Math.round(hr.width),h:Math.round(hr.height)}:null, hud:hlr?{l:Math.round(hlr.left),t:Math.round(hlr.top),w:Math.round(hlr.width),h:Math.round(hlr.height)}:null};})()""")
        M['boss_bar_narrow673'] = narrow
        s.pg.screenshot(path=f'{RAW}/ver_citadel_boss_narrow673.png')
        print('[8b] narrow673', {k: narrow[k] for k in ['vw', 'cls', 'shown', 'styleTop', 'ovParty', 'ovHud']})
        save()

        M['errors_end'] = list(s.errs[:20]); M['bad_end'] = list(s.bad[:20])
        print('[done] errors', len(s.errs), s.errs[:3], 'bad', len(s.bad), s.bad[:3])
        save()
    finally:
        try: s.close()
        except Exception: pass
        httpd.shutdown(); httpd.server_close()

print('VERIFY_DONE', MP)
