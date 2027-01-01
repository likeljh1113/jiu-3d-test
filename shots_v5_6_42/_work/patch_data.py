#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.42 patch — 데이터/모듈: 신규 스킬 15종 · 화룡 등록 · 여정 40줄 병합 · v5.6.42 모듈 · 버전/캐시버스터"""
import os, json, re
ROOT = '/workspace/work/jiu-3d-ghp-v5636'
P = ROOT + '/index.html'
HERE = os.path.dirname(os.path.abspath(__file__))
ADEN = '/workspace/work/aden-idle-rpg'
s = open(P, encoding='utf-8').read()

def rep(old, new, cnt=1, tag=''):
    global s
    n = s.count(old)
    assert n == cnt, f'[{tag}] {n} != {cnt} :: {old[:140]!r}'
    s = s.replace(old, new)
    print('ok', tag)

# ══════════════════════════════════════════════════════════════════
# 1) 버전 — 제목 · 배지 · 시트 킥커 · 탭 제목 함수 · 캐시버스터 5641→5642
# ══════════════════════════════════════════════════════════════════
rep('<title>《JIU ONLINE》 3D · v5.6.41 · 태초의 섬</title>', '<title>《JIU ONLINE》 3D · v5.6.42 · 태초의 섬</title>', 1, 'title')
rep('<span class="hud-badge">3D · v5.6.41</span>', '<span class="hud-badge">3D · v5.6.42</span>', 1, 'badge')
rep('<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.41</div>', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.42</div>', 1, 'kicker')
rep("const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.41 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.41 · ' + label);",
    "const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.42 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.42 · ' + label);", 1, 'doc title')
n5641 = s.count('?v=5641')
s = s.replace('?v=5641', '?v=5642')
print('ok cachebust ?v=5641→5642 x', n5641)

# 화룡 발광 셰이더 스니펫 스크립트 태그 (본 스크립트 앞)
rep('<script src="assets/jiu3d_winter_story_v5640.js?v=5642"></script>\n',
    '<script src="assets/jiu3d_winter_story_v5640.js?v=5642"></script>\n<script src="assets/jiu3d_fire_dragon_emissive_v5642.js?v=5642"></script>\n', 1, 'emissive script tag')

# 여정/수다 데이터 캐시버스터
rep("const RUMOR_URL = 'assets/story_v5638/rumor_wheel_lines.json?v=5642';", "const RUMOR_URL = 'assets/story_v5638/rumor_wheel_lines.json?v=5642';", 1, 'rumor url (already 5642)')
rep("const CHATTER_URL = 'assets/story_v5638/companion_chatter_30.json?v=5638';", "const CHATTER_URL = 'assets/story_v5638/companion_chatter_30.json?v=5642';", 1, 'chatter url')
rep('data-rw="all">전체 33</button>', 'data-rw="all">전체 58</button>', 1, 'wheel all label')

# ══════════════════════════════════════════════════════════════════
# 2) V5631_SKILLS — 신규 15종 (직업별 9 + 일반 추가 5 + 전설 인페르노 1)
# ══════════════════════════════════════════════════════════════════
NEW_SKILLS = r"""
  /* ═══ v5.6.42 — 직업별 신규 3종 × 3직업 (쌍검·암살 / 궁수 / 마법사) ═══ */
  { id: 'reverse_slash', name: '역수 베기', tier: 'common', jobText: '쌍검·암살', jobs: ['쌍검·암살'], icon: 'assets/icons/icon_reverse.webp?v=5642', mp: 6, cdSec: 5, mult: 1.25, radius: 0.85, splash: 0.70, desc: '검을 뒤집어 쥐고 되돌아 나가는 백핸드 베기 — 1.25× · 전방 부채꼴 0.85u · 일반 스킬북', bookId: 'book_s_reverse_slash', sheet: 'reverse_slash_4x4_sheet.webp', sheetSize: 0.85 },
  { id: 'venom_fang', name: '독니 찌르기', tier: 'uncommon', jobText: '쌍검·암살', jobs: ['쌍검·암살'], icon: 'assets/icons/icon_venom.webp?v=5642', mp: 11, cdSec: 8, mult: 1.55, radius: 1.15, splash: 0, desc: '두 갈래 독니 궤적이 앞으로 파고들어 3초 독 도트 — 1.55× · 전방 1.15u · 매직 스킬북', bookId: 'book_s_venom_fang', sheet: 'venom_fang_4x4_sheet.webp', sheetSize: 0.95 },
  { id: 'backstep_ambush', name: '배후 습격', tier: 'rare', jobText: '쌍검·암살', jobs: ['쌍검·암살'], icon: 'assets/icons/icon_ambush.webp?v=5642', mp: 18, cdSec: 12, mult: 1.95, radius: 1.30, splash: 1.15, stun: 0.6, desc: '연기처럼 등뒤로 순간이동해 X자 급소를 가른다 — 1.95× · 지름 1.30u · 0.6초 경직 · 희귀 스킬북', bookId: 'book_s_backstep_ambush', sheet: 'backstep_ambush_4x4_sheet.webp', sheetSize: 1.30 },
  { id: 'rapid_shot', name: '속사', tier: 'common', jobText: '궁수', jobs: ['궁수'], icon: 'assets/icons/icon_rapid.webp?v=5642', mp: 6, cdSec: 5, mult: 1.20, radius: 1.9, splash: 0, desc: '시위를 놓자마자 다시 당겨 쏘는 빠른 2연발 — 1.20×(2히트) · 전방 1.9u · 일반 스킬북', bookId: 'book_s_rapid_shot', sheet: 'rapid_shot_4x4_sheet.webp', sheetSize: 1.0 },
  { id: 'fire_arrow', name: '불화살', tier: 'uncommon', jobText: '궁수', jobs: ['궁수'], icon: 'assets/icons/icon_fire_arrow.webp?v=5642', mp: 12, cdSec: 8, mult: 1.55, radius: 2.0, splash: 0, desc: '화살 끝에 옮겨 붙은 불꽃이 꽂힌 뒤에도 3초 타오른다 — 1.55× · 전방 2.0u · 매직 스킬북', bookId: 'book_s_fire_arrow', sheet: 'fire_arrow_4x4_sheet.webp', sheetSize: 1.10 },
  { id: 'gale_arrow', name: '강풍 화살', tier: 'rare', jobText: '궁수', jobs: ['궁수'], icon: 'assets/icons/icon_gale.webp?v=5642', mp: 19, cdSec: 13, mult: 1.90, radius: 2.3, splash: 1.05, kb: 0.55, desc: '휘몰아치는 강풍을 두른 화살이 꿰뚫고 밀어낸다 — 1.90× · 전방 2.3u · 0.55wu 넉백 · 희귀 스킬북', bookId: 'book_s_gale_arrow', sheet: 'gale_arrow_4x4_sheet.webp', sheetSize: 1.30 },
  { id: 'arcane_bolt', name: '비전 탄환', tier: 'common', jobText: '마법사', jobs: ['마법사'], icon: 'assets/icons/icon_arcane_bolt.webp?v=5642', mp: 7, cdSec: 5, mult: 1.25, radius: 1.9, splash: 0, desc: '손끝에서 뻗는 푸른 비전 탄환 한 발 — 1.25× · 전방 1.9u · 일반 스킬북', bookId: 'book_s_arcane_bolt', sheet: 'arcane_bolt_4x4_sheet.webp', sheetSize: 1.0 },
  { id: 'frost_spike', name: '얼음 송곳', tier: 'uncommon', jobText: '마법사', jobs: ['마법사'], icon: 'assets/icons/icon_frost_spike.webp?v=5642', mp: 12, cdSec: 8, mult: 1.55, radius: 1.8, splash: 0, desc: '뾰족한 서리 송곳이 박히며 2초 이동 30% 둔화 — 1.55× · 전방 1.8u · 매직 스킬북', bookId: 'book_s_frost_spike', sheet: 'frost_spike_4x4_sheet.webp', sheetSize: 1.0 },
  { id: 'arcane_burst', name: '비전 폭발', tier: 'rare', jobText: '마법사', jobs: ['마법사'], icon: 'assets/icons/icon_arcane_burst.webp?v=5642', mp: 20, cdSec: 13, mult: 1.95, radius: 1.6, splash: 1.45, stun: 0.7, desc: '모인 비전이 한 점에서 터지며 0.7초 경직 — 1.95× · 반경 1.6u · 희귀 스킬북', bookId: 'book_s_arcane_burst', sheet: 'arcane_burst_4x4_sheet.webp', sheetSize: 1.6 },
  /* ═══ v5.6.42 — 직업별 일반 추가 5종 (기사·암살자·궁수·마법사·창병) ═══ */
  { id: 'overhead_cleave', name: '내려치기', tier: 'common', jobText: '기사·검사', jobs: ['기사·검사'], icon: 'assets/icons/icon_overhead_cleave.webp?v=5642', mp: 5, cdSec: 4.5, mult: 1.25, radius: 0.95, splash: 0.75, desc: '검을 머리 위로 치켜들었다 수직으로 찍어 내린다 — 1.25× · 전방 0.95u · 일반 스킬북', bookId: 'book_s_overhead_cleave', sheet: 'overhead_cleave_4x4_sheet.webp', sheetSize: 0.95 },
  { id: 'cross_scratch', name: '교차 긋기', tier: 'common', jobText: '쌍검·암살', jobs: ['쌍검·암살'], icon: 'assets/icons/icon_cross_scratch.webp?v=5642', mp: 5, cdSec: 4.5, mult: 1.20, radius: 0.85, splash: 0.70, desc: '얇고 빠른 X자 두 번 긋기 — 1.20× · 전방 0.85u · 일반 스킬북', bookId: 'book_s_cross_scratch', sheet: 'cross_scratch_4x4_sheet.webp', sheetSize: 0.85 },
  { id: 'fan_shot', name: '부채 사격', tier: 'common', jobText: '궁수', jobs: ['궁수'], icon: 'assets/icons/icon_fan_shot.webp?v=5642', mp: 7, cdSec: 5.5, mult: 1.15, radius: 1.9, splash: 0.80, desc: '위·가운데·아래로 부챗살처럼 세 발을 흩뿌린다 — 1.15× · 전방 1.9u 부채 3발 · 일반 스킬북', bookId: 'book_s_fan_shot', sheet: 'fan_shot_4x4_sheet.webp', sheetSize: 1.05 },
  { id: 'arcane_pulse', name: '마력 파장', tier: 'common', jobText: '마법사', jobs: ['마법사'], icon: 'assets/icons/icon_common_arcane_pulse.webp?v=5642', mp: 6, cdSec: 5, mult: 1.20, radius: 1.5, splash: 0.90, desc: '앞으로 밀려 나가는 푸른 마력 파동 — 1.20× · 전방 1.5u · 일반 스킬북', bookId: 'book_s_arcane_pulse', sheet: 'common_arcane_pulse_sheet_4x4.webp', sheetSize: 1.2 },
  { id: 'spear_sweep', name: '수평 휩쓸기', tier: 'common', jobText: '창병', jobs: ['창병'], icon: 'assets/icons/icon_common_spear_sweep.webp?v=5642', mp: 6, cdSec: 5, mult: 1.25, radius: 1.15, splash: 0.95, desc: '창을 허리 높이로 넓게 쓸어 베는 반호 궤적 — 1.25× · 전방 1.15u · 일반 스킬북', bookId: 'book_s_spear_sweep', sheet: 'common_spear_sweep_sheet_4x4.webp', sheetSize: 1.15 },
  /* ═══ v5.6.42 — 전설 「인페르노」: 화룡 드랍 전설 마법 스킬북 (4×4 16f · 24fps · 2.60wu · f10 정점 백열 용암 대폭발) ═══ */
  { id: 'inferno', name: '인페르노', tier: 'legend', jobText: '마법사', jobs: ['마법사'], icon: 'assets/icons/icon_inferno.webp?v=5642', mp: 42, cdSec: 26, mult: 3.90, radius: 2.6, splash: 2.90, desc: '지면 흑요석 용암 균열 → 불꽃 화염 기둥·마그마 파편 → 정점 백열 용암 대폭발(2.60wu) · 3.20× · 반경 2.6wu · 전설 스킬북 (화룡 드랍)', bookId: 'book_s_inferno', sheet: 'inferno_4x4_sheet.webp', sheetSize: 2.60, dropBoss: 'fire_dragon' },
"""
rep("sheetSize: 2.60, dropBoss: 'winter_boss_dragon' },\n];", "sheetSize: 2.60, dropBoss: 'winter_boss_dragon' },\n" + NEW_SKILLS + "];", 1, 'V5631_SKILLS +15')

# ══════════════════════════════════════════════════════════════════
# 3) 🔥 화룡 3D — MODELS · MODEL_KEYS · RIGGED_KEYS · MOTION_CLASS
# ══════════════════════════════════════════════════════════════════
anchor_models = "  winter_boss_dragon:  { key: 'winter_boss_dragon',  label: '백야의 빙룡',     short: '백야의 빙룡',   sex: 'm', grade: 'monster', cm: 1381, base: 8.6300, nativeH: 0.4975, halfW: 0.500, rigged: true, eager: false, url: 'assets/winter_boss_dragon_h35_opt.glb',  bytes: 1262972, tris: 19950 },\n"
assert s.count(anchor_models) == 1, 'winter_boss_dragon model line'
FIRE_LINE = "  /* v5.6.42 🔥 화룡(Hwaryong) 3D — Tripo H3.5 20k + 크리처 리깅 51본 (0 크레딧 추가 · 원본 무손실 복사) + B안(×2.2) 마그마 자체 발광 셰이더 · 차기 용의 계곡(화산) 맵 배치 대기 */\n  fire_dragon:         { key: 'fire_dragon',         label: '화룡',            short: '화룡',           sex: 'm', grade: 'monster', cm: 1375, base: 8.5940, nativeH: 0.5013, halfW: 0.490, rigged: true, eager: false, url: 'assets/fire_dragon_h35_opt.glb', bytes: 1106108, tris: 19972 },\n"
s = s.replace(anchor_models, anchor_models + FIRE_LINE, 1); print('ok MODELS fire_dragon')

rep("'lulu_v5', 'winter_boss_dragon'];   // v5.6.41: 설원 전용 3D 6종 + 루루 v5 + 백야의 빙룡 ·",
    "'lulu_v5', 'winter_boss_dragon', 'fire_dragon'];   // v5.6.42: 화룡 · v5.6.41: 설원 전용 3D 6종 + 루루 v5 + 백야의 빙룡 ·", 1, 'MODEL_KEYS fire_dragon')
rep("'lulu_v5', 'winter_boss_dragon'];   // v5.6.41: 설원 전용 3D 6종 + 루루 v5 + 백야의 빙룡(8.630×)",
    "'lulu_v5', 'winter_boss_dragon', 'fire_dragon'];   // v5.6.42: 화룡(51본 · 8.594×) · v5.6.41: 설원 전용 3D 6종 + 루루 v5 + 백야의 빙룡(8.630×)", 1, 'RIGGED_KEYS fire_dragon')
rep("lulu_v5: 'mage', winter_boss_dragon: 'boss',\n};", "lulu_v5: 'mage', winter_boss_dragon: 'boss', fire_dragon: 'boss',   /* v5.6.42: 화룡 */\n};", 1, 'MOTION_CLASS fire_dragon')

# ══════════════════════════════════════════════════════════════════
# 4) 여정 휠 40줄 병합 — rumor_wheel_lines.json (+25 여정) · companion_chatter_30.json (+15 아지트 반응)
# ══════════════════════════════════════════════════════════════════
pack = json.load(open(f'{ADEN}/story_pack_20270101_journey_winter/journey_winter_40.json', encoding='utf-8'))

RJ = ROOT + '/assets/story_v5638/rumor_wheel_lines.json'
rj = json.load(open(RJ, encoding='utf-8'))
have = set(x['id'] for x in rj['rumors'])
added_j = 0
for j in pack['journeys']:
    if j['id'] in have: continue
    rj['rumors'].append(j); have.add(j['id']); added_j += 1
rum = rj['rumors']
c = rj.setdefault('counts', {})
c['total'] = len(rum)
c['uniqueZoneIds'] = len(set(x.get('zoneId') for x in rum))
c['uniqueTitles'] = len(set(x.get('title') for x in rum))
c['uniqueSpeakers'] = len(set(x.get('speaker') for x in rum))
bycat = {}; bytype = {}
for x in rum:
    bycat[x.get('category', '?')] = bycat.get(x.get('category', '?'), 0) + 1
    bytype[x.get('speakerType', '?')] = bytype.get(x.get('speakerType', '?'), 0) + 1
c['byCategory'] = bycat; c['bySpeakerType'] = bytype
c['bossRumorCount'] = sum(1 for x in rum if x.get('isBossRumor'))
c['teaserCount'] = sum(1 for x in rum if x.get('isTeaser'))
c['journeyWinterPackAdded'] = sum(1 for x in rum if str(x.get('id', '')).startswith('jw_'))
rj['title'] = '《JIU ONLINE》 하단 [여정] 회전 휠 — 여정 %d선 (v5.6.42 · 여정 25 + 아지트 반응 15 병합)' % len(rum)
rj['version'] = '1.1.0'
summ = rj.get('summary', '')
if 'v5.6.42' not in summ:
    summ = summ + ' v5.6.42: story_pack_20270101_journey_winter 여정 25선 병합(백야의 설원 13 · 거미굴 4 · 루멘 2 · 장비 던전 2 · 화룡 전설 4) → 총 %d선. 스포일러 잠금 유지(빙룡 토벌 전 루루 진실 비노출).' % len(rum)
rj['summary'] = summ
json.dump(rj, open(RJ, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok rumor_wheel_lines.json +%d → %d' % (added_j, len(rum)))

CJ = ROOT + '/assets/story_v5638/companion_chatter_30.json'
cj = json.load(open(CJ, encoding='utf-8'))
hr = pack['hideoutReactions']['lines']
haveL = set(x['id'] for x in cj['lines'])
added_h = 0
for ln in hr:
    if ln['id'] in haveL: continue
    cj['lines'].append(ln); haveL.add(ln['id']); added_h += 1
lines = cj['lines']
cc = cj.setdefault('counts', {})
cc['total'] = len(lines)
cc['daily'] = sum(1 for x in lines if x.get('mode') == 'daily')
cc['hideout'] = sum(1 for x in lines if x.get('mode') == 'hideout')
cc['winterReactionAdded'] = sum(1 for x in lines if str(x.get('id', '')).startswith('hr_'))
cc['characters'] = len(set(x.get('characterId') for x in lines))
cj['version'] = '1.1.0'
cs = cj.get('summary', '')
if 'v5.6.42' not in cs:
    cs = cs + ' v5.6.42: 아지트 동료 반응 15선(백야의 설원·거미굴·루멘/장비·화룡 전설) 병합 → 총 %d줄 (일상 %d : 아지트 %d).' % (len(lines), cc['daily'], cc['hideout'])
cj['summary'] = cs
json.dump(cj, open(CJ, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok companion_chatter_30.json +%d → %d' % (added_h, len(lines)))

# ══════════════════════════════════════════════════════════════════
# 5) v5.6.42 통합 모듈 append (마지막 </script> 앞)
# ══════════════════════════════════════════════════════════════════
MOD = open(HERE + '/v5642_module.js', encoding='utf-8').read()
tail = '\nboot();\n})();\n</script>\n</body>\n</html>\n'
assert s.endswith(tail), repr(s[-60:])
assert 'window.__JIU_V5642__' not in s
s = s[:-len(tail)] + '\n' + MOD + '\nboot();\n})();\n</script>\n</body>\n</html>\n'
print('ok module appended before boot()', len(MOD))

open(P, 'w', encoding='utf-8').write(s)
print('written', len(s))
