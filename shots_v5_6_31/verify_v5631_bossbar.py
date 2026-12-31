#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.31 P0 (#75909) — ③ 백은의 성채 킹 버그베어 HP바 노출 조건(북서 바위 언덕 숨김 · 보스 근처 표시) + 편성 2/2 겹침 0% + 미니맵 보스 왕관 핀 실측."""
import sys, os, json
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '_work'))
from harness import *
RAW = f'{ROOT}/shots_v5_6_31/raw'
MP = f'{ROOT}/shots_v5_6_31/metrics_v5631_bossbar.json'
M = {}
with sync_playwright() as p:
    httpd = start_server(port=8996); s = Session(p, port=8996, viewport=(1280, 720))
    try:
        s.boot('v5631bb'); s.pg.wait_for_timeout(800)
        s.ev("(()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); return A.switchMap('silver_citadel');})()")
        s.pg.wait_for_timeout(4500)
        s.ev("(()=>{const A=window.__JIU3D__; A.debugNoSpawn(true); try{A.debugSetParty([]);}catch(e){} return 1;})()")
        s.pg.wait_for_timeout(800)
        s.ev("(()=>{const st=document.createElement('style'); st.id='v5631capHide'; st.textContent='#miniStatus,#miniStatusComp,.ms-wrap,#hintBar,#ragHint,#storyHint{display:none !important;}'; document.head.appendChild(st); return 1;})()")
        s.pg.wait_for_timeout(300)
        # ① 북서 바위 언덕 (u .14, v .19)
        s.ev("window.__JIU3D__.v5631.warpUV(0.14, 0.19)"); s.pg.wait_for_timeout(1500)
        nw = s.ev("""(()=>{const A=window.__JIU3D__; const el=document.getElementById('bossBar'); const u=A.v5630.unitOf(A.v5631.learnedOf('karina').key)||{x:0,z:0}; const info=A.v5631.bossBarInfo(); const b=(info.bosses||[])[0]||null;
          return {cls:el.className, shown:el.className.indexOf('show')>=0, info:info.state||null, bosses:info.bosses||[], pins:A.state.v5631BossPins||[], leader:{x:+u.x.toFixed(2), z:+u.z.toFixed(2)},
                   dist: b?+Math.hypot(b.x-u.x,b.z-u.z).toFixed(2):null};})()""")
        s.pg.screenshot(path=f'{RAW}/ver_citadel_nw_hill.png')
        # ② 보스 근처 — 보스의 실제 월드 좌표 기준 2.2wu 남서
        b0 = nw['bosses'][0]
        s.ev("(b=>{const A=window.__JIU3D__; A.v5630.warp(b.x - 1.5, b.z + 2.2); return 1;})", b0)
        s.pg.wait_for_timeout(2000)
        near = s.ev("""(()=>{const A=window.__JIU3D__; const el=document.getElementById('bossBar'); const hp=document.getElementById('hudParty'); const host=hp?hp.closest('.hud')||hp:null;
          const br=el.getBoundingClientRect(), hr=hp?hp.getBoundingClientRect():null, hlr=host?host.getBoundingClientRect():null;
          const ov=(a,b)=>{ if(!a||!b) return 0; const x0=Math.max(a.left,b.left), y0=Math.max(a.top,b.top), x1=Math.min(a.right,b.right), y1=Math.min(a.bottom,b.bottom); return (x1<=x0||y1<=y0)?0:Math.round((x1-x0)*(y1-y0)/(a.width*a.height)*1000)/10; };
          return {vw:innerWidth, vh:innerHeight, cls:el.className, shown:el.className.indexOf('show')>=0, styleTop:el.style.top||'', info:A.v5631.bossBarInfo().state||null, pins:A.state.v5631BossPins||[], ovParty:ov(br,hr), ovHud:ov(br,hlr), bar:{l:Math.round(br.left),t:Math.round(br.top),w:Math.round(br.width),h:Math.round(br.height)}, party:hr?{l:Math.round(hr.left),t:Math.round(hr.top),w:Math.round(hr.width),h:Math.round(hr.height)}:null, hud:hlr?{l:Math.round(hlr.left),t:Math.round(hlr.top),w:Math.round(hlr.width),h:Math.round(hlr.height)}:null, name:document.getElementById('bossBarName').textContent, lv:document.getElementById('bossBarLv').textContent};})()""")
        s.pg.screenshot(path=f'{RAW}/ver_citadel_boss_near.png')
        M['nw_hill'] = nw; M['near'] = near
        print('[bb] NW hill shown', nw['shown'], 'dist', nw['dist'], '| pins', [(p['name'], p['x'], p['y']) for p in nw['pins']])
        print('[bb] near shown', near['shown'], 'cls', near['cls'], 'name', near['name'], near['lv'], '| ovParty', near['ovParty'], 'ovHud', near['ovHud'], 'bar', near['bar'], 'hud', near['hud'])
        # ③ 841×673 가로 뷰포트(폴드8 내부 가로 · >699px 브레이크포인트)
        s.pg.set_viewport_size({'width': 841, 'height': 673}); s.pg.wait_for_timeout(1800)
        bcur = s.ev("window.__JIU3D__.v5631.bossBarInfo().bosses || []")
        if bcur:
            s.ev("(b=>{const A=window.__JIU3D__; A.v5630.warp(b.x - 1.5, b.z + 2.2); return 1;})", bcur[0])
        s.pg.wait_for_timeout(2000)
        narrow = s.ev("""(()=>{const A=window.__JIU3D__; const el=document.getElementById('bossBar'); const hp=document.getElementById('hudParty'); const host=hp?hp.closest('.hud')||hp:null;
          const br=el.getBoundingClientRect(), hr=hp?hp.getBoundingClientRect():null, hlr=host?host.getBoundingClientRect():null;
          const ov=(a,b)=>{ if(!a||!b) return 0; const x0=Math.max(a.left,b.left), y0=Math.max(a.top,b.top), x1=Math.min(a.right,b.right), y1=Math.min(a.bottom,b.bottom); return (x1<=x0||y1<=y0)?0:Math.round((x1-x0)*(y1-y0)/(a.width*a.height)*1000)/10; };
          return {vw:innerWidth, vh:innerHeight, cls:el.className, shown:el.className.indexOf('show')>=0, styleTop:el.style.top||'', info:A.v5631.bossBarInfo().state||null, ovParty:ov(br,hr), ovHud:ov(br,hlr), bar:{l:Math.round(br.left),t:Math.round(br.top),w:Math.round(br.width),h:Math.round(br.height)}, party:hr?{l:Math.round(hr.left),t:Math.round(hr.top),w:Math.round(hr.width),h:Math.round(hr.height)}:null, hud:hlr?{l:Math.round(hlr.left),t:Math.round(hlr.top),w:Math.round(hlr.width),h:Math.round(hlr.height)}:null};})()""")
        s.pg.screenshot(path=f'{RAW}/ver_citadel_boss_narrow841.png')
        M['narrow841'] = narrow
        print('[bb] narrow841 shown', narrow['shown'], 'styleTop', narrow['styleTop'], '| ovParty', narrow['ovParty'], 'ovHud', narrow['ovHud'], 'bar', narrow['bar'], 'hud', narrow['hud'])
        M['errors'] = list(s.errs[:10]); M['bad'] = list(s.bad[:10])
        print('[bb] errors', len(s.errs), 'bad', len(s.bad))
    finally:
        try: s.close()
        except Exception: pass
        httpd.shutdown(); httpd.server_close()
json.dump(M, open(MP, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('BB_DONE', MP)
