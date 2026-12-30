/* ═══════════════════════════════════════════════════════════════════════════════════════
   《JIU ONLINE》 3D · v5.6.10 — ✨ 10연차 대성당 리메이크 (접지 · 룬 · 직업별 히어로 포즈) 독립 모듈
   window.CATHEDRAL_REVEAL_V5610   ·   index.html 무수정 · 0 크레딧 · 2553 실기기 피드백 4대 결함 교정

   ① 10인 전원 발바닥 접지 — 대성당 석조 바닥 원근선(원형 단상 단면 타원)에 맞춘 수평면 y = yDais / yFloor
      · 배경 실측: assets/summon_sanctuary_bg.png (1344×756) 의 단상 타원 (outer 670.0,617.3 · rx 314.2 · ry 75.9 px
        / top disc 675.0,612.0 · rx 255 · ry 64 px) 을 그대로 맞춘 3D 수평 원판에서 역산
      · 카메라: PerspectiveCamera fov 40 · pos(0,1.5,5.9) · lookAt(0,1.12,0) · bg plane z = -7.0 (16×9.2 · 1.03 cover)
      · 디자인 기준 aspect = 16:9 (1280×720) — 다른 화면비는 spec.aspectScale(aspect) 로 x 만 비례 축소 (uv 그대로 유지)
   ② 바닥 룬 — 원형 석조 단상 상단 원판(top disc)에 rotation.x = -Math.PI/2 평면 고정 · 회전 0 · 최고 등급 컬러 발광
      · rune3d = 상단 원판 실측 타원과 100% 일치하는 수평 타원 (rx 1.5540 · rz 1.3806 · squash 0.888 · y -0.288)
   ③ 직업·자리별 히어로 스탠스 6종 — Mixamo 65본 setBone(rx, ry, rz) 규약 · 사타구니 앞 두 손 모으기 0%
   ④ [10회 다시 소환] 원탭 버튼 스펙 (BUTTON_RECALL)

   좌표 규약 (index.html poseKarina v5.6.9 와 동일):
     · setBone(rig, 'LeftArm', rx, ry, rz) — 각 축은 «부모 본의 레스트 월드 쿼터니언» 기준 월드 축 (전신 A-pose 레스트)
     · LeftArm z 음수 = 왼팔 내림 · RightArm z 양수 = 오른팔 내림 · rx 음수 = 팔 앞으로 · rx 양수 = 뒤로
     · ForeArm rx 음수 = 팔꿈치 굽힘 · Hand rx = 손목 앞뒤 꺾임 · Spine/Head ry 양수 = 화면 왼쪽으로 회전
   ═══════════════════════════════════════════════════════════════════════════════════════ */
(function (global) {
  'use strict';

  /* 등급 컬러 — index.html GRADES 와 동일 (일반·매직·희귀·영웅·전설·히든) */
  var GRADE_ORDER = ['common', 'uncommon', 'rare', 'epic', 'legend', 'hidden'];

  var CATHEDRAL_REVEAL_V5610 = {
    version: '5.6.10',
    module: 'cathedral_reveal_v5610',
    title: '10연차 대성당 리메이크 (접지 · 룬 · 직업별 히어로 포즈)',

    /* ── 디자인 기준 (16:9) ── */
    design: { aspect: 16 / 9, w: 1344, h: 756 },
    camera: { fov: 40, pos: [0, 1.5, 5.9], lookAt: [0, 1.12, 0], bgZ: -7.0, bgW0: 16, bgH0: 9.2, cover: 1.03, horizonV: 0.414 },
    background: { url: 'assets/summon_sanctuary_bg.png', w: 1344, h: 756 },
    runeTexture: { url: 'assets/summon_rune_circle_mask_white.webp', goldUrl: 'assets/summon_rune_circle_alpha.webp', px: 1024, circleFill: 0.934 /* 알파 원이 텍스처 폭의 93.4% (34..990 px) — plane 반폭 = rx / 0.934 */ },

    /* ── 대성당 바닥 수평면 (world y) ──────────────────────────────────────────────
       yFloor = 단상 바깥 석조 바닥 · yDais = 단상 상단 원판 · yRune = 룬 평면 (단상 + 0.012) */
    floor: { yFloor: -0.40, yDais: -0.30, yRune: -0.288 },

    /* ── 단상 실측 (painted = 배경 이미지 픽셀, 3d = 수평면 위 world 좌표) ───────── */
    dais: {
      /* 실측 타원 (1344×756 px): 바깥 단 테두리 / 상단 원판(룬·영웅이 서는 면) */
      outerPx: { cx: 670.0, cy: 617.3, rx: 314.2, ry: 75.9 },
      topPx: { cx: 675.0, cy: 612.0, rx: 255.0, ry: 64.0 },
      /* 수평면(3D) — 대응 실측 타원의 «가로 반지름·화면 세로 중심»을 정확히 맞춘 값 (ry 는 카메라 투영비 0.290 vs 그림 0.242) */
      outer3d: { cx: -0.0124, cz: -1.0387, r: 2.0409, y: -0.40 },
      /* 룬이 얹히는 상단 원판 = 실측 타원 100% 일치 (rx·rz 를 눌러 수평면 위 타원으로) */
      rune3d: { cx: 0.0179, cz: -0.4755, rx: 1.5540, rz: 1.3806, y: -0.288, squash: 0.888, rotX: -1.5707963267948966 },
      /* 룬 평면이 «룬 텍스처 원»을 꽉 채우도록 텍스처 원 지름(93.4%) 보정한 plane 반폭 */
      runePlaneHalf: { x: 1.6638, z: 1.4782 }
    },

    /* ── 10인 슬롯 (uv = 배경 이미지 좌표 0~1 · foot = 발바닥 닿는 점) ──────────────
       · 전열(V자): 0 center → ±arm(1,2) → ±wing(3,4) → ±outer(5,6)
       · 후열(노치 메움): 7,8 back_inner (센터·팔 사이) · 9 rear_guard_L (좌wing·좌arm 사이)
       · x·z = 3D 발바닥 월드 좌표 (세로가 Y-up), y = 바닥면 (단상 위 onDais=true → yDais, 바깥 바닥 → yFloor)
       · scale = index.html makeSummonActorVisual 의 visScale 배율
                   visScale = MODELS[key].base * UNIT_VIS_SCALE(0.61) * slot.scale
                   (원근 비례: scale = centerScale × depth(center) / depth(slot) → 뒤로 갈수록 자연스럽게 작아짐)
       · yaw = root.rotation.y (rad) : 좌측 두면 +, 우측 두면 − (중심을 향해 살짝 틀어 섬) */
    slots: [
      { idx: 0, role: 'center',       label: '센터',       u: 0.500, v: 0.886, x:  0.0000, y: -0.30, z:  0.7828, scale: 1.9441, yaw:  0.0000, onDais: true,  depth: 5.117, delay: 0.00, headYaw:  0.00, pose: 'center_hero' },
      { idx: 1, role: 'right_arm',    label: '우측 팔',    u: 0.618, v: 0.866, x:  0.8326, y: -0.30, z:  0.5526, scale: 1.8604, yaw: -0.1442, onDais: true,  depth: 5.347, delay: 0.08, headYaw:  0.10 },
      { idx: 2, role: 'left_arm',     label: '좌측 팔',    u: 0.390, v: 0.866, x: -0.7761, y: -0.30, z:  0.5526, scale: 1.8604, yaw:  0.1344, onDais: true,  depth: 5.347, delay: 0.08, headYaw: -0.10 },
      { idx: 3, role: 'right_wing',   label: '우측 날개',  u: 0.718, v: 0.842, x:  1.7141, y: -0.40, z: -0.0660, scale: 1.6675, yaw: -0.2663, onDais: false, depth: 5.966, delay: 0.24, headYaw:  0.14 },
      { idx: 4, role: 'left_wing',    label: '좌측 날개',  u: 0.288, v: 0.842, x: -1.6669, y: -0.40, z: -0.0660, scale: 1.6675, yaw:  0.2583, onDais: false, depth: 5.966, delay: 0.24, headYaw: -0.14 },
      { idx: 5, role: 'right_outer',  label: '우측 외곽',  u: 0.810, v: 0.818, x:  2.5814, y: -0.40, z: -0.4255, scale: 1.5727, yaw: -0.3787, onDais: false, depth: 6.326, delay: 0.38, headYaw:  0.18 },
      { idx: 6, role: 'left_outer',   label: '좌측 외곽',  u: 0.190, v: 0.818, x: -2.5814, y: -0.40, z: -0.4255, scale: 1.5727, yaw:  0.3787, onDais: false, depth: 6.326, delay: 0.38, headYaw: -0.18 },
      { idx: 7, role: 'back_inner_R', label: '후열 우',    u: 0.568, v: 0.800, x:  0.5613, y: -0.30, z: -0.3756, scale: 1.5852, yaw: -0.0831, onDais: true,  depth: 6.276, delay: 0.16, headYaw:  0.05 },
      { idx: 8, role: 'back_inner_L', label: '후열 좌',    u: 0.432, v: 0.800, x: -0.5613, y: -0.30, z: -0.3756, scale: 1.5852, yaw:  0.0831, onDais: true,  depth: 6.276, delay: 0.16, headYaw: -0.05 },
      { idx: 9, role: 'rear_guard_L', label: '후열 호위',  u: 0.343, v: 0.790, x: -1.3302, y: -0.30, z: -0.5445, scale: 1.5437, yaw:  0.1919, onDais: true,  depth: 6.445, delay: 0.30, headYaw: -0.08 }
    ],
    slotCount: 10,
    centerSlotIndex: 0,
    /* 센터 영웅(176cm 기준 base 1.10) 화면 키 = 0.34 (배경 1344×756 의 34%) → 실측 카메라 투영에서 역산 */
    designCenterHeightUv: 0.34,
    unitVisScale: 0.61,

    /* ── 등급별 바닥 룬 발광 (10연차 결과의 «최고 등급» 컬러로 은은하게 빛남) ─────────
       rank = GRADES[key].rank · color = GRADES[key].color (index.html 과 동일)
       runeOpacity  : 룬 본체 (additive) 기준 불투명도 (펄스 중앙값)
       bloomOpacity : 룬 위 겹쳐 그리는 번짐(bloom) 레이어 불투명도
       haloOpacity  : 룬 아래 원형 광휘(hologlow) 불투명도
       pulseHz      : 호흡(밝기) 주기 (Hz) — «회전 0 · 흔들림 0» · 밝기만 천천히 오르내림
       pulseDepth   : 밝기 진폭 비율 (±)
       motes        : 룬 테두리 위 느리게 떠오르는 빛가루 개수 (0 = 없음)
       lightGain    : 룬 주변 포인트 라이트 세기 (index.html 조명과 충돌 없게 낮게) */
    GRADE_GLOW: {
      common:   { key: 'common',   name: '일반', rank: 0, color: '#cfd6e2', hex: 0xcfd6e2, runeOpacity: 0.58, bloomOpacity: 0.07, haloOpacity: 0.05, pulseHz: 0.24, pulseDepth: 0.14, motes: 0,  lightGain: 0.00 },
      uncommon: { key: 'uncommon', name: '매직', rank: 1, color: '#5fe08a', hex: 0x5fe08a, runeOpacity: 0.64, bloomOpacity: 0.10, haloOpacity: 0.065, pulseHz: 0.27, pulseDepth: 0.16, motes: 8,  lightGain: 0.05 },
      rare:     { key: 'rare',     name: '희귀', rank: 2, color: '#4aa2ff', hex: 0x4aa2ff, runeOpacity: 0.70, bloomOpacity: 0.13, haloOpacity: 0.08, pulseHz: 0.30, pulseDepth: 0.18, motes: 14, lightGain: 0.08 },
      epic:     { key: 'epic',     name: '영웅', rank: 3, color: '#ff4d57', hex: 0xff4d57, runeOpacity: 0.76, bloomOpacity: 0.16, haloOpacity: 0.095, pulseHz: 0.34, pulseDepth: 0.20, motes: 20, lightGain: 0.11 },
      legend:   { key: 'legend',   name: '전설', rank: 4, color: '#c07cff', hex: 0xc07cff, runeOpacity: 0.82, bloomOpacity: 0.19, haloOpacity: 0.11, pulseHz: 0.38, pulseDepth: 0.22, motes: 26, lightGain: 0.14 },
      hidden:   { key: 'hidden',   name: '히든', rank: 5, color: '#ffd25a', hex: 0xffd25a, runeOpacity: 0.90, bloomOpacity: 0.22, haloOpacity: 0.13, pulseHz: 0.42, pulseDepth: 0.24, motes: 34, lightGain: 0.17 }
    },
    /* 최고 등급 판정 — GRADES[g].rank 최대 (동률이면 GRADE_ORDER 뒤쪽) */
    gradeOrder: GRADE_ORDER,

    /* ── 바닥 룬 기본값 ── */
    RUNE: {
      /* 룬 평면: PlaneGeometry(2, 2) → scale (runePlaneHalf.x·k, runePlaneHalf.z, 1) 후 rotation.x = -π/2
         · rotation.z·y 회전 «절대 금지» (회전 0) · 위치 고정 (y = floor.yRune)
         · 색 = GRADE_GLOW[highestGrade].color  (additive · toneMapped false) */
      blend: 'additive', opacityIn: 0.55 /* 초기 페이드인 (초) */, fadeOut: 0.85,
      haloScale: 1.55 /* halo 반폭 배율 */, bloomScale: 1.035,
      moteRise: 0.11 /* 빛가루 상승 속도 (world/s) */, moteHeight: 0.85, moteSize: 0.07
    },

    /* ── 접지 그림자 기본값 (발밑 타원 · CircleGeometry + 방사형 다크 그라디언트) ──
       radiusX·radiusZ = 센터 슬롯 기준 world 반지름 (다른 슬롯은 slot.scale / 센터 scale 비율로 축소, x 만 aspect 비례) */
    SHADOW: {
      radiusX: 0.42, radiusZ: 0.30, opacity: 0.62, lift: 0.006, color: 0x000000
    },

    /* ═══════════════════════════════════════════════════════════════════════════════
       히어로 스탠스 6종 — Mixamo 65본 (Hips·Spine·Spine1·Spine2·Neck·Head·Shoulder/Arm/ForeArm/Hand ×2·UpLeg/Leg/Foot ×2)
       · 값 = [rx, ry, rz] rad · 생략 본 = 0 · hips.dy = 골반 수직 보정 (무릎 굽힘으로 들린 발바닥을 바닥에 정확히 붙임)
       · tweaks = 무기 자산별 손목 보정 (delta, rad) — 예: odachi(태도)는 대검보다 칼날이 길어 RightHand rx −0.30 로 칼끝을 바닥에 맞춤
       · 모든 프리셋 «사타구니 앞 두 손 모으기 0%» — 무기 손은 몸 옆/바깥, 빈 손은 허리·등 뒤·옆
       ═══════════════════════════════════════════════════════════════════════════════ */
    POSES: {
      center_hero: {
        label: '센터 시그니처',
        desc: '당당한 주인공 — 가슴 펴고 턱 올린 와이드 스탠스, 무기 손은 몸 바깥 대각선(칼끝 바닥), 빈 손은 허리에',
        hips: { dy: -0.008 },
        bones: {
          Hips: [0.0, -0.06, 0.02], Spine: [-0.06, 0.05, 0.02], Spine1: [-0.035, 0.03, 0.01], Spine2: [-0.02, 0.02, 0.0],
          Neck: [-0.01, 0.0, 0.0], Head: [-0.07, -0.03, 0.03],
          RightArm: [0.10, 0.0, -0.10], RightForeArm: [-0.25, 0.0, 0.0], RightHand: [0.15, 0.0, 0.0],
          LeftArm: [0.05, 0.0, -0.25], LeftForeArm: [-0.55, 0.0, -0.55], LeftHand: [-0.15, 0.0, 0.10],
          LeftUpLeg: [-0.10, 0.0, 0.07], LeftLeg: [0.08, 0.0, 0.0], LeftFoot: [-0.03, 0.0, 0.0],
          RightUpLeg: [0.06, 0.0, -0.07], RightLeg: [0.05, 0.0, 0.0]
        },
        tweaks: { odachi: { RightHand: [-0.30, 0.0, 0.0] } }
      },
      greatsword_odachi: {
        label: '대검·태도 — 바닥 비스듬히 짚기',
        desc: '기사 휴식 스탠스 — 대검/태도를 오른손에 세워 칼끝을 바닥에 비스듬히 짚고, 왼손은 허리에 · 고개 살짝 돌림',
        hips: { dy: -0.005 },
        bones: {
          Hips: [0.01, 0.06, 0.0], Spine: [-0.04, 0.06, 0.01], Spine1: [-0.02, 0.03, 0.0], Spine2: [-0.01, 0.015, 0.0],
          Neck: [0.0, 0.0, 0.0], Head: [-0.04, -0.04, 0.02],
          RightArm: [-0.06, 0.0, -0.14], RightForeArm: [0.0, 0.0, 0.0], RightHand: [0.0, 0.0, 0.0],
          LeftArm: [0.30, 0.0, -0.30], LeftForeArm: [-0.50, 0.0, -0.95], LeftHand: [0.0, 0.0, 0.0],
          LeftUpLeg: [-0.06, 0.0, 0.05], LeftLeg: [0.05, 0.0, 0.0], LeftFoot: [-0.02, 0.0, 0.0],
          RightUpLeg: [0.05, 0.0, -0.05], RightLeg: [0.03, 0.0, 0.0], RightFoot: [0.0, 0.0, 0.0]
        },
        tweaks: { odachi: { RightHand: [-0.30, 0.0, 0.0] } }
      },
      spear_guard: {
        label: '장창 — 수직 짚기 근위병',
        desc: '장창을 오른손에 꼿꼿이 세워 수직으로 짚고 왼손은 등 뒤에 — 턱을 살짝 들고 정면 주시',
        hips: { dy: -0.002 },
        bones: {
          Hips: [0.0, -0.02, 0.0], Spine: [-0.02, 0.04, 0.0], Spine1: [-0.01, 0.02, 0.0], Spine2: [0.0, 0.01, 0.0],
          Neck: [-0.01, 0.0, 0.0], Head: [-0.02, 0.05, 0.0],
          RightArm: [-0.295, 0.0, 0.20], RightForeArm: [0.0, 0.0, 0.0], RightHand: [0.0, 0.0, 0.0],
          LeftArm: [0.40, 0.0, -0.575], LeftForeArm: [0.0, 0.0, 0.0], LeftHand: [0.0, 0.0, 0.0],
          LeftUpLeg: [0.02, 0.0, 0.03], LeftFoot: [0.0, 0.0, 0.0],
          RightUpLeg: [-0.02, 0.0, -0.03], RightFoot: [0.0, 0.0, 0.0]
        }
      },
      dual_dagger: {
        label: '쌍단검 — 반측면 경계',
        desc: '몸을 살짝 틀고 무릎을 굽힌 낮은 경계 자세 — 두 단검을 양옆 밖으로 벌려 칼끝을 아래·바깥으로',
        hips: { dy: -0.016 },
        bones: {
          Hips: [0.05, 0.20, 0.0], Spine: [0.06, 0.08, 0.0], Spine1: [0.03, 0.04, 0.0], Spine2: [0.015, 0.02, 0.0],
          Neck: [0.0, -0.10, 0.0], Head: [-0.03, -0.16, 0.03],
          LeftArm: [0.05, 0.0, 0.05], LeftForeArm: [-0.10, 0.0, -0.30], LeftHand: [0.0, 0.0, 0.0],
          RightArm: [-0.05, 0.0, -0.05], RightForeArm: [-0.25, 0.0, 0.30], RightHand: [0.0, 0.0, 0.0],
          LeftUpLeg: [-0.16, 0.0, 0.10], LeftLeg: [0.26, 0.0, 0.0], LeftFoot: [-0.10, 0.0, 0.0],
          RightUpLeg: [0.06, 0.0, -0.06], RightLeg: [0.12, 0.0, 0.0], RightFoot: [-0.06, 0.0, 0.0]
        }
      },
      bow_ranger: {
        label: '장궁 — 자연 파지',
        desc: '장궁을 왼손에 앞쪽으로 비스듬히 들고 오른손은 허리 옆에 — 몸을 살짝 틀고 고개는 옆으로',
        hips: { dy: -0.005 },
        bones: {
          Hips: [0.0, 0.05, 0.0], Spine: [0.0, 0.06, 0.0], Spine1: [0.0, 0.03, 0.0], Spine2: [0.0, 0.015, 0.0],
          Neck: [0.0, -0.04, 0.0], Head: [0.0, -0.12, 0.02],
          LeftArm: [-0.475, 0.0, -0.238], LeftForeArm: [-0.045, 0.0, 0.0], LeftHand: [0.0, 0.0, 0.0],
          RightArm: [0.10, 0.0, 0.50], RightForeArm: [-0.30, 0.0, 0.0], RightHand: [0.0, 0.0, 0.0],
          LeftUpLeg: [-0.04, 0.0, 0.05], LeftLeg: [0.03, 0.0, 0.0], LeftFoot: [0.0, 0.0, 0.0],
          RightUpLeg: [0.04, 0.0, -0.05], RightLeg: [0.03, 0.0, 0.0], RightFoot: [0.0, 0.0, 0.0]
        }
      },
      staff_mage: {
        label: '지팡이 — 수직 파지 · 마력 손',
        desc: '지팡이를 오른손에 꼿꼿이 세우고 왼손은 앞으로 내밀어 손바닥을 펴 마력을 모으는 자세 — 턱 살짝 들고',
        hips: { dy: -0.003 },
        bones: {
          Hips: [0.0, 0.04, 0.0], Spine: [-0.03, 0.05, 0.0], Spine1: [-0.015, 0.025, 0.0], Spine2: [-0.01, 0.012, 0.0],
          Neck: [-0.02, 0.0, 0.0], Head: [-0.04, 0.0, 0.03],
          RightArm: [-0.068, 0.0, 0.16], RightForeArm: [0.0, 0.0, 0.0], RightHand: [0.0, 0.0, 0.0],
          LeftArm: [-0.38, 0.0, -0.34], LeftForeArm: [-0.85, 0.0, 0.10], LeftHand: [-0.20, 0.0, 0.0],
          LeftUpLeg: [-0.03, 0.0, 0.04], LeftLeg: [0.02, 0.0, 0.0], LeftFoot: [0.0, 0.0, 0.0],
          RightUpLeg: [0.03, 0.0, -0.04], RightLeg: [0.02, 0.0, 0.0], RightFoot: [0.0, 0.0, 0.0]
        }
      }
    },
    poseKeys: ['center_hero', 'greatsword_odachi', 'spear_guard', 'dual_dagger', 'bow_ranger', 'staff_mage'],
    /* 직업 계열(MOTION_CLASS) → 프리셋 · 무기(JOB_WEAPON) → 프리셋 (둘 중 먼저 잡히는 것) */
    PRESET_BY_CLASS: { melee: 'greatsword_odachi', saint: 'greatsword_odachi', lancer: 'spear_guard', seiren: 'dual_dagger', archer: 'bow_ranger', mage: 'staff_mage' },
    PRESET_BY_WEAPON: { sword: 'greatsword_odachi', odachi: 'greatsword_odachi', spear: 'spear_guard', dual: 'dual_dagger', bow: 'bow_ranger', staff: 'staff_mage' },
    /* 무기 자산(WEAPON_KIND_ASSET) → tweaks 키 */
    WEAPON_ASSET_TO_TWEAK: { greatsword: null, odachi: 'odachi', spear: null, dagger: null, bow: null, staff: null },

    /* ═══════════════════════════════════════════════════════════════════════════════
       [10회 다시 소환] 원탭 버튼 스펙 (2553: «연속으로 뽑는 거 없어짐 10회식 버튼하나로 편하게»)
       ═══════════════════════════════════════════════════════════════════════════════ */
    BUTTON_RECALL: {
      id: 'btnSummonAgain10',
      label: '10회 다시 소환',
      badge: '10장',
      where: '#pullResult (5×2 카드) 바로 아래 · sheetBody 하단 — 결과 시트를 닫지 않는다',
      showWhen: "state.sheet === 'summon' && state.lastPull && state.lastPull.length >= 10",
      enabledWhen: 'ticketCount(state.summonTier) >= 10',
      onClick: "doSummon(10, state.summonTier)",
      disabledText: '소환권 부족 ({have}/10)',
      disabledWhen: 'ticketCount(state.summonTier) < 10',
      afterClick: 'sheetBody.scrollTop = 0 · 결과 카드 상단부터 보이게 · 연출(startSummonCine)은 기존 흐름 그대로 이어서 재생',
      aria: 'aria-label="10회 다시 소환 — 소환권 10장"',
      css: '.summon-again10{display:flex;justify-content:center;margin:10px 0 4px}.summon-again10 .btn{padding:9px 26px;font-size:15px;letter-spacing:.02em}'
    }
  };

  /* ── 최고 등급 판정 헬퍼 ── */
  CATHEDRAL_REVEAL_V5610.highestGrade = function (grades) {
    var best = 'common', br = -1;
    for (var i = 0; i < (grades || []).length; i++) {
      var g = grades[i]; var rank = ({ common: 0, uncommon: 1, rare: 2, epic: 3, legend: 4, hidden: 5 })[g];
      if (rank == null) continue;
      if (rank > br) { br = rank; best = g; }
    }
    return best;
  };

  global.CATHEDRAL_REVEAL_V5610 = CATHEDRAL_REVEAL_V5610;
  if (typeof module !== 'undefined' && module.exports) module.exports = CATHEDRAL_REVEAL_V5610;
})(typeof window !== 'undefined' ? window : globalThis);
