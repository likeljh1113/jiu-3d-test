/* ═══════════════════════════════════════════════════════════════════════════════════════
   《JIU ONLINE》 3D · v5.6.14 — ✨ 10연차 대성당 «2D 전신 투명 누끼» 레이어드 라이브 무대 (0 크레딧)
   window.CATHEDRAL_2D_V5614 · THREE 의존 0 · DOM + CSS keyframes + Canvas 2D 파티클 · ?v=5614

   · 29종 전신 투명 누끼 WebP (assets/fullbody_2d/fb_<key>_cutout.webp?v=5614 · 864×1152 RGBA · 원본 무수정 복사)
   · 원근 V자/반원 2열 포메이션 — 앞줄 5(센터 에이스 + 좌우 팔 + 좌우 날개) · 뒷줄 5(후열 안쪽 좌우 + 외곽 좌우 + 후열 중앙)
   · 캐릭터마다 다른 위상(phase)의 호흡(scaleY · 발바닥 고정) · 바람 흔들림(rotate) · 등장 스태거드 슬라이드 + 광원 버스트
   · 최고 등급 컬러 연동 — 바닥 평면 룬 발광(화이트 마스크 틴트) · 빛기둥(god rays) · 부유 빛가루(Canvas 파티클) · 등급 워시 · 에이스 광륜
   · 접지 — 컷아웃 bbox 실측으로 발바닥(y1)을 슬롯 발 위치에 1px 이내 정렬 + 타원 접지 그림자 + 등급 컬러 발밑 광휘
   · 모든 이미지 로드 실패 0 · 과금 호출 0 (images 0 · Tripo 0 · videos 0)
   ═══════════════════════════════════════════════════════════════════════════════════════ */
(function (global) {
  'use strict';

  var VERSION = '5.6.14';
  var ASSET_VER = '5637';   /* v5.6.37: 12맵 4K(황금 회랑 2×2 HQ) · 오크 숲 seam 수리 · 세이렌 10기 실루엣 · 도감 보상 다이어트 · AUTO 재개 맵 고정 — ?v=5637 캐시 버스팅 */   /* v5.6.36: 카리나 지팡이 · 심연 오우거 약탈왕 영웅 편입 · 루멘 몹 28변형 — ?v=5636 캐시 버스팅 */   /* v5.6.17: 히든 3인 투명 누끼 v2 교체 — ?v=5617 캐시 버스팅 */
  var DESIGN_ASPECT = 16 / 9;
  var IMG_W = 864, IMG_H = 1152;

  var CUTOUTS = {
  "seiren": {
    "file": "fb_seiren_cutout.webp",
    "name": "세이렌",
    "grade": "히든",
    "gradeKey": "hidden",
    "color": "#ffd25a",
    "sex": "여",
    "job": "쌍단검 암살자",
    "bbox": [
      48,
      114,
      793,
      1088
    ],
    "sha16": "4f6415652a281d22",
    "bytes": 139514
  },
  "karina": {
    "file": "fb_karina_cutout.webp",
    "name": "카리나",
    "grade": "히든",
    "gradeKey": "hidden",
    "color": "#ffd25a",
    "sex": "여",
    "job": "마법사",
    "bbox": [
      190,
      71,
      791,
      1104
    ],
    "sha16": "19ee506ddc29ce6c",
    "bytes": 116940
  },
  "sword_saint_v4": {
    "file": "fb_sword_saint_v4_cutout.webp",
    "name": "검성",
    "grade": "히든",
    "gradeKey": "hidden",
    "color": "#ffd25a",
    "sex": "남",
    "job": "태도 검객",
    "bbox": [
      47,
      89,
      824,
      1095
    ],
    "sha16": "3a87f4aad606b6ae",
    "bytes": 145368
  },
  "bella": {
    "file": "fb_bella_cutout.webp",
    "name": "벨라",
    "grade": "전설",
    "gradeKey": "legend",
    "color": "#c07cff",
    "sex": "여",
    "job": "화염 마법사",
    "bbox": [
      165,
      72,
      744,
      1128
    ],
    "sha16": "de5e873f6d1fb639",
    "bytes": 139676
  },
  "elin": {
    "file": "fb_elin_cutout.webp",
    "name": "엘린",
    "grade": "전설",
    "gradeKey": "legend",
    "color": "#c07cff",
    "sex": "여",
    "job": "엘프 궁수",
    "bbox": [
      70,
      39,
      799,
      1119
    ],
    "sha16": "050ee8e3e30ea6f5",
    "bytes": 151270
  },
  "kaien": {
    "file": "fb_kaien_cutout.webp",
    "name": "카이엔",
    "grade": "전설",
    "gradeKey": "legend",
    "color": "#c07cff",
    "sex": "남",
    "job": "용기사 · 대검",
    "bbox": [
      57,
      59,
      827,
      1125
    ],
    "sha16": "a258e312ae38f342",
    "bytes": 158560
  },
  "rowen": {
    "file": "fb_rowen_cutout.webp",
    "name": "로웬",
    "grade": "전설",
    "gradeKey": "legend",
    "color": "#c07cff",
    "sex": "여",
    "job": "기사 · 여신",
    "bbox": [
      162,
      87,
      787,
      1099
    ],
    "sha16": "08ecf8f7ff2b9435",
    "bytes": 137748
  },
  "serena": {
    "file": "fb_serena_cutout.webp",
    "name": "세레나",
    "grade": "전설",
    "gradeKey": "legend",
    "color": "#c07cff",
    "sex": "여",
    "job": "달빛 기사",
    "bbox": [
      58,
      75,
      740,
      1097
    ],
    "sha16": "f3a43469f56be74c",
    "bytes": 145410
  },
  "bea": {
    "file": "fb_bea_cutout.webp",
    "name": "베아",
    "grade": "영웅",
    "gradeKey": "epic",
    "color": "#ff4d57",
    "sex": "여",
    "job": "수호기사",
    "bbox": [
      154,
      112,
      713,
      1099
    ],
    "sha16": "b9e57b5e3f5bc0e3",
    "bytes": 131472
  },
  "garent": {
    "file": "fb_garent_cutout.webp",
    "name": "가렌트",
    "grade": "영웅",
    "gradeKey": "epic",
    "color": "#ff4d57",
    "sex": "남",
    "job": "기사 지휘관",
    "bbox": [
      133,
      71,
      752,
      1126
    ],
    "sha16": "91487b4b7dd84ccf",
    "bytes": 132338
  },
  "jade": {
    "file": "fb_jade_cutout.webp",
    "name": "제이드",
    "grade": "영웅",
    "gradeKey": "epic",
    "color": "#ff4d57",
    "sex": "남",
    "job": "쌍검 암살자",
    "bbox": [
      112,
      93,
      806,
      1126
    ],
    "sha16": "084a20ff69f086ec",
    "bytes": 130648
  },
  "kartoon": {
    "file": "fb_kartoon_cutout.webp",
    "name": "카르툰",
    "grade": "영웅",
    "gradeKey": "epic",
    "color": "#ff4d57",
    "sex": "남",
    "job": "오크 제왕 (보스)",
    "bbox": [
      30,
      45,
      807,
      1118
    ],
    "sha16": "a671a618efa19d4f",
    "bytes": 161490
  },
  "morgana": {
    "file": "fb_morgana_cutout.webp",
    "name": "모르가나",
    "grade": "영웅",
    "gradeKey": "epic",
    "color": "#ff4d57",
    "sex": "여",
    "job": "잔월의 심판관",
    "bbox": [
      139,
      60,
      689,
      1125
    ],
    "sha16": "fa68b1cf10e91e76",
    "bytes": 139162
  },
  "yurian": {
    "file": "fb_yurian_cutout.webp",
    "name": "유리안",
    "grade": "영웅",
    "gradeKey": "epic",
    "color": "#ff4d57",
    "sex": "여",
    "job": "엘프 궁수",
    "bbox": [
      187,
      97,
      778,
      1121
    ],
    "sha16": "9c13ef98c998fa01",
    "bytes": 113470
  },
  "yurina": {
    "file": "fb_yurina_cutout.webp",
    "name": "유리나",
    "grade": "영웅",
    "gradeKey": "epic",
    "color": "#ff4d57",
    "sex": "여",
    "job": "청명 마법사",
    "bbox": [
      89,
      70,
      783,
      1119
    ],
    "sha16": "a1de95db3a0ada8b",
    "bytes": 135916
  },
  "rare01_m_lord": {
    "file": "fb_rare01_m_lord_cutout.webp",
    "name": "희귀 군주 남",
    "grade": "희귀",
    "gradeKey": "rare",
    "color": "#4aa2ff",
    "sex": "남",
    "job": "군주",
    "bbox": [
      218,
      70,
      810,
      1123
    ],
    "sha16": "06fd6135c0fde1da",
    "bytes": 129734
  },
  "rare02_f_lord": {
    "file": "fb_rare02_f_lord_cutout.webp",
    "name": "희귀 군주 여",
    "grade": "희귀",
    "gradeKey": "rare",
    "color": "#4aa2ff",
    "sex": "여",
    "job": "군주",
    "bbox": [
      129,
      73,
      805,
      1123
    ],
    "sha16": "5c400d1c7c135d53",
    "bytes": 145000
  },
  "assassin_rare_f": {
    "file": "fb_assassin_rare_f_cutout.webp",
    "name": "그림자 검무사 여",
    "grade": "희귀",
    "gradeKey": "rare",
    "color": "#4aa2ff",
    "sex": "여",
    "job": "그림자 검무사",
    "bbox": [
      52,
      76,
      806,
      1127
    ],
    "sha16": "4bad5756f76afbd0",
    "bytes": 121070
  },
  "lancer_rare_m": {
    "file": "fb_lancer_rare_m_cutout.webp",
    "name": "희귀 창병 남",
    "grade": "희귀",
    "gradeKey": "rare",
    "color": "#4aa2ff",
    "sex": "남",
    "job": "창병",
    "bbox": [
      150,
      28,
      819,
      1131
    ],
    "sha16": "caa21e5bb2e18baa",
    "bytes": 133454
  },
  "assassin_uncommon_m": {
    "file": "fb_assassin_uncommon_m_cutout.webp",
    "name": "매직 암살자 남",
    "grade": "매직",
    "gradeKey": "uncommon",
    "color": "#5fe08a",
    "sex": "남",
    "job": "암살자",
    "bbox": [
      127,
      71,
      704,
      1123
    ],
    "sha16": "4e7e009a59982309",
    "bytes": 110536
  },
  "lancer_uncommon_f": {
    "file": "fb_lancer_uncommon_f_cutout.webp",
    "name": "매직 창병 여",
    "grade": "매직",
    "gradeKey": "uncommon",
    "color": "#5fe08a",
    "sex": "여",
    "job": "창병",
    "bbox": [
      34,
      108,
      817,
      1085
    ],
    "sha16": "a37eb3d376d33d0e",
    "bytes": 123188
  },
  "magic03_m": {
    "file": "fb_magic03_m_cutout.webp",
    "name": "매직 궁수 남",
    "grade": "매직",
    "gradeKey": "uncommon",
    "color": "#5fe08a",
    "sex": "남",
    "job": "궁수",
    "bbox": [
      85,
      69,
      646,
      1127
    ],
    "sha16": "09785305c97899f7",
    "bytes": 110642
  },
  "magic04_f": {
    "file": "fb_magic04_f_cutout.webp",
    "name": "매직 궁수 여",
    "grade": "매직",
    "gradeKey": "uncommon",
    "color": "#5fe08a",
    "sex": "여",
    "job": "궁수",
    "bbox": [
      83,
      86,
      670,
      1090
    ],
    "sha16": "5b91b834daea7a59",
    "bytes": 108092
  },
  "magic05_m_mage": {
    "file": "fb_magic05_m_mage_cutout.webp",
    "name": "매직 마법사 남",
    "grade": "매직",
    "gradeKey": "uncommon",
    "color": "#5fe08a",
    "sex": "남",
    "job": "마법사",
    "bbox": [
      90,
      79,
      709,
      1099
    ],
    "sha16": "f1ef72150e56ea81",
    "bytes": 105968
  },
  "magic06_f_mage": {
    "file": "fb_magic06_f_mage_cutout.webp",
    "name": "매직 마법사 여",
    "grade": "매직",
    "gradeKey": "uncommon",
    "color": "#5fe08a",
    "sex": "여",
    "job": "마법사",
    "bbox": [
      246,
      81,
      676,
      1107
    ],
    "sha16": "55233b44a7e63b06",
    "bytes": 94138
  },
  "normal01_m": {
    "file": "fb_normal01_m_cutout.webp",
    "name": "일반 기사/전사 남",
    "grade": "일반",
    "gradeKey": "common",
    "color": "#cfd6e2",
    "sex": "남",
    "job": "기사/전사",
    "bbox": [
      152,
      70,
      652,
      1123
    ],
    "sha16": "396e7ead30fb1ff1",
    "bytes": 109284
  },
  "normal02_f": {
    "file": "fb_normal02_f_cutout.webp",
    "name": "일반 기사/전사 여",
    "grade": "일반",
    "gradeKey": "common",
    "color": "#cfd6e2",
    "sex": "여",
    "job": "기사/전사",
    "bbox": [
      70,
      83,
      681,
      1106
    ],
    "sha16": "45276025fa04eeb5",
    "bytes": 105554
  },
  "assassin_common_f": {
    "file": "fb_assassin_common_f_cutout.webp",
    "name": "일반 도적 여",
    "grade": "일반",
    "gradeKey": "common",
    "color": "#cfd6e2",
    "sex": "여",
    "job": "도적",
    "bbox": [
      159,
      90,
      658,
      1117
    ],
    "sha16": "32749ce5f7418580",
    "bytes": 86290
  },
  "lancer_common_m": {
    "file": "fb_lancer_common_m_cutout.webp",
    "name": "일반 창병 남",
    "grade": "일반",
    "gradeKey": "common",
    "color": "#cfd6e2",
    "sex": "남",
    "job": "창병",
    "bbox": [
      83,
      66,
      751,
      1124
    ],
    "sha16": "71ab8ee6e08203fe",
    "bytes": 104346
  }
};
  var KEYS = Object.keys(CUTOUTS);

  /* 등급별 발광 계조 — 공식 등급 색 (일반 #cfd6e2 · 매직 #5fe08a · 희귀 #4aa2ff · 영웅 #ff4d57 · 전설 #c07cff · 히든 #ffd25a) */
  var GRADE_GLOW = {
    common:   { key: 'common',   name: '일반', rank: 0, color: '#cfd6e2', rgb: '207,214,226', runeOp: 0.58, haloOp: 0.048, rayOp: 0.20, washOp: 0.075, motes: 14, glow: 0.00, gla: 0.00, fgo: 0.00 },
    uncommon: { key: 'uncommon', name: '매직', rank: 1, color: '#5fe08a', rgb: '95,224,138',  runeOp: 0.64, haloOp: 0.060, rayOp: 0.27, washOp: 0.105, motes: 22, glow: 0.22, gla: 0.40, fgo: 0.22 },
    rare:     { key: 'rare',     name: '희귀', rank: 2, color: '#4aa2ff', rgb: '74,162,255',  runeOp: 0.70, haloOp: 0.072, rayOp: 0.35, washOp: 0.135, motes: 32, glow: 0.42, gla: 0.55, fgo: 0.36 },
    epic:     { key: 'epic',     name: '영웅', rank: 3, color: '#ff4d57', rgb: '255,77,87',   runeOp: 0.76, haloOp: 0.085, rayOp: 0.43, washOp: 0.165, motes: 44, glow: 0.62, gla: 0.68, fgo: 0.48 },
    legend:   { key: 'legend',   name: '전설', rank: 4, color: '#c07cff', rgb: '192,124,255', runeOp: 0.84, haloOp: 0.100, rayOp: 0.52, washOp: 0.20, motes: 58, glow: 0.82, gla: 0.80, fgo: 0.62 },
    hidden:   { key: 'hidden',   name: '히든', rank: 5, color: '#ffd25a', rgb: '255,210,90',  runeOp: 0.90, haloOp: 0.118, rayOp: 0.63, washOp: 0.235, motes: 78, glow: 1.00, gla: 0.92, fgo: 0.78 }
  };
  var KR2KEY = { '일반': 'common', '매직': 'uncommon', '희귀': 'rare', '영웅': 'epic', '전설': 'legend', '히든': 'hidden' };
  function gradeKeyOf(g) { if (!g) return 'common'; if (GRADE_GLOW[g]) return g; return KR2KEY[g] || 'common'; }

  /* v5.6.15 (#65348) — 넓은 U자/부채꼴 10인 대열 · 원근 스케일 3단 고정 (앞줄 1.00 → 중간줄 0.86 → 뒷줄 0.74)
     · 센터 에이스 바로 뒤(중앙 뒤) 슬롯은 완전히 비움 (뒤에 거인 현상 0 · 4:3 접은 화면까지 검증)
     · u: 디자인 박스 가로 비율 · v: 발 위치 세로 비율(낮을수록 뒤) · vh: 보이는 인물 키(디자인 박스 세로 비율 = 0.375 × scale)
     · z-index 는 발바닥 v 기준 오름차순 (v 클수록·앞일수록 높음) · 같은 줄끼리 좌우 대칭 쌍 순서 (홀수 n = 에이스 포함, 짝수 n = 좌우 쌍) */
  var FRONT_VH = 0.375;
  var TIER_CAP = { front: 1.00, mid: 0.86, back: 0.74 };
  var SLOTS = [
    { idx: 0, role: 'ace',        label: '센터 에이스', tier: 'front', scale: 1.00, u: 0.500, v: 0.896, vh: 0.375,    z: 60, delay: 0.05 },
    { idx: 1, role: 'front_R',    label: '앞줄 우',     tier: 'front', scale: 1.00, u: 0.755, v: 0.892, vh: 0.375,    z: 58, delay: 0.20 },
    { idx: 2, role: 'front_L',    label: '앞줄 좌',     tier: 'front', scale: 1.00, u: 0.245, v: 0.892, vh: 0.375,    z: 58, delay: 0.20 },
    { idx: 3, role: 'mid_OR',     label: '중간줄 외곽 우', tier: 'mid', scale: 0.86, u: 0.900, v: 0.860, vh: 0.3225,  z: 42, delay: 0.36 },
    { idx: 4, role: 'mid_OL',     label: '중간줄 외곽 좌', tier: 'mid', scale: 0.86, u: 0.100, v: 0.860, vh: 0.3225,  z: 42, delay: 0.36 },
    { idx: 5, role: 'mid_IR',     label: '중간줄 안쪽 우', tier: 'mid', scale: 0.86, u: 0.635, v: 0.860, vh: 0.3225,  z: 42, delay: 0.30 },
    { idx: 6, role: 'mid_IL',     label: '중간줄 안쪽 좌', tier: 'mid', scale: 0.86, u: 0.365, v: 0.860, vh: 0.3225,  z: 42, delay: 0.30 },
    { idx: 7, role: 'back_OR',    label: '뒷줄 우',     tier: 'back',  scale: 0.74, u: 0.830, v: 0.820, vh: 0.2775,  z: 26, delay: 0.46 },
    { idx: 8, role: 'back_OL',    label: '뒷줄 좌',     tier: 'back',  scale: 0.74, u: 0.170, v: 0.820, vh: 0.2775,   z: 26, delay: 0.46 },
    { idx: 9, role: 'back_IL',    label: '뒷줄 안쪽 좌', tier: 'back',  scale: 0.74, u: 0.330, v: 0.804, vh: 0.2775,  z: 22, delay: 0.50 }
  ];

  function cutoutUrl(key) { var c = CUTOUTS[key]; return c ? ('assets/fullbody_2d/' + c.file + '?v=' + ASSET_VER) : null; }
  function clamp(v, a, b) { return v < a ? a : v > b ? b : v; }
  function mulberry32(a) { return function () { a |= 0; a = a + 0x6D2B79F5 | 0; var t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

  /* 캐릭터별 호흡/바람 위상 — 인덱스+키 해시로 결정적(다른 캐릭터 = 다른 위상) */
  function motionOf(i, key) {
    var h = 0; for (var k = 0; k < key.length; k++) h = (h * 31 + key.charCodeAt(k)) >>> 0;
    var r = mulberry32((h ^ (0x5614 + i * 131)) >>> 0);
    var bd = 3.05 + 1.35 * r();
    var amp = 0.011 + 0.006 * r();
    var sd = 5.2 + 3.4 * r();
    var sway = 0.42 + 0.55 * r();
    var ph = 0.08 + 0.9 * r();
    var sph = (ph * 0.37 + 0.11) % 1;
    return { bd: +bd.toFixed(2), amp: +amp.toFixed(4), sd: +sd.toFixed(2), sway: +sway.toFixed(2),
      bph: (-ph * bd).toFixed(2) + 's', sph: (-sph * sd).toFixed(2) + 's', phase: +ph.toFixed(3) };
  }

  /* 10인 미만(1·2·…·9회)도 좌우 대칭이 되도록 슬롯 선택 — 홀수: 센터 포함 0..n-1 · 짝수: 좌우 쌍 1..n */
  function slotsFor(n) {
    var out = [];
    if (n >= 10) return SLOTS.slice(0, 10);
    var start = (n % 2 === 0) ? 1 : 0;
    for (var i = 0; i < n; i++) out.push(SLOTS[start + i]);
    return out;
  }

  function el(tag, cls, style) { var e = global.document.createElement(tag); if (cls) e.className = cls; if (style) e.setAttribute('style', style); return e; }

  function makeSprite(rgb, white) {
    var S = 64, cv = global.document.createElement('canvas'); cv.width = cv.height = S;
    var g = cv.getContext('2d'); var c = white ? '255,248,232' : rgb;
    var gr = g.createRadialGradient(S / 2, S / 2, 0, S / 2, S / 2, S / 2);
    gr.addColorStop(0, 'rgba(' + c + ',1)'); gr.addColorStop(0.28, 'rgba(' + c + ',0.62)');
    gr.addColorStop(0.62, 'rgba(' + c + ',0.18)'); gr.addColorStop(1, 'rgba(' + c + ',0)');
    g.fillStyle = gr; g.fillRect(0, 0, S, S); return cv;
  }

  function makeParticles(G) {
    var rnd = mulberry32((0x5614 + G.rank * 977 + 13) >>> 0); var arr = [], n = G.motes;
    for (var i = 0; i < n; i++) {
      var y0 = 0.52 + 0.40 * rnd();
      arr.push({
        x0: 0.5 + (rnd() - 0.5) * (0.50 + 0.34 * rnd()),
        y0: y0,
        rise: 0.26 + 0.44 * rnd(),
        sp: 0.030 + 0.070 * rnd(),
        ph: rnd(),
        wob: 0.006 + 0.024 * rnd(),
        wf: 0.5 + 1.3 * rnd(),
        tw: 2.2 + 4.8 * rnd(),
        sz: (2.5 + 4.1 * rnd()) * (rnd() < 0.16 ? 1.7 : 1),
        a: 0.44 + 0.52 * rnd(),
        white: rnd() < 0.22,
        streak: (G.rank >= 4) && (rnd() < 0.18)
      });
    }
    return arr;
  }

  function layout(stage) {
    var iw = global.innerWidth || 1280, ih = global.innerHeight || 720;
    var W = iw, H = iw * 9 / 16;
    if (H < ih) { H = ih; W = ih * 16 / 9; }
    stage.iw = iw; stage.ih = ih; stage.W = W; stage.H = H;
    stage.design.style.width = W + 'px';
    stage.design.style.height = H + 'px';
    stage.root.style.setProperty('--dh', H + 'px');
    var dpr = Math.min(2, global.devicePixelRatio || 1);
    if (stage.cv.width !== Math.round(W * dpr) || stage.cv.height !== Math.round(H * dpr)) {
      stage.cv.width = Math.round(W * dpr); stage.cv.height = Math.round(H * dpr);
    }
    stage.mctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    stage.dpr = dpr;
  }

  /* ══════════════════ 무대 생성 ══════════════════ */
  function build(container, opts) {
    opts = opts || {};
    if (!container) return null;
    var all = (opts.units || []).filter(function (u) { return u && u.key && CUTOUTS[u.key]; }).slice(0, 10);
    if (!all.length) return null;
    var n = all.length;
    var slots = slotsFor(n);
    var units = [];
    for (var i = 0; i < n; i++) units.push({ unit: all[i], slot: slots[i] });

    var highest = gradeKeyOf(opts.highest || all[0].grade || CUTOUTS[all[0].key].gradeKey);
    /* 최고 등급은 실제 등급들로 다시 계산 (전달값 신뢰 불가 시 대비) */
    var bestRank = -1;
    for (var q = 0; q < n; q++) { var gq = gradeKeyOf(all[q].grade || CUTOUTS[all[q].key].gradeKey); var rq = GRADE_GLOW[gq].rank; if (rq > bestRank) { bestRank = rq; highest = gq; } }
    var GH = GRADE_GLOW[highest] || GRADE_GLOW.common;

    var aspect = (global.innerWidth || 1280) / Math.max(1, global.innerHeight || 720);
    var kx = Math.min(1, Math.max(0.74, (aspect / DESIGN_ASPECT) * 1.02));

    var root = el('div', 'c2d-root');
    root.setAttribute('data-ver', VERSION);
    root.setAttribute('data-highest', highest);
    root.style.setProperty('--gc', GH.color);
    root.style.setProperty('--rgb', GH.rgb);
    root.style.setProperty('--rune', GH.runeOp.toFixed(3));
    root.style.setProperty('--halo', GH.haloOp.toFixed(3));
    root.style.setProperty('--ray', GH.rayOp.toFixed(3));
    root.style.setProperty('--wash', GH.washOp.toFixed(3));

    var design = el('div', 'c2d-design');
    design.appendChild(el('div', 'c2d-bg'));
    design.appendChild(el('div', 'c2d-wash'));
    design.appendChild(el('div', 'c2d-halo'));
    var rays = el('div', 'c2d-rays');
    rays.innerHTML = '<i class="c2d-ray r1"></i><i class="c2d-ray r2"></i><i class="c2d-ray r3"></i><i class="c2d-ray r4"></i>';
    design.appendChild(rays);
    var rune = el('div', 'c2d-rune');
    rune.innerHTML = '<i class="c2d-rune-bloom"></i><i class="c2d-rune-core"></i>';
    design.appendChild(rune);

    var chars = [], shadows = [], footglows = [], bursts = [], anim = [];
    for (var j = 0; j < units.length; j++) {
      var u0 = units[j].unit, sl = units[j].slot, c = CUTOUTS[u0.key];
      var gk = gradeKeyOf(u0.grade || c.gradeKey), G = GRADE_GLOW[gk] || GRADE_GLOW.common;
      var bb = c.bbox; var bw = Math.max(1, bb[2] - bb[0]), bh = Math.max(1, bb[3] - bb[1]);
      var cm = Number(u0.cm) || 172;
      /* v5.6.15 (#65348): 키 보정 폭을 0.94~1.06 으로 제한 + 3단 스케일 캡 — 뒷줄이 앞줄보다 커지는 역전 0
         (뒷줄 최대 0.2775×1.06 = 0.294 < 중간줄 최소 0.3225×0.94 = 0.303 < 앞줄 최소 0.375×0.94 = 0.3525) */
      var hfac = clamp(cm / 172, 0.94, 1.06);
      var tierCap = TIER_CAP[sl.tier || 'front'] || 1.0;
      var vh = Math.min(sl.vh, FRONT_VH * tierCap) * hfac;   /* 보이는 인물 키 / 디자인 세로 (원근 스케일 캡) */
      var ihf = vh * IMG_H / bh;                   /* 컷아웃 이미지 박스 높이 / 디자인 세로 */
      var fpp = (IMG_H - bb[3]) / IMG_H;           /* 아래 투명 여백 / 이미지 높이 */
      var fxf = (IMG_W / 2 - (bb[0] + bb[2]) / 2) / IMG_W;   /* 인물 가로 중심 보정 / 이미지 가로 (+오른쪽) */
      var uu = 0.5 + (sl.u - 0.5) * kx;
      var vv = sl.v;
      var m = motionOf(j, u0.key);
      var delay = sl.delay + j * 0.012;
      var baseV = '--u:' + uu.toFixed(4) + ';--v:' + vv.toFixed(4) + ';--vh:' + vh.toFixed(4) + ';--ihf:' + ihf.toFixed(4) + ';--fpp:' + fpp.toFixed(4) + ';--fxf:' + fxf.toFixed(4) + ';--z:' + sl.z + ';';
      var own = '--cg:' + G.color + ';--crgb:' + G.rgb + ';--gr:' + G.glow.toFixed(2) + ';--gla:' + G.gla.toFixed(2) + ';--fgo:' + G.fgo.toFixed(2) + ';';

      if (G.rank >= 1) {
        var fg = el('div', 'c2d-footglow', baseV + own + '--ph:' + m.bph + ';');
        fg.setAttribute('data-idx', String(j));
        design.appendChild(fg); footglows.push(fg);
      }
      var sh = el('div', 'c2d-shadow', baseV + own + '--ph:' + m.bph + ';--bd:' + m.bd + 's;');
      sh.setAttribute('data-idx', String(j));
      design.appendChild(sh); shadows.push(sh);

      var ch = el('div', 'c2d-char g-' + gk + ' r' + G.rank + (j === 0 ? ' is-ace' : '') + (sl.tier === 'back' ? ' is-back' : ''),
        baseV + own + '--d:' + delay.toFixed(2) + 's;--bd:' + m.bd + 's;--amp:' + m.amp + ';--sd:' + m.sd + 's;--sway:' + m.sway + 'deg;--bph:' + m.bph + ';--sph:' + m.sph + ';--aceop:' + (0.26 + 0.13 * G.rank).toFixed(2) + ';');
      ch.setAttribute('data-idx', String(j)); ch.setAttribute('data-key', u0.key); ch.setAttribute('data-grade', gk); ch.setAttribute('data-role', sl.role);
      var inner = '';
      if (j === 0) inner += '<div class="c2d-ace-burst"></div>';
      inner += '<div class="c2d-thread"></div><div class="c2d-burst"></div><div class="c2d-ring"></div>' +
        '<div class="c2d-ent"><div class="c2d-breathe"><div class="c2d-sway"><img class="c2d-img" alt="" draggable="false" decoding="async" src="' + cutoutUrl(u0.key) + '"></div></div></div>';
      ch.innerHTML = inner;
      design.appendChild(ch);
      chars.push(ch);
      anim.push({ idx: j, key: u0.key, name: u0.name || c.name, grade: gk, role: sl.role, tier: sl.tier || 'front', scale: sl.scale || 1, slotIdx: sl.idx, u: uu, v: vv, vh: vh, ihf: ihf, fpp: fpp, fxf: fxf, z: sl.z, delay: delay, motion: m, color: G.color, glow: G.glow, gradeRank: G.rank });
    }
    var cv = el('canvas', 'c2d-motes');
    design.appendChild(cv);
    design.appendChild(el('div', 'c2d-vignette'));
    root.appendChild(design);
    container.appendChild(root);

    var stage = {
      version: VERSION, root: root, design: design, cv: cv, mctx: cv.getContext('2d'),
      highest: highest, glow: GH, units: anim, chars: chars, shadows: shadows, bursts: bursts, footglows: footglows,
      parts: makeParticles(GH), sprites: { g: makeSprite(GH.rgb, false), w: makeSprite(GH.rgb, true) },
      frames: 0, t0: null, lastT: 0, active: true, iw: 0, ih: 0, W: 0, H: 0, dpr: 1
    };
    layout(stage);
    return stage;
  }

  /* ══════════════════ 파티클 (부유 빛가루) ══════════════════ */
  function drawMotes(stage, t) {
    var ctx = stage.mctx, W = stage.W, H = stage.H; if (!ctx) return;
    ctx.clearRect(0, 0, W, H);
    ctx.globalCompositeOperation = 'lighter';
    var parts = stage.parts, spr = stage.sprites, k = H / 756;
    for (var i = 0; i < parts.length; i++) {
      var p = parts[i];
      var cyc = ((t * p.sp + p.ph) % 1 + 1) % 1;
      var fade = Math.sin(Math.PI * cyc);              /* 0→1→0 */
      if (fade <= 0.01) continue;
      var x = (p.x0 + Math.sin(t * p.wf + p.ph * 6.283) * p.wob) * W;
      var y = (p.y0 - cyc * p.rise) * H;
      var tw = 0.62 + 0.38 * Math.sin(t * p.tw + p.ph * 12.56);
      var a = clamp(fade * tw * p.a, 0, 1);
      var r = p.sz * k * (0.75 + 0.5 * fade);
      ctx.globalAlpha = a;
      ctx.drawImage(p.white ? spr.w : spr.g, x - r, y - r, r * 2, r * 2);
      if (p.streak) {
        var L = r * 5.5 * fade;
        var g = ctx.createLinearGradient(x, y, x, y - L);
        var c = p.white ? '255,248,232' : stage.glow.rgb;
        g.addColorStop(0, 'rgba(' + c + ',' + (a * 0.55).toFixed(3) + ')'); g.addColorStop(1, 'rgba(' + c + ',0)');
        ctx.strokeStyle = g; ctx.lineWidth = Math.max(1, r * 0.42);
        ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x, y - L); ctx.stroke();
      }
    }
    ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  }

  /* ══════════════════ 프레임 업데이트 (메인 RAF 에서 호출 — 자체 RAF 0) ══════════════════ */
  function update(stage, st, dt, down) {
    if (!stage || !stage.root) return;
    if (stage.t0 == null) stage.t0 = st;
    var iw = global.innerWidth || 1280, ih = global.innerHeight || 720;
    if (iw !== stage.iw || ih !== stage.ih) layout(stage);
    stage.frames++;
    stage.lastT = st;
    if (stage.mctx) drawMotes(stage, st);
    if (down != null && down < 0.999) stage.root.style.opacity = clamp(down, 0, 1).toFixed(3);
    else if (stage.root.style.opacity) stage.root.style.opacity = '';
  }
  function resize(stage) { if (stage && stage.design) layout(stage); }

  function dispose(stage) {
    if (!stage) return;
    try { if (stage.root && stage.root.parentNode) stage.root.parentNode.removeChild(stage.root); } catch (e) {}
    stage.active = false; stage.root = null; stage.design = null; stage.cv = null; stage.mctx = null;
  }

  /* ══════════════════ 실측 정보 (검증 · 디버그 API) ══════════════════ */
  function stageInfo(stage) {
    if (!stage || !stage.root) return null;
    var g = global, dr = stage.design.getBoundingClientRect();
    var out = {
      version: VERSION, highest: stage.highest, glow: stage.glow, frames: stage.frames, t: +stage.lastT.toFixed(3),
      W: stage.W, H: stage.H, rect: { x: +dr.left.toFixed(1), y: +dr.top.toFixed(1), w: +dr.width.toFixed(1), h: +dr.height.toFixed(1) },
      gradeColor: (g.getComputedStyle(stage.root).getPropertyValue('--gc') || '').trim(),
      expectedColor: (GRADE_GLOW[stage.highest] || GRADE_GLOW.common).color,
      particles: stage.parts.length, canvas: { w: stage.cv.width, h: stage.cv.height },
      chars: [], rune: null, rays: null, shadows: 0, footglows: 0
    };
    var nodes = stage.root.querySelectorAll('.c2d-char');
    for (var i = 0; i < nodes.length; i++) {
      var node = nodes[i], img = node.querySelector('.c2d-img');
      var info = stage.units[i] || {};
      var r = img.getBoundingClientRect();
      var bb = (CUTOUTS[node.getAttribute('data-key')] || {}).bbox || [0, 0, IMG_W, IMG_H];
      var vis = {
        x0: r.left + r.width * bb[0] / IMG_W, x1: r.left + r.width * bb[2] / IMG_W,
        y0: r.top + r.height * bb[1] / IMG_H, y1: r.top + r.height * bb[3] / IMG_H
      };
      vis.w = vis.x1 - vis.x0; vis.h = vis.y1 - vis.y0;
      var expFeet = dr.top + (info.v || 0) * dr.height;
      var offH = img.offsetHeight || 0, offW = img.offsetWidth || 0;
      var layoutFeet = dr.top + node.offsetTop - offH * (1 - bb[3] / IMG_H);
      var swayDeg = info.motion ? info.motion.sway : 0;
      var swayTol = (offW / 2) * Math.abs(Math.sin(swayDeg * Math.PI / 180)) + 1.6;
      var visDelta = vis.y1 - expFeet;
      var bc = g.getComputedStyle(node.querySelector('.c2d-breathe') || node);
      var sc = g.getComputedStyle(node.querySelector('.c2d-sway') || node);
      var ec = g.getComputedStyle(node.querySelector('.c2d-ent') || node);
      var sh = node.parentNode.querySelector('.c2d-shadow[data-idx="' + i + '"]');
      var shr = sh ? sh.getBoundingClientRect() : null;
      var fg = node.parentNode.querySelector('.c2d-footglow[data-idx="' + i + '"]');
      var fgr = fg ? fg.getBoundingClientRect() : null;
      out.chars.push({
        idx: i, key: node.getAttribute('data-key'), name: info.name || null, grade: node.getAttribute('data-grade'), role: node.getAttribute('data-role'), tier: info.tier || null, scale: info.scale || null,
        slotIdx: info.slotIdx, u: info.u, v: info.v, vh: info.vh, z: info.z, delay: info.delay, color: info.color, glow: info.glow, phase: info.motion ? info.motion.phase : null,
        src: img.getAttribute('src'), complete: !!img.complete, natural: [img.naturalWidth, img.naturalHeight],
        rect: { x: +r.left.toFixed(1), y: +r.top.toFixed(1), w: +r.width.toFixed(1), h: +r.height.toFixed(1) },
        layoutRect: { x: +(dr.left + node.offsetLeft - offW / 2).toFixed(1), y: +(dr.top + node.offsetTop - offH).toFixed(1), w: offW, h: offH },
        vis: { x0: +vis.x0.toFixed(1), x1: +vis.x1.toFixed(1), y0: +vis.y0.toFixed(1), y1: +vis.y1.toFixed(1), w: +vis.w.toFixed(1), h: +vis.h.toFixed(1) },
        feetY: +vis.y1.toFixed(2), expectedFeetY: +expFeet.toFixed(2), layoutFeet: +layoutFeet.toFixed(2),
        grounded: Math.abs(layoutFeet - expFeet) <= 1.0, visFootDelta: +visDelta.toFixed(2), swayTol: +swayTol.toFixed(2),
        visualGrounded: Math.abs(visDelta) <= swayTol,
        onDais: (info.v || 0) >= 0.80,
        anim: { entName: ec.animationName, entDelay: ec.animationDelay, entTransform: ec.transform, entOpacity: ec.opacity,
          breatheName: bc.animationName, breatheDur: bc.animationDuration, breatheDelay: bc.animationDelay, breatheTransform: bc.transform,
          swayName: sc.animationName, swayDur: sc.animationDuration, swayDelay: sc.animationDelay, swayTransform: sc.transform },
        shadow: !!(shr && shr.width > 4), shadowRect: shr ? { w: +shr.width.toFixed(1), h: +shr.height.toFixed(1), o: +parseFloat(g.getComputedStyle(sh).opacity).toFixed(2) } : null,
        footglow: !!(fgr && fgr.width > 4) ? { w: +fgr.width.toFixed(1), o: +parseFloat(g.getComputedStyle(fg).opacity).toFixed(2) } : null
      });
    }
    var rc = stage.root.querySelector('.c2d-rune-core');
    if (rc) {
      var rcs = g.getComputedStyle(rc), rcr = rc.getBoundingClientRect();
      out.rune = { visible: parseFloat(rcs.opacity) > 0.02 && rcs.display !== 'none', opacity: +parseFloat(rcs.opacity).toFixed(3), color: rcs.backgroundColor,
        mask: String(rcs.webkitMaskImage || rcs.maskImage || '').slice(0, 140), blend: rcs.mixBlendMode,
        rect: { x: +rcr.left.toFixed(1), y: +rcr.top.toFixed(1), w: +rcr.width.toFixed(1), h: +rcr.height.toFixed(1) },
        cx: +(rcr.left + rcr.width / 2).toFixed(1), cy: +(rcr.top + rcr.height / 2).toFixed(1),
        expCx: +(dr.left + 0.5022 * dr.width).toFixed(1), expCy: +(dr.top + 0.8095 * dr.height).toFixed(1) };
    }
    var re = stage.root.querySelector('.c2d-rays');
    if (re) { var res = g.getComputedStyle(re); out.rays = { opacity: +parseFloat(res.opacity).toFixed(3), beams: re.querySelectorAll('.c2d-ray').length }; }
    var ab = stage.root.querySelector('.c2d-ace-burst');
    if (ab) { var abs_ = g.getComputedStyle(ab); out.aceBurst = { opacity: +parseFloat(abs_.opacity).toFixed(3), w: +ab.getBoundingClientRect().width.toFixed(1) }; }
    out.shadows = out.chars.filter(function (c) { return c.shadow; }).length;
    out.footglows = out.chars.filter(function (c) { return !!c.footglow; }).length;
    out.grounded = out.chars.filter(function (c) { return c.grounded; }).length;
    out.loaded = out.chars.filter(function (c) { return c.complete && c.natural[0] > 0; }).length;
    return out;
  }

  function probeMotes(stage) {
    if (!stage || !stage.cv) return null;
    try {
      var g = stage.cv.getContext('2d'), W = stage.cv.width, H = stage.cv.height;
      var d = g.getImageData(0, 0, W, H).data, n = 0, sum = 0, c = 0;
      var step = Math.max(1, Math.floor(Math.sqrt(W * H / 12000)));
      for (var y = 0; y < H; y += step) for (var x = 0; x < W; x += step) { var a = d[(y * W + x) * 4 + 3]; c++; sum += a; if (a > 10) n++; }
      return { w: W, h: H, samples: c, nonEmpty: n, alphaSum: sum };
    } catch (e) { return { error: String(e && e.message || e) }; }
  }

  /* 29종 전원 로드 실측 (검증용) */
  function preloadAll() {
    return Promise.all(KEYS.map(function (key) {
      return new Promise(function (res) {
        var im = new global.Image(); var done = false;
        function fin(ok) { if (done) return; done = true; res({ key: key, file: CUTOUTS[key].file, src: cutoutUrl(key), grade: CUTOUTS[key].gradeKey, ok: !!(ok && im.naturalWidth > 0), w: im.naturalWidth, h: im.naturalHeight, bytes: CUTOUTS[key].bytes }); }
        im.onload = function () { fin(true); }; im.onerror = function () { fin(false); };
        im.src = cutoutUrl(key);
        if (im.complete && im.naturalWidth) fin(true);
        setTimeout(function () { fin(im.naturalWidth > 0); }, 15000);
      });
    }));
  }

  global.CATHEDRAL_2D_V5614 = {
    version: VERSION, ASSET_VER: ASSET_VER, CUTOUTS: CUTOUTS, KEYS: KEYS, GRADE_GLOW: GRADE_GLOW, SLOTS: SLOTS,
    cutoutUrl: cutoutUrl, gradeKeyOf: gradeKeyOf, build: build, update: update, resize: resize, dispose: dispose,
    stageInfo: stageInfo, probeMotes: probeMotes, preloadAll: preloadAll
  };
})(window);
