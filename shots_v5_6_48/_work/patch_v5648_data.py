#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.48 데이터 패치 — town_npcs_data.js (태초 3인 개명·7인 대화 일러 dialog2d·망각의 주문서 정리) ·
   story_v5638/rumor_wheel_lines.json 화자 개명 · jiu3d_continent_v5621.js 포탈 arrive +6h 교정."""
import io, json, os, re

ROOT = '/workspace/work/jiu-3d-ghp-v5636'
LOG = []

# ── A) town_npcs_data.js ────────────────────────────────────────────────────
P = ROOT + '/assets/town_npcs_data.js'
s = io.open(P, encoding='utf-8').read()


def rep(tag, old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        raise SystemExit(f'[{tag}] expected {count} got {n} :: {old[:200]!r}')
    s = s.replace(old, new)
    LOG.append(tag)


# 1) 태초 3인 개명 (#88164) + 2D 바스트업 누끼 교체
rep('ti.potion', """      name: '미나', nameplate: '물약 상인 미나', title: '잡화 상점 주인 미나', place: '여관/잡화 큰집 왼쪽 아래 나무 문 앞',   /* v5.6.31: ① 태초의 섬 NPC 고유 이름 · v5.6.38 2902/#81268 재배치 */
      x: 768, y: 618, unarmed: true, dialog2d: 'assets/npc_2d/npc_mina_dialog_2d_cutout.webp',   /* v5.6.38: 맨손 + 말 걸면 2D 대화 일러스트 */""",
    """      name: '베스', nameplate: '물약 상인 베스', title: '잡화 상점 주인 베스', place: '여관/잡화 큰집 왼쪽 아래 나무 문 앞',   /* v5.6.48 #88164: 미나 → 베스 (중세 개명) · v5.6.38 2902/#81268 재배치 */
      x: 768, y: 618, unarmed: true, dialog2d: 'assets/npc_2d/npc_beth_clean.webp',   /* v5.6.48: 글래머3 구도 바스트업 클린 누끼 (864×1152) */""")
rep('ti.skillbook', """      name: '도현', nameplate: '스킬북 상인 도현', title: '우물가 이야기꾼 도현', place: '서고 천막 바로 앞 흙길',   /* v5.6.31 · v5.6.38 재배치 */
      x: 591, y: 616, unarmed: true, dialog2d: 'assets/npc_2d/npc_dohyeon_dialog_2d_cutout.webp',   /* v5.6.38: 맨손 + 2D 대화 일러스트 */""",
    """      name: '톰', nameplate: '스킬북 상인 톰', title: '우물가 이야기꾼 톰', place: '서고 천막 바로 앞 흙길',   /* v5.6.48 #88164: 도현 → 톰 (중세 개명) · v5.6.38 재배치 */
      x: 591, y: 616, unarmed: true, dialog2d: 'assets/npc_2d/npc_tom_clean.webp',   /* v5.6.48: 글래머3 구도 바스트업 클린 누끼 (864×1152) */""")
rep('ti.weapon', """      name: '철수', nameplate: '무기 상인 철수', title: '마을 대장장이 철수', place: '대장장이 앞 모루 옆',   /* v5.6.31 · v5.6.38 재배치 */
      x: 534, y: 733, unarmed: true, dialog2d: 'assets/npc_2d/npc_cheolsu_dialog_2d_cutout.webp',   /* v5.6.38: 맨손 + 2D 대화 일러스트 */""",
    """      name: '보브', nameplate: '무기 상인 보브', title: '마을 대장장이 보브', place: '대장장이 앞 모루 옆',   /* v5.6.48 #88164: 철수 → 보브 (중세 개명) · v5.6.38 재배치 */
      x: 534, y: 733, unarmed: true, dialog2d: 'assets/npc_2d/npc_bob_clean.webp',   /* v5.6.48: 글래머3 구도 바스트업 클린 누끼 (864×1152) */""")

# 2) 백은 4인 dialog2d (mkCitadelNpc 반환에 추가)
rep('cit.mk', """      verified: true, placeholder: false,
      greeting: def.greeting
    };
  }
  var CITADEL_NPCS = [""",
    """      verified: true, placeholder: false,
      unarmed: !!def.unarmed, dialog2d: def.dialog2d || null,   /* v5.6.48: 전 NPC 좌측 50% 풀하이트 2D 바스트업 */
      greeting: def.greeting
    };
  }
  var CITADEL_NPCS = [""")
rep('sc.potion', """      modelKey: 'magic06_f_mage', glb: 'assets/magic06_f_mage_h35_opt.glb', glbBytes: 916024, sex: 'f', heightCm: 162,
      greeting: '백은 마을의 약재는 한결 깊은 향이 나지요. 성채 사냥엔 좋은 물약이 필수예요.'""",
    """      modelKey: 'magic06_f_mage', glb: 'assets/magic06_f_mage_h35_opt.glb', glbBytes: 916024, sex: 'f', heightCm: 162,
      dialog2d: 'assets/npc_2d/npc_elena_clean.webp',   /* v5.6.48: 물약 상인 엘레나 — 글래머3 바스트업 정밀 누끼 */
      greeting: '백은 마을의 약재는 한결 깊은 향이 나지요. 성채 사냥엔 좋은 물약이 필수예요.'""")
rep('sc.skillbook', """      modelKey: 'rare02_f_lord', glb: 'assets/rare02_f_lord_h35_opt.glb', glbBytes: 958296, sex: 'f', heightCm: 165,
      greeting: '성채의 기록은 분수 곁에 보관되어 있습니다. 오늘 펼쳐 볼 마법서를 골라 보시겠어요?'""",
    """      modelKey: 'rare02_f_lord', glb: 'assets/rare02_f_lord_h35_opt.glb', glbBytes: 958296, sex: 'f', heightCm: 165,
      dialog2d: 'assets/npc_2d/npc_vivian_clean.webp',   /* v5.6.48: 스킬북 상인 비비안(섹시 교수님) — 글래머3 바스트업 정밀 누끼 */
      greeting: '성채의 기록은 분수 곁에 보관되어 있습니다. 오늘 펼쳐 볼 마법서를 골라 보시겠어요?'""")
rep('sc.scroll', """      modelKey: 'irin', glb: 'assets/irin_h35_opt.glb', glbBytes: 1002484, sex: 'f', heightCm: 168,
      greeting:""",
    """      modelKey: 'irin', glb: 'assets/irin_h35_opt.glb', glbBytes: 1002484, sex: 'f', heightCm: 168,
      dialog2d: 'assets/npc_2d/npc_irin_scroll_cutout.webp',   /* v5.6.48: 주문서 상인 이린 전용 바스트업 누끼 (아린 플레이어블 누끼 절대 사용 금지!) */
      greeting:""")
rep('sc.weapon', """      modelKey: 'rare01_m_lord', glb: 'assets/rare01_m_lord_h35_opt.glb', glbBytes: 985780, sex: 'm', heightCm: 180,
      greeting: '성채 대장간에 들어온 물건들은 격이 다릅니다. 희귀한 무기가 걸릴 때도 있지요.'""",
    """      modelKey: 'rare01_m_lord', glb: 'assets/rare01_m_lord_h35_opt.glb', glbBytes: 985780, sex: 'm', heightCm: 180,
      dialog2d: 'assets/npc_2d/npc_marcus_weapon.webp',   /* v5.6.48: 무기 상인 마르쿠스 — 바스트업 누끼 (WebP 변환 탑재) */
      greeting: '성채 대장간에 들어온 물건들은 격이 다릅니다. 희귀한 무기가 걸릴 때도 있지요.'""")
rep('town.comment', "      returnAnchor: { x: 768, y: 618 },   // v5.6.38: 물약 상인 미나 새 자리 (여관 큰집 문 앞 흙길) — 자동 귀환 목적지",
    "      returnAnchor: { x: 768, y: 618 },   // v5.6.48: 물약 상인 베스(구 미나) 자리 (여관 큰집 문 앞 흙길) — 자동 귀환 목적지")
# 3) 망각의 주문서 — ▤(📜) 기호 · (v5.6.32) 개발자 버전 태그 제거 (#3011)
rep('obliv.item', "{ id: 'sc_oblivion', key: 'oblivion', name: '📜 망각의 주문서', price: 30000, icon: 'scroll_oblivion', desc: '공용 스킬 1개 망각 — 전설·히든 고유 스킬 제외 (v5.6.32)' }",
    "{ id: 'sc_oblivion', key: 'oblivion', name: '망각의 주문서', price: 30000, icon: 'scroll_oblivion', desc: '공용 스킬 1개 망각 — 전설·히든 고유 스킬 제외' }")
rep('obliv.note', "note: '귀환 40 · 순간이동 100 · 망각의 주문서 30,000 · 젤 30,000 · 세공석 30,000 · 장신구 40,000 · 데이 50,000 루멘 (#73180 · v5.6.32 망각의 주문서)'",
    "note: '귀환 40 · 순간이동 100 · 망각의 주문서 30,000 · 젤 30,000 · 세공석 30,000 · 장신구 40,000 · 데이 50,000 루멘 (#73180)'")
io.open(P, 'w', encoding='utf-8').write(s)
print('town_npcs_data.js OK', len(LOG))

# ── B) story_v5638/rumor_wheel_lines.json — 화자 개명 ───────────────────────
P2 = ROOT + '/assets/story_v5638/rumor_wheel_lines.json'
r = io.open(P2, encoding='utf-8').read()
for old, new in [('잡화 상점 주인 미나', '잡화 상점 주인 베스'), ('마을 대장장이 철수', '마을 대장장이 보브'), ('우물가 이야기꾼 도현', '우물가 이야기꾼 톰'), ('스킬북 상인 도현', '스킬북 상인 톰')]:
    c = r.count(old)
    if c != 1:
        raise SystemExit(f'[rumor] {old} count {c}')
    r = r.replace(old, new)
json.loads(r)
io.open(P2, 'w', encoding='utf-8').write(r)
print('rumor_wheel_lines.json OK')

# ── C) jiu3d_continent_v5621.js — 포탈 arrive +6시간 정반대 교정 ──────────────
P3 = ROOT + '/assets/jiu3d_continent_v5621.js'
cjs = io.open(P3, encoding='utf-8').read()
old = '"arrive":{"map":"silver_citadel","u":0.32438,"v":0.45455}'
n = cjs.count(old)
if n != 2:
    raise SystemExit(f'[portal] expected 2 got {n}')
# highway(동단 3시) → silver(서단 9시): 도착지 = silver 서단 포탈(0.0032, 0.5229)에서 r=650 밖(0.0292, 0.5229)
cjs = cjs.replace(old, '"arrive":{"map":"silver_citadel","u":0.0292,"v":0.5229}')
io.open(P3, 'w', encoding='utf-8').write(cjs)
print('continent portal arrive fixed x2')
