/* ═══════════════════════════════════════════════════════════════════════════
   《JIU ONLINE》 3D v5.6.29 — 마을별 NPC 4종(물약·스킬북·무기·주문서) · 4대 물약 리니지W 가격 · 주문서 상인 6종
   독립 데이터 모듈  `window.TOWN_NPCS_V5610`
   · 0 크레딧 (이미지/Tripo/영상/음악 호출 0) · index.html 무수정
   · 좌표계: 각 맵 master 1344×756 (uv = x/1344, y/756 · full = master × scale)
   · NPC 6명(① 태초 마을 3 + ③ 백은 마을 4) 전원 walk_mask == 255 실측 좌표 — v5.6.47: ① 주문서 상인 제거(대도시 전용) · ③ 전원 상점 문 앞 보도블록으로 접지 스냅 · ③ 주문서 상인 = 이린
   · ④ 요정의 안개숲 초소는 공통 템플릿(placeholder · 마스크 확정 후 실측 교체)
   · 65본 인간형 GLB 만 사용 (등장식 0%)
   ═══════════════════════════════════════════════════════════════════════════ */
(function () {
  'use strict';

  var ASSET_BASE = 'work/jiu-3d-test-ghpages/assets/';   // 표기용 (실제 로드 경로는 index.html 기준 'assets/...')
  var MASTER_W = 1344, MASTER_H = 756;

  /* ── 등급 메타 (index.html ITEM_RARITY 와 동일 색·순서) ── */
  var GRADES = ['common', 'uncommon', 'rare', 'epic', 'legend'];
  var GRADE_META = {
    common:   { key: 'common',   name: '일반', rank: 0, color: '#cfd6e2', mul: 1.00 },
    uncommon: { key: 'uncommon', name: '매직', rank: 1, color: '#5fe08a', mul: 1.30 },
    rare:     { key: 'rare',     name: '희귀', rank: 2, color: '#4aa2ff', mul: 1.75 },
    epic:     { key: 'epic',     name: '영웅', rank: 3, color: '#ff4d57', mul: 2.30 },
    legend:   { key: 'legend',   name: '전설', rank: 4, color: '#c07cff', mul: 3.20 }
  };

  /* ── 마을 티어별 무기 상인 5등급 확률표 (%) — 각 티어 합계 정확히 100.0 ── */
  var TIER_RARITY = {
    1: { common: 68.0, uncommon: 22.0, rare: 8.0,  epic: 1.8,  legend: 0.2 },   // ① 태초 마을 — 일반 위주 기본 확률
    2: { common: 45.0, uncommon: 30.0, rare: 17.0, epic: 6.5,  legend: 1.5 },   // ③ 백은 마을 — 매직/희귀/영웅 UP
    3: { common: 25.0, uncommon: 28.0, rare: 27.0, epic: 15.0, legend: 5.0 }    // ④+ 상위 마을 — 희귀/영웅/전설 UP
  };
  var TIER_META = {
    1: { tier: 1, label: '기본 (일반 위주)',            towns: ['① 태초 마을'] },
    2: { tier: 2, label: '중급 (매직·희귀·영웅 UP)',     towns: ['③ 백은 마을'] },
    3: { tier: 3, label: '상급 (희귀·영웅·전설 UP)',     towns: ['④ 요정의 안개숲 초소', '⑤+ 상위 마을'] }
  };

  /* ── 실제 무기 풀 25종 (GEAR_NAMES.weapon 이름풀 + gearAff/gearIconName 규칙 + gearBaseStatsV565 스탯 공식) ──
     · 리니지1 클래식 스케일: ATK +2 ~ +18 · 등급 오를수록 단조 증가
     · ilvl 은 기존 gearBaseStatsV565 공식에 넣어 crit/spd/critDmg/skill 을 뽑는 기준값
     · price 는 루멘(기존 SHOP_GEAR 270루멘·빨간 물약 30루멘 스케일과 정합) */
  var RAW_WEAPONS = [
    /* 일반 — ATK +2 ~ +4 */
    { id: 'wpn_common_iron_sword',        name: '낡은 철검',           rarity: 'common',   ilvl: 4,  atk: 2,  price: 260 },
    { id: 'wpn_common_wood_dagger',       name: '나무 단검',           rarity: 'common',   ilvl: 4,  atk: 2,  price: 240 },
    { id: 'wpn_common_rusty_bow',         name: '녹슨 사냥꾼의 활',    rarity: 'common',   ilvl: 5,  atk: 3,  price: 300 },
    { id: 'wpn_common_dust_spear',        name: '흙먼지 창',           rarity: 'common',   ilvl: 5,  atk: 3,  price: 320 },
    { id: 'wpn_common_smith_hammer',      name: '마을 장인의 망치',    rarity: 'common',   ilvl: 6,  atk: 4,  price: 360 },
    /* 매직 — ATK +5 ~ +8 */
    { id: 'wpn_uncommon_steel_sword',     name: '단단한 강철검',       rarity: 'uncommon', ilvl: 8,  atk: 5,  price: 900 },
    { id: 'wpn_uncommon_ranger_bow',      name: '정찰대의 장궁',       rarity: 'uncommon', ilvl: 8,  atk: 5,  price: 1100 },
    { id: 'wpn_uncommon_apprentice_staff',name: '견습 마법봉',         rarity: 'uncommon', ilvl: 9,  atk: 6,  price: 1000 },
    { id: 'wpn_uncommon_red_mace',        name: '붉은 철퇴',           rarity: 'uncommon', ilvl: 10, atk: 7,  price: 1250 },
    { id: 'wpn_uncommon_wind_spear',      name: '바람을 가르는 창',    rarity: 'uncommon', ilvl: 11, atk: 8,  price: 1400 },
    /* 희귀 — ATK +9 ~ +12 */
    { id: 'wpn_rare_red_knight_greatsword', name: '붉은 기사의 대검',  rarity: 'rare',     ilvl: 15, atk: 9,  price: 3200 },
    { id: 'wpn_rare_giran_bow',           name: '기란의 성궁',         rarity: 'rare',     ilvl: 15, atk: 10, price: 3800 },
    { id: 'wpn_rare_arcane_staff',        name: '비전 수정 지팡이',    rarity: 'rare',     ilvl: 15, atk: 10, price: 3600 },
    { id: 'wpn_rare_storm_spear',         name: '폭풍의 창',           rarity: 'rare',     ilvl: 16, atk: 11, price: 4200 },
    { id: 'wpn_rare_shadow_twinblade',    name: '그림자 쌍검',         rarity: 'rare',     ilvl: 16, atk: 12, price: 4800 },
    /* 영웅 — ATK +13 ~ +15 */
    { id: 'wpn_epic_dragon_scale_sword',  name: '용의 비늘검',         rarity: 'epic',     ilvl: 22, atk: 13, price: 11000 },
    { id: 'wpn_epic_meteor_bow',          name: '유성궁',              rarity: 'epic',     ilvl: 22, atk: 14, price: 12800 },
    { id: 'wpn_epic_abyss_scythe',        name: '심연의 낫',           rarity: 'epic',     ilvl: 22, atk: 14, price: 12500 },
    { id: 'wpn_epic_mail_breaker',        name: '메일 브레이커',       rarity: 'epic',     ilvl: 23, atk: 15, price: 14000 },
    { id: 'wpn_epic_assassin_twinblade',  name: '암살자의 쌍단검',     rarity: 'epic',     ilvl: 23, atk: 15, price: 15000 },
    /* 전설 — ATK +16 ~ +18 */
    { id: 'wpn_legend_dawn_holy_sword',   name: '여명의 성검',         rarity: 'legend',   ilvl: 30, atk: 16, price: 38000 },
    { id: 'wpn_legend_dawn_starlight_staff', name: '여명의 성광 지팡이', rarity: 'legend', ilvl: 30, atk: 17, price: 42000 },
    { id: 'wpn_legend_oriharukon_dagger', name: '오리하루콘 단검',     rarity: 'legend',   ilvl: 30, atk: 17, price: 40000 },
    { id: 'wpn_legend_crystal_dagger',    name: '수정 단검',           rarity: 'legend',   ilvl: 31, atk: 18, price: 46000 },
    { id: 'wpn_legend_moon_reaper_twinblade', name: '달빛 사신의 쌍단검', rarity: 'legend', ilvl: 31, atk: 18, price: 52000 }
  ];

  /* index.html gearAff(slot,name) · gearIconName('weapon',rarity,name) 규칙 그대로 */
  function affOf(name) {
    var n = String(name || '');
    if (/단검|쌍검|비수|대거|절삭/.test(n)) return 'dagger';
    if (/활|궁|석궁|투창|화살|유성궁/.test(n)) return 'bow';
    if (/지팡이|마법봉|완드|스태프|성광/.test(n)) return 'staff';
    if (/철퇴|망치|도끼|창|낫|해머|브레이커/.test(n)) return 'mace';
    return 'sword';
  }
  function iconOf(rarity, aff) {
    var t = rarity === 'rare' ? 'rare' : rarity === 'epic' ? 'hero' : rarity === 'legend' ? 'leg' : '';
    if (t) return 'wep_' + t + '_' + aff;
    return ({ dagger: 'eq_dagger', bow: 'eq_bow', staff: 'eq_staff', mace: 'eq_mace', sword: 'eq_sword' })[aff] || 'eq_sword';
  }
  function r1(v) { return Math.round(v * 10) / 10; }

  /* gearBaseStatsV565 weapon 분기와 동일 공식 (mul = 등급 mul · atkMul = dagger 0.86 / bow 0.95 / staff 1.0 / mace 1.12 / sword 1.0) */
  function buildWeapon(raw) {
    var G = GRADE_META[raw.rarity];
    var rank = G.rank;
    var aff = affOf(raw.name);
    var stats = { atk: raw.atk };
    var crit = r1((0.6 + raw.ilvl * 0.1) * (1 + rank * 0.3));
    if (crit > 0) stats.crit = crit;
    if (rank >= 2) stats.spd = r1((1 + raw.ilvl * 0.25) * (1 + rank * 0.2));
    if (rank >= 3) stats.critDmg = 4 + rank * 3;
    if (aff === 'staff') stats.skill = 3 + rank * 2;
    var parts = ['ATK +' + raw.atk];
    if (stats.crit) parts.push('치명 +' + stats.crit + '%');
    if (stats.spd) parts.push('공속 +' + stats.spd + '%');
    if (stats.critDmg) parts.push('치명피해 +' + stats.critDmg + '%');
    if (stats.skill) parts.push('스킬 +' + stats.skill + '%');
    return {
      id: raw.id, name: raw.name, rarity: raw.rarity, gradeName: G.name, rank: rank, color: G.color,
      aff: aff, icon: iconOf(raw.rarity, aff), ilvl: raw.ilvl, atk: raw.atk, stats: stats,
      price: raw.price, desc: parts.join(' · ')
    };
  }
  var WEAPON_POOL = RAW_WEAPONS.map(buildWeapon);
  var WEAPON_BY_ID = {};
  WEAPON_POOL.forEach(function (w) { WEAPON_BY_ID[w.id] = w; });
  var WEAPONS_BY_RARITY = {};
  GRADES.forEach(function (g) { WEAPONS_BY_RARITY[g] = WEAPON_POOL.filter(function (w) { return w.rarity === g; }); });

  /* ── 상점 데이터 (index.html POTION_DEFS/POTION_PRICE/POTION_PACK · 2D v90 스킬북 상점 규칙 그대로) ── */
  /* v5.6.29 — 4대 물약 ‘리니지W’ 개편 (#72796 · #72832): 빨강 25 · 주홍 110 · 초록 180 · 맑은 340 루멘 */
  var POTION_PACK = {
    red:   { 1: 25,  5: 115,  20: 420 },
    hi:    { 1: 110, 5: 510,  20: 1900 },
    clear: { 1: 340, 5: 1600, 20: 6000 },
    green: { 1: 180, 5: 820,  20: 2900 }
  };
  var POTION_META = {
    red:   { key: 'red',   name: '빨간 물약', desc: '피가 제일 낮은 아군 1명 · HP 15% 회복', icon: 'use_pot_red',    lolCol: 0, lolRow: 0 },
    hi:    { key: 'hi',    name: '주홍 물약', desc: '리더 + 파티원 전원 · HP 25% 회복',       icon: 'use_pot_orange', lolCol: 1, lolRow: 0 },
    clear: { key: 'clear', name: '맑은 물약', desc: '300초 지속 · 16초마다 MP +8 회복',       icon: 'use_pot_clear',  lolCol: 2, lolRow: 0 },
    green: { key: 'green', name: '초록 물약', desc: '300초 지속 · 이동·공격 속도 +33%',       icon: 'use_pot_green',  lolCol: 3, lolRow: 0 }
  };
  /* v5.6.29 — 주문서 상인 6종 정식 판매 품목 (#73137 · #73149 · #73159 · #73180) */
  var SCROLL_ITEMS = [
    { id: 'sc_return', key: 'return', name: '귀환 주문서',            price: 40,    icon: 'scroll_return',   desc: '마을 즉시 귀환 · 1장' },
    { id: 'sc_tele',   key: 'tele',   name: '순간이동 주문서',        price: 100,   icon: 'scroll_teleport', desc: '사냥터·지역 순간이동 · 1장' },
    { id: 'sc_armor',  key: 'armor',  name: '젤 (갑옷 마법 주문서)',   price: 30000, icon: 'use_scr_arm',     desc: '갑옷 마법 주문서 — 방어구 강화 재료' },
    { id: 'sc_stone',  key: 'stone',  name: '세공석',                 price: 30000, icon: 'stone',           desc: '옵션 재련(세공) 재료' },
    { id: 'sc_jewel',  key: 'jewel',  name: '장신구 마법 주문서',      price: 40000, icon: 'scroll_return',   desc: '장신구 마법 주문서 — 장신구 강화 재료' },
    { id: 'sc_weapon', key: 'weapon', name: '데이 (무기 마법 주문서)', price: 50000, icon: 'use_scr_wep',     desc: '무기 마법 주문서 — 무기 강화 재료' },
    { id: 'sc_oblivion', key: 'oblivion', name: '망각의 주문서', price: 30000, icon: 'scroll_oblivion', desc: '공용 스킬 1개 망각 — 전설·히든 고유 스킬 제외' }
  ];
  var POTION_ITEMS = [];
  ['red', 'hi', 'clear', 'green'].forEach(function (k) {
    [1, 5, 20].forEach(function (n) {
      POTION_ITEMS.push({
        id: 'pot_' + k + '_' + n, kind: 'potion', potion: k, qty: n,
        name: POTION_META[k].name + (n > 1 ? ' ×' + n : ''), price: POTION_PACK[k][n],
        icon: POTION_META[k].icon, lolCol: POTION_META[k].lolCol, lolRow: POTION_META[k].lolRow,
        desc: POTION_META[k].desc
      });
    });
  });

  var SKILLBOOK_ITEMS = [
    { id: 'book_common',   grade: 'common',   gradeIdx: 0, gradeName: '일반', name: '일반 스킬북', price: 5000,  dailyLimit: 1, icon: 'book_rare', color: '#cfd6e2', desc: '하급 스킬 합성·학습용 (하루 1회 · 00:00 KST 초기화)' },
    { id: 'book_uncommon', grade: 'uncommon', gradeIdx: 1, gradeName: '매직', name: '매직 스킬북', price: 10000, dailyLimit: 1, icon: 'book_hero', color: '#5fe08a', desc: '중급 스킬 합성·학습용 (하루 1회 · 00:00 KST 초기화)' }
  ];

  /* ── NPC 좌표 계산 헬퍼 (master 1344×756 → uv · full px) ── */
  function mkPos(x, y, scale) {
    return {
      master: { x: x, y: y },
      uv: { u: Math.round((x / MASTER_W) * 1e6) / 1e6, v: Math.round((y / MASTER_H) * 1e6) / 1e6 },
      full: { x: Math.round(x * scale), y: Math.round(y * scale) }
    };
  }

  /* ── ① 태초 마을 NPC 3종 (talking_island · tier 1) ── */
  var ISLAND_SCALE = 9856 / 1344;   // 7.333333… (9856×5544 = master 1344×756 × 7.3333)
  function mkIslandNpc(def) {
    var p = mkPos(def.x, def.y, ISLAND_SCALE);
    return {
      id: def.id, townId: 'talking_island', townTier: 1,
      role: def.role, shopType: def.role, shopName: def.shopName,
      name: def.name, nameplate: def.nameplate, title: def.title, place: def.place,
      master: p.master, uv: p.uv, full: p.full,
      modelKey: def.modelKey, glb: def.glb, glbBytes: def.glbBytes, bones: 65,
      sex: def.sex, heightCm: def.heightCm,
      facing: 'down',            // 카메라(남쪽) 쪽을 바라보고 서서 맞이
      barrier: 'pillar',         // 플레이어 통과 불가 (작은 원형 발밑 충돌)
      hitRadiusMaster: 9,
      interactRadiusMaster: 34,
      verified: true, placeholder: false,
      unarmed: !!def.unarmed, dialog2d: def.dialog2d || null,
      greeting: def.greeting
    };
  }
  var ISLAND_NPCS = [
    mkIslandNpc({
      id: 'ti_potion', role: 'potion', shopName: '물약 상점',
      name: '베스', nameplate: '물약 상인 베스', title: '잡화 상점 주인 베스', place: '여관/잡화 큰집 왼쪽 아래 나무 문 앞',   /* v5.6.48 #88164: 미나 → 베스 (중세 개명) · v5.6.38 2902/#81268 재배치 */
      x: 150, y: 295, unarmed: true, dialog2d: 'assets/npc_2d/npc_beth_clean.webp',   /* v5.6.55: 새 태초의 섬 v2 열린 부스 3개 위치 매칭 — 베스 부스 (0.1116, 0.3902) walk=1 */   /* v5.6.48: 글래머3 구도 바스트업 클린 누끼 (864×1152) */
      modelKey: 'normal02_f', glb: 'assets/normal02_f_h35_opt.glb', glbBytes: 1057864, sex: 'f', heightCm: 160,
      greeting: '어서 오세요, 모험가님! 다친 덴 없으세요? 회복 물약은 여기 있답니다.'
    }),
    mkIslandNpc({
      id: 'ti_skillbook', role: 'skillbook', shopName: '스킬북 상점',
      name: '톰', nameplate: '스킬북 상인 톰', title: '우물가 이야기꾼 톰', place: '서고 천막 바로 앞 흙길',   /* v5.6.48 #88164: 도현 → 톰 (중세 개명) · v5.6.38 재배치 */
      x: 95, y: 390, unarmed: true, dialog2d: 'assets/npc_2d/npc_tom_clean.webp',   /* v5.6.55: 새 태초의 섬 v2 — 톰 부스 (0.0707, 0.5159) walk=1 */   /* v5.6.48: 글래머3 구도 바스트업 클린 누끼 (864×1152) */
      modelKey: 'magic05_m_mage', glb: 'assets/magic05_m_mage_h35_opt.glb', glbBytes: 945304, sex: 'm', heightCm: 178,
      greeting: '우물가에 앉아 옛 마법서를 읽고 있지요. 새 기술을 배우고 싶다면 이쪽입니다.'
    }),
    /* v5.6.47 #87661/#87664: 태초의 섬 주문서 상인(이린) 제거 — 주문서 상인은 대도시(③ 백은의 성채) 전용. ① 태초 마을은 물약·스킬북·무기 3인. */
    mkIslandNpc({
      id: 'ti_weapon', role: 'weapon', shopName: '무기 상점',
      name: '보브', nameplate: '무기 상인 보브', title: '마을 대장장이 보브', place: '대장장이 앞 모루 옆',   /* v5.6.48 #88164: 철수 → 보브 (중세 개명) · v5.6.38 재배치 */
      x: 160, y: 500, unarmed: true, dialog2d: 'assets/npc_2d/npc_bob_clean.webp',   /* v5.6.55: 새 태초의 섬 v2 — 보브 부스 (0.119, 0.6614) walk=1 */   /* v5.6.48: 글래머3 구도 바스트업 클린 누끼 (864×1152) */
      modelKey: 'normal01_m', glb: 'assets/normal01_m_h35_opt.glb', glbBytes: 999628, sex: 'm', heightCm: 176,
      greeting: '불길은 좋아. 오늘 들어온 물건들 구경해 볼 텐가? 하루 세 번은 새로 들여온다.'
    })
  ];

  /* ── ③ 백은 마을 NPC 4종 (silver_citadel · tier 2 · v5.6.47: 전원 문 앞 보도블록 접지) ── */
  var CITADEL_SCALE = 4;   // 5376×3024 = master 1344×756 × 4
  function mkCitadelNpc(def) {
    var p = mkPos(def.x, def.y, CITADEL_SCALE);
    return {
      id: def.id, townId: 'silver_citadel', townTier: 2,
      role: def.role, shopType: def.role, shopName: def.shopName,
      name: def.name, nameplate: def.nameplate, title: def.title, place: def.place,
      master: p.master, uv: p.uv, full: p.full,
      modelKey: def.modelKey, glb: def.glb, glbBytes: def.glbBytes, bones: 65,
      sex: def.sex, heightCm: def.heightCm,
      facing: 'down',
      barrier: 'pillar',
      hitRadiusMaster: 9,
      interactRadiusMaster: 34,
      verified: true, placeholder: false,
      unarmed: !!def.unarmed, dialog2d: def.dialog2d || null,   /* v5.6.48: 전 NPC 좌측 50% 풀하이트 2D 바스트업 */
      greeting: def.greeting
    };
  }
  var CITADEL_NPCS = [
    mkCitadelNpc({
      id: 'sc_potion', role: 'potion', shopName: '물약 상점',
      name: '엘레나', nameplate: '물약 상인 엘레나', title: '시장 상점가 약재상 엘레나', place: '분수 광장 북서 · 약재상(초록 지붕) 문 앞 보도블록',   /* v5.6.31 고유 이름 · v5.6.47 #87652 접지: 지붕 위 (478,310) → 문 앞 보도블록 (524,331) walk=255 */
      x: 524, y: 331,
      modelKey: 'magic06_f_mage', glb: 'assets/magic06_f_mage_h35_opt.glb', glbBytes: 916024, sex: 'f', heightCm: 162,
      dialog2d: 'assets/npc_2d/npc_elena_clean.webp',   /* v5.6.48: 물약 상인 엘레나 — 글래머3 바스트업 정밀 누끼 */
      greeting: '백은 마을의 약재는 한결 깊은 향이 나지요. 성채 사냥엔 좋은 물약이 필수예요.'
    }),
    mkCitadelNpc({
      id: 'sc_skillbook', role: 'skillbook', shopName: '스킬북 상점',
      name: '비비안', nameplate: '스킬북 상인 비비안', title: '백은 서기관 비비안', place: '분수 광장 북서 · 큰집(청회색 지붕) 왼쪽 문 앞 보도블록',   /* v5.6.31 · v5.6.47 #87652 접지: (415,302) 지붕 → 문 앞 (428,331) walk=255 */
      x: 428, y: 331,
      modelKey: 'rare02_f_lord', glb: 'assets/rare02_f_lord_h35_opt.glb', glbBytes: 958296, sex: 'f', heightCm: 165,
      dialog2d: 'assets/npc_2d/npc_vivian_clean.webp',   /* v5.6.48: 스킬북 상인 비비안(섹시 교수님) — 글래머3 바스트업 정밀 누끼 */
      greeting: '성채의 기록은 분수 곁에 보관되어 있습니다. 오늘 펼쳐 볼 마법서를 골라 보시겠어요?'
    }),
    mkCitadelNpc({
      id: 'sc_scroll', role: 'scroll', shopName: '주문서 상점',
      name: '이린', nameplate: '주문서 상인 이린', title: '전설급 쌍둥이 대마법사 · 주문서 상인', place: '분수 광장 북서 · 약재상 옆 매대 앞 보도블록',   /* v5.6.47 #87671/#87674: 주문서 상인 = 이린 (동생 NPC 전용) · 아린(언니)은 플레이어블 전설 캐릭터 전용 */
      x: 548, y: 331,
      modelKey: 'irin', glb: 'assets/irin_h35_opt.glb', glbBytes: 1002484, sex: 'f', heightCm: 168,
      dialog2d: 'assets/npc_2d/npc_irin_scroll_cutout.webp',   /* v5.6.48: 주문서 상인 이린 전용 바스트업 누끼 (아린 플레이어블 누끼 절대 사용 금지!) */
      greeting: '백은의 주문서는 제가 맡을게요! 귀환 40 · 순간이동 100 · 젤과 세공석 30,000 · 장신구 40,000 · 데이 50,000 루멘. 언니 아린은 모험을 떠났지만, 지인 할인 10%는 제가 챙겨 드릴게요!'   /* v5.6.47: 이린 실 3D GLB (청록 쌍둥이 · 망토 없음) · v5.6.47 #87652 접지: (523,315) 지붕 → 문 앞 (548,331) walk=255 */
    }),
    mkCitadelNpc({
      id: 'sc_weapon', role: 'weapon', shopName: '무기 상점',
      name: '마르쿠스', nameplate: '무기 상인 마르쿠스', title: '백은 성채 무기 명장 마르쿠스', place: '분수 광장 동쪽 대장간 용광로 문 앞 보도블록',   /* v5.6.31 · v5.6.47 #87652 접지: 서문 망루 (302,428) → 대장간 문 앞 (821,332) walk=255 */
      x: 821, y: 332,
      modelKey: 'rare01_m_lord', glb: 'assets/rare01_m_lord_h35_opt.glb', glbBytes: 985780, sex: 'm', heightCm: 180,
      dialog2d: 'assets/npc_2d/npc_marcus_weapon.webp',   /* v5.6.48: 무기 상인 마르쿠스 — 바스트업 누끼 (WebP 변환 탑재) */
      greeting: '성채 대장간에 들어온 물건들은 격이 다릅니다. 희귀한 무기가 걸릴 때도 있지요.'
    })
  ];

  /* ── ④ 요정의 안개숲 초소 — 공통 템플릿 (placeholder · 아직 walk 마스크 없음 · 마스크 확정 후 실측 교체) ── */
  var ELF_SCALE = 4;   // 개념 마스터 1344×756 × 4 = 5376×3024 (6×6 · 조각당 224×126)
  function mkElfNpc(def) {
    var p = mkPos(def.x, def.y, ELF_SCALE);
    return {
      id: def.id, townId: 'elf_forest', townTier: 3,
      role: def.role, shopType: def.role, shopName: def.shopName,
      name: def.name, nameplate: def.nameplate, title: def.title, place: def.place,
      master: p.master, uv: p.uv, full: p.full,
      modelKey: def.modelKey, glb: def.glb, glbBytes: def.glbBytes, bones: 65,
      sex: def.sex, heightCm: def.heightCm,
      facing: 'down',
      barrier: 'pillar',
      hitRadiusMaster: 9,
      interactRadiusMaster: 34,
      verified: false, placeholder: true,
      placeholderNote: '④ 안개숲 타일·walk 마스크 확정 전 임시 좌표 — 확정 시 실측 255 좌표로 교체',
      greeting: def.greeting
    };
  }
  var ELF_NPCS = [
    mkElfNpc({
      id: 'ef_potion', role: 'potion', shopName: '물약 상점',
      name: '물약 상인', nameplate: '물약 상인', title: '안개숲 약초지기', place: '2-2 등불 여관 · 모닥불 광장 앞 (임시)',
      x: 520, y: 292,
      modelKey: 'magic04_f', glb: 'assets/magic04_f_h35_opt.glb', glbBytes: 916248, sex: 'f', heightCm: 162,
      greeting: '안개가 짙은 숲이지요. 이슬 맺힌 약초로 만든 물약을 챙겨 가세요.'
    }),
    mkElfNpc({
      id: 'ef_skillbook', role: 'skillbook', shopName: '스킬북 상점',
      name: '스킬북 상인', nameplate: '스킬북 상인', title: '숲의 이야기꾼', place: '2-4 빛나는 신목 광장 (임시)',
      x: 742, y: 270,
      modelKey: 'magic03_m', glb: 'assets/magic03_m_h35_opt.glb', glbBytes: 950732, sex: 'm', heightCm: 177.5,
      greeting: '신목 아래에서 읽는 마법서는 유난히 빛이 나지요.'
    }),
    mkElfNpc({
      id: 'ef_weapon', role: 'weapon', shopName: '무기 상점',
      name: '무기 상인', nameplate: '무기 상인', title: '초소 망루 병기지기', place: '2-5 시장 천막 · 초소 망루 앞 (임시)',
      x: 900, y: 300,
      modelKey: 'lancer_uncommon_f', glb: 'assets/lancer_uncommon_f_h35_opt.glb', glbBytes: 1032284, sex: 'f', heightCm: 163,
      greeting: '숲의 정령결이 깃든 물건들입니다. 오늘은 어떤 것이 걸렸을까요?'
    })
  ];

  /* ── 마을 목록 ── */
  var TOWNS = {
    talking_island: {
      id: 'talking_island', idx: '①', name: '태초 마을', fullName: '① 태초의 섬 · 태초 마을',
      tier: 1, tierLabel: TIER_META[1].label,
      mapKey: 'talking_island',
      mapName: '① 태초의 섬 + 태초 마을 완전체 (5×4 · 20조각)',
      mapDir: 'work/aden-idle-rpg/map_01_talking_island_complete_tiles/',
      masks: {
        masterWalk: 'master_walkable_1344x756.png',
        fullWalk: 'walkable_mask.png',
        masterShade: 'master_shade_occl_1344x756.png',
        fullShade: 'shade_occl_mask.png'
      },
      masterSize: [1344, 756], fullSize: [9856, 5544], scale: ISLAND_SCALE,
      returnAnchor: { x: 768, y: 618 },   // v5.6.48: 물약 상인 베스(구 미나) 자리 (여관 큰집 문 앞 흙길) — 자동 귀환 목적지
      available: true, placeholder: false,
      npcs: ISLAND_NPCS
    },
    silver_citadel: {
      id: 'silver_citadel', idx: '③', name: '백은 마을', fullName: '③ 백은의 성채 · 백은 마을',
      tier: 2, tierLabel: TIER_META[2].label,
      mapKey: 'silver_citadel',
      mapName: '③ 백은의 성채 v3 HQ (31조각)',
      mapDir: 'work/aden-idle-rpg/map_03_silver_citadel_v3_tiles_hq/',
      altDraftDir: 'work/aden-idle-rpg/map_03_silver_citadel_v3_tiles/',
      masks: { fullWalk: 'walk_mask.png', shade: 'shade_occl_mask.png', water: 'water_flow_mask.png', alive: 'alive_mask.png' },
      masterSize: [1344, 756], fullSize: [5376, 3024], scale: CITADEL_SCALE,
      returnAnchor: { x: 524, y: 331 },   /* v5.6.47 #87652: 물약 상인 엘레나 새 자리(문 앞 보도블록) — 자동 귀환 목적지 */
      available: true, placeholder: false,
      npcs: CITADEL_NPCS
    },
    elf_forest: {
      id: 'elf_forest', idx: '④', name: '요정의 안개숲 초소', fullName: '④ 요정의 안개숲 · 초소 거점',
      tier: 3, tierLabel: TIER_META[3].label,
      mapKey: 'elf_forest',
      mapName: '④ 요정의 안개숲 6×6 (컨셉 마스터 · 타일/마스크 확정 전)',
      mapDir: 'work/aden-idle-rpg/map_04_fairy_forest_6x6/',
      masks: { masterWalk: null, fullWalk: null },
      masterSize: [1344, 756], fullSize: [5376, 3024], scale: ELF_SCALE,
      returnAnchor: { x: 520, y: 292 },
      available: false, placeholder: true,
      placeholderNote: '공통 템플릿 — ④ 타일·walk 마스크 확정 후 좌표 실측(255) 교체 + available:true',
      npcs: ELF_NPCS
    }
  };
  var TOWN_LIST = [TOWNS.talking_island, TOWNS.silver_citadel, TOWNS.elf_forest];

  /* ── 자동 귀환 기본값 ── */
  var AUTO_RETURN = {
    states: ['HUNTING', 'RETURNING', 'RESTOCKING', 'WALKING_BACK'],
    cycle: ['HUNTING', 'RETURNING', 'RESTOCKING', 'WALKING_BACK', 'HUNTING'],
    defaultPotion: 'red',
    defaultTargetPotions: 30,          // 지휘 potionBuyCap 기본값(30개)
    potionBuyCapOptions: [10, 30, 50, 100, 999],
    trigger: 'AUTO ON + (HP 위험 또는 물약 0개) → 가까운 마을 → 물약 보충 → 직전 사냥터 복귀',
    crossMapPenalty: 1200,             // 다른 맵 마을까지 추가 거리(master px 환산)
    crossMapTravelSec: 4.0,            // 다른 맵 이동(포탈·0.4초 페이드) 소요 시간
    maxConsecutive: 5,                 // 연속 자동 귀환 5회 안전 정지 (2D v90 규칙)
    travelSpeedPxPerSec: 140           // 시뮬레이션 이동 속도 (master px/s)
  };

  window.TOWN_NPCS_V5610 = {
    version: '5.6.10',
    module: 'town_npcs_v5610',
    credits: 0,
    assetBase: ASSET_BASE,
    coords: {
      masterSize: [MASTER_W, MASTER_H],
      note: 'master x,y → uv = (x/1344, y/756) → full px = master × scale (① 7.3333 · ③④ 4)'
    },
    grades: GRADES,
    gradeMeta: GRADE_META,
    tierRarity: TIER_RARITY,
    tierMeta: TIER_META,
    townTiers: { talking_island: 1, silver_citadel: 2, elf_forest: 3 },
    towns: TOWNS,
    townList: TOWN_LIST,
    npcCount: ISLAND_NPCS.length + CITADEL_NPCS.length + ELF_NPCS.length,
    weaponPool: WEAPON_POOL,
    weaponById: WEAPON_BY_ID,
    weaponsByRarity: WEAPONS_BY_RARITY,
    shops: {
      potion: {
        shopType: 'potion', name: '물약 상점', currency: 'lumen',
        packs: POTION_PACK, potionMeta: POTION_META, items: POTION_ITEMS
      },
      skillbook: {
        shopType: 'skillbook', name: '스킬북 상점', currency: 'lumen',
        resetAt: '00:00 Asia/Seoul', dailyLimitPerGrade: 1, items: SKILLBOOK_ITEMS,
        note: '일반·매직 스킬북만 판매 (각 하루 1회) · 희귀 이상은 보스 드랍 전용'
      },
      weapon: {
        shopType: 'weapon', name: '무기 상점', currency: 'lumen',
        shelfSize: 6, refreshPerDay: 3, resetAt: '00:00 Asia/Seoul',
        tierRarityKey: 'tierRarity'
      },
      scroll: {
        shopType: 'scroll', name: '주문서 상점', currency: 'lumen',
        items: SCROLL_ITEMS,
        note: '귀환 40 · 순간이동 100 · 망각의 주문서 30,000 · 젤 30,000 · 세공석 30,000 · 장신구 40,000 · 데이 50,000 루멘 (#73180)'
      }
    },
    autoReturn: AUTO_RETURN,
    mapLinks: {
      talking_island: { talking_island: 0 },
      highway:        { talking_island: 1, silver_citadel: 1 },
      silver_citadel: { silver_citadel: 0 },
      elf_forest:     { elf_forest: 0 },
      catacomb:       { highway: 1 }
    }
  };
})();
