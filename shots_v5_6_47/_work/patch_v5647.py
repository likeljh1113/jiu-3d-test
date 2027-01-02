#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.47 통합 패치 — 버전 5647 · ① 내장 무기 스킵(P0 무기 2개 완치) · ② 세아 벚꽃 성역 동료 대사팩 20줄 실배선 · ③ 성녀 세아로 새 게임/리더 체험."""
import io, os, shutil

ROOT = '/workspace/work/jiu-3d-ghp-v5636'
P = ROOT + '/index.html'
HERE = os.path.dirname(os.path.abspath(__file__))
s = io.open(P, encoding='utf-8').read()
LOG = []


def rep(tag, old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        raise SystemExit(f'[{tag}] expected {count} got {n} :: {old[:200]!r}')
    s = s.replace(old, new)
    LOG.append(tag)


bk = HERE + '/index_v5646_BEFORE.html'
if not os.path.exists(bk):
    shutil.copyfile(P, bk)

# ── 1) 버전 · 캐시버스트 ────────────────────────────────────────────────────
rep('title', '<title>《JIU ONLINE》 3D · v5.6.46 · 태초의 섬</title>', '<title>《JIU ONLINE》 3D · v5.6.47 · 태초의 섬</title>')
rep('badge', '<span class="hud-badge">3D · v5.6.46</span>', '<span class="hud-badge">3D · v5.6.47</span>')
rep('kicker', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.46</div>', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.47</div>')
rep('doctitle', "state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.46 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.46 · ' + label)",
    "state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.47 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.47 · ' + label)")
n_v = s.count('?v=5646'); s = s.replace('?v=5646', '?v=5647'); LOG.append(f'?v=5646->5647 x{n_v}')

# ── 2) 내장 무기(Baked Weapon) 스킵 — P0 '무기 2개' 완치 ─────────────────────
rep('baked.def', "function jobWeaponOf(key) { return JOB_WEAPON[key] || null; }",
    """function jobWeaponOf(key) { return JOB_WEAPON[key] || null; }
/* ═══ v5.6.47 P0 (2027-01-02 09:05 캐릭터·몬스터 3D 감사 TOP 1) — 내장 무기 모델 10종: 몸(SkinnedMesh)에 무기를 박은 채 들어와 '맨손 A포즈 + 독립 소켓' 철칙을 어긴 모델.
   · 아래 모델은 JOB_WEAPON 에 직업이 적혀 있어도 attachJobWeapon() 이 런타임 무기를 «부착하지 않는다»(스킵 분기) → 내장 무기 1개만 남는다.
   · 감사 실측 이중 부착 4명: 카리나(낫 내장 + 지팡이 6,500 tris) · 로웬(장검+방패 내장 + 대검 6,999) · 세레나(장검 내장 + 대검 6,999) · 모르가스(대검 내장, morgas_boss GLB 공유 + 대검 6,999).
   · 나머지 6종(고블린·코볼트·스켈레톤·스켈레톤 병사·설원 코볼트·설원의 트롤)은 JOB_WEAPON 미등록이지만 같은 규칙으로 방어한다. */
const BAKED_WEAPON_KEYS = {
  karina: '낫 + 망토 내장',
  rowen: '장검 + 방패 내장',
  serena: '장검 내장',
  morgas: '대검 내장 (morgas_boss GLB 공유)',
  morgas_boss: '대검 내장 (morgas 와 GLB 공유)',
  goblin: '단검 내장',
  kobalt: '창 내장',
  skeleton: '장검 내장',
  skeleton_soldier: '장검 + 방패 내장',
  snowfield_kobold: '창 + 단검 내장',
  snowfield_troll: '철퇴 내장'
};
function hasBakedWeapon(key) { return !!(key && Object.prototype.hasOwnProperty.call(BAKED_WEAPON_KEYS, key)); }
function bakedWeaponLabel(key) { return hasBakedWeapon(key) ? BAKED_WEAPON_KEYS[key] : null; }""")

rep('baked.skip', """    if (!rig || !rig.info || !rig.info.bones || !rig.root) return null;
    const kind = jobWeaponOf(key);
    if (!kind) return null;
    if (rig.root.userData && rig.root.userData._jobWeapon) return rig.weapons || null;""",
    """    if (!rig || !rig.info || !rig.info.bones || !rig.root) return null;
    /* v5.6.47 P0: 내장 무기 모델은 런타임 무기 부착 스킵 — '무기 2개' 완치 (내장 무기만 유지 · rig.weapons = []) */
    const _modelKey = rig.kind || key;
    const _bakedKey = hasBakedWeapon(_modelKey) ? _modelKey : (hasBakedWeapon(key) ? key : null);
    if (_bakedKey) {
      rig.weapons = [];
      rig.weaponSkip = { key: _bakedKey, modelKey: _modelKey, weaponKey: key || null, label: BAKED_WEAPON_KEYS[_bakedKey], reason: 'baked-weapon' };
      try { rig.root.userData = rig.root.userData || {}; rig.root.userData._jobWeapon = '__baked__'; rig.root.userData._jobWeapons = []; rig.root.userData._jobWeaponSkipped = rig.weaponSkip; } catch (eU) {}
      try { const w = (window.__v5647WeaponSkip = window.__v5647WeaponSkip || { n: 0, byKey: {} }); w.n++; w.byKey[_bakedKey] = (w.byKey[_bakedKey] || 0) + 1; } catch (eL) {}
      return null;
    }
    const kind = jobWeaponOf(key);
    if (!kind) return null;
    if (rig.root.userData && rig.root.userData._jobWeapon) return rig.weapons || null;""")

# ── 3) 설정 시트 — 성녀 세아로 새 게임 시작 / 세아를 리더로 체험 ─────────────
rep('sheet.btn', """    '<button class="btn" id="btnDemo30" type="button" data-act="v5634-demo30" style="border-color:rgba(242,206,110,.85);color:#ffe9a8">⚡ [전원 Lv.30 · 던전 체험]</button>' +""",
    """    '<button class="btn" id="btnDemo30" type="button" data-act="v5634-demo30" style="border-color:rgba(242,206,110,.85);color:#ffe9a8">⚡ [전원 Lv.30 · 던전 체험]</button>' +
    '<button class="btn" id="btnSeaNewGame" type="button" data-act="v5647-sea-newgame" style="border-color:rgba(246,206,224,.95);color:#ffd9e6">🕊️ [성녀 세아로 새 게임 시작]</button>' +
    '<button class="btn" id="btnSeaLeader" type="button" data-act="v5647-sea-leader" style="border-color:rgba(246,206,224,.7);color:#ffe9f2">🕊️ [세아를 리더로 — 현재 세이브 체험]</button>' +""")

rep('sheet.desc', "  html += v5613SettingsHtml();   // v5.6.13: [픽미업 · 하드코어 모드] 토글 (기본값 OFF 안전)",
    """  html += '<div class="empty-small" style="padding:6px;line-height:1.5">· <b>[성녀 세아로 새 게임 시작]</b> — 현재 v5 저장을 <b>jiu3d_v5_save_prev</b>에 1회 백업하고, <b>[태초의] 성녀 세아 Lv.1</b> 단독으로 새로 출발합니다. 가챠 확률·풀 변경 없음(세아는 랜덤 추첨 제외 그대로 · 시작 리더 전용).<br>· <b>[세아를 리더로 — 현재 세이브 체험]</b> — 진행(레벨·경험치·장비·동료·루멘)은 그대로 두고 리더 슬롯만 성녀 세아로 바꿉니다.</div>';
  html += v5613SettingsHtml();   // v5.6.13: [픽미업 · 하드코어 모드] 토글 (기본값 OFF 안전)""")

# ── 4) 메인 루프 tick — v5647Tick ───────────────────────────────────────────
rep('tick', "  try { if (typeof window.v5646Tick === 'function') window.v5646Tick(rawDt, t); } catch (e46) { v56Err('v5646', e46); }   /* v5.6.46: 세아 성역 장판(회전·호흡·5m 축소·3초 힐) + 정령 소환 5속성 */",
    "  try { if (typeof window.v5646Tick === 'function') window.v5646Tick(rawDt, t); } catch (e46) { v56Err('v5646', e46); }   /* v5.6.46: 세아 성역 장판(회전·호흡·5m 축소·3초 힐) + 정령 소환 5속성 */\n  try { if (typeof window.v5647Tick === 'function') window.v5647Tick(rawDt, t); } catch (e47) { v56Err('v5647', e47); }   /* v5.6.47: 세아 벚꽃 성역 동료 대사 20줄 (말풍선·동료 대화 스트립·대화 타임라인) */")

# ── 5) v5647 모듈 (파일 → 인라인) ──────────────────────────────────────────
MOD = io.open(HERE + '/v5647_module.js', encoding='utf-8').read()
rep('module', "\n\nboot();\n})();\n</script>", MOD + "\nboot();\n})();\n</script>")

io.open(P, 'w', encoding='utf-8').write(s)
io.open(HERE + '/patch_v5647_log.txt', 'w', encoding='utf-8').write('\n'.join(LOG) + f'\nlen {len(s)}\n')
print('OK', len(LOG), 'edits · bytes', len(s))
for t in LOG:
    print('  -', t)
