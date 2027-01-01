#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.39 P0 #82379 E2E (데스크톱 실제 마우스) — [🧪 물약] 회전 휠 · [🧭 소문] 사냥터 유도 회전 휠 · [아지트]."""
import sys, os, json, time, traceback
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.tmp/syslibs/usr/lib/x86_64-linux-gnu')
os.environ['TMPDIR'] = '/workspace/.tmp/v5639-chrome'
os.makedirs(os.environ['TMPDIR'], exist_ok=True)
ROOT = '/workspace/work/jiu-3d-test-ghpages'
sys.path.insert(0, ROOT + '/shots_v5_6_32/_work')
from harness import sync_playwright, start_server, Session

RAW = ROOT + '/shots_v5_6_39/raw'
PORT = 8988
res = {'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'checks': [], 'shots': []}


def main():
    def ck(n, ok, d=None):
        res['checks'].append({'name': n, 'ok': bool(ok), 'detail': d}); print(('PASS ' if ok else 'FAIL ') + n, str(d)[:230], flush=True)
        return ok
    with sync_playwright() as p:
        httpd = start_server(PORT, ROOT)
        s = Session(p, port=PORT, viewport=(1440, 810))
        pg = s.pg
        def ev(js, a=None): return pg.evaluate(js, a) if a is not None else pg.evaluate(js)
        def box(sel): return ev("(s)=>{ const e=document.querySelector(s); if(!e) return null; const r=e.getBoundingClientRect(); return {x:r.left+r.width/2,y:r.top+r.height/2,w:r.width,h:r.height,left:r.left,top:r.top}; }", sel)
        def shot(name):
            pg.wait_for_timeout(150)
            for i in range(4):
                try: pg.screenshot(path=f'{RAW}/{name}.png', timeout=30000); res['shots'].append(name); print('SHOT', name, flush=True); return True
                except Exception as e: print('RETRY', i, str(e)[:60], flush=True); pg.wait_for_timeout(700)
            return False
        def wait(ms): pg.wait_for_timeout(ms)
        try:
            s.boot('wheels39')
            ev("()=>{ try{ window.__JIU3D__.setAuto(false); window.__JIU3D__.debugNoSpawn(true); }catch(e){} return 1; }")
            wait(1400)
            g0 = ev("()=>window.__JIU3D__.v5639.dom()")
            ck('W00_buttons_bound', g0['rumorBtnBound'] is True and g0['potBtnBound'] is True and g0['agitBtnBound'] is True and g0['rumorWheel'] is None, {'dom': g0})

            # ═══ A. [🧭 소문] 버튼 — 실제 클릭 ═══
            gb0 = ev("()=>window.__JIU3D__.v5639.dom().gameT"); wait(1000); gb1 = ev("()=>window.__JIU3D__.v5639.dom().gameT")
            base_rate = gb1 - gb0
            b = box('#btnRumor'); pg.mouse.click(b['x'], b['y']); wait(900)
            t0 = ev("()=>window.__JIU3D__.v5639.dom().gameT")
            rw = ev("()=>window.__JIU3D__.v5638.rumorWheel()"); dom = ev("()=>window.__JIU3D__.v5639.dom()")
            nodes = ev("()=>document.querySelectorAll('#rwRing .jw-node').length")
            card = ev("()=>document.getElementById('rwCard').innerText")
            wait(700)
            t1 = ev("()=>window.__JIU3D__.v5639.dom().gameT")
            ck('W01_rumor_click_opens_wheel', dom['rumorWheel'] and dom['rumorWheel']['hidden'] is False and dom['rumorWheel']['display'] != 'none' and rw['open'] is True and rw['count'] == 30 and nodes == 30,
               {'open': rw['open'], 'count': rw['count'], 'nodes': nodes, 'dom': dom['rumorWheel']})
            ck('W02_rumor_card_content', '권장 Lv.' in card and '싸우면서 가기' in card and '그냥 이동' in card and '순간이동' in card, card.replace('\n', ' | ')[:200])
            ck('W03_game_continues_while_wheel', dom['playing'] is True and (t1 - t0) > 0.04 and (t1 - t0) >= base_rate * 0.3, {'t0': t0, 't1': t1, 'base_rate': round(base_rate, 3)})
            shot('v5639_wheel_rumor_open')
            # 휠 드래그 회전 (실제 마우스 드래그)
            wb = box('#rwRingWrap'); cx, cy = wb['x'], wb['y']
            idx0 = rw['idx']
            pg.mouse.move(cx, cy); pg.mouse.down(); pg.mouse.move(cx - 45, cy - 40, steps=5); pg.mouse.move(cx - 90, cy - 55, steps=5); pg.mouse.up(); wait(500)
            rw1 = ev("()=>window.__JIU3D__.v5638.rumorWheel()")
            ck('W04_rumor_drag_rotates', rw1['idx'] != idx0 and ev("()=>document.getElementById('rwRing').style.transform").startswith('rotate'), {'idx0': idx0, 'idx1': rw1['idx'], 'cur': (rw1['current'] or {}).get('title')})
            # 마우스 휠 이벤트 회전
            pg.mouse.move(cx, cy); pg.mouse.wheel(0, 120); wait(350)
            rw2 = ev("()=>window.__JIU3D__.v5638.rumorWheel()")
            ck('W05_rumor_mousewheel_steps', rw2['idx'] == (rw1['idx'] + 1) % 30, {'from': rw1['idx'], 'to': rw2['idx']})
            # 노드 클릭 선택 (실제 클릭)
            nd = box('#rwRing .jw-node[data-i="0"]')
            pg.mouse.click(nd['x'], nd['y']); wait(450)
            rw3 = ev("()=>window.__JIU3D__.v5638.rumorWheel()")
            ck('W06_rumor_node_click_selects', rw3['idx'] == 0 and (rw3['current'] or {}).get('zoneId') == 'pier_meadow', {'idx': rw3['idx'], 'cur': (rw3['current'] or {}).get('title')})

            # A1) 같은 맵 · ⚔ 싸우면서 가기
            pg.mouse.click(*[box('#rumorWheel [data-rw="go"][data-mode="fight"]')[k] for k in ('x', 'y')]); wait(900)
            rwA = ev("()=>window.__JIU3D__.v5638.rumorWheel()"); trA = ev("()=>window.__JIU3D__.v5639.travel()"); domA = ev("()=>window.__JIU3D__.v5639.dom()")
            pos0 = ev("()=>window.__JIU3D__.v5639.state().leader")
            wait(2200)
            trA2 = ev("()=>window.__JIU3D__.v5639.travel()"); pos1 = ev("()=>window.__JIU3D__.v5639.state().leader")
            moved = pos0 and pos1 and (abs(pos1['x'] - pos0['x']) + abs(pos1['z'] - pos0['z']) > 0.15)
            ck('W07_rumor_fight_same_map_moves', rwA['open'] is False and domA['rumorWheel']['hidden'] is True and rwA['lastAct'] and rwA['lastAct']['mode'] == 'fight' and rwA['lastAct']['zoneId'] == 'pier_meadow'
               and trA['v5625'] and trA['v5625']['active'] is True and trA['v5625']['mode'] == 'fight' and moved,
               {'lastAct': rwA['lastAct'], 'v5625': trA['v5625'], 'travelled': (trA2.get('v5625') or {}).get('travelled'), 'moved': moved})

            # A2) 같은 맵 · ➤ 그냥 이동 (idx 5 orc_forest)
            pg.mouse.click(b['x'], b['y']); wait(700)
            nd = box('#rwRing .jw-node[data-i="5"]'); pg.mouse.click(nd['x'], nd['y']); wait(400)
            rwT = ev("()=>window.__JIU3D__.v5638.rumorWheel()")
            pg.mouse.click(*[box('#rumorWheel [data-rw="go"][data-mode="rush"]')[k] for k in ('x', 'y')]); wait(800)
            rwB = ev("()=>window.__JIU3D__.v5638.rumorWheel()"); trB = ev("()=>window.__JIU3D__.v5639.travel()")
            ck('W08_rumor_rush_same_map', rwT['idx'] == 5 and rwB['lastAct'] and rwB['lastAct']['mode'] == 'rush' and rwB['lastAct']['zoneId'] == 'orc_forest' and trB['v5625'] and trB['v5625']['active'] is True and trB['v5625']['mode'] == 'rush',
               {'lastAct': rwB['lastAct'], 'v5625': trB['v5625']})

            # A3) 다른 맵 · ➤ 그냥 이동 → 자동 경유 이동 (idx 6 = bridge br_west)
            pg.mouse.click(b['x'], b['y']); wait(700)
            nd = box('#rwRing .jw-node[data-i="6"]'); pg.mouse.click(nd['x'], nd['y']); wait(400)
            pg.mouse.click(*[box('#rumorWheel [data-rw="go"][data-mode="rush"]')[k] for k in ('x', 'y')]); wait(900)
            rwC = ev("()=>window.__JIU3D__.v5638.rumorWheel()"); trC = ev("()=>window.__JIU3D__.v5639.travel()")
            ck('W09_rumor_rush_cross_map_autotravel', rwC['lastAct'] and rwC['lastAct']['mapKey'] == 'bridge' and rwC['lastAct']['mode'] == 'rush' and trC['autoTravel'] is not None and trC['autoTravel']['targetMap'] == 'bridge' and trC['manualDest'] is not None,
               {'lastAct': rwC['lastAct'], 'autoTravel': trC['autoTravel'], 'manualDest': trC['manualDest']})

            # A4) 다른 맵 · 순간이동 (idx 6 bridge → 500 루멘 즉시 워프)
            g = ev("()=>({ lumen0: window.__JIU3D__.v5639.grant({ lumen: 5000, teleportScrolls: 3 }).lumen })")
            pg.mouse.click(b['x'], b['y']); wait(700)
            nd = box('#rwRing .jw-node[data-i="6"]'); pg.mouse.click(nd['x'], nd['y']); wait(400)
            pg.mouse.click(*[box('#rumorWheel [data-rw="go"][data-mode="teleport"]')[k] for k in ('x', 'y')]); wait(3200)
            rwD = ev("()=>window.__JIU3D__.v5638.rumorWheel()"); stD = ev("()=>window.__JIU3D__.v5639.state()"); trD = ev("()=>window.__JIU3D__.v5639.travel()")
            ck('W10_rumor_teleport_cross_map', rwD['lastAct'] and rwD['lastAct']['mode'] == 'teleport' and stD['map'] == 'bridge' and stD['zone'] == 'br_west' and trD['lastTeleport'] and trD['lastTeleport']['cost'] == 500 and trD['lastTeleport']['mapKey'] == 'bridge',
               {'lastAct': rwD['lastAct'], 'map': stD['map'], 'zone': stD['zone'], 'lastTeleport': trD['lastTeleport']})
            shot('v5639_wheel_rumor_teleported_bridge')

            # A5) 보스 소문 (idx 8 br_mideast) — '직접 확인' → 확인창 → '들어간다'
            pg.mouse.click(b['x'], b['y']); wait(800)
            nd = box('#rwRing .jw-node[data-i="8"]'); pg.mouse.click(nd['x'], nd['y']); wait(450)
            rwE0 = ev("()=>window.__JIU3D__.v5638.rumorWheel()")
            la0 = rwE0['lastAct']
            bossBtn = box('#rumorWheel [data-rw="bossgo"]')
            pg.mouse.click(bossBtn['x'], bossBtn['y']); wait(450)
            rwE1 = ev("()=>window.__JIU3D__.v5638.rumorWheel()"); cfm = box('#rumorWheel [data-rw="bossok"]')
            trE1 = ev("()=>window.__JIU3D__.v5639.travel()")
            ck('W11_boss_rumor_requires_confirm', rwE0['current'] and rwE0['current'].get('isBossRumor') is True and rwE0['idx'] == 8 and rwE1['confirm'] is True and cfm is not None
               and rwE1['open'] is True and rwE1['lastAct'] and la0 and rwE1['lastAct']['at'] == la0['at']
               and not (trE1['v5625'] and trE1['v5625']['zoneId'] == 'br_mideast' and trE1['v5625']['active']),
               {'idx': rwE0['idx'], 'confirm': rwE1['confirm'], 'lastActUnchanged': bool(rwE1['lastAct'] and la0 and rwE1['lastAct']['at'] == la0['at']), 'v5625': trE1['v5625']})
            pg.mouse.click(cfm['x'], cfm['y']); wait(700)
            rwE2 = ev("()=>window.__JIU3D__.v5638.rumorWheel()"); trE2 = ev("()=>window.__JIU3D__.v5639.travel()")
            ck('W12_boss_rumor_confirm_travels', rwE2['open'] is False and rwE2['lastAct'] and rwE2['lastAct']['boss'] is True and rwE2['lastAct']['mode'] == 'fight' and trE2['v5625'] and trE2['v5625']['active'] is True and trE2['v5625']['zoneId'] == 'br_mideast',
               {'lastAct': rwE2['lastAct'], 'v5625': trE2['v5625']})

            # A6) 닫기 버튼 & 배경 탭
            pg.mouse.click(b['x'], b['y']); wait(600)
            cb = box('#rumorWheel .jw-close'); pg.mouse.click(cb['x'], cb['y']); wait(350)
            c1 = ev("()=>window.__JIU3D__.v5638.rumorWheel().open")
            pg.mouse.click(b['x'], b['y']); wait(500)
            pg.mouse.click(18, 18); wait(350)
            c2 = ev("()=>window.__JIU3D__.v5638.rumorWheel().open")
            ck('W13_rumor_close_button_and_shade', c1 is False and c2 is False, {'btn': c1, 'shade': c2})
            ev("()=>{ try{ window.__JIU3D__.v5639.travel(); }catch(e){} return 1; }")

            # ═══ B. [🧪 물약] 버튼 — 실제 클릭 (짧게 탭 = 즉시 복용) ═══
            ev("()=>{ window.__JIU3D__.v5639.grant({ pots: { red: 20, hi: 10, clear: 10, green: 5 }, potCfg: { auto: true, hp: 55, mp: 50, red: true, hi: true, clear: true, green: true } }); window.__JIU3D__.v5639.setHp(0.30); return 1; }")
            b = box('#btnPot')
            pg.mouse.click(b['x'], b['y']); wait(650)
            pwA = ev("()=>window.__JIU3D__.v5638.potionWheel()"); domB = ev("()=>window.__JIU3D__.v5639.dom()")
            ck('W14_potion_short_tap_quick_use', pwA['open'] is False and domB['potionWheel'] is None or (domB['potionWheel'] and domB['potionWheel']['hidden'] is True), {'pw': pwA})
            ck('W15_potion_short_tap_used_one_no_old_pop', pwA['lastQuick'] and pwA['lastQuick']['ok'] is True and pwA['pots']['hi'] == 9 and domB['potionPop'] is not None and domB['potionPop']['hidden'] is True,
               {'lastQuick': pwA['lastQuick'], 'pots': pwA['pots'], 'pop': domB['potionPop']})

            # B1) 길게 누르기 = 회전 휠 열기
            pg.mouse.move(b['x'], b['y']); pg.mouse.down(); wait(450); pg.mouse.up(); wait(600)
            pwB = ev("()=>window.__JIU3D__.v5638.potionWheel()"); domC = ev("()=>window.__JIU3D__.v5639.dom()")
            pnodes = ev("()=>document.querySelectorAll('#pwRing .jw-node').length")
            pcard = ev("()=>document.getElementById('pwCard').innerText")
            ck('W16_potion_long_press_opens_wheel', pwB['open'] is True and domC['potionWheel'] and domC['potionWheel']['hidden'] is False and domC['potionWheel']['display'] != 'none' and pnodes == 4 and '자동' in pcard and domC['potionPop']['hidden'] is True,
               {'open': pwB['open'], 'nodes': pnodes, 'dom': domC['potionWheel'], 'card': pcard.replace('\n', ' | ')[:160]})
            shot('v5639_wheel_potion_open')
            # B2) 복용 1개 버튼 (현재 idx 0 = green)
            k0 = pwB['idx']; pots0 = pwB['pots']
            ub = box('#potionWheel [data-pw="use"]'); pg.mouse.click(ub['x'], ub['y']); wait(450)
            pwC = ev("()=>window.__JIU3D__.v5638.potionWheel()")
            ck('W17_potion_wheel_use_one', pwC['pots']['green'] == pots0['green'] - 1, {'before': pots0['green'], 'after': pwC['pots']['green'], 'idx': k0})
            # B3) AUTO 토글 · 임계값 % · 전체 자동
            kb = box('#potionWheel [data-pw="kind"]'); pg.mouse.click(kb['x'], kb['y']); wait(350)
            pwD = ev("()=>window.__JIU3D__.v5638.potionWheel()")
            hb = box('#potionWheel [data-pw="hp"][data-v="65"]'); pg.mouse.click(hb['x'], hb['y']); wait(350)
            mb = box('#potionWheel [data-pw="mp"][data-v="60"]'); pg.mouse.click(mb['x'], mb['y']); wait(350)
            ab = box('#potionWheel [data-pw="auto"]'); pg.mouse.click(ab['x'], ab['y']); wait(350)
            pwE = ev("()=>window.__JIU3D__.v5638.potionWheel()")
            ck('W18_potion_wheel_settings_apply', pwD['potCfg']['green'] is False and pwE['potCfg']['hp'] == 65 and pwE['potCfg']['mp'] == 60 and pwE['potCfg']['auto'] is False,
               {'afterKind': pwD['potCfg'], 'afterHpMpAuto': pwE['potCfg']})
            # B4) 휠 드래그 회전 (오른쪽 180px → idx +1) & 마우스 휠 & 노드 클릭
            pwb = box('#pwRingWrap'); pcx, pcy = pwb['x'], pwb['y']
            idxP0 = pwE['idx']
            pg.mouse.move(pcx, pcy); pg.mouse.down(); pg.mouse.move(pcx + 90, pcy - 30, steps=5); pg.mouse.move(pcx + 182, pcy - 40, steps=6); pg.mouse.up(); wait(500)
            pwF = ev("()=>window.__JIU3D__.v5638.potionWheel()")
            ck('W19_potion_drag_rotates', pwF['idx'] == (idxP0 + 1) % 4, {'from': idxP0, 'to': pwF['idx'], 'transform': ev("()=>document.getElementById('pwRing').style.transform")})
            pg.mouse.move(pcx, pcy); pg.mouse.wheel(0, 120); wait(350)
            pwG = ev("()=>window.__JIU3D__.v5638.potionWheel()")
            ck('W20_potion_mousewheel_steps', pwG['idx'] == (pwF['idx'] + 1) % 4, {'from': pwF['idx'], 'to': pwG['idx']})
            ndp = box('#pwRing .jw-node[data-i="2"]'); pg.mouse.click(ndp['x'], ndp['y']); wait(400)
            pwH = ev("()=>window.__JIU3D__.v5638.potionWheel()")
            ck('W21_potion_node_click_selects', pwH['idx'] == 2, {'idx': pwH['idx']})
            # B5) 닫기
            pc = box('#potionWheel .jw-close'); pg.mouse.click(pc['x'], pc['y']); wait(350)
            pwI = ev("()=>window.__JIU3D__.v5638.potionWheel()"); domI = ev("()=>window.__JIU3D__.v5639.dom()")
            ck('W22_potion_close', pwI['open'] is False and domI['potionWheel']['hidden'] is True, {'open': pwI['open']})

            # ═══ C. [아지트] — 실제 클릭으로 3D 아지트(레거시 2D 방과 충돌 없음) ═══
            ba = box('#btnAgit'); pg.mouse.click(ba['x'], ba['y']); wait(1300)
            domJ = ev("()=>window.__JIU3D__.v5639.dom()")
            fr = ev("()=>{ const f=document.getElementById('agit3dFrame'); return f ? f.getAttribute('src') : null; }")
            ck('W23_agit_click_opens_3d_only', domJ['agit3dHidden'] is False and fr and 'hideout3d/index.html' in fr and domJ['hideoutRoomVisible'] is False, {'dom': domJ, 'iframe': fr})
            ev("()=>{ const b=document.getElementById('agit3dClose'); if(b) b.click(); return 1; }"); wait(500)
            domK = ev("()=>window.__JIU3D__.v5639.dom()")
            ck('W24_agit_close', domK['agit3dHidden'] is True and domK['hideoutRoomVisible'] is False, {'dom': domK})

            # ═══ D. 콘솔/404 ═══
            errs = [e for e in s.errs if 'WebGL' not in e and 'GPU stall' not in e]; bad = list(s.bad)
            aerr = ev("()=>window.__errors.slice(0,10)")
            ck('W25_console_errors_zero', len(errs) == 0 and len(aerr) == 0, {'errs': errs[:5], 'app': aerr})
            ck('W26_http_404_zero', len(bad) == 0, bad[:5])
        except Exception as e:
            traceback.print_exc(); res['exception'] = traceback.format_exc(); ck('EXC_unexpected', False, str(e)[:250])
        finally:
            try: s.close()
            except Exception: pass
            try: httpd.shutdown()
            except Exception: pass
    res['passed'] = sum(1 for c in res['checks'] if c['ok']); res['total'] = len(res['checks']); res['all_pass'] = res['passed'] == res['total']
    json.dump(res, open(ROOT + '/shots_v5_6_39/verify_v5639_wheels.json', 'w'), ensure_ascii=False, indent=1)
    print('WHEELS RESULT', res['passed'], '/', res['total'], 'ALL', res['all_pass'])


if __name__ == '__main__':
    main()
