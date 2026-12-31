#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.21 → v5.6.22 패치 (0 크레딧)
  · 버전 범프 title/hud-badge/sheet-kicker/updateZoneUi/A.v5622
  · MASK_SRC ver 5621→5622 (수정 마스크 캐시 버스팅)
  · 대륙 6맵 그늘·가림·X-ray 활성 (끝없는 대교·벚꽃길·안개숲 포함)
  · 3D 대륙 필드 보스 리스폰 쿨타임 = 2D v90 정본 BOSS_ZONE_RESPAWN_SEC
    (등대지기·버그베어 우두머리·모르가나·고블린 대족장 = 1지역 2h · 지역 보스 ③ 8h · ④ 16h)
    + 처치 기록 + localStorage(세이브 contBossCd 서브객체 · 새 키 0) 저장/복원 + 보스/월드맵 안내 표기
"""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
IDX = ROOT / "index.html"
s = IDX.read_text(encoding="utf-8")
orig = s
reps = []


def rep(name, old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        print(f"[FAIL] {name}: expected {count} occurrence(s), found {n}")
        sys.exit(1)
    s = s.replace(old, new, count)
    reps.append(name)


# ── 1) 버전 범프 ─────────────────────────────────────────────
rep("title", "<title>《JIU ONLINE》 3D · v5.6.21 · 태초의 섬</title>", "<title>《JIU ONLINE》 3D · v5.6.22 · 태초의 섬</title>")
rep("badge", '<span class="hud-badge">3D · v5.6.21</span>', '<span class="hud-badge">3D · v5.6.22</span>')
rep("kicker", '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.21</div>', '<div class="sheet-kicker">《JIU ONLINE》 3D · v5.6.22</div>')
rep("zoneUi", "const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.21 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.21 · ' + label);",
    "const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.22 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.22 · ' + label);")

# ── 2) MASK_SRC ver 5621 → 5622 ──────────────────────────────
rep("maksrc_ver", "ver: '5621',", "ver: '5622',", count=6)

# ── 3) 대륙 6맵 X-ray/가림 활성 ──────────────────────────────
rep("occlusion_on",
    "  const on = state.playing && state.openingDone && state.view === 'battle' && (state.map === 'island' || state.map === 'duel_arena' || state.map === 'highway' || state.map === 'silver_citadel');",
    "  const on = state.playing && state.openingDone && state.view === 'battle' && (state.map === 'island' || state.map === 'duel_arena' || state.map === 'highway' || state.map === 'silver_citadel' || isContMap(state.map));   // v5.6.22: 대륙 6맵(끝없는 대교·벚꽃길·안개숲 포함) 그늘·가림·X-ray")

# ── 4) 대륙 필드 보스 리스폰 쿨타임 시스템 ──────────────────
old_cb = """const contBossState = { map: null, slots: [] };
function resetContBosses() { for (const b of contBossState.slots) if (b.e && !b.e._removed) { try { removeEnemy(b.e); } catch (e) {} } contBossState.slots = []; contBossState.map = null; }
function initContBosses() {
  contBossState.map = state.map; contBossState.slots = [];
  const D = CONT.maps[state.map]; if (!D) return;
  for (const b of (D.bosses || [])) {
    if (!ENEMY_DEFS[b.kind]) continue;
    contBossState.slots.push({ def: b, e: null, respawnT: 1.0 });
  }
}
function updateContBosses(dt) {
  if (!isContMap(state.map)) return;
  if (contBossState.map !== state.map) initContBosses();
  for (const sl of contBossState.slots) {
    if (sl.e && (sl.e.dying || sl.e._removed || enemies.indexOf(sl.e) < 0)) { sl.e = null; sl.respawnT = 300; }
    if (sl.e) continue;
    if (sl.respawnT > 0) { sl.respawnT -= dt; if (sl.respawnT > 0) continue; }
    const x = worldXFromBgU(sl.def.u); let z = zFromBgV(sl.def.v); if (z == null) z = 0;
    const e = spawnEnemy(sl.def.kind, { x: x, z: z });
    if (e) { e.contBoss = true; e.contBossDef = sl.def; sl.e = e; }
    else sl.respawnT = 2.0;
  }
}"""
new_cb = """const contBossState = { map: null, slots: [] };
/* v5.6.22: 2D v90 정본 BOSS_ZONE_RESPAWN_SEC — 3D 대륙 필드 보스 리스폰 쿨타임 (1지역 2시간 → 6지역 64시간, ×2배)
   · 지역 보스 = 맵 지역 tier (① 2h · ② 4h · ③ 8h · ④ 16h)
   · 중간·미니 보스(등대지기 · 버그베어 우두머리 · 모르가나 · 고블린 대족장) = 1지역 tier 2h */
const BOSS_ZONE_RESPAWN_SEC = { 1: 7200, 2: 14400, 3: 28800, 4: 57600, 5: 115200, 6: 230400, 7: 14400, 8: 57600 };
const CONT_BOSS_TIER = { island: 1, catacomb: 2, silver_citadel: 3, fairy_forest: 4 };
function contBossKey(mapKey, def) { return mapKey + ':' + ((def && def.kind) || 'boss'); }
function contBossRespawnSec(mapKey, def) {
  if (def && def.role === 'region_boss') return BOSS_ZONE_RESPAWN_SEC[CONT_BOSS_TIER[mapKey] || 1] || 7200;
  return BOSS_ZONE_RESPAWN_SEC[1] || 7200;
}
function contBossCdRemainMs(mapKey, def) {
  try { const cd = save && save.contBossCd; const t = cd ? Number(cd[contBossKey(mapKey, def)]) || 0 : 0; return Math.max(0, t - Date.now()); } catch (e) { return 0; }
}
function fmtBossDur(ms) {
  const sec = Math.max(0, Math.ceil(ms / 1000));
  const h = Math.floor(sec / 3600), m2 = Math.floor((sec % 3600) / 60), s2 = sec % 60;
  if (h >= 1) return h + '시간' + (m2 > 0 ? ' ' + m2 + '분' : '');
  if (m2 >= 1) return m2 + '분';
  return s2 + '초';
}
function contBossNextText(mapKey, def) {
  const nm = (def && def.name) || (def && def.kind) || '보스';
  const rem = contBossCdRemainMs(mapKey, def);
  return rem > 0 ? ('⏳ ' + nm + ' 다음 출현 ' + fmtBossDur(rem) + ' 후') : ('💀 ' + nm + ' 출현 중');
}
function resetContBosses() { for (const b of contBossState.slots) if (b.e && !b.e._removed) { try { removeEnemy(b.e); } catch (e) {} } contBossState.slots = []; contBossState.map = null; }
function initContBosses() {
  contBossState.map = state.map; contBossState.slots = [];
  const D = CONT.maps[state.map]; if (!D) return;
  for (const b of (D.bosses || [])) {
    if (!ENEMY_DEFS[b.kind]) continue;
    const rem = contBossCdRemainMs(state.map, b);   // v5.6.22: 저장된 쿨타임이 남아 있으면 그만큼 늦게 출현
    contBossState.slots.push({ def: b, e: null, respawnT: rem > 0 ? rem / 1000 : 1.0 });
  }
}
function updateContBosses(dt) {
  if (!isContMap(state.map)) return;
  if (contBossState.map !== state.map) initContBosses();
  for (const sl of contBossState.slots) {
    if (sl.e && (sl.e.dying || sl.e._removed || enemies.indexOf(sl.e) < 0)) { sl.e = null; const remMs = contBossCdRemainMs(state.map, sl.def); sl.respawnT = remMs > 0 ? remMs / 1000 : contBossRespawnSec(state.map, sl.def); }
    if (sl.e) continue;
    if (sl.respawnT > 0) { sl.respawnT -= dt; if (sl.respawnT > 0) continue; }
    const remMs2 = contBossCdRemainMs(state.map, sl.def);
    if (remMs2 > 0) { sl.respawnT = remMs2 / 1000; continue; }
    const x = worldXFromBgU(sl.def.u); let z = zFromBgV(sl.def.v); if (z == null) z = 0;
    const e = spawnEnemy(sl.def.kind, { x: x, z: z });
    if (e) { e.contBoss = true; e.contBossDef = sl.def; sl.e = e; }
    else sl.respawnT = 2.0;
  }
}"""
rep("cont_boss_block", old_cb, new_cb)

# ── 5) killEnemy — 필드 보스 격파 시 쿨타임 기록 + 안내 ────
old_kill = """  if (E.boss) {
    if (E.roomBoss || state.map === 'boss_island' || state.map === 'boss_catacomb') {"""
new_kill = """  if (e.contBoss) {
    /* v5.6.22: 대륙 필드 보스 격파 — 2D v90 정본 BOSS_ZONE_RESPAWN_SEC 쿨타임 기록 + localStorage 영속 + 다음 출현 안내 */
    const _cdef = e.contBossDef || { kind: e.kind, name: E.name, role: (E && E.boss ? 'region_boss' : 'mid_boss') };
    const _csec = contBossRespawnSec(state.map, _cdef);
    try {
      if (!save.contBossCd || typeof save.contBossCd !== 'object' || Array.isArray(save.contBossCd)) save.contBossCd = {};
      save.contBossCd[contBossKey(state.map, _cdef)] = Date.now() + _csec * 1000;
      saveNow();
    } catch (err) {}
    for (const _sl of (contBossState.slots || [])) if (_sl.def && _sl.def.kind === _cdef.kind) { _sl.e = null; _sl.respawnT = _csec; }
    state.bossKills = (state.bossKills || 0) + 1;
    toast('🏆 ' + ((E && E.name) || _cdef.name || '필드 보스') + ' 격파! — 다음 출현 ⏳ ' + fmtBossDur(_csec * 1000) + ' 후', 'gold');
  } else if (E.boss) {
    if (E.roomBoss || state.map === 'boss_island' || state.map === 'boss_catacomb') {"""
rep("kill_enemy_contboss", old_kill, new_kill)

# ── 6) loadSave — contBossCd 서브객체 정리 ─────────────────
old_save = "  if (!s.heroSkills || typeof s.heroSkills !== 'object' || Array.isArray(s.heroSkills)) s.heroSkills = {};"
new_save = """  if (!s.heroSkills || typeof s.heroSkills !== 'object' || Array.isArray(s.heroSkills)) s.heroSkills = {};
  /* v5.6.22: 대륙 필드 보스 리스폰 쿨타임 (BOSS_ZONE_RESPAWN_SEC · 2D v90 정본) — 서브 객체 1개 (새 localStorage 키 0) */
  if (!s.contBossCd || typeof s.contBossCd !== 'object' || Array.isArray(s.contBossCd)) s.contBossCd = {};
  for (const _bk of Object.keys(s.contBossCd)) { const _vv = Math.floor(Number(s.contBossCd[_bk])); if (!Number.isFinite(_vv) || _vv <= 0) delete s.contBossCd[_bk]; else s.contBossCd[_bk] = _vv; }"""
rep("loadsave_contbosscd", old_save, new_save)

# ── 7) 월드맵 CSS ───────────────────────────────────────────
rep("wm_css",
    ".wm-pin[data-pos=\"north\"] .pin-lbl{top:calc(100% + 2px)}",
    ".wm-pin[data-pos=\"north\"] .pin-lbl{top:calc(100% + 2px)}\n"
    ".wm-pin .pin-lbl .pl-boss{display:block;font-style:normal;font-size:8px;font-weight:700;color:#ffd9a0;margin-top:1px;letter-spacing:-.02em}\n"
    ".wm-zone-panel .wm-boss-cd{grid-column:1/-1;display:flex;flex-wrap:wrap;gap:4px 10px;justify-content:center;padding:3px 2px 1px;font-size:10px;font-weight:800;color:#ffd9a0;line-height:1.3}")

# ── 8) 월드맵 보스 안내 헬퍼 + 핀/패널/풋 반영 ──────────────
rep("wm_helpers",
    "function renderWorldMapPins() {",
    """/* v5.6.22: 월드맵 — 대륙 필드 보스 리스폰 쿨타임 안내 (BOSS_ZONE_RESPAWN_SEC) */
function wmContBossList(mapKey) {
  const D = CONT.maps[mapKey]; if (!D || !D.bosses || !D.bosses.length) return [];
  return D.bosses.map(b => ({ def: b, remainMs: contBossCdRemainMs(mapKey, b), sec: contBossRespawnSec(mapKey, b) }));
}
function wmBossPinHtml(mapKey) {
  const L = wmContBossList(mapKey); if (!L.length) return '';
  const b = L[0]; const nm = escHtml(b.def.name || b.def.kind);
  return '<i class="pl-boss">' + (b.remainMs > 0 ? ('⏳ ' + nm + ' ' + fmtBossDur(b.remainMs) + ' 후') : ('💀 ' + nm + ' 출현 중')) + '</i>';
}
function wmBossPanelHtml(regionN) {
  const r = WORLD_REGIONS.find(x => x.n === Number(regionN)); if (!r) return '';
  const L = wmContBossList(r.key); if (!L.length) return '';
  return '<div class="wm-boss-cd">' + L.map(b => '<span>' + (b.remainMs > 0 ? ('⏳ ' + escHtml(b.def.name || b.def.kind) + ' · 다음 출현 ' + fmtBossDur(b.remainMs) + ' 후') : ('💀 ' + escHtml(b.def.name || b.def.kind) + ' · 출현 중')) + '</span>').join('') + '</div>';
}
function wmBossFootText(mapKey) {
  const L = wmContBossList(mapKey); if (!L.length) return '';
  return L.map(b => (b.remainMs > 0 ? ('⏳ ' + b.def.name + ' ' + fmtBossDur(b.remainMs) + ' 후') : ('💀 ' + b.def.name + ' 출현 중'))).join(' / ');
}
function renderWorldMapPins() {""")

rep("wm_pin_html",
    "'<span class=\"pl-full\">' + r.name + '</span><span class=\"pl-short\">' + (r.short || r.name) + '</span>' +\n      (r.open ? '' : '<span class=\"pl-lock\" aria-hidden=\"true\">🔒</span><i class=\"pl-soon\">오픈 예정</i>') + '</span>' +",
    "'<span class=\"pl-full\">' + r.name + '</span><span class=\"pl-short\">' + (r.short || r.name) + '</span>' +\n      (r.open ? wmBossPinHtml(r.key) : '') +\n      (r.open ? '' : '<span class=\"pl-lock\" aria-hidden=\"true\">🔒</span><i class=\"pl-soon\">오픈 예정</i>') + '</span>' +")

rep("wm_panel_html",
    "  wmZonePanel.innerHTML = choices.map(c =>\n    '<button type=\"button\" class=\"' + (c.boss ? 'boss' : '') + '\" data-wm-zone=\"' + c.id + '\"><span>' + (c.idx ? c.idx + ' ' : '') + c.name + '</span><i>' + c.sub + '</i></button>').join('');\n}",
    "  wmZonePanel.innerHTML = choices.map(c =>\n    '<button type=\"button\" class=\"' + (c.boss ? 'boss' : '') + '\" data-wm-zone=\"' + c.id + '\"><span>' + (c.idx ? c.idx + ' ' : '') + c.name + '</span><i>' + c.sub + '</i></button>').join('') + wmBossPanelHtml(state.wmRegion);\n}")

rep("wm_foot_region",
    "  if (wmFoot) wmFoot.textContent = r.name + ' — 아래에서 구역을 선택하세요';\n  return { n, name: r.name, open: true, action: 'zones' };",
    "  const _bt = wmBossFootText(r.key);\n  if (wmFoot) wmFoot.textContent = r.name + ' — 아래에서 구역을 선택하세요' + (_bt ? (' · ' + _bt) : '');\n  return { n, name: r.name, open: true, action: 'zones' };")

# ── 9) 검증 API A.v5622 ─────────────────────────────────────
rep("api_v5622",
    "  A.v5621PortalGo = (u, v) => {",
    """  A.v5622 = () => ({
    version: 'v5.6.22', title: document.title,
    badge: (document.querySelector('.hud-badge') || {}).textContent || null,
    kicker: (document.querySelector('.sheet-kicker') || {}).textContent || null,
    bossRespawnSec: BOSS_ZONE_RESPAWN_SEC, contBossTier: CONT_BOSS_TIER,
    contBosses: CONT_KEYS.reduce((acc, k) => acc.concat((CONT.maps[k].bosses || []).map(b => ({ key: contBossKey(k, b), map: k, kind: b.kind, name: b.name, role: b.role, sec: contBossRespawnSec(k, b),
      remainMs: contBossCdRemainMs(k, b), until: (save && save.contBossCd ? Number(save.contBossCd[contBossKey(k, b)]) || 0 : 0),
      alive: !!(contBossState.map === k && (contBossState.slots || []).some(sl => sl.e && sl.def && sl.def.kind === b.kind)) }))), []),
    contBossState: { map: contBossState.map, slots: (contBossState.slots || []).map(sl => ({ kind: sl.def.kind, name: sl.def.name, alive: !!sl.e, respawnT: +(+sl.respawnT).toFixed(2) })) },
    worldmapBossText: CONT_KEYS.reduce((o, k) => { o[k] = wmBossPinHtml(k); return o; }, {}),
    mapMaskVer: Object.fromEntries(Object.keys(MASK_SRC).map(k => [k, MASK_SRC[k].ver])),
    occlusionOn: !!(state.playing && state.openingDone && state.view === 'battle' && (state.map === 'island' || state.map === 'duel_arena' || state.map === 'highway' || state.map === 'silver_citadel' || isContMap(state.map))),
  });
  A.v5622KillContBoss = (kind) => {
    const e = enemies.find(x => !x.dying && x.contBoss && (x.kind === kind || (x.contBossDef && x.contBossDef.kind === kind) || x.variant === kind));
    if (!e) return null;
    const r = { kind: e.contBossDef ? e.contBossDef.kind : e.kind, name: e.enemyDef ? e.enemyDef.name : e.kind, map: state.map };
    killEnemy(e, karinaUnit); return r;
  };
  A.v5622ContBossSlots = () => (contBossState.slots || []).map(sl => ({ kind: sl.def.kind, name: sl.def.name, alive: !!sl.e, respawnT: +(+sl.respawnT).toFixed(2), remainMs: contBossCdRemainMs(contBossState.map, sl.def) }));
  A.v5621PortalGo = (u, v) => {""")

if s == orig:
    print("no change"); sys.exit(1)
IDX.write_text(s, encoding="utf-8")
print("patched OK:", len(reps), "replacements ->", IDX, len(s), "chars")
print(reps)
