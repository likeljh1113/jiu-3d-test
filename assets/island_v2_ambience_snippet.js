/* 🏝️ ① 새 태초의 섬 v2 — 해변 잔파도 · 얕은 여울 · 초원 바닷바람 · 숲새 · 고요한 연못 · 저녁 풀벌레 앰비언스 (0 크레딧 · Web Audio 드롭인)
 * 대상: state.map === 'island' (① 새 태초의 섬 v2 11×11) — 존(위치)별 레이어 6겹을 실시간 믹스
 * 소스: Freesound CC0 1.0 실제 현장 녹음 10건을 잘라 이어 붙인 스템 6종 (LICENSE.md · 합성 0 · AI 생성 0)
 *   layer_meadow_breeze_loop  13 s  초원 바닷바람 (갈대·마른풀 + 나뭇잎 바람)
 *   layer_forest_birds_loop   13 s  숲·들판 새소리
 *   layer_sand_waves_loop     12 s  백사장 잔파도
 *   layer_sea_breeze_loop     14 s  바닷바람·고요한 바다
 *   layer_pond_water_loop     15 s  고요한 연못 물
 *   layer_evening_crickets_loop 13 s 저녁 풀벌레
 *   ※ 스템 길이가 12·13·14·15 s 로 서로 소(素)라(최소공배수 5,460 s) 6겹이 동시에 돌아도 같은 조합이 91분 동안 반복되지 않는다.
 *
 * 무엇을 해 주나:
 *   ① 맵 진입/이탈 — setMap('island') → 2.0 s 페이드 인 · 다른 맵 → 1.5 s 페이드 아웃 후 스템 전부 정지
 *   ② 위치(존)별 레이어 믹스 — setZone(zoneId): town_plaza(초원 바람+숲새) / south_beach(잔파도+바닷바람)
 *      / shallow_lagoon(잔물결+바다+연못 공기) / dark_pond(고요한 물+저녁 풀벌레) / ruins(마른 바람+드문 새)
 *      가중치가 존마다 고정 스케일로 정규화되어 있어 **어느 존이든 인게임 RMS 가 같다**(≈ −27 dBFS · 피크 여유).
 *      전환은 setTargetAtTime(zoneTau) 로 부드럽게 — 볼륨이 아니라 "레이어가 겹치며 바뀐다".
 *   ③ 시간대(낮↔저녁) — setTimeOfDay(0~1): 0 = 낮(새소리·바람 중심) ↔ 1 = 저녁/밤(새 ↓ · 풀벌레 ↑)
 *   ④ uv 자동 존 판정(선택) — setFromUV(heroU, heroV): 게임의 contZoneAtUV('island', u, v) 를 써서 존 id 를 찾아 setZone
 *      (게임에 없으면 false 반환 — 아무 일도 하지 않음)
 *   ⑤ 가드 — state.soundOn=false / state.playing=false / state.audioUnlocked=false / ctx suspended / 미로드 → 자동 페이드 아웃, 복귀 시 페이드 인
 *      · sfx.master(0.5) 볼륨 연동 · sfx.ctx / sfx.master / sfxRunning() / state 그대로 사용 · 새 AudioContext 0 · BGM 무관
 *
 * 붙이는 법 (v5.6.55 드롭인 — index.html 은 건드리지 않는다):
 *   ① 산출물의 ogg/·mp3/·wav/ 폴더를  assets/sfx/island_v2/  로 복사 (예: assets/sfx/island_v2/ogg/layer_*.ogg)
 *      · 기본 ext 'ogg'(6스템 합계 약 1.4 MB) · wav(마스터, 약 14 MB) · mp3(호환용) 중 하나만 있으면 된다
 *   ② sfxUnlock() 안, SFX_PACK.load() 옆에 한 줄:
 *        if (sfx['_islandV2AmbKick'] !== true) { sfx['_islandV2AmbKick'] = true; try { ISLAND_V2_AMBIENCE.load(); ISLAND_V2_AMBIENCE.autoStart(); } catch (e) {} }
 *   ③ 맵 전환 함수의 `try { SFX_PACK.setAmbient(key); } catch (e) {}` 자리에 (BRIDGE_AMBIENCE.setMap 은 그대로 둔다):
 *        try { ISLAND_V2_AMBIENCE.setMap(key); } catch (e) {}
 *      · setSound(on) 안의 `SFX_PACK.setAmbient(state.map)` 옆에도 한 줄: try { ISLAND_V2_AMBIENCE.setMap(state.map); } catch (e) {}
 *   ④ 존이 바뀔 때(또는 0.25 s tick 안에서 바뀌었을 때만) — 둘 중 하나:
 *        ISLAND_V2_AMBIENCE.setFromUV(heroU, heroV)         // 게임의 contZoneAtUV('island', u, v) 자동 사용
 *        ISLAND_V2_AMBIENCE.setZone('south_beach')          // 또는 존 id 직접 (v5.6.55 존 id 12개 + 별칭 매핑 내장)
 *      · 한 번도 안 부르면 기본값 town_plaza 로 동작한다.
 *   ⑤ (선택) 시간대 연출: ISLAND_V2_AMBIENCE.setTimeOfDay(0~1)   // 낮 0 ↔ 저녁 1
 *   ※ 인게임 미적용 상태(독립 산출물) — 이 파일은 드롭인 코드만 담고 index.html 은 건드리지 않는다.
 */
const ISLAND_V2_AMBIENCE = {
  base: 'assets/sfx/island_v2/',
  files: {
    breeze: 'layer_meadow_breeze_loop',
    birds: 'layer_forest_birds_loop',
    sand_waves: 'layer_sand_waves_loop',
    sea_breeze: 'layer_sea_breeze_loop',
    pond_water: 'layer_pond_water_loop',
    crickets: 'layer_evening_crickets_loop'
  },
  ext: 'ogg',                                   // 'ogg'(기본 · 경량 160 kbps) | 'wav'(마스터) | 'mp3'
  subdir: { ogg: 'ogg/', wav: '', mp3: 'mp3/' },
  mapKey: 'island',                             // ① 새 태초의 섬 v2 (state.map)
  ambLevel: 0.55,                               // 존 정규화(= −16 dBFS 등가) × 0.55 × master 0.5 → 인게임 ≈ −27.2 dBFS
  enterFadeS: 2.0,                              // 맵 진입 페이드 인 (초, timeConstant = /3)
  exitFadeS: 1.5,                               // 맵 이탈 페이드 아웃 (초)
  zoneTau: 1.2,                                 // 존 전환 가중치 스무딩 시상수 (초)
  todTau: 2.0,                                  // setTimeOfDay 스무딩 시상수 (초)
  tickMs: 250,                                  // autoStart 내부 tick 주기 (ms)
  defaultZone: 'town_plaza',

  /* 존별 스템 가중치 (make_island_v2_ambience.py 가 측정값으로 자동 산출 → metrics.json zones.*.snippet_weights 와 동일)
   * 스템 파일에 그대로 곱하는 리니어 게인 · day = 프리믹스 파일(island_*_loop.wav)과 같은 배합 · eve = setTimeOfDay(1) */
  zones: {
    town_plaza: {
      day: { breeze: 2.38056, birds: 1.78536, sea_breeze: 0.09513, crickets: 0.08084 },
      eve: { breeze: 2.02348, birds: 0.56111, sea_breeze: 0.07135, crickets: 0.62654 }
    },
    south_beach: {
      day: { sand_waves: 1.82207, sea_breeze: 1.07277, birds: 0.40603 },
      eve: { sand_waves: 1.82207, sea_breeze: 1.00966, birds: 0.16241, crickets: 0.3432 }
    },
    shallow_lagoon: {
      day: { sand_waves: 1.3115, sea_breeze: 1.12315, pond_water: 1.71593, birds: 0.2834 },
      eve: { sand_waves: 1.3115, sea_breeze: 1.05708, pond_water: 1.71593, birds: 0.11336, crickets: 0.42668 }
    },
    dark_pond: {
      day: { pond_water: 3.46065, crickets: 0.63181, breeze: 0.48012, birds: 0.1286 },
      eve: { pond_water: 3.46065, crickets: 0.89676, breeze: 0.31208, birds: 0.05144 }
    },
    ruins: {
      day: { breeze: 2.63005, birds: 1.25973, sea_breeze: 0.18548, crickets: 0.10508 },
      eve: { breeze: 2.63005, birds: 0.59671, sea_breeze: 0.15457, crickets: 0.59106 }
    }
  },

  /* 게임 존 id → 섬 v2 앰비언스 존
   * · v5.6.55 ① 새 태초 섬 v2 존 12개(태초 마을 광장 isl_plaza · 초원 · 대로 · 고딕 석교 isl_causeway · south_beach · shallow_lagoon · dark_pond · se_ruins · ne_ruins)를 정본으로 매핑
   * · 옛 섬 id(pier_meadow · west_coast …)도 함께 매핑(게임의 V55_ISL_ALIAS 와 동일 방향)
   * · 실제 존 id 가 바뀌면 이 표만 고치면 된다 (모르는 id → defaultZone) */
  alias: {
    town_plaza: 'town_plaza', island: 'town_plaza', taecho_town: 'town_plaza', town: 'town_plaza', plaza: 'town_plaza',
    isl_plaza: 'town_plaza',
    isl_meadow_w: 'town_plaza', isl_meadow_n: 'town_plaza', isl_meadow_s: 'town_plaza',
    isl_avenue_w: 'ruins', isl_avenue_e: 'ruins',
    isl_causeway: 'shallow_lagoon',
    pier_meadow: 'town_plaza', bridge_meadow: 'town_plaza', north_meadow: 'town_plaza',
    south_beach: 'south_beach', west_coast: 'south_beach', beach: 'south_beach',
    shallow_lagoon: 'shallow_lagoon', lagoon: 'shallow_lagoon', waterfall: 'shallow_lagoon', fairy_falls: 'shallow_lagoon',
    dark_pond: 'dark_pond', pond: 'dark_pond',
    ruins: 'ruins', se_ruins: 'ruins', ne_ruins: 'ruins', sanctuary: 'ruins', mushroom: 'ruins',
    orc_forest: 'ruins', kobold: 'ruins', goblin_cave: 'ruins'
  },

  buf: {}, loading: null, failed: {},
  mapOn: false, zone: 'town_plaza', tod: 0,
  sources: [], stemGain: {}, env: null, out: null, stopTimer: null, autoTimer: null, wantPrev: false,

  /* ── ① 로드 (sfxUnlock 안에서 1회 — 중복 호출 안전) ── */
  _url(k) {
    const ext = this.ext || 'ogg';
    return this.base + (this.subdir[ext] || '') + this.files[k] + '.' + ext;
  },
  load() {
    if (!sfx.ctx) return Promise.resolve(false);
    if (this.loading) return this.loading;
    if (this._ready()) return Promise.resolve(true);
    const keys = Object.keys(this.files).filter(k => !this.buf[k]);
    this.loading = Promise.all(keys.map(k => fetch(this._url(k))
      .then(r => { if (!r.ok) throw new Error('http ' + r.status); return r.arrayBuffer(); })
      .then(ab => sfx.ctx.decodeAudioData(ab))
      .then(b => { this.buf[k] = b; })
      .catch(e => { this.failed[k] = String(e && e.message || e); })))
      .then(() => { this.loading = null; try { this._apply(); } catch (e) {} return this._ready(); });
    return this.loading;
  },
  _ready() { return Object.keys(this.files).every(k => !!this.buf[k]); },
  _want() {
    try {
      const run = (typeof sfxRunning === 'function') ? sfxRunning()
        : !!(state.soundOn && state.audioUnlocked && sfx.ctx && sfx.ctx.state === 'running');
      return !!(this.mapOn && state.map === this.mapKey && run && state.playing !== false && this._ready());
    } catch (e) { return false; }
  },

  /* ── ② 맵 진입/이탈 ── */
  setMap(key) {
    this.mapOn = (key === this.mapKey);
    return this._apply();
  },

  /* ── ③ 존(위치) 전환 ── */
  _resolve(zone) {
    const id = String(zone == null ? '' : zone).toLowerCase();
    return this.alias[id] || this.defaultZone;
  },
  setZone(zone) {
    this.zone = this._resolve(zone);
    return this._applyWeights();
  },
  setFromUV(u, v) {
    try {
      if (typeof contZoneAtUV === 'function') {
        const z = contZoneAtUV(this.mapKey, u, v);
        if (z && z.id) return this.setZone(z.id);
      }
    } catch (e) {}
    return false;
  },

  /* ── ④ 시간대 (0 낮 ↔ 1 저녁/밤) ── */
  setTimeOfDay(t) {
    const v = Math.max(0, Math.min(1, Number(t)));
    this.tod = isNaN(v) ? 0 : v;
    return this._applyWeights();
  },
  _weight(k) {
    const z = this.zones[this.zone] || this.zones[this.defaultZone];
    const d = z.day[k] || 0, e = z.eve[k] || 0;
    return d + (e - d) * this.tod;
  },
  _applyWeights() {
    try {
      const c = sfx.ctx; if (!c || !this.stemGain || !Object.keys(this.stemGain).length) return false;
      const t = c.currentTime;
      Object.keys(this.files).forEach(k => {
        this.stemGain[k].gain.setTargetAtTime(this._weight(k), t, Math.max(0.01, this.zoneTau));
      });
      return true;
    } catch (e) { return false; }
  },

  _apply() {
    try {
      const c = sfx.ctx; if (!c) return false;
      const want = this._want();
      this.wantPrev = want;
      if (want && !this.sources.length && this._ready()) this._startLoop();
      if (this.sources.length) {
        const t = c.currentTime;
        if (want) {
          if (this.stopTimer) { clearTimeout(this.stopTimer); this.stopTimer = null; }
          this.env.gain.cancelScheduledValues(t);
          this.env.gain.setTargetAtTime(1.0, t, this.enterFadeS / 3);
          this._applyWeights();
        } else {
          this.env.gain.cancelScheduledValues(t);
          this.env.gain.setTargetAtTime(0.0, t, this.exitFadeS / 3);
          this._scheduleStop(this.exitFadeS * 2.2);
        }
      }
      return want;
    } catch (e) { return false; }
  },

  _startLoop() {
    const c = sfx.ctx;
    const env = c.createGain(); env.gain.value = 0;
    const out = c.createGain(); out.gain.value = this.ambLevel;
    env.connect(out); out.connect(sfx.master);
    const sources = [], stemGain = {};
    Object.keys(this.files).forEach(k => {
      const buf = this.buf[k];
      const s = c.createBufferSource(); s.buffer = buf; s.loop = true; s.loopStart = 0; s.loopEnd = buf.duration;
      const g = c.createGain(); g.gain.value = this._weight(k);       // 시작부터 목표 가중치(env 가 0 → 1 로 열린다)
      s.connect(g); g.connect(env);
      s.start();
      sources.push(s); stemGain[k] = g;
    });
    this.sources = sources; this.stemGain = stemGain; this.env = env; this.out = out;
  },

  _scheduleStop(delayS) {
    if (this.stopTimer) clearTimeout(this.stopTimer);
    this.stopTimer = setTimeout(() => {
      this.stopTimer = null;
      if (this._want() || !this.sources.length) return;
      this._killLoop();
    }, Math.max(50, delayS * 1000));
  },

  _killLoop() {
    try {
      this.sources.forEach(s => { try { s.stop(); } catch (e) {} try { s.disconnect(); } catch (e) {} });
      Object.keys(this.stemGain).forEach(k => { try { this.stemGain[k].disconnect(); } catch (e) {} });
      [this.env, this.out].forEach(n => { try { n && n.disconnect(); } catch (e) {} });
    } catch (e) {}
    this.sources = []; this.stemGain = {}; this.env = null; this.out = null;
  },

  /* ── ⑤ tick — 상태 동기화 (autoStart 가 0.25 s 마다 호출) ── */
  tick() {
    try {
      const c = sfx.ctx; if (!c) return;
      const want = this._want();
      if (want !== this.wantPrev || (want && !this.sources.length)) this._apply();
    } catch (e) {}
  },

  autoStart() {
    if (this.autoTimer) return false;
    this.autoTimer = setInterval(() => this.tick(), this.tickMs);
    return true;
  },

  stop() {   // 수동 정지(씬 종료 등) — 0.15 s 페이드 아웃 후 정지
    try {
      if (this.stopTimer) { clearTimeout(this.stopTimer); this.stopTimer = null; }
      if (this.autoTimer) { clearInterval(this.autoTimer); this.autoTimer = null; }
      this.mapOn = false; this.wantPrev = false;
      if (this.sources.length && sfx.ctx) { this.env.gain.setTargetAtTime(0, sfx.ctx.currentTime, 0.05); this._scheduleStop(0.35); }
    } catch (e) {}
  },

  /* 테스트·디버그용 현재 상태 */
  debug() {
    const gains = {};
    Object.keys(this.files).forEach(k => { gains[k] = (this.stemGain && this.stemGain[k]) ? +this.stemGain[k].gain.value.toFixed(5) : null; });
    return { mapOn: this.mapOn, zone: this.zone, tod: this.tod, wanted: this._want(), loopActive: this.sources.length > 0,
             env: this.env ? +this.env.gain.value.toFixed(4) : null,
             out: this.out ? +this.out.gain.value.toFixed(4) : null,
             stems: gains, loaded: this._ready(), failed: Object.assign({}, this.failed),
             now: sfx.ctx ? +sfx.ctx.currentTime.toFixed(3) : null };
  }
};
