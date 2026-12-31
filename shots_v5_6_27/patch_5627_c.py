#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""JIU ONLINE 3D v5.6.27 패치 C — 동적 타이틀 버전 · v5627 API 보강(envAlive·slots by key·testImmortalOath 안전구역 이탈)."""
from pathlib import Path
import sys

P = Path('/workspace/work/jiu-3d-test-ghpages/index.html')
s = P.read_text(encoding='utf-8')


def rep(old, new, tag, count=1):
    global s
    c = s.count(old)
    if c != count:
        print(f'FAIL [{tag}] expected {count} got {c}: {old[:120]!r}')
        sys.exit(1)
    s = s.replace(old, new)
    print('ok', tag)


# (a) 동적 문서 타이틀
rep("  const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.26 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.26 · ' + label);",
    "  const title = state.map === 'island' ? '《JIU ONLINE》 3D · v5.6.27 · 태초의 섬' : ('《JIU ONLINE》 3D · v5.6.27 · ' + label);",
    'dyn-title')

# (b) envAlive 필드 추가
rep("      icons: Object.assign({}, HERO_ICONS), iconVer: HERO_ICON_VER,\n      msSkillIconImg: Object.assign({}, MS_SKILL_ICON_IMG), ksIconImg: Object.assign({}, KS_ICON_IMG),",
    """      envAlive: (typeof JIU_ENV_ALIVE !== 'undefined') ? (() => { try { const i = JIU_ENV_ALIVE.info(); return { exists: true, version: JIU_ENV_ALIVE.version || null, inited: !!i.inited, cur: i.cur || null, ready: !!i.ready, lite: i.lite, frames: i.frames, drawMs: i.drawMs, particles: i.particles, shown: !!i.shown, map: i.map ? { key: i.map.key, state: i.map.state, src: i.map.src, tex: i.map.tex, parts: i.map.parts, pool: i.map.pool ? { water: i.map.pool.water, fire: i.map.pool.fire, area: i.map.pool.area } : null } : null, loaded: (i.loaded || []).slice() }; } catch (e) { return { exists: true, error: String(e && e.message || e) }; } })() : { exists: false },
      icons: Object.assign({}, HERO_ICONS), iconVer: HERO_ICON_VER,
      msSkillIconImg: Object.assign({}, MS_SKILL_ICON_IMG), ksIconImg: Object.assign({}, KS_ICON_IMG),""",
    'info-envAlive')

# (c) slots() — key 로 owned 검색 + 없으면 임시 컴프
rep("""    slots: (key, grade) => {
      try {
        if (key === 'karina' || key === 'sword_saint_v4' || key === 'seiren' || key === 'elin') { const c = compById(key); if (!c) return null; const u = partyUnits.find(x => x.comp && x.comp.id === c.id) || null; return heroSkillSlots(c, u).map(s => ({ id: s.id, name: s.name, kind: s.kind, icon: s.icon || null, lol: s.lol || null, svg: !!s.svg, tip: s.tip || '' })); }
        const tmp = { id: '__p_' + key, key: key, grade: grade || 'common', lv: 1, name: 'probe', cm: 170, trait: 'guardian', stats: {} };
        recalcComp(tmp);
        return heroSkillSlots(tmp, { comp: tmp, skillCd: 0 }).map(s => ({ id: s.id, name: s.name, kind: s.kind, icon: s.icon || null, lol: s.lol || null, svg: !!s.svg, tip: s.tip || '' }));
      } catch (e) { return { error: String(e && e.message || e) }; }
    },""",
    """    slots: (key, grade) => {
      try {
        const own = (save && save.owned ? save.owned : []).find(c => c && c.key === key) || null;
        if (own) { const u = partyUnits.find(x => x.comp && x.comp.id === own.id) || null; return heroSkillSlots(own, u).map(s => ({ id: s.id, name: s.name, kind: s.kind, icon: s.icon || null, lol: s.lol || null, svg: !!s.svg, tip: s.tip || '' })); }
        const tmp = { id: '__p_' + key, key: key, grade: grade || 'common', lv: 1, name: 'probe', cm: 170, trait: 'guardian', stats: {} };
        recalcComp(tmp);
        return heroSkillSlots(tmp, { comp: tmp, skillCd: 0 }).map(s => ({ id: s.id, name: s.name, kind: s.kind, icon: s.icon || null, lol: s.lol || null, svg: !!s.svg, tip: s.tip || '' }));
      } catch (e) { return { error: String(e && e.message || e) }; }
    },""",
    'slots-by-key')

# (d) testImmortalOath — 안전구역 밖으로 임시 이동 + evade 0
rep("""        u.alive = true; u.comp = c; u.hp = Math.round(c.hpMax * 0.5); u.mp = c.mpMax; u.invulnT = 0; u.shieldT = 0; u.immortalUsed = false; u.sealed = false; u.outOfCombatT = 0;
        state.lethalOrder = []; state.lastLethalOrder = null;
        const D = 999999;""",
    """        u.alive = true; u.comp = c; u.hp = Math.round(c.hpMax * 0.5); u.mp = c.mpMax; u.invulnT = 0; u.shieldT = 0; u.immortalUsed = false; u.sealed = false; u.outOfCombatT = 0;
        state.lethalOrder = []; state.lastLethalOrder = null;
        /* 안전구역(마을) 안에서는 damageAlly 가 0 피해 — 테스트 동안만 안전구역 밖 좌표로 옮겨 다녀온다 */
        const px0 = u.x, pz0 = u.z, prevEvade = c.evade || 0; c.evade = 0;
        try { const _tx = worldXFromBgU(0.50), _tz = zFromBgV(0.70); if (_tx != null && _tz != null && !safeZoneAtWorld(_tx, _tz)) { u.x = _tx; u.z = _tz; } } catch (e) {}
        const D = 999999;""",
    'immortal-safe-zone')

rep("""        c.trait = prevTpl.trait; recalcComp(c);
        u.alive = true; u.hp = c.hpMax; u.mp = c.mpMax; u.invulnT = 0; u.shieldT = 0; u.immortalUsed = false; u.sealed = false; u.outOfCombatT = 9; u.attackT = -1; u.target = null;""",
    """        c.trait = prevTpl.trait; c.evade = prevEvade; recalcComp(c);
        u.alive = true; u.hp = c.hpMax; u.mp = c.mpMax; u.invulnT = 0; u.shieldT = 0; u.immortalUsed = false; u.sealed = false; u.outOfCombatT = 9; u.attackT = -1; u.target = null;
        try { u.x = px0; u.z = pz0; } catch (e) {}""",
    'immortal-restore-pos')

P.write_text(s, encoding='utf-8')
print('WROTE', P)
