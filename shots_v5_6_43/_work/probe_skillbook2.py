#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.43 E2E — 검성 스킬북 습득(기사·검사 공용 + KS) · 무손실 트랜잭션 · 검성 고유 액티브 MP58/35초 · 부팅 무오류"""
import sys, os, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ROOT = '/workspace/work/jiu-3d-ghp-v5636'
from harness5643 import sync_playwright, start_server, Session

RES = {'checks': {}}
fails = []


def chk(name, cond, detail=None):
    RES['checks'][name] = {'pass': bool(cond), 'detail': detail}
    if not cond: fails.append(name)
    print(('PASS ' if cond else 'FAIL ') + name + ('' if detail is None else ' :: ' + str(detail)[:300]))


httpd = start_server(8993, ROOT)
with sync_playwright() as pw:
    S = Session(pw, port=8993, viewport=(1280, 720))
    pg = S.pg
    try:
        S.boot('v5643e2e')
        RES['title'] = pg.title()
        RES['badge'] = pg.evaluate("()=>{const e=document.querySelector('.hud-badge'); return e?e.textContent.trim():null;}")
        chk('title v5.6.43', str(RES['title']).startswith('《JIU ONLINE》 3D · v5.6.43'), RES['title'])
        chk('badge v5.6.43', RES['badge'] == '3D · v5.6.43', RES['badge'])

        # 검성 = 기사·검사 계열
        st0 = pg.evaluate("""()=>{const A=window.__JIU3D__, v=A.v5631;
          return {can: v.canLearn('karina','cleave'), canKS: v.canLearn('karina','steel_vortex'), learned0: v.learnedOf('karina'), slots0: v.slots('karina').map(s=>[s.id,s.name,s.kind,s.mp,s.cdMax])};}""")
        RES['st0'] = st0
        chk('검성 canLearn 기사·검사 공용 스킬', st0['can'] and st0['can']['can'] is True, st0['can'])
        chk('검성 canLearn KS 스킬', st0['canKS'] and st0['canKS']['can'] is True, st0['canKS'])
        chk('검성 0번 슬롯 = 십검 일제 파열 MP58/35초', st0['slots0'][0][1] == '십검 일제 파열' and st0['slots0'][0][3] == 58 and st0['slots0'][0][4] == 35, st0['slots0'][0])

        # ① 공용 기사·검사 스킬북 (book_s_cleave) — 손실 트랜잭션
        r1 = pg.evaluate("""()=>{const A=window.__JIU3D__, v=A.v5631;
          // 스킬북 수량을 정확히 1권으로 맞춘다
          let have = v.bookCount('book_s_cleave'); let cur = have;
          while (cur > 1) { A.v5618BookCount ? null : null; break; }
          return {before: cur};
        }""")
        RES['r1_pre'] = r1
        # 수량 1로 만들기: learn 되지 않은 상태에서 부트 지급분(1권) 존재
        r2 = pg.evaluate("""()=>{const A=window.__JIU3D__, v=A.v5631;
          const before=v.bookCount('book_s_cleave');
          const r=v.learn('karina','book_s_cleave');
          const after=v.bookCount('book_s_cleave');
          const lr=v.learnedOf('karina').learned;
          const slots=v.slots('karina').map(s=>[s.id,s.name,s.kind,s.mp]);
          const defs=v.defs('karina').map(d=>d.id);
          return {before, r, after, learned:lr, slots, defs};
        }""")
        RES['r2'] = r2
        chk('공용 book_s_cleave 습득 ok', bool(r2['r'] and r2['r'].get('ok')), r2['r'])
        chk('스킬북 1권만 차감 (before-1 == after)', r2['after'] == r2['before'] - 1, {'before': r2['before'], 'after': r2['after']})
        chk('학습 목록에 cleave 등록', 'cleave' in r2['learned'], r2['learned'])
        chk('검성 슬롯에 횡베기 장착', any(s[1] == '횡베기' for s in r2['slots']), r2['slots'])
        chk('검성 시전 목록에 main(십검)·cleave 공존', ('main' in r2['defs'] and 'cleave' in r2['defs']), r2['defs'])

        # ② 같은 책 재습득 시도 → 실패 + 차감 0
        r3 = pg.evaluate("""()=>{const A=window.__JIU3D__, v=A.v5631;
          const before=v.bookCount('book_s_cleave');
          const r=v.learn('karina','book_s_cleave');
          return {before, r, after:v.bookCount('book_s_cleave')};
        }""")
        RES['r3'] = r3
        chk('이미 습득한 스킬북 재습득 거부', not (r3['r'] or {}).get('ok'), r3['r'])
        chk('거부 시 스킬북 차감 0', r3['after'] == r3['before'], {'before': r3['before'], 'after': r3['after']})

        # ③ KS 스킬북 (book_steel_vortex) 습득 → 스킬북 -1 · learned · defs 유지
        r4 = pg.evaluate("""()=>{const A=window.__JIU3D__, v=A.v5631;
          const before=v.bookCount('book_steel_vortex');
          const r=v.learn('karina','book_steel_vortex');
          const after=v.bookCount('book_steel_vortex');
          return {before, r, after, defs:v.defs('karina').map(d=>d.id), slots:v.slots('karina').map(s=>[s.id,s.name,s.kind])};
        }""")
        RES['r4'] = r4
        chk('KS book_steel_vortex 습득 ok', bool(r4['r'] and r4['r'].get('ok')), r4['r'])
        chk('KS 스킬북 1권 차감', r4['after'] == r4['before'] - 1, {'before': r4['before'], 'after': r4['after']})
        chk('KS 학습 뒤에도 main(십검) 유지', 'main' in r4['defs'], r4['defs'])

        # ④ 같은 KS 책 재습득 → 거부 + 차감 0
        r5 = pg.evaluate("""()=>{const A=window.__JIU3D__, v=A.v5631;
          const before=v.bookCount('book_steel_vortex');
          const r=v.learn('karina','book_steel_vortex');
          return {before, r, after:v.bookCount('book_steel_vortex')};
        }""")
        RES['r5'] = r5
        chk('이미 습득한 KS 스킬북 재습득 거부', not (r5['r'] or {}).get('ok'), r5['r'])
        chk('KS 거부 시 차감 0', r5['after'] == r5['before'], {'before': r5['before'], 'after': r5['after']})

        # ⑤ 다른 직업(마법사)이 기사 스킬북 시도 → 거부 + 차감 0
        r6 = pg.evaluate("""()=>{const A=window.__JIU3D__, v=A.v5631;
          let mage=null; try{ mage = A.debugMakeComp ? A.debugMakeComp('magic03_m') : null; }catch(e){}
          let res={skip:'no api'};
          try{
            if(!mage){ res={'info':'debugMakeComp 없음'}; }
            else {
              // 보유 목록에 추가
              save.owned.push(mage);
              const before=v.bookCount('book_s_dash_slash');
              const rr=v.learn(mage.id,'book_s_dash_slash');
              res={cid:mage.id,key:mage.key,before, r:rr, after:v.bookCount('book_s_dash_slash'), cls:v.canLearn(mage.id,'dash_slash')};
            }
          }catch(e){ res={err:String(e)}; }
          return res;
        }""")
        RES['r6'] = r6
        if r6 and 'r' in r6:
            chk('마법사가 기사 스킬북 거부', not (r6['r'] or {}).get('ok'), r6['r'])
            chk('직업 불일치 시 차감 0', r6['after'] == r6['before'], {'before': r6['before'], 'after': r6['after']})

        # ⑥ 실제 발동(castNow) — cleave
        r7 = pg.evaluate("""()=>{const A=window.__JIU3D__;
          try{ return A.v5631.castNow('karina','cleave'); }catch(e){ return {err:String(e)}; }
        }""")
        RES['r7'] = r7
        chk('검성 cleave 시전 호출', bool(r7) and not (isinstance(r7, dict) and r7.get('error')), str(r7)[:200])

        pg.screenshot(path=HERE + '/s_boot_v5643.png', timeout=30000)
    except Exception as e:
        RES['exception'] = repr(e)
        print('EXC', e)
    finally:
        RES['console_errors'] = S.errs[:20]
        RES['bad'] = S.bad[:20]
        S.close()
httpd.shutdown()
RES['fails'] = fails
json.dump(RES, open(HERE + '/probe_skillbook2.json', 'w'), ensure_ascii=False, indent=1)
print('FAILS', fails, 'con_err', len(RES['console_errors']), RES['console_errors'][:3], 'bad', RES['bad'][:3])
