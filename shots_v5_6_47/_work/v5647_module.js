
/* ═════════════ v5.6.47 — ① 내장 무기 스킵(P0 '무기 2개' 완치) 검증 API · ② 성녀 「세아」 벚꽃 성역 동료 감성 대사팩 20줄 실배선 · ③ 성녀 세아로 새 게임/리더 체험 ═════════════
   · 0 크레딧 (images 0 · Tripo 0 · videos 0) · 새 GLB 0 · 새 텍스처 0
   · ① attachJobWeapon() 은 BAKED_WEAPON_KEYS(내장 무기 모델 10종)에서 런타임 무기를 부착하지 않는다 — 카리나·로웬·세레나·모르가스(+morgas_boss) '무기 2개' 완치.
   · ② assets/story_v5647/sea_cherry_chatter_20.json — 세아 「성서의 찬가」 패시브(상시 이중 동심원 벚꽃 성역 장판)가 필드에서 켜져 있는 동안
        현재 맵(state.map)·구역(state.zoneDef.id)에 맞는 대사 한 줄을 뽑아, 파티에 있는 화자(세아 포함)는 머리 위 3D 말풍선 + 전 줄은 화면 왼쪽 아래 「동료 대화」 스트립으로 보여 준다.
        처음 보는 줄은 스토리 타임라인(대화)에 1회 기록. 연속 같은 줄·같은 화자 금지(pickNoRepeat) · 세아 응답은 동료 반응 뒤 낮은 빈도로만.
        대사가 있는 8개 장소(거미굴 B1·B2 · 백야의 설원 · 끝없는 대교 · 백은의 성채 · 루멘 던전 1·3·5층 · 요정의 안개숲) 밖(태초의 섬·지하묘지·관문길·벚꽃길 등)에서는 조용히 대기(오류 0).
   · ③ 「성녀 세아로 새 게임 시작」 — 가챠 확률·풀 무변경(세아는 hidden 랜덤 추첨 제외 그대로). 시작 리더 전용 템플릿 makeSeaLeaderV5647() 로 Lv.1 새 세이브 생성(직전 저장은 jiu3d_v5_save_prev 백업).
        「세아를 리더로 — 현재 세이브 체험」 — 현재 리더 슬롯(id 'karina' 유지)을 세아로 전환(레벨·경험치 유지 · v5630RebuildLeaderUnit 로 모델 재생성).
   · 검증 API: window.__JIU3D__.v5647 */
(function () {
  'use strict';
  if (window.__JIU_V5647__) return;
  window.__JIU_V5647__ = { ver: 'v5.6.47', at: Date.now() };

  const CH = {
    url: 'assets/story_v5647/sea_cherry_chatter_20.json?v=5647',
    loaded: false, loading: null, err: null, source: null,
    lines: [], byMap: {}, byZone: {},
    gapMs: 9000, firstDelayMs: 4000, quietMs: 110000, visitMax: 3, seaMix: 0.45, stripMs: 4600, bubbleMs: 3600,
    nextAt: 0, budget: 0, zoneKey: '', lastId: null, lastSpeaker: null,
    log: [], n: 0, errors: 0, stripUntil: 0, bubbles: 0, storyPushed: 0, storyNew: 0, last: null, forced: 0,
  };

  function toastSafe(msg, tone) { try { toast(msg, tone || ''); } catch (e) {} }

  /* ───────────────────────── 1) 대사팩 로드 + 장소 풀 ───────────────────────── */
  function v5647Load() {
    if (CH.loaded) return Promise.resolve(CH.lines);
    if (CH.loading) return CH.loading;
    CH.loading = fetch(CH.url).then(function (r) { if (!r.ok) throw new Error('http ' + r.status); return r.json(); }).then(function (j) {
      const ls = (j && Array.isArray(j.lines)) ? j.lines.filter(function (l) { return l && l.text && l.id; }) : [];
      CH.lines = ls; CH.byMap = {}; CH.byZone = {};
      for (let i = 0; i < ls.length; i++) {
        const l = ls[i];
        if (l.mapKey) (CH.byMap[l.mapKey] = CH.byMap[l.mapKey] || []).push(l);
        if (l.zoneId) (CH.byZone[l.zoneId] = CH.byZone[l.zoneId] || []).push(l);
      }
      CH.loaded = true; CH.err = null; CH.loading = null; CH.source = 'assets/story_v5647/sea_cherry_chatter_20.json';
      return CH.lines;
    }).catch(function (e) { CH.err = String(e && e.message || e); CH.loading = null; CH.errors++; return CH.lines; });
    return CH.loading;
  }
  /* 현재 맵의 대사 풀 — mapKey 일치 · zoneLive !== false(용의 계곡 3줄은 맵이 열릴 때까지 제외) · 현재 구역(locationKey === zoneId) 줄을 앞에 둔다 */
  function v5647Pool(mapKey, zoneId) {
    if (!CH.loaded || !mapKey) return [];
    const base = CH.byMap[mapKey] || [];
    const out = [];
    for (let i = 0; i < base.length; i++) { const l = base[i]; if (l.zoneLive === false) continue; out.push(l); }
    out.sort(function (a, b) { return ((zoneId && a.locationKey === zoneId) ? 0 : 1) - ((zoneId && b.locationKey === zoneId) ? 0 : 1); });
    return out;
  }

  /* ───────────────────────── 2) 뽑기 — pickNoRepeat + 세아 응답 낮은 빈도 ───────────────────────── */
  function v5647PickFrom(pool, zoneId, ctx, rnd) {
    if (!pool || !pool.length) return null;
    const rand = rnd || Math.random;
    const seen = (ctx && ctx.seen) || {};
    const lastId = ctx ? ctx.lastId : null, lastSp = ctx ? ctx.lastSpeaker : null;
    const isSea = function (l) { return l.speakerType === 'sea'; };
    const spk = function (l) { return isSea(l) ? 'sea' : l.characterId; };
    const comp = pool.filter(function (l) { return !isSea(l); });
    const sea = pool.filter(isSea);
    const rank = function (l) { return (seen[l.id] ? 2 : 0) + ((zoneId && l.locationKey === zoneId) ? 0 : 1); };
    const take = function (arr, avoidSameSpeaker) {
      let a = arr.filter(function (l) { return l.id !== lastId; });
      if (avoidSameSpeaker && lastSp) {
        const b = a.filter(function (l) { return spk(l) !== lastSp; });
        if (b.length) a = b;
      }
      if (!a.length) a = arr.slice();
      if (!a.length) return null;
      let mr = 9; const rk = {};
      for (let i = 0; i < a.length; i++) { const r = rank(a[i]); rk[a[i].id] = r; if (r < mr) mr = r; }
      const top = a.filter(function (l) { return rk[l.id] === mr; });
      /* 같은 순위 안에서 — 직전과 다른 화자를 우선 */
      const notLast = top.filter(function (l) { return spk(l) !== lastSp; });
      const bag = (notLast.length && top.length > 1) ? notLast : top;
      return bag[Math.floor(rand() * bag.length) % bag.length];
    };
    /* 세아 응답은 «동료 반응 직후» 에만, 낮은 확률로 섞는다 (연속 세아 금지) */
    let wantSea = false;
    if (sea.length) {
      if (!comp.length) wantSea = true;
      else if (lastSp && lastSp !== 'sea') wantSea = (rand() < CH.seaMix);
    }
    if (wantSea) { const s = take(sea, true); if (s) return s; }
    const c = take(comp, true); if (c) return c;
    return take(pool, false) || pool[0];
  }
  function v5647PickLive(pool, zoneId) {
    const ctx = { lastId: CH.lastId, lastSpeaker: CH.lastSpeaker, seen: (save && save.v5647Chatter && save.v5647Chatter.seen) || {} };
    return v5647PickFrom(pool, zoneId, ctx);
  }

  /* ───────────────────────── 3) 출력 — 말풍선(파티 화자) + 동료 대화 스트립 + 스토리(대화) 첫 기록 ───────────────────────── */
  function v5647GradeKey(gradeName) {
    try { for (const k in GRADES) { if (GRADES[k] && GRADES[k].name === gradeName) return k; } } catch (e) {}
    return 'hidden';
  }
  function v5647PartyUnitOf(characterId) {
    try {
      if (typeof partyUnits === 'undefined' || !partyUnits) return null;
      for (let i = 0; i < partyUnits.length; i++) { const u = partyUnits[i]; if (u && u.alive && u.comp && u.comp.key === characterId) return u; }
    } catch (e) {}
    return null;
  }
  function v5647Strip(line) {
    try {
      let el = document.getElementById('v5647Chat');
      if (!el) {
        el = document.createElement('div'); el.id = 'v5647Chat';
        el.setAttribute('role', 'status'); el.setAttribute('aria-live', 'polite');
        el.style.cssText = 'position:fixed;left:12px;bottom:92px;z-index:7;max-width:min(370px,calc(100vw - 24px));padding:7px 11px;border-radius:12px;border:1px solid rgba(246,206,224,.55);background:rgba(10,13,18,.9);color:#f3ecdf;font-size:11.5px;font-weight:700;line-height:1.42;box-shadow:0 6px 18px rgba(0,0,0,.5);pointer-events:none;opacity:0;transition:opacity .28s ease';
        el.innerHTML = '<small id="v5647ChatKick" style="display:block;color:#f6c9d8;font-size:9px;font-weight:800;letter-spacing:.04em;margin-bottom:1px"></small><span id="v5647ChatWho" style="margin-right:5px"></span><span id="v5647ChatTxt"></span>';
        document.body.appendChild(el);
      }
      const kk = document.getElementById('v5647ChatKick'), ww = document.getElementById('v5647ChatWho'), tt = document.getElementById('v5647ChatTxt');
      const col = /^#[0-9a-fA-F]{3,8}$/.test(String(line.gradeColor || '')) ? line.gradeColor : '#ffe9a8';
      if (kk) kk.textContent = '벚꽃 성역 · ' + (line.characterGrade || '') + ' ' + (line.location || '');
      if (ww) { ww.textContent = line.characterName; ww.style.color = col; }
      if (tt) tt.textContent = line.text;
      el.hidden = false; el.style.opacity = '1';
      CH.stripUntil = performance.now() + CH.stripMs;
    } catch (e) { CH.errors++; }
  }
  function v5647StripTick(now) {
    try {
      if (!CH.stripUntil) return;
      if (now > CH.stripUntil) {
        CH.stripUntil = 0;
        const el = document.getElementById('v5647Chat');
        if (el) { el.style.opacity = '0'; }
      }
    } catch (e) {}
  }
  function v5647Emit(line, loc, opts) {
    try {
      const now = performance.now();
      CH.lastId = line.id; CH.lastSpeaker = (line.speakerType === 'sea') ? 'sea' : line.characterId;
      CH.n++;
      const rec = { n: CH.n, id: line.id, speaker: line.characterName, speakerType: line.speakerType || 'companion', text: line.text, mood: line.mood || null,
        locationKey: line.locationKey, location: line.location || null, mapKey: line.mapKey, zoneId: line.zoneId, at: Date.now(), forced: !!(opts && opts.force),
        live: { map: loc ? loc.map : null, zoneId: loc ? loc.zoneId : null } };
      /* ① 파티에 있는 화자(세아 포함) → 머리 위 3D 말풍선 */
      const u = v5647PartyUnitOf(line.characterId);
      if (u && u.comp) {
        let pers = 'free'; try { pers = traitPersona(u.comp); } catch (eP) {}
        u._bubbleAt = now;
        u._bubble = { text: line.text, pers: pers, key: 'cherry', until: now + CH.bubbleMs, who: u.comp.name };
        rec.bubbleUnit = u.comp.name; rec.bubbleUnitKey = u.comp.key; rec.bubbleMs = CH.bubbleMs;
        CH.bubbles++;
        try { state.lastBubble = { who: u.comp.name, pers: pers, key: 'cherry', text: line.text, at: Date.now() }; if (!state.bubbleLog) state.bubbleLog = []; state.bubbleLog.push(state.lastBubble); if (state.bubbleLog.length > 30) state.bubbleLog.shift(); } catch (eB) {}
      } else rec.bubbleUnit = null;
      /* ② 왼쪽 아래 「동료 대화」 스트립 (모든 줄) */
      v5647Strip(line);
      /* ③ 처음 보는 줄 1회 — 스토리 타임라인(대화) 기록 + save.v5647Chatter.seen (새 localStorage 키 0) */
      try {
        if (!save.v5647Chatter || typeof save.v5647Chatter !== 'object') save.v5647Chatter = { seen: {}, at: 0 };
        if (!save.v5647Chatter.seen || typeof save.v5647Chatter.seen !== 'object') save.v5647Chatter.seen = {};
        const firstTime = !save.v5647Chatter.seen[line.id];
        if (firstTime) {
          save.v5647Chatter.seen[line.id] = Date.now(); save.v5647Chatter.at = Date.now();
          const P = (typeof pickModule === 'function') ? pickModule() : null;
          if (P && P.pushStory) {
            const pushed = P.pushStory(save, 'talk', line.characterName + ' — ' + line.text, [{ name: line.characterName, rarity: v5647GradeKey(line.characterGrade) }], { now: Date.now() });
            CH.storyPushed++; if (pushed) { CH.storyNew++; rec.story = true; }
          }
        }
      } catch (eS) { CH.errors++; }
      CH.last = rec; CH.log.push(rec); if (CH.log.length > 60) CH.log.shift();
      state.v5647Chatter = { n: CH.n, last: rec, bubbles: CH.bubbles, storyNew: CH.storyNew, at: Date.now() };
      return rec;
    } catch (e) { CH.errors++; return null; }
  }

  /* ───────────────────────── 4) 장판 활성 판정 · 현재 장소 · tick ───────────────────────── */
  function v5647AuraOn() {
    try {
      if (state.view !== 'battle' || !state.playing) return false;
      if (typeof partyUnits === 'undefined' || !partyUnits) return false;
      let sea = null;
      for (let i = 0; i < partyUnits.length; i++) { const u = partyUnits[i]; if (u && u.alive && u.comp && u.comp.key === 'sea') { sea = u; break; } }
      if (!sea) return false;
      const g = (typeof scene !== 'undefined' && scene && scene.getObjectByName) ? scene.getObjectByName('v5646_sea_sanctuary_aura_group') : null;
      return !!(g && g.visible);
    } catch (e) { return false; }
  }
  function v5647Loc() {
    let mapKey = null, zoneId = null;
    try { mapKey = state.map || null; } catch (e) {}
    try { zoneId = (state.zoneDef && state.zoneDef.id) || null; } catch (e) {}
    try { if (!zoneId && typeof currentZoneDef === 'function') { const z = currentZoneDef(); if (z && z.id) zoneId = z.id; } } catch (e) {}
    return { map: mapKey, zoneId: zoneId };
  }
  function v5647ChatterTick(dt, t) {
    try {
      const now = performance.now();
      v5647StripTick(now);
      const on = v5647AuraOn();
      if (!on) { CH.budget = 0; CH.zoneKey = ''; CH.nextAt = 0; return; }
      if (!CH.loaded) { if (!CH.loading && !CH.err) v5647Load(); return; }
      const loc = v5647Loc();
      const key = (loc.map || '') + '|' + (loc.zoneId || '');
      if (key !== CH.zoneKey) { CH.zoneKey = key; CH.budget = 0; CH.nextAt = 0; }
      const pool = v5647Pool(loc.map, loc.zoneId);
      if (!pool.length) return;   /* 이 장소는 대사팩 8개 장소 밖 — 조용히 대기 */
      if (!CH.nextAt) CH.nextAt = now + CH.firstDelayMs;
      if (now < CH.nextAt) return;
      if (CH.budget <= 0) CH.budget = Math.min(CH.visitMax, pool.length);
      const line = v5647PickLive(pool, loc.zoneId);
      if (!line) { CH.nextAt = now + CH.gapMs; return; }
      v5647Emit(line, loc);
      CH.budget--;
      CH.nextAt = now + (CH.budget > 0 ? CH.gapMs : CH.quietMs);
    } catch (e) { CH.errors++; }
  }
  window.v5647Tick = function (dt, t) { v5647ChatterTick(dt, t); };

  /* ───────────────────────── 5) 성녀 세아 — 시작 리더 템플릿 · 새 게임 · 현재 세이브 리더 전환 ───────────────────────── */
  function makeSeaLeaderV5647() {
    const st = Object.assign({}, GRADE_STATS.hidden);
    st.int += 1; st.wis += 1;                 // 여성
    st.str += 1; st.int += 1;                 // 이상적인 키 (171cm → STR +1 · INT +1)
    for (const k in st) st[k] += 1;           // [태초의] ALL +1
    const comp = {
      id: 'karina', key: 'sea', name: '세아', sex: 'f', grade: 'hidden', race: '인간',
      cm: 171, base: +(171 / 160).toFixed(4), trait: 'goddessenvoy', keyBonus: '이상적인 키 · STR +1 · INT +1',
      doppel: false, first: true, lv: 1, exp: 0, title: '성녀', job: '성녀', named: false, stats: st,
    };
    return recalcComp(comp);
  }
  function v5647ApplyLeaderSea(opts) {
    try {
      const cur = leaderCompOf(); if (!cur) return { ok: false, reason: 'no_leader' };
      const keepLv = (opts && opts.fresh) ? 1 : (cur.lv || 1), keepExp = (opts && opts.fresh) ? 0 : (cur.exp || 0);
      const prev = { key: cur.key, name: cur.name, lv: keepLv };
      const tpl = makeSeaLeaderV5647();
      for (const k of Object.keys(tpl)) { if (k === 'id') continue; cur[k] = tpl[k]; }
      cur.lv = keepLv; cur.exp = keepExp;
      recalcComp(cur);
      if (typeof karinaUnit !== 'undefined' && karinaUnit) karinaUnit.comp = cur;
      try { rebuildParty(); } catch (e1) {}
      try { if (typeof v5630RebuildLeaderUnit === 'function') v5630RebuildLeaderUnit(); } catch (e2) {}
      try { saveNow(); updateHud(); } catch (e3) {}
      state.v5647Leader = { at: Date.now(), key: cur.key, name: cur.name, lv: cur.lv, prev: prev, via: 'apply' };
      return { ok: true, key: cur.key, name: cur.name, lv: cur.lv, exp: cur.exp, grade: cur.grade, trait: cur.trait, title: cur.title, job: cur.job, prev: prev, loaded: !!(state.loaded && state.loaded.sea) };
    } catch (e) { return { ok: false, error: String(e && e.message || e) }; }
  }
  function v5647SeaNewGame() {
    try {
      try { if (typeof Jiu3dCommand !== 'undefined') Jiu3dCommand.removeStored(); } catch (e1) {}
      try { if (typeof Jiu3dCodexSynth !== 'undefined') Jiu3dCodexSynth.removeStored(); } catch (e2) {}
      try { state._resetting = true; } catch (e3) {}
      try {
        const cur = localStorage.getItem(SAVE_KEY);
        if (cur) localStorage.setItem(RESET_BACKUP_KEY, cur);
      } catch (e4) {}
      const s = defaultSaveV5(Date.now());
      s.owned = [makeSeaLeaderV5647()];
      s.party = [];
      s.nextId = 2;
      s.v5647StartLeader = 'sea';
      try { localStorage.setItem(SAVE_KEY, JSON.stringify(s)); } catch (e5) { return { ok: false, error: 'storage:' + String(e5 && e5.message || e5) }; }
      try { window.__v5647NewGame = { at: Date.now(), leader: 'sea', saved: true }; } catch (e6) {}
      location.reload();
      return { ok: true, leader: 'sea', reload: true };
    } catch (e) { return { ok: false, error: String(e && e.message || e) }; }
  }
  function v5647LeaderInfo() {
    try {
      const c = leaderCompOf();
      const u = karinaUnit;
      const ws = (u && u.rig && (u.rig.weapons || (u.rig.root && u.rig.root.userData && u.rig.root.userData._jobWeapons))) || [];
      const holy = !!(u && u.rig && u.rig.holyBook);
      const auraG = (typeof scene !== 'undefined' && scene && scene.getObjectByName) ? scene.getObjectByName('v5646_sea_sanctuary_aura_group') : null;
      return { at: Date.now(), key: c ? c.key : null, name: c ? c.name : null, id: c ? c.id : null, grade: c ? c.grade : null, sex: c ? c.sex : null, cm: c ? c.cm : null, base: c ? c.base : null,
        lv: c ? c.lv : null, exp: c ? c.exp : null, title: c ? (c.title || null) : null, job: c ? (c.job || null) : null, trait: c ? c.trait : null, first: !!(c && c.first),
        hpMax: c ? c.hpMax : null, mpMax: c ? c.mpMax : null, atk: c ? c.atk : null, skillPow: c ? c.skillPow : null, combatPower: c ? c.combatPower : null, range: c ? c.range : null,
        unit: u ? { kind: u.kind, isLeader: !!u.isLeader, alive: !!u.alive, rig: !!u.rig, weapons: ws.length, holyBook: holy, world: [+u.x.toFixed(2), +u.z.toFixed(2)], inParty: (typeof partyUnits !== 'undefined' && partyUnits.indexOf(u) >= 0) } : null,
        partyLen: (typeof partyUnits !== 'undefined' && partyUnits) ? partyUnits.length : null,
        loadedSea: !!(state.loaded && state.loaded.sea), rigTemplateSea: !!(typeof RIG_TEMPLATES !== 'undefined' && RIG_TEMPLATES.sea),
        aura: { exists: !!auraG, visible: !!(auraG && auraG.visible), active: v5647AuraOn() },
        ownedN: save ? (save.owned || []).length : null, partyIds: save ? (save.party || []).slice() : null, savesSea: save ? (save.owned || []).some(function (x) { return x && x.key === 'sea'; }) : null,
        startLeaderSaved: save ? (save.v5647StartLeader || null) : null };
    } catch (e) { return { error: String(e && e.message || e) }; }
  }

  /* ───────────────────────── 6) 설정 시트 버튼 (⚙ 설정 · 데이터 관리) — data-act 캡처 핸들러 ───────────────────────── */
  document.addEventListener('click', function (ev) {
    try {
      const tg = ev.target; if (!tg || !tg.closest) return;
      const b = tg.closest('[data-act="v5647-sea-newgame"], [data-act="v5647-sea-leader"]');
      if (!b) return;
      ev.preventDefault(); ev.stopPropagation();
      const act = b.dataset.act;
      if (act === 'v5647-sea-newgame') {
        openConfirm({ kicker: '성녀 세아 시작', title: '성녀 세아로 새 게임을 시작할까요?', ok: '세아로 시작',
          desc: '현재 v5 저장(레벨·동료·장비·루멘·소환권)은 <b>jiu3d_v5_save_prev</b>에 1회 백업되고, <b>[태초의] 성녀 세아 Lv.1</b> 단독으로 새로 출발합니다.<br>가챠 확률·확률 풀은 <b>변경 없음</b>(세아는 랜덤 추첨 제외 그대로) — 시작 리더 전용입니다. <b>v4.9 보관본은 지워지지 않습니다.</b>',
          onOk: function () { try { v5647SeaNewGame(); } catch (e) {} } });
      } else if (act === 'v5647-sea-leader') {
        const cur = leaderCompOf(); const nm = cur ? cur.name : '리더';
        openConfirm({ kicker: '성녀 세아 체험', title: '지금 리더(' + nm + ')를 성녀 세아로 바꿀까요?', ok: '세아로 전환',
          desc: '현재 세이브의 진행(레벨·경험치·장비·동료·루멘)은 그대로 두고 <b>리더 슬롯만 성녀 세아</b>로 바꿉니다(레벨·경험치 유지 · 가챠 확률 무변경).<br>성서의 찬가 벚꽃 성역 장판이 바로 켜지며, 대사가 있는 장소에서 동료 대화가 나옵니다.',
          onOk: function () { const r = v5647ApplyLeaderSea(); try { toast(r && r.ok ? ('🕊️ 성녀 세아 — 이제 리더입니다 (Lv.' + r.lv + ' · ' + r.title + ')') : ('세아 전환 실패: ' + ((r && r.error) || '?')), r && r.ok ? 'gold' : ''); } catch (e) {} } });
      }
    } catch (e) {}
  }, true);

  /* ───────────────────────── 7) 검증 API — window.__JIU3D__.v5647 ───────────────────────── */
  function v5647WeaponInfo(key) {
    try {
      const k = key || state.galleryChar || 'karina';
      const gu = (typeof galleryUnits !== 'undefined' && galleryUnits) ? (galleryUnits[k] || null) : null;
      const rig = gu ? gu.rig : null;
      const ws = (rig && (rig.weapons || (rig.root && rig.root.userData && rig.root.userData._jobWeapons))) || [];
      const ud = rig ? (rig.root.userData || {}) : {};
      const hasRH = !!(rig && rig.info && rig.info.bones && rig.info.bones.RightHand);
      const rh = ws.filter(function (w) { return w && w.bone === 'RightHand'; });
      let sockNodes = 0; try { if (rig && rig.root) rig.root.traverse(function (o) { if (o.name && o.name.indexOf('weapon_socket_') === 0) sockNodes++; }); } catch (e0) {}
      return { key: k, modelLoaded: !!(state.loaded && state.loaded[k]), rig: !!rig, hasRightHand: hasRH,
        baked: hasBakedWeapon(k), bakedLabel: bakedWeaponLabel(k), jobWeapon: jobWeaponOf(k) || null,
        skipped: !!(rig && rig.weaponSkip), skipLabel: (rig && rig.weaponSkip && rig.weaponSkip.label) || null,
        rootMark: ud._jobWeapon || null, count: ws.length, rightHandCount: rh.length,
        weapons: ws.map(function (w) { return { kind: w.kind, asset: w.asset || null, label: w.label || null, bone: w.bone, ready: !!w.ready, filled: !!(w.mesh && w.mesh.userData && w.mesh.userData.filled) }; }),
        socketNodes: sockNodes };
    } catch (e) { return { error: String(e && e.message || e) }; }
  }
  function v5647WeaponTable() {
    const keys = ['karina', 'rowen', 'serena', 'morgas', 'morgas_boss', 'goblin', 'kobalt', 'skeleton', 'skeleton_soldier', 'snowfield_kobold', 'snowfield_troll',
      'sword_saint_v4', 'seiren', 'arin', 'bella', 'kaien', 'cursed_knight', 'kartoon'];
    const out = {};
    for (let i = 0; i < keys.length; i++) {
      const k = keys[i];
      out[k] = { baked: hasBakedWeapon(k), label: bakedWeaponLabel(k), jobWeapon: jobWeaponOf(k) || null, expectRuntime: !!jobWeaponOf(k) && !hasBakedWeapon(k) };
    }
    return out;
  }
  function v5647ChatterInfo() {
    const loc = v5647Loc();
    const pool = v5647Pool(loc.map, loc.zoneId);
    const seen = (save && save.v5647Chatter && save.v5647Chatter.seen) || {};
    return { loaded: CH.loaded, loading: !!CH.loading, err: CH.err, source: CH.source, lines: CH.lines.length,
      maps: Object.keys(CH.byMap).map(function (k) { return k + ':' + CH.byMap[k].length; }), zones: Object.keys(CH.byZone).length,
      auraOn: v5647AuraOn(), view: state.view, playing: !!state.playing, map: loc.map, zoneId: loc.zoneId, poolN: pool.length, pool: pool.map(function (l) { return l.id + ':' + l.characterName; }),
      n: CH.n, bubbles: CH.bubbles, storyPushed: CH.storyPushed, storyNew: CH.storyNew, errors: CH.errors, lastId: CH.lastId, lastSpeaker: CH.lastSpeaker,
      seenN: Object.keys(seen).length, gapMs: CH.gapMs, firstDelayMs: CH.firstDelayMs, quietMs: CH.quietMs, visitMax: CH.visitMax, seaMix: CH.seaMix,
      nextInMs: CH.nextAt ? Math.max(0, Math.round(CH.nextAt - performance.now())) : null, budget: CH.budget, zoneKey: CH.zoneKey,
      strip: (function () { const el = document.getElementById('v5647Chat'); return el ? { exists: true, hidden: !!el.hidden, opacity: el.style.opacity, text: (el.textContent || '').replace(/\s+/g, ' ').trim(), rect: (function () { const r = el.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)]; })(), on: el.style.opacity === '1' } : { exists: false }; })(),
      last: CH.last, log: CH.log.slice(-8) };
  }
  /* 결정적 시뮬레이션 — 현재 장소 풀에서 n회 뽑기 (실제 상태 변경 0) → 연속 같은 줄/같은 화자 0 · 사용 분포 실측 */
  function v5647Simulate(mapKey, zoneId, n, seed) {
    try {
      const pool = v5647Pool(mapKey || v5647Loc().map, zoneId || v5647Loc().zoneId);
      n = Math.max(1, Math.min(500, n || 40));
      let sd = (Number(seed) || 20270102) >>> 0;
      const rnd = function () { sd = (sd * 1664525 + 1013904223) >>> 0; return sd / 4294967296; };
      const ctx = { lastId: null, lastSpeaker: null, seen: {} };
      const seq = []; let dupId = 0, dupSp = 0, seaN = 0; const hist = {};
      for (let i = 0; i < n; i++) {
        const l = v5647PickFrom(pool, zoneId || null, ctx, rnd);
        if (!l) break;
        const sp = (l.speakerType === 'sea') ? 'sea' : l.characterId;
        if (l.id === ctx.lastId) dupId++;
        if (sp === ctx.lastSpeaker) dupSp++;
        if (sp === 'sea') seaN++;
        hist[l.id] = (hist[l.id] || 0) + 1;
        seq.push(l.id + ':' + l.characterName);
        ctx.lastId = l.id; ctx.lastSpeaker = sp; ctx.seen[l.id] = 1;
      }
      return { mapKey: mapKey, zoneId: zoneId, poolN: pool.length, n: seq.length, seq: seq, dupId: dupId, dupSpeaker: dupSp, seaN: seaN, seaPct: seq.length ? +(seaN / seq.length * 100).toFixed(1) : 0, hist: hist, uniqueIds: Object.keys(hist).length, poolIds: pool.map(function (l) { return l.id; }) };
    } catch (e) { return { error: String(e && e.message || e) }; }
  }
  /* 지금 한 줄 강제 출력 (검증·체험용 — 장판·장소 조건은 호출측이 맞춘 상태에서만 의미) */
  function v5647ChatterNow(lineId) {
    try {
      const loc = v5647Loc(); const pool = v5647Pool(loc.map, loc.zoneId);
      let line = null;
      if (lineId) { for (const k in CH.byMap) { for (const l of CH.byMap[k]) if (l.id === lineId) line = l; } }
      if (!line) line = v5647PickLive(pool, loc.zoneId);
      if (!line) return { ok: false, reason: pool.length ? 'no_pick' : 'no_pool_for_this_map', map: loc.map, zoneId: loc.zoneId };
      CH.forced++;
      const rec = v5647Emit(line, loc, { force: true });
      return { ok: true, rec: rec, poolN: pool.length, map: loc.map, zoneId: loc.zoneId };
    } catch (e) { return { ok: false, error: String(e && e.message || e) }; }
  }
  function v5647SetParams(p) {
    try {
      if (!p) return null;
      if (Number.isFinite(Number(p.gapMs))) CH.gapMs = Math.max(200, Number(p.gapMs));
      if (Number.isFinite(Number(p.firstDelayMs))) CH.firstDelayMs = Math.max(0, Number(p.firstDelayMs));
      if (Number.isFinite(Number(p.quietMs))) CH.quietMs = Math.max(500, Number(p.quietMs));
      if (Number.isFinite(Number(p.visitMax))) CH.visitMax = Math.max(1, Math.min(10, Number(p.visitMax)));
      if (Number.isFinite(Number(p.seaMix))) CH.seaMix = Math.max(0, Math.min(1, Number(p.seaMix)));
      if (Number.isFinite(Number(p.stripMs))) CH.stripMs = Math.max(500, Number(p.stripMs));
      CH.nextAt = 0; CH.budget = 0;
      return { gapMs: CH.gapMs, firstDelayMs: CH.firstDelayMs, quietMs: CH.quietMs, visitMax: CH.visitMax, seaMix: CH.seaMix, stripMs: CH.stripMs };
    } catch (e) { return null; }
  }

  function v5647AttachApi() {
    try {
      const A = window.__JIU3D__; if (!A) return;
      A.v5647 = {
        version: 'v5.6.47',
        info: function () {
          return { version: 'v5.6.47', title: document.title, badge: (document.querySelector('.hud-badge') || {}).textContent || null, kicker: (document.querySelector('.sheet-kicker') || {}).textContent || null,
            errors: (window.__errors || []).length,
            bakedWeapons: Object.keys(BAKED_WEAPON_KEYS), bakedCount: Object.keys(BAKED_WEAPON_KEYS).length,
            weaponSkipLog: window.__v5647WeaponSkip || null,
            chatter: v5647ChatterInfo(), leader: v5647LeaderInfo(),
            settingsButtons: Array.from(document.querySelectorAll('#sheetBody [data-act="v5647-sea-newgame"], #sheetBody [data-act="v5647-sea-leader"], #sheetTabs [data-act="v5647-sea-newgame"]')).map(function (b) { return b.textContent.trim(); }),
            gachaHidden: (function () { try { return { hiddenProb: GRADES.hidden.prob, seaInNamedDefs: !!(typeof NAMED_BY_KEY !== 'undefined' && NAMED_BY_KEY.sea), ratesNormal: Object.assign({}, SUMMON_TICKETS.normal.rates) }; } catch (e) { return null; } })() };
        },
        weapon: v5647WeaponInfo, weaponTable: v5647WeaponTable,
        chatter: { info: v5647ChatterInfo, ensure: function () { return v5647Load().then(function () { return v5647ChatterInfo(); }); }, now: v5647ChatterNow, simulate: v5647Simulate, setParams: v5647SetParams,
          pool: function (m, z) { return v5647Pool(m || v5647Loc().map, z || v5647Loc().zoneId).map(function (l) { return { id: l.id, speaker: l.characterName, speakerType: l.speakerType, locationKey: l.locationKey, text: l.text }; }); },
          auraOn: v5647AuraOn, loc: v5647Loc, log: function () { return CH.log.slice(); }, resetLog: function () { CH.log = []; CH.n = 0; CH.bubbles = 0; CH.lastId = null; CH.lastSpeaker = null; CH.last = null; return true; } },
        leader: { info: v5647LeaderInfo, applySea: v5647ApplyLeaderSea, seaNewGame: v5647SeaNewGame, template: function () { const c = makeSeaLeaderV5647(); return { id: c.id, key: c.key, name: c.name, sex: c.sex, grade: c.grade, cm: c.cm, base: c.base, trait: c.trait, title: c.title, job: c.job, lv: c.lv, hpMax: c.hpMax, mpMax: c.mpMax, atk: c.atk, skillPow: c.skillPow, def: c.def, combatPower: c.combatPower, first: c.first }; } },
      };
    } catch (e) { try { window.__errors && window.__errors.push('v5647api:' + (e && e.message)); } catch (e2) {} }
  }
  setTimeout(v5647AttachApi, 0);
  setTimeout(v5647AttachApi, 1200);
  setTimeout(v5647AttachApi, 2800);
})();
