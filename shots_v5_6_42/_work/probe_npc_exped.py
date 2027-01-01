#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.42 스티어링 실측 — #84288 미니맵·[지도] NPC 마커 + #84320·#84334 원정 모달 상단 출격 바·명단 기본 접힘"""
import sys, os, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ROOT = '/workspace/work/jiu-3d-ghp-v5636'; OUT = ROOT + '/shots_v5_6_42/raw'
from harness5642 import sync_playwright, start_server, Session

res = {}; fails = []
def chk(name, cond, detail=None):
    res.setdefault('checks', {})[name] = {'pass': bool(cond), 'detail': detail}
    if not cond: fails.append(name)
    print(('PASS ' if cond else 'FAIL ') + name + ('' if detail is None else ' :: ' + str(detail)[:260]))

httpd = start_server(8977, ROOT)
with sync_playwright() as pw:
    S = Session(pw, port=8977, viewport=(1280, 720)); pg = S.pg
    try:
        S.boot('npc5642')
        # 마을 NPC GLB 로드 대기 (미나·도현·이린·철수)
        for _ in range(40):
            n = pg.evaluate("()=>window.__JIU3D__.v5642.npcs().count")
            if n >= 4: break
            pg.wait_for_timeout(500)
        pg.wait_for_timeout(600)
        npc = pg.evaluate("()=>window.__JIU3D__.v5642.npcs()")
        res['npcs'] = npc
        chk('미니맵 NPC 마커 4명(태초 마을)', npc['count'] == 4 and len(npc['minimap']) == 4, {'count': npc['count'], 'mm': [(m['name'], m['roleLabel'], m['color'], m['px'], m['py']) for m in npc['minimap']]})
        cols = {m['role']: m['color'] for m in npc['markers']}
        chk('NPC 역할 색상 — 물약 레드/핑크 · 스킬북 스카이블루 · 주문서/무기 골드', cols.get('potion') == '#ff5a8a' and cols.get('skillbook') == '#6fd0ff' and cols.get('scroll') == '#ffc24d' and cols.get('weapon') == '#ffc24d', cols)
        pg.screenshot(path=OUT + '/s_npc_minimap.png', timeout=30000)
        # 미니맵 마커 탭 → 툴팁 (이동 대신)
        mm = npc['minimap']
        pot = next(m for m in mm if m['role'] == 'potion')
        geo = pg.evaluate("()=>{ const c=document.getElementById('minimapCanvas'); const r=c.getBoundingClientRect(); return {l:r.left,t:r.top,w:r.width,h:r.height,cw:c.width,ch:c.height}; }")
        cx = geo['l'] + pot['px'] / geo['cw'] * geo['w']; cy = geo['t'] + pot['py'] / geo['ch'] * geo['h']
        pg.mouse.click(cx, cy)
        pg.wait_for_timeout(350)
        tip = pg.evaluate("()=>{ const el=document.getElementById('v5642NpcTip'); return { on: !!(el && el.classList.contains('on')), text: el ? el.innerText : null, state: window.__JIU3D__.v5642.npcs().tip }; }")
        res['tip_minimap'] = tip
        chk('미니맵 NPC 점 탭 → 이름·역할 툴팁', tip['on'] and tip['state'] and tip['state']['name'] == pot['name'] and pot['roleLabel'] in tip['text'], tip)
        pg.screenshot(path=OUT + '/s_npc_minimap_tip.png', timeout=30000)
        # [지도] 월드맵 → 현재 맵 NPC 패널 + 라벨 핀
        pg.click('#btnWorldMap'); pg.wait_for_timeout(900)
        wm = pg.evaluate("""()=>{ const p=document.getElementById('wmNpcPanel'); const pins=Array.from(document.querySelectorAll('#wmNpcPins .wm-npc-pin'));
          const labels=pins.map(b=>{ const l=b.querySelector('.pin-label'); const r=l.getBoundingClientRect(); return { id:b.getAttribute('data-npc'), text:l.textContent, x0:Math.round(r.left), y0:Math.round(r.top), x1:Math.round(r.right), y1:Math.round(r.bottom) }; });
          let ov=0; for(let i=0;i<labels.length;i++) for(let j=i+1;j<labels.length;j++){ const a=labels[i], b=labels[j]; if(a.x0<b.x1 && a.x1>b.x0 && a.y0<b.y1 && a.y1>b.y0) ov++; }
          const map=document.getElementById('wmNpcMap').getBoundingClientRect();
          const stage=document.getElementById('wmStage').getBoundingClientRect();
          const centers=pins.map(b=>{ const r=b.getBoundingClientRect(); return { id:b.getAttribute('data-npc'), x:Math.round(r.left+r.width/2), y:Math.round(r.top+r.height/2) }; });
          const outside=labels.filter(l=> l.x0 < map.left-1 || l.x1 > map.right+1 || l.y0 < map.top-1 || l.y1 > map.bottom+1).length;
          return { panel: !!p && p.style.display!=='none', title: (document.getElementById('wmNpcTitle')||{}).textContent, pins: pins.length, labels: labels, centers: centers, overlap: ov, outside: outside, stageRect: [Math.round(stage.left),Math.round(stage.top),Math.round(stage.width),Math.round(stage.height)], mapRect: [Math.round(map.left),Math.round(map.top),Math.round(map.width),Math.round(map.height)], state: window.__JIU3D__.v5642.npcs().wm }; }""")
        res['worldmap'] = wm
        chk('[지도] 현재 맵 NPC 패널 + 이름 라벨 핀 4개', wm['panel'] and wm['pins'] == 4 and all(l['text'] for l in wm['labels']), wm['title'])
        chk('[지도] NPC 라벨 겹침 0 · 맵 밖 이탈 0', wm['overlap'] == 0 and wm['outside'] == 0, {'overlap': wm['overlap'], 'outside': wm['outside'], 'labels': wm['labels']})
        chk('[지도] 월드맵 디오라마(지역 핀) 영역 유지', wm['stageRect'][3] >= 150, wm['stageRect'])
        pg.screenshot(path=OUT + '/s_npc_worldmap.png', timeout=30000)
        # 핀 클릭 → 툴팁
        pin = wm['centers'][0]
        pg.mouse.click(pin['x'], pin['y'])
        pg.wait_for_timeout(300)
        tip2 = pg.evaluate("()=>{ const el=document.getElementById('v5642NpcTip'); return { on: !!(el && el.classList.contains('on')), text: el ? el.innerText : null }; }")
        res['tip_worldmap'] = tip2
        chk('[지도] NPC 핀 클릭 → 툴팁', tip2['on'], tip2)
        pg.evaluate("()=>{ try{ document.getElementById('btnWorldMapClose').click(); }catch(e){} return 1; }"); pg.wait_for_timeout(400)

        # ── 원정 모달 (#84320 · #84334) ────────────────────────────────
        pg.evaluate("()=>{ try{ window.__JIU3D__.debugCloseAll && window.__JIU3D__.debugCloseAll(); }catch(e){} return 1; }")
        added = pg.evaluate("()=>window.__JIU3D__.pickTestAddCompanions(88).length")
        res['addedCompanions'] = added
        pg.wait_for_timeout(500)
        pg.evaluate("()=>{ try{ document.getElementById('btnExped').click(); }catch(e){} return 1; }")
        pg.wait_for_timeout(900)
        exp = pg.evaluate("""()=>{ const b=document.getElementById('sheetBody'); const tb=document.getElementById('expedTopBar'); const go=document.getElementById('expedGoBtn'); const tg=document.getElementById('expedRosterToggle');
          return { sheet: (window.__JIU3D__.state||{}).sheet||null, hasTop: !!tb, topY: tb?Math.round(tb.getBoundingClientRect().top):null, goText: go?go.textContent:null, goDisabled: go?go.disabled:null, toggle: tg?tg.textContent:null, rosterBox: !!document.getElementById('expedRosterBox'), chips: document.querySelectorAll('#expedRosterBox .pm-chip').length, selChips: document.querySelectorAll('#expedSelChips .etb-chip').length, scrollTop: b?b.scrollTop:null, bodyH: b?b.clientHeight:null, scrollH: b?b.scrollHeight:null }; }""")
        res['exped_collapsed'] = exp
        chk('원정 상단 출격 바 존재 · 0명 비활성', exp['hasTop'] and exp['goText'] == '원정 보내기 (0/3)' and exp['goDisabled'] is True, exp)
        chk('원정 88명 명단 기본 접힘 · [명단 보기 (88명) ▾] 토글', exp['rosterBox'] is False and exp['chips'] == 0 and exp['toggle'] == '명단 보기 (88명) ▾', exp['toggle'])
        chk('원정 상단 바 = 스크롤 0 지점', exp['scrollTop'] == 0 and exp['topY'] is not None, {'topY': exp['topY']})
        pg.screenshot(path=OUT + '/s_exped_collapsed.png', timeout=30000)
        # 원탭 자동 선택(전투력순) → 3명 선택 · 보내기 활성
        pg.click('#expedTopBar [data-act="exped-autofill"][data-by="power"]'); pg.wait_for_timeout(700)
        e2 = pg.evaluate("""()=>{ const go=document.getElementById('expedGoBtn'); const tg=document.getElementById('expedRosterToggle'); return { goText: go.textContent, goDisabled: go.disabled, selChips: Array.from(document.querySelectorAll('#expedSelChips .etb-chip')).map(b=>b.textContent), rosterBox: !!document.getElementById('expedRosterBox'), toggle: tg.textContent, scrollTop: document.getElementById('sheetBody').scrollTop }; }""")
        res['exped_autofill'] = e2
        chk('원탭 자동 선택 → 1~3명 칩 + [원정 보내기 (N/3)] 활성', e2['selChips'] and e2['goText'].endswith('(' + str(len(e2['selChips'])) + '/3)') and e2['goDisabled'] is False and e2['rosterBox'] is False, e2)
        pg.screenshot(path=OUT + '/s_exped_selected.png', timeout=30000)
        # 명단 펼치기
        pg.click('#expedRosterToggle'); pg.wait_for_timeout(700)
        e3 = pg.evaluate("""()=>{ const b=document.getElementById('expedRosterBox'); const go=document.getElementById('expedGoBtn'); const tg=document.getElementById('expedRosterToggle'); return { rosterBox: !!b, chips: document.querySelectorAll('#expedRosterBox .pm-chip').length, toggle: tg.textContent, goText: go.textContent, scrollTop: document.getElementById('sheetBody').scrollTop, topY: Math.round(document.getElementById('expedTopBar').getBoundingClientRect().top) }; }""")
        res['exped_expanded'] = e3
        chk('명단 보기 펼침 — 88명 칩 렌더 · 토글 [명단 접기 ▴]', e3['rosterBox'] and e3['chips'] == 88 and '명단 접기' in (e3['toggle'] or '') and '▴' in (e3['toggle'] or ''), {'chips': e3['chips'], 'toggle': e3['toggle']})
        pg.screenshot(path=OUT + '/s_exped_expanded.png', timeout=30000)
        # 접기
        pg.click('#expedRosterToggle'); pg.wait_for_timeout(500)
        e4 = pg.evaluate("()=>({ rosterBox: !!document.getElementById('expedRosterBox'), toggle: document.getElementById('expedRosterToggle').textContent, selChips: document.querySelectorAll('#expedSelChips .etb-chip').length, goText: document.getElementById('expedGoBtn').textContent })")
        res['exped_collapsed_again'] = e4
        chk('명단 접기 → 다시 숨김(선택 유지)', e4['rosterBox'] is False and e4['selChips'] >= 1, e4)
        # 상단 버튼으로 원정 출발 (스크롤 0)
        pg.evaluate("()=>{ document.getElementById('sheetBody').scrollTop = 0; return 1; }"); pg.wait_for_timeout(200)
        before = pg.evaluate("()=>window.__JIU3D__.v5642.exped()")
        pg.click('#expedGoBtn'); pg.wait_for_timeout(1200)
        after = pg.evaluate("()=>window.__JIU3D__.v5642.exped()")
        res['exped_send'] = {'before': before, 'after': after}
        chk('상단 [원정 보내기] 클릭 → 즉시 원정 출발 (스크롤 0)', after['teams'] == before['teams'] + 1 and after['goText'] == '원정 보내기 (0/3)' and after['goDisabled'] is True, {'before': before, 'after': after})
        pg.screenshot(path=OUT + '/s_exped_sent.png', timeout=30000)

        res['errs'] = S.errs[:20]; res['bad'] = S.bad[:20]
        chk('콘솔 오류 0', len(S.errs) == 0, S.errs[:4])
        chk('404 0', len(S.bad) == 0, S.bad[:4])
    except Exception as e:
        import traceback; traceback.print_exc(); res['fatal'] = str(e)
        res['errs'] = S.errs[:20]; res['bad'] = S.bad[:20]
    finally:
        try: S.close()
        except Exception: pass
httpd.shutdown()
res['fails'] = fails; res['allPass'] = (len(fails) == 0 and 'fatal' not in res)
print('\nSUMMARY fails', fails, 'errs', res.get('errs'), 'bad', res.get('bad'))
json.dump(res, open(HERE + '/probe_npc_exped.json', 'w'), ensure_ascii=False, indent=1)
