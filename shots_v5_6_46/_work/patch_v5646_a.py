#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.46 통합 패치 — 버전 5646 · P0 3맵 마스크 ver · cherry_v3 스폰 교정 · 세아 「성서의 찬가」·「은혜의 빛줄기」 · 「정령 소환」 5속성 · v5646 모듈."""
import io, os, json, time, shutil

ROOT = '/workspace/work/jiu-3d-ghp-v5636'
P = ROOT + '/index.html'
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = '/workspace/work/aden-idle-rpg'
s = io.open(P, encoding='utf-8').read()
ORIG_LEN = len(s)
LOG = []


def rep(tag, old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        raise SystemExit(f'[{tag}] expected {count} got {n} :: {old[:180]!r}')
    s = s.replace(old, new)
    LOG.append(tag)


# 백업 (원본 1회)
bk = HERE + '/index_v5645_BEFORE.html'
if not os.path.exists(bk):
    shutil.copyfile(P, bk)

# ── 1) 버전 · 캐시버스트 ────────────────────────────────────────────────────
rep('title', '<title>《JIU ONLINE》 3D · v5.6.45 · 태초의 섬</title>', '<title>《JIU ONLINE》 3D · v5.6.46 · 태초의 섬</title>')
rep('badge', '<span class="hud-badge">3D · v5.6.45</span>', '<span class="hud-badge">3D · v5.6.46</span>')
rep('kicker', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.45</div>', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.46</div>')
rep('doctitle', "state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.45 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.45 · ' + label)",
    "state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.46 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.46 · ' + label)")
n_v = s.count('?v=5645'); s = s.replace('?v=5645', '?v=5646'); LOG.append(f'?v=5645->5646 x{n_v}')

# ── 2) 04:05 새벽 당직 P0 3맵 교정 마스크 — MASK_SRC ver 5646 ───────────────
rep('mask.bridge', "bridge:     { dir: 'assets/maps/bridge_v1/',  meta: 'mask_meta.json', ver: '5644'",
    "bridge:     { dir: 'assets/maps/bridge_v1/',  meta: 'mask_meta.json', ver: '5646'")   # v5.6.46: 동측 화로 상판 덱 개통(61셀 단절 해제 · nav 2→1 · 하드 Flag 2→0)
rep('mask.silver', "silver_citadel: { dir: 'assets/maps/silver_v4/', meta: 'mask_meta.json', ver: '5634'",
    "silver_citadel: { dir: 'assets/maps/silver_v4/', meta: 'mask_meta.json', ver: '5646'")   # v5.6.46: s_temple 317셀 고립 해제 + 고립 섬 112→0 + 하드 Flag 2→0
rep('mask.highway', "highway:    { dir: 'assets/maps/gateway_v4/', meta: 'mask_meta.json', ver: '5645'",
    "highway:    { dir: 'assets/maps/gateway_v4/', meta: 'mask_meta.json', ver: '5646'")   # v5.6.46: 고립 섬 722→0

# ── 3) cherry_v3 P1 스폰 좌표 교정 (런타임 오버레이) ───────────────────────
rep('cherry.overlay', "const CONT_KEYS = CONT.keys;",
    """/* v5.6.46 — cherry_v3 P1 스폰 좌표 교정: cherry_south.zone_spawn/anchor0/camp0 (구 0.81278 · 0.70327 = 분홍 연못 물 위 walk=0) → 남쪽 잔디 (0.81278 · 0.75 · walk=255 실측 · shade 0) */
(function () { try { const C = CONT.maps && CONT.maps.cherry_path; if (!C || !C.zones) return; const z = C.zones.find(function (x) { return x.id === 'cherry_south'; }); if (z) { z.spawn = [0.81278, 0.75]; if (z.anchors && z.anchors[0]) z.anchors[0] = [0.81278, 0.75]; if (z.camps && z.camps[0]) { z.camps[0].u = 0.81278; z.camps[0].v = 0.75; } } window.__JIU_CONT_OVERLAY_5646__ = { cherry: !!(C && C.zones), cherrySpawn: z ? z.spawn : null, cherryAnchor0: z && z.anchors ? z.anchors[0] : null, cherryCamp0: z && z.camps ? { u: z.camps[0].u, v: z.camps[0].v } : null, at: Date.now() }; } catch (e) { try { (window.__errors = window.__errors || []).push('cont5646:' + (e && e.message)); } catch (e2) {} } })();
const CONT_KEYS = CONT.keys;""")

# ── 4) 히든 4호 성녀 「세아」 고유 「성서의 찬가」 (V5631_UNIQUES) ─────────
UNIQUE_ADD = """  /* ═══ v5.6.46 — 히든 4호 성녀 「세아」 고유 1개 (패시브 + 액티브 통합 · 패시브: 이중 동심원 벚꽃 성역 장판 + 공격 마법 70% · 기본 공격 +15% / 액티브: 유저 지정 부활 12시간) ═══ */
  { id: 'sea_hymn_of_scripture', name: '성서의 찬가', tier: 'unique', owner: 'sea', ownerName: '세아 · 히든', jobText: '마법사', icon: 'assets/icons/icon_sea_hymn.webp?v=5646', mp: 58, cdSec: 43200, passive: false,
    desc: '패시브 — 상시 이중 동심원 벚꽃 성역 장판 (진주 화이트 + 옅은 샴페인 골드 · 0.6°/s 회전 · 호흡) : 5m 이내 3초마다 아군 최대 HP 3% / 세아 본인 5% · 5~10m 이내 1.5% / 본인 3% · 활성화 시 5m 집중 축소 + 공격 마법 70% · 기본 공격 +15% · 액티브 — 유저 지정 부활 (12시간 실시간 쿨타임 · 즉시 자동 불가 · 추후 유저 간 거래 가능) · MP 58 · 4×4 16f 플립북' },
"""
rep('unique.sea', "];\n\n/* ── 2) 공용 스킬 32종", UNIQUE_ADD + "];\n\n/* ── 2) 공용 스킬 32종")

# ── 5) 마법사 공용 「은혜의 빛줄기」 · 「정령 소환」 (V5631_SKILLS) ─────────
SKILLS_ADD = """  /* ═══ v5.6.46 — 마법사 공용 신규 2종: 「은혜의 빛줄기」(생존기 · 쿨 45초) · 「정령 소환」(영웅+ 전용 5속성 소환) ═══ */
  { id: 'sea_grace_ray', name: '은혜의 빛줄기', tier: 'epic', jobText: '마법사', jobs: ['마법사'], icon: 'assets/icons/icon_sea_grace.webp?v=5646', mp: 24, cdSec: 45, mult: 1.00, radius: 0, splash: 0,
    desc: '마법사 공용 생존기 — 하늘에서 내려꽂히는 진주 화이트 수직 빛줄기 · 방어력(DEF) +5 · HP 60~90 회복 (세아 100%) · 일반 마법사 50% (방어 +2~3 · HP 30~45) · 쿨타임 45초 · 영웅 스킬북 · 4×4 16f 플립북', bookId: 'book_s_sea_grace_ray', sheet: 'sea_grace_4x4_sheet.webp', sheetSize: 2.2, graceRay: true },
  { id: 'spirit_summon', name: '정령 소환', tier: 'epic', jobText: '마법사', jobs: ['마법사'], icon: 'assets/icons/icon_spirit_summon.webp?v=5646', mp: 30, cdSec: 30, mult: 1.00, radius: 0, splash: 0,
    desc: '영웅 이상 마법사 전용 — 5속성(🔥 화염 · ⚡ 번개 · ❄️ 서리 · ✨ 신성 · 🌑 어둠) 중 습득 시 1종 랜덤 영구 각인 (세아는 어둠 제외 4속성) → 각인된 정령을 상시 소환 · 화염: 3초마다 파이볼 한 방 / 번개: 지속 기본 공격 + 감전 도트 / 서리: 3초마다 저계수 아이스 미사일 2방 + 둔화 / 신성: 30초마다 파티 방어 +5 · MR +10 (20초) + 세아 보유 시 번개 동일 1타 · 0.5× 공속 기본 공격 / 어둠: 35초마다 적 공격력 -5 (20초) · 영웅 스킬북', bookId: 'book_s_spirit_summon', sheet: null, sheetSize: 0, spiritSummon: true, epicPlusOnly: true },
"""
rep('skills.sea', "];\n\n/* 기존 스킬북 id → 메타 갱신", SKILLS_ADD + "];\n\n/* 기존 스킬북 id → 메타 갱신")

# ── 6) V5630_ART 자동 등록 — 전 플립북 ?v=5646 캐시버스트 ──────────────────
rep('art.bust', "url: 'assets/vfx/' + _sk.sheet + (_sk.id === 'rapid_shot' ? '?v=5646' : '')", "url: 'assets/vfx/' + _sk.sheet + '?v=5646'")

# ── 7) 적 이동 둔화(서리 정령) · 적 공격력 -5(어둠 정령) 반영 ──────────────
rep('enemy.strike', "damageAlly(t, e.atk * rand(0.9, 1.1), e.enemyLvl);", "damageAlly(t, v5646EnemyAtk(e) * rand(0.9, 1.1), e.enemyLvl);   /* v5.6.46: 어둠 정령 — 적 공격력 -5 (20초) */")
rep('enemy.tele', "const raw = (T.e.atk || 10) * T.dmgMul * rand(0.92, 1.08);", "const raw = v5646EnemyAtk(T.e) * T.dmgMul * rand(0.92, 1.08);   /* v5.6.46: 어둠 정령 -5 반영 */")
rep('enemy.chase', "const chase = E.speed * (E.chaseMul || 1.6) * (e._phase === 2 ? 1.30 : (e._phase === 1 ? 1.15 : 1));",
    "const chase = E.speed * (E.chaseMul || 1.6) * (e._phase === 2 ? 1.30 : (e._phase === 1 ? 1.15 : 1)) * v5646SlowFactor(e);   /* v5.6.46: 서리 정령 둔화 */")
rep('enemy.leash', "const _chase = E.speed * (E.chaseMul || 1.6);", "const _chase = E.speed * (E.chaseMul || 1.6) * v5646SlowFactor(e);")
rep('enemy.patrol', "const patrol = E.speed * (E.patrolMul || 0.42);", "const patrol = E.speed * (E.patrolMul || 0.42) * v5646SlowFactor(e);")

# ── 8) 전몰 명단 액션 — 성서의 찬가 유저 지정 부활 ────────────────────────
rep('sheetact.sea', "  if (act === 'revive-use') { useReviveScrollOnFallen(el.dataset.id); return true; }",
    "  if (act === 'revive-use') { useReviveScrollOnFallen(el.dataset.id); return true; }\n  if (act === 'v5646-sea-revive') { try { if (typeof window.v5646SeaRevive === 'function') window.v5646SeaRevive(el.dataset.id); } catch (eVR) {} return true; }   /* v5.6.46: 세아 「성서의 찬가」 유저 지정 부활 (12h · 자동 발동 없음) */")

# ── 9) 메인 루프 tick ───────────────────────────────────────────────────────
rep('loop.v5646', "  try { if (typeof window.v5645Tick === 'function') window.v5645Tick(rawDt, t); } catch (e45) { v56Err('v5645', e45); }   /* v5.6.45: 세아 부유 금장 성서 부유·성광 파티클 */",
    "  try { if (typeof window.v5645Tick === 'function') window.v5645Tick(rawDt, t); } catch (e45) { v56Err('v5645', e45); }   /* v5.6.45: 세아 부유 금장 성서 부유·성광 파티클 */\n  try { if (typeof window.v5646Tick === 'function') window.v5646Tick(rawDt, t); } catch (e46) { v56Err('v5646', e46); }   /* v5.6.46: 세아 성역 장판(회전·호흡·5m 축소·3초 힐) + 정령 소환 5속성 */")

# ── 10) JIU_ELEMENTAL_TINT 스니펫 + v5646 모듈 삽입 (boot 직전) ────────────
snip = io.open(SRC + '/preview_20270102_elementals_4_tint/tools/elementals_5_tint_snippet.js', encoding='utf-8').read()
mod = io.open(HERE + '/v5646_module.js', encoding='utf-8').read()
block = "\n/* ═════════════ v5.6.46 — JIU_ELEMENTAL_TINT (preview_20270102_elementals_4_tint/tools/elementals_5_tint_snippet.js · 0 크레딧 런타임 리컬러 스니펫 원문 이식) ═════════════ */\n" + snip + "\n" + mod + "\n"
rep('tail.insert', "\nboot();\n})();\n</script>", block + "\nboot();\n})();\n</script>")

io.open(P, 'w', encoding='utf-8').write(s)
json.dump({'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'log': LOG, 'origBytes': ORIG_LEN, 'bytes': len(s.encode('utf-8'))}, open(HERE + '/patch_v5646_a.json', 'w'), ensure_ascii=False, indent=1)
print('OK', len(LOG), 'edits; bytes', ORIG_LEN, '->', len(s.encode('utf-8')))
for l in LOG: print(' -', l)
