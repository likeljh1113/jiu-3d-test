/* ═════════════ v5.6.31 통합 모듈 (0 크레딧) ═════════════
   · 전설 3인(벨라·카이엔·아린) 2D 로열 망토 전신 누끼 교체 (자산 교체 + FUSION_2D_META)
   · 전 등급 풀컬러 스킬 아이콘 100% 연결 (매직5 · 희귀5 · 영웅5 · 전설8 · 그림자 소환1 — HERO_ICON_VER 5631)
   · D안 장비·스킬 통합 휠 — 전 등급 스킬 도감 (고유·일반·매직·희귀·영웅·전설 전체 열람 + 배운 스킬 밝게)
   · [내 아이템] 스킬북 탭 — 전 등급 공용 스킬북 1권씩 지급 · [배우기] 학습
   · 전설 「그림자 소환 (일어나라)」 정식 액티브 스킬 + 레벨 차 보정 (저렙 +2%/Lv·상한 +30% / 고렙 -4%/Lv·하한 40%)
   · 일반 5/5 · 매직 5/5 플립북 assets/vfx 내장 · 프리로드 · 공용 스킬 시전 연동
   ※ 3D 정품 마스터 망토(cape_master_opt)는 이중 견장 문제로 v5.6.31 제외 → v5.6.32 순수 천 망토 v2 에서 전설 5인 장착 */
const V5631 = {
  VERSION: 'v5.6.31', ICON_VER: '5631',
  SHADOW_BASE: 1.10, SHADOW_LOW_STEP: 0.02, SHADOW_LOW_CAP: 0.30,
  SHADOW_HIGH_STEP: 0.04, SHADOW_HIGH_FLOOR: 0.40,
  SHADOW_DUR: 60, SHADOW_WINDOW_MS: 7200000, SHADOW_RANGE: 6.5, SHADOW_SPEED: 1.65, SHADOW_ATK_DELAY: 1.15,
  SHARED_SLOTS: 3,
};
const V5631_TIER = {
  unique:   { name: '고유', color: '#ffd25a', idx: -1 },
  common:   { name: '일반', color: '#cfd6e2', idx: 0 },
  uncommon: { name: '매직', color: '#5fe08a', idx: 1 },
  rare:     { name: '희귀', color: '#4aa2ff', idx: 2 },
  epic:     { name: '영웅', color: '#ff4d57', idx: 3 },
  legend:   { name: '전설', color: '#c07cff', idx: 4 },
};
const V5631_TIER_ORDER = ['unique', 'common', 'uncommon', 'rare', 'epic', 'legend'];

/* ── 1) 고유 스킬 (히든 3인 + 전설 5인 + 군주) ── */
const V5631_UNIQUES = [
  { id: 'seiren_shadow_exec', name: '그림자 처형', tier: 'unique', owner: 'seiren', ownerName: '세이렌 · 히든', jobText: '쌍검·암살', icon: HERO_ICONS.seiren_shadow_exec, mp: 15, cdSec: 12, passive: false,
    desc: '본체 + 생존 분신 전원 보라·흑 잔상 순간이동 → 대상 1명 포위 → 역수 쌍단검 X자 합동 급소 찌르기 (본체 180% + 분신 1기당 +55%)' },
  { id: 'seiren_shadow_clone', name: '그림자 분신', tier: 'unique', owner: 'seiren', ownerName: '세이렌 · 히든', jobText: '쌍검·암살', icon: 'assets/icons/icon_seiren_02_clone.webp?v=5631', mp: 0, cdSec: 0, passive: true,
    desc: '고유 패시브 — 50:50 랜덤 분신 1기(본체 70%) 또는 2기(각 40%) 상시 소환 · 사망 시 15초 재소환' },
  { id: 'karina_soul_harvest', name: '영혼 수확', tier: 'unique', owner: 'karina', ownerName: '카리나 · 히든', jobText: '네크로맨서', icon: HERO_ICONS.karina_soul_harvest, mp: 20, cdSec: 8, passive: false,
    desc: '주변 영혼을 거두어 베는 광역 수확 — 단일 skillPow + 광역 0.60×(반경 1.9wu) · 피흡 12%' },
  { id: 'karina_soul_summon', name: '영혼 소환', tier: 'unique', owner: 'karina', ownerName: '카리나 · 히든', jobText: '네크로맨서', icon: HERO_ICONS.karina_soul_summon, mp: 0, cdSec: 0, passive: true,
    desc: '고유 패시브 — 에메랄드 영혼 소환수 2기 자동 소환 · 소환수 공격력·HP 각 35% · 사망 시 15초 후 재소환' },
  { id: 'sword_immortal_oath', name: '불멸의 서약', tier: 'unique', owner: 'sword_saint_v4', ownerName: '검성 · 히든', jobText: '기사·검사', icon: HERO_ICONS.sword_immortal_oath, mp: 0, cdSec: 43200, passive: false,
    desc: '치명상 순간 3.0초 황금 봉인(무적·어그로 흡수) → HP 30% 부활 + 1.0초 무적 · 평타 5타마다 황금 검기 파동 · 12시간 쿨타임' },
  { id: 'bella_meteor', name: '홍염의 운석 낙하', tier: 'unique', owner: 'bella', ownerName: '벨라 · 전설', jobText: '마법사', icon: HERO_ICONS.bella_meteor, mp: 16, cdSec: 10, passive: false,
    desc: '하늘에서 거대 화염 운석 급강하 — 반경 2.0wu(지름 4.0) 진홍 용암 크레이터 · 주 대상 100% + 범위 내 90%' },
  { id: 'elin_moonfall', name: '월광 화살비', tier: 'unique', owner: 'elin', ownerName: '엘린 · 전설', jobText: '궁수', icon: HERO_ICONS.elin_moonfall, mp: 16, cdSec: 10, passive: false,
    desc: '반경 1.4wu(지름 2.8) 달빛 성진 — 좌 5 + 우 5 대칭 부채꼴 10발 유도 매직미사일(발당 28% · 총 280%) · 0.55wu 넉백 · 경직 0' },
  { id: 'kaien_spear', name: '뇌룡 투창', tier: 'unique', owner: 'kaien', ownerName: '카이엔 · 전설', jobText: '창병', icon: HERO_ICONS.kaien_spear, mp: 16, cdSec: 10, passive: false,
    desc: '2박자 콤보 — 도약(+0.7wu) → 사선 뇌룡 투창 관통(단일 0.85wu) → +0.35초 뒤 번개 낙하(85%) + 2.0초 풀 스턴(보스 감쇄 0%)' },
  { id: 'arin_rift', name: '차원 균열', tier: 'unique', owner: 'arin', ownerName: '아린 · 전설', jobText: '마법사', icon: HERO_ICONS.arin_rift, mp: 16, cdSec: 10, passive: false,
    desc: '수정 지팡이로 공간을 찢어 반경 1.9wu(지름 3.8) 황금·자수정 이중 마법진 폭발 — 주 대상 100% + 범위 내 90% + 흡인 CC' },
  { id: 'morgas_slam', name: '핏빛 대지 강타', tier: 'unique', owner: 'morgas', ownerName: '모르가스 · 전설', jobText: '기사·검사', icon: HERO_ICONS.morgas_blood_slam, mp: 16, cdSec: 10, passive: false,
    desc: '대검을 내리쳐 반경 1.7wu(지름 3.4) 핏빛 균열 — 강한 넉백 + 0.6초 경직 · 4×4 16f 플립북 + 1:1 탑뷰 균열' },
];

/* ── 2) 공용 스킬 32종 (일반 5 · 매직 5 · 희귀 6 · 영웅 7 · 전설 9) + 스킬북 매핑 ──
   bookId: 기존 스킬북(KS 4 · 세이렌 3 · book_fireball · book_meteor)은 그 id 재사용, 나머지는 book_s_<skillId> 신설 */
const V5631_SKILLS = [
  /* 일반 (5) */
  { id: 'strike', name: '강타', tier: 'common', jobText: '기사·검사', jobs: ['기사·검사'], icon: HERO_ICONS.common_smash, mp: 8, cdSec: 6, mult: 1.0, radius: 0.72, splash: 0, desc: '한 방 묵직하게 내려치기 — 기사의 시작 · 대검 0.68~0.76u · 일반 스킬북', bookId: 'book_s_strike', sheet: 'common_smash_sheet_4x4.webp', sheetSize: 0.75 },
  { id: 'shadow_dagger', name: '그림자 비수', tier: 'common', jobText: '쌍검·암살', jobs: ['쌍검·암살'], icon: HERO_ICONS.common_shadow_dagger, mp: 8, cdSec: 6, mult: 1.0, radius: 0.57, splash: 0, desc: '낮게 파고드는 짧은 비수 — 쌍단검 기본기 · 단일 skillPow · 0.56~0.58u · 일반 스킬북', bookId: 'book_s_shadow_dagger', sheet: 'common_shadow_dagger_sheet_4x4.webp', sheetSize: 0.65 },
  { id: 'piercing_arrow', name: '관통 화살', tier: 'common', jobText: '궁수', jobs: ['궁수'], icon: HERO_ICONS.common_piercing_arrow, mp: 8, cdSec: 6, mult: 1.0, radius: 0.85, splash: 0, desc: '직선으로 꿰뚫는 한 발 — 최장 사거리 · 투사체 skillPow + 1명 0.7× · 장궁 2.05~2.15u · 일반 스킬북', bookId: 'book_s_piercing_arrow', sheet: 'common_piercing_arrow_sheet_4x4.webp', sheetSize: 0.85 },
  { id: 'fireball', name: '화염구', tier: 'common', jobText: '마법사', jobs: ['마법사'], icon: HERO_ICONS.common_fireball, mp: 8, cdSec: 6, mult: 1.0, radius: 0.70, splash: 0.35, desc: '날아가 터지는 작은 불덩이 — 마법사 기본기 · 0.70u 폭발 · 일반 스킬북', bookId: 'book_fireball', sheet: 'common_fireball_sheet_4x4.webp', sheetSize: 0.70 },
  { id: 'piercing_thrust', name: '관통 찌르기', tier: 'common', jobText: '창병', jobs: ['창병'], icon: HERO_ICONS.common_piercing_thrust, mp: 8, cdSec: 6, mult: 1.0, radius: 0.85, splash: 0, desc: '긴 창 끝으로 직선 찌르기 — 판정이 길다 · 단일 skillPow · 0.92~1.05u · 일반 스킬북', bookId: 'book_s_piercing_thrust', sheet: 'common_piercing_thrust_sheet_4x4.webp', sheetSize: 0.85 },
  /* 매직 (5) */
  { id: 'steel_vortex', name: '강철 소용돌이', tier: 'uncommon', jobText: '기사·검사', jobs: ['기사·검사'], icon: HERO_ICONS.magic_steel_vortex, mp: 18, cdSec: 6.5, mult: 1.45, radius: 1.9, splash: 0.45, desc: '제자리에서 두 바퀴 회전 베기 — 청록 칼바람 · 1.45× · 반경 1.9u · 매직 스킬북', bookId: 'book_steel_vortex', sheet: 'magic_steel_vortex_sheet_4x4.webp', sheetSize: 1.20 },
  { id: 'new_yeonhwan_dagger', name: '연환 단검', tier: 'uncommon', jobText: '쌍검·암살', jobs: ['쌍검·암살'], icon: HERO_ICONS.magic_yeonhwan_dagger, mp: 14, cdSec: 7, mult: 1.45, radius: 1.0, splash: 0.30, desc: '전방으로 두 번 교차 베기 — 담백한 2연타 · 1.45×(2타) · 전방 1.4u · 매직 스킬북', bookId: 'book_s_new_yeonhwan_dagger', sheet: 'magic_twin_dagger_sheet_4x4.webp', sheetSize: 0.80 },
  { id: 'new_precision_shot', name: '정밀 사격', tier: 'uncommon', jobText: '궁수', jobs: ['궁수'], icon: HERO_ICONS.magic_precision_shot, mp: 14, cdSec: 7, mult: 1.50, radius: 0.85, splash: 0, desc: '숨 참고 당기는 정조준 저격 한 방 · 1.50× · 사거리 4.0u · 매직 스킬북', bookId: 'book_s_new_precision_shot', sheet: 'magic_precision_shot_sheet_4x4.webp', sheetSize: 1.00 },
  { id: 'new_scorch', name: '작열', tier: 'uncommon', jobText: '마법사', jobs: ['마법사'], icon: HERO_ICONS.magic_scorch, mp: 14, cdSec: 7, mult: 1.40, radius: 1.0, splash: 0.25, desc: '붙으면 타오르는 작은 불씨 — 1.40× + 3초 화상(초당 0.20×) · 사거리 2.0u · 매직 스킬북', bookId: 'book_s_new_scorch', sheet: 'magic_scorch_sheet_4x4.webp', sheetSize: 0.85 },
  { id: 'new_whirl_spear', name: '회오리 창', tier: 'uncommon', jobText: '창병', jobs: ['창병'], icon: HERO_ICONS.magic_whirl_spear, mp: 14, cdSec: 7, mult: 1.45, radius: 1.2, splash: 0.35, desc: '창을 반 바퀴 돌려 후려치는 2연 창격 · 1.45×(2타) · 전방 1.8u · 매직 스킬북', bookId: 'book_s_new_whirl_spear', sheet: 'magic_whirl_spear_sheet_4x4.webp', sheetSize: 1.05 },
  /* 희귀 (6) */
  { id: 'sacred_slash', name: '성광 베기', tier: 'rare', jobText: '기사·검사', jobs: ['기사·검사'], icon: HERO_ICONS.rare_holy_slash, mp: 28, cdSec: 8, mult: 1.85, radius: 1.5, splash: 0.35, desc: '정면으로 뻗는 빛줄기 한 베기 — 줄줄이 관통 · 1.85× · 사거리 4.2u · 희귀 스킬북', bookId: 'book_sacred_slash', sheet: null, sheetSize: 0 },
  { id: 'seiren_flurry', name: '그림자 난무', tier: 'rare', jobText: '쌍검·암살', jobs: ['쌍검·암살'], icon: HERO_ICONS.seiren_flurry, mp: 5, cdSec: 8, mult: 1.55, radius: 1.4, splash: 0.45, desc: '그림자 잔상 2기가 돌진 + 본체 추가 2연격 · 1.55× + 2연격(각 0.45×) · 세이렌 스킬북', bookId: 'book_twin', sheet: null, sheetSize: 0 },
  { id: 'new_ice_arrow', name: '얼음 화살', tier: 'rare', jobText: '궁수', jobs: ['궁수'], icon: HERO_ICONS.rare_ice_arrow, mp: 24, cdSec: 9, mult: 1.75, radius: 1.0, splash: 0, desc: '맞으면 살짝 얼어붙어 발이 무거워진다 — 1.75× + 2초 이동 30% 둔화 · 사거리 2.1u · 희귀 스킬북', bookId: 'book_s_new_ice_arrow', sheet: null, sheetSize: 0 },
  { id: 'new_chain_lightning', name: '연쇄 번개', tier: 'rare', jobText: '마법사', jobs: ['마법사'], icon: HERO_ICONS.rare_chain_lightning, mp: 26, cdSec: 9, mult: 1.30, radius: 2.4, splash: 0.55, desc: '맞은 적에게서 번개가 옆 적까지 튀어 감전 — 최대 3명 연쇄 각 1.30× · 사거리 2.0u · 희귀 스킬북', bookId: 'book_s_new_chain_lightning', sheet: null, sheetSize: 0 },
  { id: 'new_heaven_spear', name: '파천 창격', tier: 'rare', jobText: '창병', jobs: ['창병'], icon: HERO_ICONS.rare_sky_thrust, mp: 26, cdSec: 9, mult: 1.95, radius: 1.2, splash: 0.30, desc: '창을 앞세우고 직선 관통 돌진 · 1.95× · 사거리 5.0u · 희귀 스킬북', bookId: 'book_s_new_heaven_spear', sheet: null, sheetSize: 0 },
  { id: 'new_grasp_dead', name: '망자의 손아귀', tier: 'rare', jobText: '네크로맨서', jobs: ['네크로맨서'], icon: HERO_ICONS.rare_dead_grasp, mp: 22, cdSec: 10, mult: 1.35, radius: 2.1, splash: 0.55, desc: '발밑에서 솟는 망자의 손 — 1.35× · 반경 2.1u · 3초 이동 25% 둔화 · 네크로맨서 스킬북', bookId: 'book_s_new_grasp_dead', sheet: null, sheetSize: 0 },
  /* 영웅 (7) — 메테오는 전설 승격(#75044) */
  { id: 'judgment_drop', name: '심판의 낙하', tier: 'epic', jobText: '기사·검사', jobs: ['기사·검사'], icon: HERO_ICONS.epic_judgment_drop, mp: 45, cdSec: 12, mult: 2.40, radius: 2.2, splash: 0.80, desc: '하늘로 뛰어올라 대지 강타 — 충격 링 확산 · 2.40× · 반경 2.2u · 영웅 스킬북', bookId: 'book_judgment_drop', sheet: null, sheetSize: 0 },
  { id: 'seiren_assassinate', name: '그림자 암살', tier: 'epic', jobText: '쌍검·암살', jobs: ['쌍검·암살'], icon: HERO_ICONS.seiren_assassinate, mp: 8, cdSec: 12, mult: 2.15, radius: 1.2, splash: 0.30, desc: '그림자 비수 관통 — 정면 강타 · 2.15× + 추가 0.85× · 세이렌 스킬북', bookId: 'book_shadow', sheet: null, sheetSize: 0 },
  { id: 'new_arrow_rain', name: '화살 비', tier: 'epic', jobText: '궁수', jobs: ['궁수'], icon: HERO_ICONS.elin_bow_2, mp: 36, cdSec: 14, mult: 2.50, radius: 2.2, splash: 0.55, desc: '전방 부채꼴 화살 소나기 — 0.8초 난사 · 총연사 2.50× · 부채꼴 3.2u · 영웅 스킬북', bookId: 'book_s_new_arrow_rain', sheet: null, sheetSize: 0 },
  { id: 'new_binding_arrow', name: '결박 화살', tier: 'epic', jobText: '궁수', jobs: ['궁수'], icon: HERO_ICONS.epic_binding_arrow, mp: 34, cdSec: 13, mult: 1.60, radius: 1.0, splash: 0, stun: 1.5, desc: '꽂히면 발이 묶이는 속박 화살 — 1.60× · 1.5초 속박(하드 CC) + 둔화 · 영웅 스킬북', bookId: 'book_s_new_binding_arrow', sheet: null, sheetSize: 0 },
  { id: 'new_frost_chain', name: '빙결의 사슬', tier: 'epic', jobText: '마법사', jobs: ['마법사'], icon: HERO_ICONS.epic_frost_chain, mp: 38, cdSec: 14, mult: 1.70, radius: 1.6, splash: 0.40, stun: 2.4, desc: '얼음 사슬로 묶어 2.4초 꼼짝 못 하게 — 1.70× · 2.4초 빙결(하드 CC) · 영웅 스킬북', bookId: 'book_s_new_frost_chain', sheet: null, sheetSize: 0 },
  { id: 'new_dragon_shock', name: '용린 충격파', tier: 'epic', jobText: '창병', jobs: ['창병'], icon: HERO_ICONS.epic_dragon_shock, mp: 38, cdSec: 14, mult: 2.35, radius: 2.2, splash: 0.65, stun: 2.0, kb: 0.55, desc: '용의 비늘 폭발 — 주변 적 기절·넉백 · 2.35× · 반경 2.2u · 2초 기절 + 0.55wu 넉백 · 영웅 스킬북', bookId: 'book_s_new_dragon_shock', sheet: null, sheetSize: 0 },
  { id: 'new_wraith_burst', name: '망령 폭발', tier: 'epic', jobText: '네크로맨서', jobs: ['네크로맨서'], icon: HERO_ICONS.epic_wraith_burst, mp: 34, cdSec: 12, mult: 2.35, radius: 2.3, splash: 0.60, stun: 0.8, desc: '망령이 터지며 주변 적을 얼어붙게 — 2.35× · 반경 2.3u · 0.8초 기절(하드 CC) · 네크로맨서 스킬북', bookId: 'book_s_new_wraith_burst', sheet: null, sheetSize: 0 },
  /* 전설 (9) — 메테오 승격 + 그림자 소환 정식 액티브 포함 */
  { id: 'fate_cut', name: '운명 절단', tier: 'legend', jobText: '기사·검사', jobs: ['기사·검사'], icon: HERO_ICONS.leg_fate_cut, mp: 68, cdSec: 18, mult: 3.20, radius: 2.2, splash: 0.60, desc: '발도 돌진 → 0.25초 뒤 교차 황금·보라 폭발 · 3.20×(1타 1.20 관통 + 2타 2.00 교차) · 사거리 4.5u · 전설 스킬북', bookId: 'book_fate_cut', sheet: null, sheetSize: 0 },
  { id: 'leg_shadow_summon', name: '그림자 소환', tier: 'legend', jobText: '마법사·세이렌', jobs: ['마법사', '쌍검·암살'], seirenOnlyJob: true, icon: HERO_ICONS.leg_shadow_summon, mp: 16, cdSec: 20, mult: 1.10, radius: 0, splash: 0, desc: '「일어나라」 — 최근 2시간 내 처치한 일반 몬스터 중 가장 강한 1마리의 그림자를 60초간 원본 110%의 하수인으로 소환한다. 레벨 차 보정: 시전자보다 낮은 레벨 +2%/Lv(상한 +30%) · 높은 레벨 -4%/Lv(하한 40%) · 전설 스킬북 · 마법사·세이렌 전용', bookId: 'book_shadow_raise', sheet: null, sheetSize: 0, shadow: true },
  { id: 'new_storm_barrage', name: '폭풍 난사', tier: 'legend', jobText: '궁수', jobs: ['궁수'], icon: HERO_ICONS.leg_storm_barrage, mp: 60, cdSec: 20, mult: 3.15, radius: 2.6, splash: 0.60, desc: '전방 부채꼴 화살 폭풍 1.4초 난사 — 총연사 3.15× · 부채꼴 3.4u · 전설 스킬북', bookId: 'book_s_new_storm_barrage', sheet: null, sheetSize: 0 },
  { id: 'new_aimed_strike', name: '정조준 일격', tier: 'legend', jobText: '궁수', jobs: ['궁수'], icon: HERO_ICONS.leg_true_shot, mp: 60, cdSec: 20, mult: 3.00, radius: 1.4, splash: 0.35, desc: '짧은 차징 → 거대 초승달 파동이 일직선 끝까지 관통 · 3.00× 관통 · 직선 7.0u · 전설 스킬북', bookId: 'book_s_new_aimed_strike', sheet: null, sheetSize: 0 },
  { id: 'new_judgment_bolt', name: '심판의 낱뢰', tier: 'legend', jobText: '마법사', jobs: ['마법사'], icon: HERO_ICONS.leg_judgment_bolt, mp: 68, cdSec: 20, mult: 3.20, radius: 2.8, splash: 0.70, desc: '하늘에서 떨어지는 심판의 낱뢰 — 0.25초 지연 · 3.20× · 반경 2.8u · 전설 스킬북', bookId: 'book_s_new_judgment_bolt', sheet: null, sheetSize: 0 },
  { id: 'new_crescendo', name: '빛의 크레센도', tier: 'legend', jobText: '마법사', jobs: ['마법사'], icon: HERO_ICONS.leg_crescendo, mp: 66, cdSec: 20, mult: 1.80, radius: 4.5, splash: 0.80, stun: 2.0, desc: '전방 넓은 황금·보라 파동이 쫙 — 일제 기절 · 1.80× · 부채꼴 4.5u · 2초 기절(보스 1초) · 전설 스킬북', bookId: 'book_s_new_crescendo', sheet: null, sheetSize: 0 },
  { id: 'new_sky_piercer', name: '천공 관통창', tier: 'legend', jobText: '창병', jobs: ['창병'], icon: HERO_ICONS.leg_sky_piercer, mp: 66, cdSec: 20, mult: 3.05, radius: 2.5, splash: 0.55, desc: '창 돌진 관통 → 끝점에서 폭발 · 3.05×(관통 6.0u + 끝점 2.5u 폭발) · 전설 스킬북', bookId: 'book_s_new_sky_piercer', sheet: null, sheetSize: 0 },
  { id: 'new_soul_lord', name: '혼백의 군주', tier: 'legend', jobText: '네크로맨서', jobs: ['네크로맨서'], icon: HERO_ICONS.leg_soul_lord, mp: 64, cdSec: 20, mult: 3.00, radius: 2.8, splash: 0.70, desc: '혼백의 군주 강림 — 8초간 함께 싸우고 소환수 광폭화 · 3.00× · 반경 2.8u · 전설 스킬북', bookId: 'book_s_new_soul_lord', sheet: null, sheetSize: 0 },
  { id: 'meteor', name: '메테오', tier: 'legend', jobText: '마법사', jobs: ['마법사'], icon: HERO_ICONS.leg_meteor, mp: 64, cdSec: 20, mult: 2.45, radius: 2.5, splash: 0.75, desc: '0.7초 뒤 떨어지는 자줏빛·홍염 거대 운석 — 착탄 폭발 · 2.45× · 반경 2.5u · 전설 스킬북 (영웅→전설 승격 #75044)', bookId: 'book_meteor', sheet: null, sheetSize: 0 },
];

/* 기존 스킬북 id → 메타 갱신 (등급 정합 · 아이콘 · 색) */
const V5631_BOOK_FIX = {
  book_steel_vortex:  { skill: 'steel_vortex',  skillName: '강철 소용돌이', grade: 1, price: 900,  icon: HERO_ICONS.magic_steel_vortex,  color: '#5fe08a', classes: ['기사', '검사'] },
  book_sacred_slash:  { skill: 'sacred_slash',  skillName: '성광 베기',     grade: 2, price: 1500, icon: HERO_ICONS.rare_holy_slash,    color: '#4aa2ff', classes: ['기사', '검사'] },
  book_judgment_drop: { skill: 'judgment_drop', skillName: '심판의 낙하',   grade: 3, price: 3200, icon: HERO_ICONS.epic_judgment_drop, color: '#ff4d57', classes: ['기사', '검사'] },
  book_fate_cut:      { skill: 'fate_cut',      skillName: '운명 절단',     grade: 4, price: 5600, icon: HERO_ICONS.leg_fate_cut,       color: '#c07cff', classes: ['기사', '검사'] },
  book_fireball:      { skill: 'fireball',      skillName: '화염구',        grade: 0, price: 600,  icon: HERO_ICONS.common_fireball,    color: '#cfd6e2', classes: ['마법사'] },
  book_twin:          { skill: 'seiren_flurry', skillName: '그림자 난무',   grade: 2, price: 1500, icon: HERO_ICONS.seiren_flurry,      color: '#4aa2ff', classes: ['쌍검', '암살'] },   /* v5.6.31: 등급 불일치 정합 (전설→희귀 · #75058) */
  book_shadow:        { skill: 'seiren_assassinate', skillName: '그림자 암살', grade: 3, price: 2800, icon: HERO_ICONS.seiren_assassinate, color: '#ff4d57', classes: ['쌍검', '암살'] },
  book_shadow_raise:  { skill: 'leg_shadow_summon', skillName: '그림자 소환', grade: 4, price: 5600, icon: HERO_ICONS.leg_shadow_summon, color: '#c07cff', classes: ['쌍검', '암살', '네크로맨서'] },
  book_meteor:        { skill: 'meteor',        skillName: '메테오',        grade: 4, price: 5600, icon: HERO_ICONS.leg_meteor,         color: '#c07cff', classes: ['마법사'] },   /* v5.6.31 (#75044): 메테오 전설 승격 (영웅 3→전설 4) */
};
const V5631_BY_ID = {}; V5631_SKILLS.forEach(function (s) { V5631_BY_ID[s.id] = s; });
const V5631_ALL = V5631_UNIQUES.concat(V5631_SKILLS);
const V5631_ALL_BY_ID = {}; V5631_ALL.forEach(function (s) { V5631_ALL_BY_ID[s.id] = s; });
const V5631_BOOK_SKILL = {};
V5631_SKILLS.forEach(function (s) { V5631_BOOK_SKILL[s.bookId] = s; });

/* 공용 스킬북 카탈로그 생성/보정 — initCodexSynth 의 CS.configure(books) 직전 호출 */
function v5631BuildBooks(baseBooks) {
  var out = [];
  var seen = {};
  if (Array.isArray(baseBooks)) {
    for (var i = 0; i < baseBooks.length; i++) {
      var b = baseBooks[i];
      if (!b || !b.id || seen[b.id]) continue;
      seen[b.id] = true;
      var nb = Object.assign({}, b);
      var fx = V5631_BOOK_FIX[nb.id];
      if (fx) {
        Object.assign(nb, fx);
        nb.gradeKey = (V5631_TIER[['common', 'uncommon', 'rare', 'epic', 'legend'][nb.grade]] || {}).name || '일반';
        nb.gradeName = (V5631_TIER[['common', 'uncommon', 'rare', 'epic', 'legend'][nb.grade]] || {}).name || '일반';
      }
      out.push(nb);
    }
  }
  /* 신설 공용 스킬북 (book_s_<skillId>) */
  var prices = [600, 900, 1500, 3200, 5600];
  for (var j = 0; j < V5631_SKILLS.length; j++) {
    var sk = V5631_SKILLS[j];
    if (V5631_BOOK_FIX[sk.bookId]) continue;
    if (seen[sk.bookId]) continue;
    seen[sk.bookId] = true;
    var g = V5631_TIER[sk.tier].idx;
    var tm = V5631_TIER[sk.tier];
    out.push({ id: sk.bookId, name: sk.name + ' 스킬북', skill: sk.id, skillName: sk.name, grade: g, gradeKey: tm.name, gradeName: tm.name,
      price: prices[g] || 600, color: tm.color, icon: sk.icon, gradeIcon: sk.icon, classes: sk.jobs.slice(), v5631: true });
  }
  return out;
}

/* ── 3) 클래스 판정 · 학습 ── */
function v5631ClassOf(c) {
  if (!c) return null;
  var k = c.key;
  if (k === 'karina') return '네크로맨서';
  var mc = (typeof motionClassOf === 'function') ? motionClassOf(k) : null;
  if (mc === 'mage') return '마법사';
  if (mc === 'archer') return '궁수';
  if (mc === 'lancer') return '창병';
  if (mc === 'seiren') return '쌍검·암살';
  if (mc === 'melee' || mc === 'saint' || mc === 'boss') return '기사·검사';
  return null;
}
function v5631CanUseClass(c, sk) {
  if (!c || !sk) return false;
  var cls = v5631ClassOf(c);
  if (!cls || sk.jobs.indexOf(cls) < 0) return false;
  /* v5.6.31 #76034: 「그림자 소환」은 마법사 계열 + 세이렌만 습득 가능 (쌍검·암살 일반 암살자는 제외) */
  if (sk.seirenOnlyJob && cls === '쌍검·암살' && c.key !== 'seiren') return false;
  return true;
}
function v5631SkillMap(ensure) {
  if (!save) return {};
  if (!save.v5631Skills || typeof save.v5631Skills !== 'object' || Array.isArray(save.v5631Skills)) {
    if (!ensure) return {};
    save.v5631Skills = {};
  }
  return save.v5631Skills;
}
function v5631IsLearned(c, sk) {
  if (!c || !sk) return false;
  if (sk.tier === 'unique') {
    if (sk.owner === c.key) return true;
    if (sk.id === 'sword_immortal_oath' && KS && ksState && KS.isSwordSaint && KS.isSwordSaint(c)) return true;
    return false;
  }
  var m = v5631SkillMap(false);
  if (m[c.id] && m[c.id][sk.id]) return true;
  if (typeof HERO_ACTIVE_SKILLS !== 'undefined' && HERO_ACTIVE_SKILLS[sk.id]) {
    try { if (heroLearnedSkill(c, sk.id)) return true; } catch (e) {}
  }
  try { if (KS && ksState && KS.getSkill && KS.getSkill(sk.id) && KS.hasSkill(ksState, c.id, sk.id)) return true; } catch (e2) {}
  return false;
}
function v5631LearnedSharedList(c) {
  var out = [];
  if (!c) return out;
  for (var i = 0; i < V5631_SKILLS.length; i++) {
    var sk = V5631_SKILLS[i];
    if (v5631IsLearned(c, sk)) out.push(sk);
  }
  return out;
}
function v5631SharedSlotsUsed(c) {
  var n = 0; var m = v5631SkillMap(false); var map = m[c && c.id] || {};
  for (var id in map) if (map[id] && V5631_BY_ID[id]) n++;
  return n;
}
/* 통합 학습 — [내 아이템] 스킬북 탭 / D안 스킬 도감 [배우기] 공용 */
function v5631Learn(c, bookId) {
  if (!c) return { ok: false, reason: 'no_comp' };
  var sk = V5631_BOOK_SKILL[bookId];
  if (!sk) return { ok: false, reason: 'not_shared_book' };
  if (!v5631CanUseClass(c, sk)) {
    try { toast('「' + sk.name + '」은 ' + sk.jobText + ' 전용 스킬북입니다', ''); } catch (e) {}
    return { ok: false, reason: 'class', need: sk.jobs, compClass: v5631ClassOf(c) };
  }
  if (v5631IsLearned(c, sk)) {
    try { toast('이미 습득한 스킬입니다', ''); } catch (e) {}
    return { ok: false, reason: 'already_learned', skillId: sk.id };
  }
  var have = 0; try { have = CS.synth.bookCount(bookId); } catch (e2) { have = 0; }
  if (have < 1) {
    try { toast('스킬북이 없습니다', ''); } catch (e) {}
    return { ok: false, reason: 'no_book', bookId: bookId };
  }
  /* ① 기사·검사 KS 전용 스킬북 4종 → KS 모듈 학습 */
  if (KS && ksState && KS.isSkillBookId && KS.isSkillBookId(bookId)) {
    if (!KS.isKnightOrSwordsman(c)) { try { toast('기사·검사 클래스만 습득할 수 있습니다', ''); } catch (e) {} return { ok: false, reason: 'not_knight' }; }
    var rr = null; try { rr = KS.learnFromBook(ksState, c.id, bookId, c); } catch (e3) { rr = { ok: false, reason: 'err' }; }
    if (rr && rr.ok) {
      try { CS.synth.removeBook(bookId, 1); } catch (e4) {}
      try { recalcComp(c); } catch (e5) {}
      try { if (typeof updateMiniStatus === 'function') updateMiniStatus(); } catch (e6) {}
      try { toast(c.name + ' — 「' + (rr.name || sk.name) + '」 습득! (스킬북 1권 소모)', 'gold'); } catch (e7) {}
      try { saveNow(); updateHud(); } catch (e8) {}
      return { ok: true, path: 'ks', skillId: rr.skillId || sk.id, name: rr.name || sk.name, bookId: bookId, left: Math.max(0, have - 1) };
    }
    try { toast(rr && rr.reason === 'already_learned' ? '이미 습득한 스킬입니다' : '습득할 수 없습니다', ''); } catch (e9) {}
    return rr || { ok: false };
  }
  /* ② 세이렌 전용 스킬북 (book_twin · book_shadow · book_shadow_raise) */
  var hd = (typeof HERO_ACTIVE_SKILLS !== 'undefined') ? HERO_ACTIVE_SKILLS[sk.id] : null;
  if (hd && hd.bookId === bookId && hd.key === c.key) {
    var hr = null; try { hr = heroLearnBookSkill(c, bookId); } catch (e10) { hr = { ok: false, reason: 'err' }; }
    if (hr && hr.ok) {
      try { recalcComp(c); } catch (e11) {}
      try { if (typeof updateMiniStatus === 'function') updateMiniStatus(); } catch (e12) {}
      try { toast(c.name + ' — 「' + hr.name + '」 습득! (스킬북 1권 소모)', 'gold'); } catch (e13) {}
      try { saveNow(); updateHud(); } catch (e14) {}
      return { ok: true, path: 'hero', skillId: hr.id, name: hr.name, bookId: bookId, left: hr.left };
    }
    try { toast(hr && hr.reason === 'no_book' ? '스킬북이 없습니다' : (hr && hr.reason === 'already_learned' ? '이미 습득한 스킬입니다' : '습득할 수 없습니다'), ''); } catch (e15) {}
    return hr || { ok: false };
  }
  /* ③ 공용 스킬 (v5631 학습 맵) */
  if (v5631SharedSlotsUsed(c) >= V5631.SHARED_SLOTS) {
    try { toast(c.name + ' — 스킬북 슬롯 3칸이 가득 찼습니다', ''); } catch (e16) {}
    return { ok: false, reason: 'slots_full' };
  }
  try { CS.synth.removeBook(bookId, 1); } catch (e17) { return { ok: false, reason: 'no_book' }; }
  var m = v5631SkillMap(true);
  if (!m[c.id]) m[c.id] = {};
  m[c.id][sk.id] = true;
  try { if (typeof skillCfgOf === 'function') skillCfgOf(c); } catch (e18) {}
  try { if (typeof recalcComp === 'function') recalcComp(c); } catch (e19) {}
  try { if (typeof updateMiniStatus === 'function') updateMiniStatus(); } catch (e20) {}
  try { toast(c.name + ' — 「' + sk.name + '」 습득! (스킬북 1권 소모 · ' + sk.jobText + ')', 'gold'); } catch (e21) {}
  try { saveNow(); updateHud(); } catch (e22) {}
  return { ok: true, path: 'shared', skillId: sk.id, name: sk.name, bookId: bookId, left: Math.max(0, have - 1) };
}

/* ── 4) 스킬 4칸 · AI 시전 목록 연동 ── */
function v5631FillSlots(c, u, out) {
  if (!c || !Array.isArray(out)) return out;
  var learned = v5631LearnedSharedList(c);
  if (!learned.length) return out;
  var taken = {};
  out.forEach(function (s) { if (!s) return; if (s.id) taken[s.id] = 1; if (typeof s.id === 'string' && s.id.indexOf('ss_') === 0) taken[s.id.slice(3)] = 1; });
  var isLockSlot = function (s) {
    if (!s || s.kind !== 'locked' || typeof s.id !== 'string') return false;
    if (s.id.indexOf('book') === 0) return true;
    if (c.key === 'karina' && (s.id === 'necro_grasp_of_dead' || s.id === 'necro_wraith_burst' || s.id === 'necro_soul_monarch')) return true;
    return false;
  };
  for (var i = 0; i < learned.length; i++) {
    var sk = learned[i];
    if (taken[sk.id]) continue;
    var pos = -1;
    for (var j = 0; j < out.length; j++) { if (isLockSlot(out[j])) { pos = j; break; } }
    if (pos < 0) break;
    var cd = (u && u.heroCd && u.heroCd[sk.id]) || 0;
    var cdMax = sk.cdSec || 10;
    var ready = cd <= 0.05;
    var tierMeta = V5631_TIER[sk.tier];
    out[pos] = { id: sk.id, name: sk.name, kind: ready ? 'ready' : 'used', icon: sk.icon, color: tierMeta.color, cd: cd, cdMax: cdMax, ready: ready, mp: sk.mp,
      tip: sk.name + ' — ' + tierMeta.name + ' · ' + sk.jobText + ' · MP ' + sk.mp + ' · 쿨타임 ' + cdMax + '초' + (cd > 0.05 ? ' · 남은 ' + Math.ceil(cd) + '초' : ' · 준비 완료') + ' · 스킬북 습득' };
    taken[sk.id] = 1;
  }
  return out;
}
var _v5631OrigHeroSkillSlots = heroSkillSlots;
heroSkillSlots = function (c, u) {
  var out = _v5631OrigHeroSkillSlots(c, u);
  try { out = v5631FillSlots(c, u, out); } catch (e) {}
  return out;
};
var _v5631OrigSkillDefsOf = skillDefsOf;
skillDefsOf = function (c) {
  var out = _v5631OrigSkillDefsOf(c) || [];
  try {
    var learned = v5631LearnedSharedList(c);
    var have = {}; out.forEach(function (d) { have[d.id] = 1; });
    for (var i = 0; i < learned.length; i++) {
      var sk = learned[i];
      if (have[sk.id]) continue;
      /* 4칸 슬롯에 들어간 순서와 동일하게 최대 3개까지 AI 시전 목록에 추가 */
      out.push({ id: sk.id, name: sk.name, mp: sk.mp });
      have[sk.id] = 1;
    }
  } catch (e) {}
  return out;
};

/* ── 5) 공용 스킬 시전 (일반·매직·희귀·영웅·전설) ── */
function v5631SkillDef(id) {
  if (!id) return null;
  var sk = V5631_BY_ID[id];
  if (!sk) {
    if (typeof HERO_ACTIVE_SKILLS !== 'undefined' && HERO_ACTIVE_SKILLS[id] && HERO_ACTIVE_SKILLS[id].kind === 'shadow_summon') return HERO_ACTIVE_SKILLS[id];
    return null;
  }
  return { id: sk.id, name: sk.name, mp: sk.mp, cdMs: Math.round((sk.cdSec || 10) * 1000), color: V5631_TIER[sk.tier].color, kind: sk.shadow ? 'shadow_summon' : 'shared', mult: sk.mult || 1, icon: sk.icon, desc: sk.desc, v5631: true };
}
function v5631IsSharedCast(id) { return !!(id && V5631_BY_ID[id]); }
/* 세이렌 전용 기존 액티브(그림자 처형·난무·암살·비기)는 기존 전용 로직이 처리 — 공용 시전 가로채기 제외 */
function v5631ShouldSharedCast(c, hs) {
  if (!hs || !v5631IsSharedCast(hs.id)) return false;
  if (typeof HERO_ACTIVE_SKILLS !== 'undefined' && HERO_ACTIVE_SKILLS[hs.id] && c && HERO_ACTIVE_SKILLS[hs.id].key === c.key && hs.kind !== 'shadow_summon') return false;
  return true;
}
function v5631SharedCast(u, c, e, dmg, hitY, hs) {
  var sk = V5631_BY_ID[hs && hs.id];
  if (!sk) return null;
  if (sk.shadow) return v5631ShadowSummon(u, c, e, hs);
  /* 기존 세이렌 전용 스킬(난무·암살)은 기존 전용 로직에 맡김 */
  if (c && c.key === 'seiren' && (sk.id === 'seiren_flurry' || sk.id === 'seiren_assassinate')) return null;
  var col = V5631_TIER[sk.tier].color;
  var hex = parseInt(col.replace('#', ''), 16);
  var rec = { at: Date.now(), cid: c.id, cname: c.name, skillId: sk.id, name: sk.name, tier: sk.tier, tierName: V5631_TIER[sk.tier].name, mainDmg: dmg, skillPow: c.skillPow,
    hits: [], radius: sk.radius || 0, splash: sk.splash || 0, stunSec: sk.stun || 0, kb: sk.kb || 0, flip: null };
  rec.hits.push({ id: e.id, kind: e.variant || e.kind, dmg: dmg, main: true });
  /* 주 대상 추가 배수 (엔진이 100% skillPow 를 이미 적용 → (mult-1) 만큼 추가) */
  if (sk.mult > 1.001 && e && !e.dying && e.hp > 0) {
    var extraMain = Math.max(1, Math.round(c.skillPow * (sk.mult - 1) * rand(0.9, 1.1)));
    var am = v5630ApplyDamage(u, e, extraMain, col, hex, { power: 1.7 });
    rec.extraMain = am;
  }
  /* 범위 확산 */
  if (sk.radius > 0 && sk.splash > 0) {
    for (var i = 0; i < enemies.length; i++) {
      var o = enemies[i];
      if (!o || o === e || o.dying || o.hp <= 0) continue;
      if (Math.hypot(o.x - e.x, o.z - e.z) > sk.radius + 1e-6) continue;
      var od = Math.max(1, Math.round(c.skillPow * sk.splash * rand(0.9, 1.1)));
      var ap = v5630ApplyDamage(u, o, od, col, hex, { power: 1.5 });
      rec.hits.push({ id: o.id, kind: o.variant || o.kind, dmg: ap, main: false, dist: +Math.hypot(o.x - e.x, o.z - e.z).toFixed(3) });
    }
  }
  /* CC — 기절(속박·빙결 포함) */
  if (sk.stun > 0) {
    var list = [e];
    if (sk.radius > 0) for (var j = 0; j < enemies.length; j++) { var o2 = enemies[j]; if (o2 && o2 !== e && !o2.dying && o2.hp > 0 && Math.hypot(o2.x - e.x, o2.z - e.z) <= sk.radius) list.push(o2); }
    var stunN = 0;
    for (var k = 0; k < list.length; k++) {
      var t2 = list[k]; if (!t2 || t2.dying || t2.hp <= 0) continue;
      var st = sk.stun; if (t2.enemyDef && t2.enemyDef.boss) st = Math.min(st, 1.0);   /* 보스 1초 상한 (빛의 크레센도) */
      t2.stunT = Math.max(t2.stunT || 0, st); t2.provoked = true; stunN++;
    }
    rec.stunApplied = sk.stun; rec.stunned = stunN;
  }
  /* 넉백 (용린 충격파) */
  if (sk.kb > 0 && e && !e.dying && e.hp > 0 && !(e.enemyDef && e.enemyDef.boss)) {
    var dx = e.x - u.x, dz = e.z - u.z, dl = Math.hypot(dx, dz) || 1;
    e.kbvx = (dx / dl) * (sk.kb / 0.2); e.kbvz = (dz / dl) * (sk.kb / 0.2); e.kbT = 0.20;
    rec.kbWu = sk.kb;
  }
  /* 일반·매직 플립북 연결 (assets/vfx 내장 4×4) */
  if (sk.sheet && typeof v5630Flip === 'function') {
    try {
      var fx = v5630Flip({ sheet: 'v5631_' + sk.id, x: e.x, z: e.z, size: sk.sheetSize || 0.9, delay: 0, dur: 16 / 24, gain: 1.05 });
      if (fx) rec.flip = { id: fx.id, sheet: 'assets/vfx/' + sk.sheet, sizeWu: fx.sizeWu };
    } catch (eF) {}
  }
  try { spawnSpark(e.x, hitY, e.z, hex, 0.36, 0.2); } catch (eS) {}
  state.hitstopT = Math.max(state.hitstopT || 0, sk.tier === 'legend' ? 0.09 : (sk.tier === 'epic' ? 0.07 : 0.05));
  state.lastV5631Cast = rec;
  return rec;
}

/* ── 6) 전설 「그림자 소환 (일어나라)」 — 레벨 차 보정 ── */
function v5631ShadowMemory() {
  var r = (save && save.v5631ShadowMem) ? save.v5631ShadowMem : null;
  if (!r || !r.kind || !MODELS[r.kind]) return null;
  if (Date.now() - (r.at || 0) > V5631.SHADOW_WINDOW_MS) return null;
  return r;
}
function v5631RecordKill(e, killer) {
  try {
    if (!e) return false;
    var E = e.enemyDef || {};
    if (E.boss || E.midBoss || E.elite || E.contBoss || e.contBoss || e.escort || e.escortOf || E.lucky || E.enhanced || e.enhanced) return false;
    var kind = e.kind;
    if (!kind || !MODELS[kind]) return false;
    var rec = { kind: kind, variant: e.variant || null, name: (E.name || kind), lv: Math.round(e.enemyLvl || E.lv || 1), atk: Math.round(e.atk || 10), hpMax: Math.round(e.hpMax || 50), at: Date.now(), map: state.map };
    var cur = v5631ShadowMemory();
    var pow = function (r) { return (r.lv || 1) * Math.max(1, r.atk || 1) * Math.max(1, r.hpMax || 1); };
    if (cur && pow(cur) >= pow(rec)) return false;
    save.v5631ShadowMem = rec;
    return true;
  } catch (err) { return false; }
}
/* 레벨 차 보정 — 저렙 소환: +2%/Lv (상한 +30%) · 고렙 소환: -4%/Lv (하한 40%) · 기본 110% */
function v5631ShadowScale(casterLv, memLv) {
  var cl = Number(casterLv) || 1, ml = Number(memLv) || 1;
  var diff = cl - ml;
  var levelMul = 1, rate = 0, capped = false, floorHit = false, bonusPct = 0;
  if (diff > 0) {
    var rawUp = V5631.SHADOW_LOW_STEP * diff;
    levelMul = 1 + Math.min(V5631.SHADOW_LOW_CAP, rawUp);
    rate = V5631.SHADOW_LOW_STEP; capped = rawUp > V5631.SHADOW_LOW_CAP + 1e-9;
    bonusPct = +(Math.min(V5631.SHADOW_LOW_CAP, rawUp) * 100).toFixed(1);
  } else if (diff < 0) {
    var rawDn = 1 - V5631.SHADOW_HIGH_STEP * (-diff);
    levelMul = Math.max(V5631.SHADOW_HIGH_FLOOR, rawDn);
    rate = -V5631.SHADOW_HIGH_STEP; floorHit = rawDn < V5631.SHADOW_HIGH_FLOOR - 1e-9;
    bonusPct = +((levelMul - 1) * 100).toFixed(1);
  }
  var mul = +(V5631.SHADOW_BASE * levelMul).toFixed(4);
  return { casterLv: cl, memLv: ml, diff: diff, base: V5631.SHADOW_BASE, levelMul: +levelMul.toFixed(4), mul: mul, rate: rate,
    bonusPct: bonusPct, effectivePct: +(mul * 100).toFixed(1), capped: capped, floorHit: floorHit };
}
function v5631StyleShadowLook(u) {
  var ms = unitBodyMats(u);
  ms.forEach(function (m) {
    if (!m) return;
    if (m.color) m.color.setRGB(0.50, 0.36, 0.86);
    if (m.emissive) { m.emissive.setHex(0x1c0b38); m.emissiveIntensity = 0.48; }
    if ('metalness' in m) m.metalness = 0.32;
    if ('roughness' in m) m.roughness = 0.55;
    m.transparent = true; m.opacity = 0.84; m.depthWrite = true;
    try { addVariantRim(m, { top: 0xc9a8ff, bottom: 0x2a0f55, strength: 0.68, power: 2.0 }); } catch (e) {}
    m.needsUpdate = true;
  });
}
function v5631RemoveShadowUnit(su, expired) {
  if (!su) return;
  var arr = state.v5631ShadowUnits || [];
  var i = arr.indexOf(su); if (i >= 0) arr.splice(i, 1);
  su.alive = false;
  try { if (expired) { spawnRing(su.x, su.z, 0x7a5cff, 0.18, 1.0, 0.5, 0.03, 0.7); spawnBurst(su.x, 0.3, su.z, 0x1b1030, 10, 0.9, 0.09, 0.45, 0.8); } } catch (e) {}
  try { scene.remove(su.root); } catch (e2) {}
  try { if (su.slash) su.slash.material.dispose(); } catch (e3) {}
  try { if (su.aura) su.aura.traverse(function (o) { if (o.geometry && o.geometry !== aoGeo) o.geometry.dispose(); if (o.material && o.material !== aoMat) o.material.dispose(); }); } catch (e4) {}
  try { if (su.rig && su.rig.cloned && su.rig.mats) su.rig.mats.forEach(function (m) { if (m) m.dispose(); }); } catch (e5) {}
}
function v5631ShadowSummon(u, c, e, hs) {
  try {
    if (!u || !c) return null;
    var memNow = v5631ShadowMemory();
    var mem = memNow || (e ? { kind: e.kind, variant: e.variant || null, name: (e.enemyDef && e.enemyDef.name) || e.kind, lv: Math.round(e.enemyLvl || 1), atk: Math.round(e.atk || 10), hpMax: Math.round(e.hpMax || 50), at: Date.now(), fallback: true } : null);
    if (!mem) { try { toast('그림자 소환 — 최근 처치한 일반 몬스터의 그림자가 없습니다', ''); } catch (e0) {} return null; }
    for (var i = (state.v5631ShadowUnits || []).length - 1; i >= 0; i--) v5631RemoveShadowUnit(state.v5631ShadowUnits[i], false);
    var sc = v5631ShadowScale(c.lv, mem.lv);
    var kind = MODELS[mem.kind] ? mem.kind : 'skeleton';
    var spawnUnit = function () {
      var M = MODELS[kind]; var base = M.base;
      var side = (u.x >= 0 ? -1 : 1) * (0.55 + Math.random() * 0.15);
      var fp = null;
      try { fp = (typeof freePoint === 'function') ? freePoint(u.x + side, u.z - 0.25) : null; } catch (e1) { fp = null; }
      if (!fp) fp = { x: u.x + side, z: u.z - 0.25 };
      var v = makeVisualUnit(kind, base, fp.x, fp.z, u.yaw || 0, { slashColor: 0xc07cff });
      var atk = Math.max(3, Math.round((mem.atk || 10) * sc.mul));
      var hpMax = Math.max(20, Math.round((mem.hpMax || 50) * sc.mul));
      var su = Object.assign(v, {
        id: ++uidSeq, isEnemy: false, isSummon: true, isShadowSummon: true, isLeader: false, comp: null, kind: kind, base: base, slot: 0,
        x: fp.x, z: fp.z, yaw: u.yaw || 0, targetYaw: u.yaw || 0, moving: false, walkSpeed: 0, phase: rand(0, 6.28),
        alive: true, hp: hpMax, hpMax: hpMax, atk: atk, attackT: -1, attackDur: 0.58, swingDir: 1, atkT: rand(0.10, 0.35), skillCd: 99, castSkill: false, hitDone: false, target: null,
        flashT: 0, punchT: 0, kbT: 0, kbvx: 0, kbvz: 0, invulnT: 0, fadeT: 0, fadeDur: 0.5, dieT: 0, downT: 0, outOfCombatT: 9,
        aura: null, seirenAura: null, swordAura: null, flashMats: [], plateEl: null, gallery: false, fx: null, occlK: 0, shadeK: 0,
        ownerUid: u.id, ownerCompId: c.id, expT: V5631.SHADOW_DUR, spawnedAt: Date.now(), hits: 0, lastHit: null,
      });
      try { v5631StyleShadowLook(su); } catch (e2) {}
      try { collectFlashMats(su); } catch (e3) {}
      try { su.aura = makeGradeAura(0x7a5cff); su.aura.scale.setScalar(base); su.root.add(su.aura); } catch (e4) {}
      try { if (typeof attachSpawnFx === 'function') attachSpawnFx(su); } catch (e5) {}
      if (!state.v5631ShadowUnits) state.v5631ShadowUnits = [];
      state.v5631ShadowUnits.push(su);
      try { spawnRing(fp.x, fp.z, 0x7a5cff, 0.20, 1.2, 0.6, 0.03, 0.85); spawnBurst(fp.x, 0.35, fp.z, 0x0d0b14, 14, 1.0, 0.10, 0.5, 0.8); spawnSpark(fp.x, 0.4, fp.z, 0xc9b0ff, 0.4, 0.22); } catch (e6) {}
      try { spawnFloater(u.x, MODELS[u.kind].nativeH * uBase(u) + 0.34, u.z, '그림자 소환 — ' + mem.name + '!', 'skillname', '#c07cff', 6000 + (u.id || 0)); } catch (e7) {}
      state.lastV5631ShadowSummon = {
        at: Date.now(), casterId: c.id, casterKey: c.key, casterLv: c.lv, casterName: c.name,
        mem: { kind: mem.kind, name: mem.name, lv: mem.lv, atk: mem.atk, hpMax: mem.hpMax }, fallbackTarget: !memNow,
        diff: sc.diff, base: sc.base, levelMul: sc.levelMul, mul: sc.mul, rate: sc.rate, bonusPct: sc.bonusPct, effectivePct: sc.effectivePct, capped: sc.capped, floorHit: sc.floorHit,
        stats: { atk: atk, hpMax: hpMax }, dur: V5631.SHADOW_DUR, unitId: su.id, lunge: 0,
      };
      return su;
    };
    if (!state.loaded[kind] || ((MODELS[kind] && MODELS[kind].rigged) && !RIG_TEMPLATES[kind])) {
      try { loadOne(kind).then(function () { try { if (u && u.alive !== false) spawnUnit(); } catch (e8) {} }).catch(function () {}); } catch (e9) {}
      return null;
    }
    return spawnUnit();
  } catch (err) { try { window.__errors && window.__errors.push('v5631shadow:' + (err && err.message)); } catch (e) {} return null; }
}
function v5631UpdateShadowUnits(dt, t) {
  var arr = state.v5631ShadowUnits;
  if (!arr || !arr.length) return;
  for (var i = arr.length - 1; i >= 0; i--) {
    var su = arr[i];
    if (!su || !su.alive) { arr.splice(i, 1); continue; }
    su.expT -= dt;
    if (su.expT <= 0) { v5631RemoveShadowUnit(su, true); continue; }
    if (su.fadeT < 1) su.fadeT = Math.min(1, su.fadeT + dt / (su.fadeDur || 0.5));
    var tgt = (su.target && !su.target.dying && su.target.hp > 0) ? su.target : null;
    if (!tgt) {
      var bd = 1e9;
      for (var k = 0; k < enemies.length; k++) {
        var e2 = enemies[k];
        if (!e2 || e2.dying || e2.hp <= 0) continue;
        if (safeZoneAtWorld(e2.x, e2.z)) continue;
        var dC = Math.hypot(e2.x - su.x, e2.z - su.z);
        if (dC < V5631.SHADOW_RANGE && dC < bd) { bd = dC; tgt = e2; }
      }
    }
    su.target = tgt;
    if (tgt) {
      var dx = tgt.x - su.x, dz = tgt.z - su.z, d = Math.hypot(dx, dz);
      if (d > 0.78) {
        var step = Math.min(V5631.SHADOW_SPEED * dt, d - 0.76);
        var mdir = null;
        try { mdir = (typeof ghostMoveTo === 'function') ? ghostMoveTo(su, tgt.x, tgt.z, step) : null; } catch (e3) {}
        if (!mdir) { su.x += dx / (d || 1) * step; su.z += dz / (d || 1) * step; }
        su.targetYaw = Math.atan2(dx, dz); su.yaw += shortest(su.targetYaw - su.yaw) * Math.min(1, dt * 10);
        su.moving = true; su.walkSpeed = 0.9;
      } else {
        su.moving = false; su.walkSpeed = 0;
        try { faceTarget(su, tgt.x, tgt.z, dt, 12); } catch (e4) {}
        if (su.atkT <= 0 && su.attackT < 0) {
          su.atkT = V5631.SHADOW_ATK_DELAY * rand(0.92, 1.08);
          su.attackT = 0; su.attackDur = 0.58; su.hitDone = false; su.swingDir = Math.random() < 0.5 ? 1 : -1;
          if (su.slash) { su.slash.visible = true; su.slash.material.opacity = 0; }
        }
      }
      if (su.attackT >= 0) {
        su.attackT += dt;
        if (!su.hitDone && su.attackT >= su.attackDur * 0.42) {
          su.hitDone = true;
          if (su.target && !su.target.dying && su.target.hp > 0 && Math.hypot(su.target.x - su.x, su.target.z - su.z) <= 1.15) {
            var dmg = Math.max(1, Math.round(su.atk * rand(0.9, 1.1)));
            var owner = (karinaUnit && karinaUnit.comp && su.ownerCompId === karinaUnit.comp.id) ? karinaUnit : karinaUnit;
            var applied = v5630ApplyDamage(owner, su.target, dmg, '#c07cff', 0x7a5cff, { power: 1.3 });
            su.hits++; su.lastHit = { at: Date.now(), dmg: applied, target: su.target.variant || su.target.kind };
            if (state.lastV5631ShadowSummon) { state.lastV5631ShadowSummon.hits = su.hits; state.lastV5631ShadowSummon.lastHit = su.lastHit; }
          }
        }
        if (su.attackT >= su.attackDur) su.attackT = -1;
      } else su.atkT -= dt;
    } else {
      su.moving = false; su.walkSpeed = 0;
      var owner2 = karinaUnit;
      if (owner2) {
        var fx2 = owner2.x + (su.id % 2 ? 0.55 : -0.55), fz2 = owner2.z - 0.3;
        var ddx = fx2 - su.x, ddz = fz2 - su.z, dd = Math.hypot(ddx, ddz);
        if (dd > 0.35) {
          var st2 = Math.min(1.55 * dt, dd - 0.3);
          su.x += ddx / dd * st2; su.z += ddz / dd * st2;
          su.targetYaw = Math.atan2(ddx, ddz); su.yaw += shortest(su.targetYaw - su.yaw) * Math.min(1, dt * 9);
          su.moving = true; su.walkSpeed = 0.7;
        }
      }
    }
    try { animateUnit(su, dt, t); } catch (e5) { try { su.root.position.set(su.x, 0, su.z); su.root.rotation.y = su.yaw; } catch (e6) {} }
  }
}
function updateV5631(dt) {
  try { v5631UpdateShadowUnits(Number(dt) || 0, (typeof state.clockT === 'number' ? state.clockT : performance.now() / 1000)); } catch (e) {}
}

/* ── 7) 일반·매직 플립북 내장 연결 (assets/vfx 10장 · V5630_ART 등록 → 프리로드 + 시전 연동) ── */
try {
  if (typeof V5630_ART === 'object' && V5630_ART) {
    for (var _i = 0; _i < V5631_SKILLS.length; _i++) {
      var _sk = V5631_SKILLS[_i];
      if (_sk.sheet) V5630_ART['v5631_' + _sk.id] = { url: 'assets/vfx/' + _sk.sheet, anchors: new Array(16).fill(0.80) };
    }
  }
} catch (e) {}
function v5631Preload() {
  try { if (typeof v5630Preload === 'function') v5630Preload(); } catch (e) {}
}
function v5631Flipbooks() {
  var out = [];
  for (var i = 0; i < V5631_SKILLS.length; i++) {
    var sk = V5631_SKILLS[i];
    if (!sk.sheet) continue;
    var t = (typeof V5630_TEX !== 'undefined') ? V5630_TEX['v5631_' + sk.id] : null;
    out.push({ skillId: sk.id, name: sk.name, tier: sk.tier, url: 'assets/vfx/' + sk.sheet, sizeWu: sk.sheetSize, loaded: !!(t && t.image && t.image.width), w: t && t.image ? t.image.width : 0, h: t && t.image ? t.image.height : 0 });
  }
  return out;
}

/* ── 8) 부팅 초기화 — 전 등급 공용 스킬북 1권씩 지급 (1회 · save.v5631BooksGranted) ── */
function v5631BootInit() {
  try {
    if (!CS || !CS.synth) return;
    if (!save.v5631BooksGranted) {
      var all = (CS.synth.books && CS.synth.books()) || [];
      var added = 0, sharedN = 0;
      for (var i = 0; i < all.length; i++) {
        var b = all[i];
        if (!b || !b.id) continue;
        if (CS.synth.bookCount(b.id) < 1) { CS.synth.addBook(b.id, 1); added++; }
        if (V5631_BOOK_SKILL[b.id]) sharedN++;
      }
      if ((save.skillBooks || 0) < 1) save.skillBooks = 1;
      save.v5631BooksGranted = { at: Date.now(), added: added, total: all.length, shared: sharedN };
      try { saveNow(); } catch (e1) {}
      state.v5631Grant = save.v5631BooksGranted;
    }
    if (!state.v5631ShadowUnits) state.v5631ShadowUnits = [];
  } catch (e) {}
}
function v5631BookCount(bookId) { try { return CS && CS.synth ? CS.synth.bookCount(bookId) : 0; } catch (e) { return 0; } }
function v5631GrantAllBooks() {
  try {
    var all = (CS.synth.books && CS.synth.books()) || [];
    var added = 0;
    for (var i = 0; i < all.length; i++) { if (all[i] && all[i].id && CS.synth.bookCount(all[i].id) < 1) { CS.synth.addBook(all[i].id, 1); added++; } }
    saveNow();
    return { added: added, total: all.length };
  } catch (e) { return { error: String(e && e.message || e) }; }
}

/* ── 8-B) v5.6.31 P0 (#75909): 필드 보스 HP바 노출 조건 + 편성 2/2 겹침 0 + 미니맵 보스 왕관 핀 ── */
function v5631BossCandidate() {
  var best = null, bestD = 1e9, leader = karinaUnit;
  var inRoom = (state.map === 'boss_island' || state.map === 'boss_catacomb');
  for (var i = 0; i < enemies.length; i++) {
    var e = enemies[i];
    if (!e || e.dying || e.hp <= 0 || !(e.enemyDef && e.enemyDef.boss)) continue;
    var d = leader ? Math.hypot(e.x - leader.x, e.z - leader.z) : 1e9;
    var engaged = !!(e.provoked || (e.target && e.target.comp) || (e.target && e.target.isLeader));
    var qualify = inRoom || engaged || d <= 13.0;
    if (!qualify) continue;
    if (d < bestD) { bestD = d; best = e; }
  }
  return best ? { e: best, d: bestD, field: !inRoom } : null;
}
function v5631RectOverlapPct(a, b) {
  if (!a || !b) return 0;
  var x0 = Math.max(a.left, b.left), y0 = Math.max(a.top, b.top);
  var x1 = Math.min(a.right, b.right), y1 = Math.min(a.bottom, b.bottom);
  if (x1 <= x0 || y1 <= y0) return 0;
  var area = Math.max(1, a.width * a.height);
  return Math.round(((x1 - x0) * (y1 - y0)) / area * 1000) / 10;
}
var _v5631OrigUpdateBossBar = updateBossBar;
updateBossBar = function () {
  if (!bossBarEl) return;
  var cand = null;
  try { cand = v5631BossCandidate(); } catch (e) {}
  var b = cand ? cand.e : null;
  var show = !!(b && state.playing && state.view === 'battle');
  var cls = show ? ('show' + (cand && cand.field ? ' v5631-field' : '')) : '';
  if (bossBarEl.className !== cls) bossBarEl.className = cls;
  if (show) {
    var E = b.enemyDef;
    var lvT = 'Lv.' + b.enemyLvl;
    if (bossBarLv.textContent !== lvT) bossBarLv.textContent = lvT;
    if (bossBarName.textContent !== E.name) bossBarName.textContent = E.name;
    var subT = state.map === 'boss_island' ? BOSS_ROOM.name : (state.map === 'boss_catacomb' ? BOSS_ROOM_CATACOMB.name : ((MAP_DEFS[state.map] || {}).name || ''));
    if (bossBarSub.textContent !== subT) bossBarSub.textContent = subT;
    var w = clamp(b.hp / b.hpMax * 100, 0, 100).toFixed(1) + '%';
    if (bossBarEl._hw !== w) { bossBarFill.style.width = w; bossBarEl._hw = w; }
    bossBarEl.dataset.boss = E.name; bossBarEl.dataset.hp = String(Math.round(b.hp)); bossBarEl.dataset.hpMax = String(b.hpMax);
    /* 편성 2/2 (상단 HUD) 와 겹치면 그 아래로 내려 여백 확보 — 겹침 0% (#75909) */
    try {
      bossBarEl.style.top = '';
      var hpEl = document.getElementById('hudParty');
      var cs = window.getComputedStyle(bossBarEl);
      var topMode = cs && cs.top !== 'auto';
      if (hpEl && topMode) {
        var hostBar = hpEl.closest('.hud') || hpEl.parentElement || hpEl;
        var hr = hostBar.getBoundingClientRect(), br = bossBarEl.getBoundingClientRect();
        if (hr.width && br.width) {
          var ov = (Math.min(hr.right, br.right) > Math.max(hr.left, br.left)) && (Math.min(hr.bottom, br.bottom) > Math.max(hr.top, br.top));
          if (ov) bossBarEl.style.top = Math.round(hr.bottom + 8) + 'px';
        }
      }
    } catch (e2) {}
    try {
      var br2 = bossBarEl.getBoundingClientRect(), hp2 = document.getElementById('hudParty');
      var hp3 = hp2 ? hp2.closest('.hud') || hp2 : null;
      var hr2 = hp3 ? hp3.getBoundingClientRect() : null;
      state.v5631BossBar = { shown: true, field: !!(cand && cand.field), boss: E.name, dist: +(cand ? cand.d : 0).toFixed(2), overlapHudPct: v5631RectOverlapPct(br2, hr2), overlapPartyPct: hp2 ? v5631RectOverlapPct(br2, hp2.getBoundingClientRect()) : 0, top: br2.top };
    } catch (e3) {}
  } else {
    try { bossBarEl.style.top = ''; state.v5631BossBar = { shown: false, field: false }; } catch (e4) {}
  }
};
/* 미니맵 보스 핀 — 현재 맵에 살아있는 보스(필드 보스 포함 · 시야 밖도) 위치에 왕관/해골 마커 */
function v5631MinimapBossPins() {
  try {
    if (!mmCtx || !mmCanvas) return;
    if (state.map === 'boss_island' || state.map === 'boss_catacomb') { state.v5631BossPins = []; return; }
    var W = mmCanvas.width, H = mmCanvas.height, ctx = mmCtx, pins = [];
    for (var i = 0; i < enemies.length; i++) {
      var e = enemies[i];
      if (!e || e.dying || e.hp <= 0 || !(e.enemyDef && (e.enemyDef.boss || e.contBoss))) continue;
      var u = worldToBgU(e.x), v = bgVFromZ(e.z);
      if (u == null || v == null) continue;
      var x = clamp(u, 0, 1) * W, y = clamp(v, 0, 1) * H, r = Math.max(7, H * 0.040);
      /* 어두운 원형 배지 + 금테 */
      ctx.beginPath(); ctx.arc(x, y, r + 2.2, 0, Math.PI * 2); ctx.fillStyle = 'rgba(20,8,6,.92)'; ctx.fill();
      ctx.lineWidth = 2.2; ctx.strokeStyle = '#ffd25a'; ctx.stroke();
      /* 왕관 (해골 보스 마커) */
      ctx.beginPath();
      ctx.moveTo(x - r * 0.62, y - r * 0.18);
      ctx.lineTo(x - r * 0.66, y - r * 0.72);
      ctx.lineTo(x - r * 0.26, y - r * 0.36);
      ctx.lineTo(x, y - r * 0.86);
      ctx.lineTo(x + r * 0.26, y - r * 0.36);
      ctx.lineTo(x + r * 0.66, y - r * 0.72);
      ctx.lineTo(x + r * 0.62, y - r * 0.18);
      ctx.closePath(); ctx.fillStyle = '#ffd25a'; ctx.fill();
      ctx.lineWidth = 1.1; ctx.strokeStyle = 'rgba(60,20,6,.95)'; ctx.stroke();
      /* 해골 두 눈 */
      ctx.fillStyle = '#3a1206';
      ctx.beginPath(); ctx.arc(x - r * 0.26, y + r * 0.16, r * 0.15, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.arc(x + r * 0.26, y + r * 0.16, r * 0.15, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.rect(x - r * 0.34, y + r * 0.42, r * 0.68, r * 0.22); ctx.fill();
      pins.push({ name: e.enemyDef.name || e.kind, kind: e.variant || e.kind, u: +u.toFixed(4), v: +v.toFixed(4), x: Math.round(x), y: Math.round(y), hp: Math.round(e.hp), hpMax: Math.round(e.hpMax) });
    }
    state.v5631BossPins = pins;
  } catch (e5) {}
}
var _v5631OrigUpdateMinimap = updateMinimap;
updateMinimap = function (dt) {
  var r = _v5631OrigUpdateMinimap.apply(this, arguments);
  try { if (state.mmT === 0 && state.view === 'battle' && state.playing) v5631MinimapBossPins(); } catch (e) {}
  return r;
};

/* ── 9) D안 통합 휠 — 전 등급 스킬 도감 ── */
const V5631_UI = { tier: 'mine', sel: null };   /* v5.6.31 #76062: 기본 = 내 직업이 배울 수 있는 스킬만, 등급 탭으로 전체 열람 */
function v5631InjectCss() {
  try {
    if (document.getElementById('v5631Css')) return;
    var st = document.createElement('style'); st.id = 'v5631Css';
    st.textContent = [
      '#gearWheel .v5631-codex{margin-top:8px;padding-top:6px;border-top:1px solid rgba(200,155,60,.34)}',
      '#gearWheel .v5631-head{display:flex;align-items:baseline;justify-content:space-between;font-size:10.5px;font-weight:900;color:#f2ce6e;letter-spacing:.04em}',
      '#gearWheel .v5631-head small{font-size:9px;color:#8d9aa3;font-weight:700}',
      '#gearWheel .v5631-chips{display:flex;flex-wrap:wrap;gap:3px;margin:5px 0 5px}',
      '#gearWheel .v5631-chip{padding:2px 6px;border:1px solid rgba(200,155,60,.36);border-radius:3px;background:rgba(8,12,16,.82);color:#c9c2ae;font:inherit;font-size:9px;font-weight:800;cursor:pointer;-webkit-tap-highlight-color:transparent}',
      '#gearWheel .v5631-chip.on{border-color:#f2ce6e;background:rgba(46,34,12,.92);color:#ffe9a8}',
      '#gearWheel .v5631-detail{border:1px solid rgba(242,206,110,.62);background:rgba(20,16,8,.86);border-radius:4px;padding:5px 6px;margin-bottom:5px}',
      '#gearWheel .v5631-dtop{display:flex;gap:6px;align-items:center}',
      '#gearWheel .v5631-dic{width:36px;height:36px;flex:0 0 auto;border:1px solid var(--vc,#d8ab52);border-radius:4px;padding:2px;box-sizing:border-box;background:radial-gradient(circle at 50% 30%,#1c2337,#070a11 82%);overflow:hidden}',
      '#gearWheel .v5631-dic img{width:100%;height:100%;object-fit:cover;border-radius:2px;display:block}',
      '#gearWheel .v5631-dnm{font-size:11.5px;font-weight:900;color:#ffe9a8;line-height:1.25}',
      '#gearWheel .v5631-dsub{font-size:9px;color:#9aa7ae;line-height:1.35}',
      '#gearWheel .v5631-ddesc{font-size:10px;color:#e8e2d2;line-height:1.5;margin-top:4px}',
      '#gearWheel .v5631-dstat{display:flex;align-items:center;justify-content:space-between;gap:5px;margin-top:4px}',
      '#gearWheel .v5631-dinfo{font-size:9px;color:#9aa7ae}',
      '#gearWheel .v5631-badge{display:inline-block;padding:0 4px;border-radius:3px;font-size:8.5px;font-weight:900;margin-left:3px;vertical-align:1px}',
      '#gearWheel .v5631-badge.on{color:#0d1a12;background:linear-gradient(180deg,#b6f5d8,#63c79b)}',
      '#gearWheel .v5631-badge.off{color:#d9c49a;background:rgba(52,42,22,.92);border:1px solid rgba(200,155,60,.5)}',
      '#gearWheel .v5631-badge.unq{color:#1a1206;background:linear-gradient(180deg,#ffe7a0,#d9a93c)}',
      '#gearWheel .v5631-list{display:flex;flex-direction:column;gap:3px}',
      '#gearWheel .v5631-tierhd{display:flex;align-items:center;gap:5px;margin:4px 0 2px;font-size:9.5px;font-weight:900;letter-spacing:.03em}',
      '#gearWheel .v5631-tierhd i{flex:1 1 auto;height:1px;background:currentColor;opacity:.35}',
      '#gearWheel .v5631-row{display:flex;align-items:center;gap:5px;padding:3px 4px;border:1px solid rgba(200,155,60,.22);background:rgba(8,12,16,.78);border-radius:3px;cursor:pointer;-webkit-tap-highlight-color:transparent}',
      '#gearWheel .v5631-row.learned{border-color:rgba(242,206,110,.78);background:rgba(36,27,10,.78);box-shadow:inset 2px 0 0 #f2ce6e}',
      '#gearWheel .v5631-row.unlearned{opacity:.78}',
      '#gearWheel .v5631-row.unlearned img{filter:grayscale(.85) brightness(.62)}',
      '#gearWheel .v5631-row.sel{border-color:#fff1c4;box-shadow:0 0 0 1px rgba(255,233,168,.6)}',
      '#gearWheel .v5631-ric{width:24px;height:24px;flex:0 0 auto;border:1px solid var(--vc,rgba(200,155,60,.45));border-radius:3px;padding:1px;box-sizing:border-box;background:rgba(4,8,11,.88);overflow:hidden}',
      '#gearWheel .v5631-ric img{width:100%;height:100%;object-fit:cover;display:block;border-radius:1px}',
      '#gearWheel .v5631-rtx{flex:1 1 auto;min-width:0}',
      '#gearWheel .v5631-rn{font-size:10px;font-weight:900;color:#ffe9a8;line-height:1.2;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}',
      '#gearWheel .v5631-rb{font-size:8.5px;color:#9aa7ae;line-height:1.3;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}',
      '#gearWheel .v5631-rg{flex:0 0 auto;font-size:8.5px;font-weight:900;padding:1px 4px;border-radius:2px;border:1px solid currentColor}',
      '#gearWheel .v5631-btn{flex:0 0 auto;min-height:24px;padding:0 6px;border:1px solid #f2ce6e;border-radius:3px;background:linear-gradient(180deg,#ffe7a0,#d9a93c);color:#1a1206;font:inherit;font-size:9.5px;font-weight:900;cursor:pointer;white-space:nowrap;-webkit-tap-highlight-color:transparent}',
      '#gearWheel .v5631-btn[disabled]{border-color:rgba(120,110,88,.5);background:rgba(15,19,24,.85);color:#857e6c;cursor:default}',
      /* [내 아이템] 스킬북 탭 */
      '.v5631-bag-sec{display:flex;align-items:center;gap:6px;margin:8px 2px 4px;font-size:11px;font-weight:900;letter-spacing:.03em}',
      '.v5631-bag-sec i{flex:1 1 auto;height:1px;background:currentColor;opacity:.3}',
      '.v5631-bag-sec small{font-size:9px;color:#8d9aa3;font-weight:700}',
      '.v5631-brow{display:flex;align-items:center;gap:6px;padding:5px 6px;border:1px solid rgba(200,155,60,.26);border-radius:4px;background:rgba(8,12,16,.78);margin-bottom:3px}',
      '.v5631-brow.learned{border-color:rgba(127,235,190,.55);background:rgba(10,26,22,.82);box-shadow:inset 2px 0 0 #63c79b}',
      '.v5631-brow img.bic{width:28px;height:28px;flex:0 0 auto;border:1px solid var(--vc,rgba(200,155,60,.45));border-radius:3px;padding:1px;box-sizing:border-box;background:rgba(4,8,11,.88);object-fit:cover}',
      '.v5631-btx{flex:1 1 auto;min-width:0}',
      '.v5631-bnm{font-size:11px;font-weight:900;color:#ffe9a8;line-height:1.25}',
      '.v5631-bnm small{font-size:9px;color:#9aa7ae;font-weight:700;margin-left:4px}',
      '.v5631-bsub{font-size:9px;color:#9aa7ae;line-height:1.3}',
      '.v5631-bbtn{flex:0 0 auto;min-height:28px;padding:0 8px;border:1px solid #f2ce6e;border-radius:3px;background:linear-gradient(180deg,#ffe7a0,#d9a93c);color:#1a1206;font:inherit;font-size:10.5px;font-weight:900;cursor:pointer;white-space:nowrap}',
      '.v5631-bbtn.learned{border-color:rgba(127,235,190,.6);background:rgba(12,30,24,.9);color:#8ff5d6;cursor:default}',
      '.v5631-bbtn[disabled]{border-color:rgba(120,110,88,.5);background:rgba(15,19,24,.85);color:#857e6c;cursor:default}',
    ].join('\n');
    (document.body || document.documentElement).appendChild(st);
  } catch (e) {}
}
function v5631CodexRowsHtml(c, tierFilter) {
  var html = '';
  var mineOnly = (tierFilter === 'mine');
  var tiers = (tierFilter === 'all' || mineOnly) ? V5631_TIER_ORDER : [tierFilter];
  for (var ti = 0; ti < tiers.length; ti++) {
    var tr = tiers[ti], tm = V5631_TIER[tr];
    var list = tr === 'unique' ? V5631_UNIQUES : V5631_SKILLS.filter(function (s) { return s.tier === tr && (!mineOnly || v5631CanUseClass(c, s)); });
    if (!list.length) continue;
    html += '<div class="v5631-tierhd" style="color:' + tm.color + '">' + tm.name + ' <span style="opacity:.75;font-weight:700">' + list.length + '</span><i></i></div>';
    for (var i = 0; i < list.length; i++) {
      var sk = list[i];
      var learned = v5631IsLearned(c, sk);
      var cls = 'v5631-row ' + (learned ? 'learned' : 'unlearned') + (V5631_UI.sel === sk.id ? ' sel' : '');
      var badge = tr === 'unique' ? '<span class="v5631-badge unq">고유</span>' : (learned ? '<span class="v5631-badge on">습득</span>' : '<span class="v5631-badge off">미습득</span>');
      html += '<div class="' + cls + '" data-v5631-skill="' + sk.id + '" style="--vc:' + tm.color + '" role="button" tabindex="0">' +
        '<span class="v5631-ric"><img src="' + sk.icon + '" alt="" draggable="false"></span>' +
        '<div class="v5631-rtx"><div class="v5631-rn">' + escHtml(sk.name) + badge + '</div>' +
        '<div class="v5631-rb">' + escHtml(sk.jobText + (sk.tier === 'unique' ? ' · ' + sk.ownerName : '')) + ' · ' + escHtml(sk.desc) + '</div></div>' +
        '<span class="v5631-rg" style="color:' + tm.color + '">' + tm.name + '</span></div>';
    }
  }
  return html;
}
function v5631CodexDetailHtml(c) {
  var sk = V5631_UI.sel ? V5631_ALL_BY_ID[V5631_UI.sel] : null;
  if (!sk) return '';
  var tm = V5631_TIER[sk.tier];
  var learned = v5631IsLearned(c, sk);
  var badge = sk.tier === 'unique' ? '<span class="v5631-badge unq">고유</span>' : (learned ? '<span class="v5631-badge on">습득</span>' : '<span class="v5631-badge off">미습득</span>');
  var btn = '';
  if (sk.tier !== 'unique') {
    if (learned) btn = '<button class="v5631-btn" type="button" disabled>습득 완료</button>';
    else if (v5631CanUseClass(c, sk)) {
      var own = v5631BookCount(sk.bookId);
      if (own > 0) btn = '<button class="v5631-btn" type="button" data-v5631-learn="' + sk.id + '" data-v5631-book="' + sk.bookId + '">배우기</button>';
      else btn = '<button class="v5631-btn" type="button" disabled>스킬북 없음</button>';
    } else btn = '<button class="v5631-btn" type="button" disabled>' + escHtml(sk.jobText) + ' 전용</button>';
  }
  return '<div class="v5631-detail" data-v5631-detail="' + sk.id + '" style="--vc:' + tm.color + '">' +
    '<div class="v5631-dtop"><div class="v5631-dic"><img src="' + sk.icon + '" alt="" draggable="false"></div>' +
    '<div style="min-width:0"><div class="v5631-dnm">' + escHtml(sk.name) + badge + '</div>' +
    '<div class="v5631-dsub">' + tm.name + ' · ' + escHtml(sk.jobText) + (sk.tier === 'unique' ? (' · ' + escHtml(sk.ownerName)) : (' · 스킬북 「' + escHtml(sk.name) + ' 스킬북」 보유 ' + (CS ? v5631BookCount(sk.bookId) : 0) + '권')) + '</div></div></div>' +
    '<div class="v5631-ddesc">' + escHtml(sk.desc) + '</div>' +
    '<div class="v5631-dstat"><span class="v5631-dinfo">' + (sk.passive ? '패시브 (상시)' : ('MP ' + sk.mp + ' · 쿨타임 ' + sk.cdSec + '초' + (sk.radius ? (' · 반경 ' + sk.radius + 'wu') : '') + (sk.stun ? (' · 기절 ' + sk.stun + '초') : ''))) + '</span>' + btn + '</div></div>';
}
function v5631AppendCodex() {
  try {
    var det = document.getElementById('gwDetail');
    if (!det) return;
    var selEl = document.querySelector('#gearWheel .gw-sk.sel');
    if (!selEl) return;   /* 스킬 칸을 탭했을 때만 도감 표시 */
    var c = null; try { c = wheelWearer(); } catch (e) { c = null; }
    if (!c) return;
    var counts = {}; counts.all = V5631_ALL.length;
    V5631_UNIQUES.forEach(function (s) { counts.unique = (counts.unique || 0) + 1; });
    var mineN = V5631_UNIQUES.length;
    V5631_SKILLS.forEach(function (s) { counts[s.tier] = (counts[s.tier] || 0) + 1; if (v5631CanUseClass(c, s)) mineN++; });
    var chips = '<button class="v5631-chip' + (V5631_UI.tier === 'mine' ? ' on' : '') + '" type="button" data-v5631-tier="mine">내 직업 ' + mineN + '</button>';
    V5631_TIER_ORDER.forEach(function (t) {
      chips += '<button class="v5631-chip' + (V5631_UI.tier === t ? ' on' : '') + '" type="button" data-v5631-tier="' + t + '">' + V5631_TIER[t].name + ' ' + (counts[t] || 0) + '</button>';
    });
    chips += '<button class="v5631-chip' + (V5631_UI.tier === 'all' ? ' on' : '') + '" type="button" data-v5631-tier="all">전체 도감 ' + counts.all + '</button>';
    var html = '<div class="v5631-codex" id="v5631Codex">' +
      '<div class="v5631-head"><span>스킬 도감 · ' + escHtml(v5631ClassOf(c) || '-') + '</span><small>' + escHtml(c.name) + ' 이 배울 수 있는 스킬 · 밝은 줄 = 습득</small></div>' +
      '<div class="v5631-chips">' + chips + '</div>' +
      v5631CodexDetailHtml(c) +
      '<div class="v5631-list">' + v5631CodexRowsHtml(c, V5631_UI.tier) + '</div>' +
      '<div class="gsk-note">고유 · 일반 · 매직 · 희귀 · 영웅 · 전설 전 스킬 열람 — 줄을 탭하면 설명·MP·쿨타임과 [배우기]</div></div>';
    det.insertAdjacentHTML('beforeend', html);
  } catch (e) {}
}
/* 휠을 닫으면 도감 필터를 기본 «내 직업» 으로 복귀 (#76062) */
var _v5631OrigCloseGearWheel = closeGearWheel;
closeGearWheel = function () { try { V5631_UI.tier = 'mine'; V5631_UI.sel = null; } catch (e) {} return _v5631OrigCloseGearWheel.apply(this, arguments); };
var _v5631OrigRGD = renderGearWheelDetail;
renderGearWheelDetail = function () {
  var r = _v5631OrigRGD.apply(this, arguments);
  try { v5631AppendCodex(); } catch (e) {}
  return r;
};

/* ── 10) [내 아이템] 가방 — 스킬북 탭 + [배우기] ── */
function v5631BagTabsHtml(sub) {
  var n = 0; try { n = Object.keys(V5631_BOOK_SKILL).length; } catch (e) {}
  var tabs = [['bag', '📦 가방'], ['equip', '🛡 장비'], ['potion', '🧪 물약'], ['books', '📖 스킬북'], ['enhance', '⚒ 강화'], ['reforge', '🔨 세공']];
  return tabs.map(function (t) { return '<button class="tabbtn' + (sub === t[0] ? ' on' : '') + '" type="button" data-bagtab="' + t[0] + '">' + t[1] + '</button>'; }).join('');
}
function v5631RenderBooksTab() {
  sheetTabs.innerHTML = v5631BagTabsHtml('books');
  var wearers = partyComps().filter(Boolean);
  if (!wearers.some(function (c) { return c.id === state.bagWearer; })) state.bagWearer = 'karina';
  var c = compById(state.bagWearer) || compById('karina');
  var html = '<div class="inv-meta"><span>📖 스킬북 — 일반 · 매직 · 희귀 · 영웅 · 전설 공용 스킬북 (1권씩 지급)</span><span>학습 대상 <b>' + escHtml(c.name) + '</b> (' + escHtml(v5631ClassOf(c) || '-') + ')</span></div>';
  html += '<div class="chips" style="flex-wrap:wrap;overflow:visible">' + wearers.map(function (w) { return '<button type="button" class="chip sm' + (w.id === c.id ? ' on gold' : '') + '" data-act="wearer" data-cid="' + w.id + '">' + (w.id === 'karina' ? '★ ' : '') + escHtml(w.name) + '</button>'; }).join('') + '</div>';
  html += '<div class="empty-small" style="padding:5px 2px">캐릭터를 고른 뒤 [배우기] → 스킬북 1권 소모 · 해당 클래스 스킬 습득 · 4칸 스킬 슬롯에 자동 장착 (캐릭터당 3칸)</div>';
  var tiers = ['common', 'uncommon', 'rare', 'epic', 'legend'];
  for (var ti = 0; ti < tiers.length; ti++) {
    var tr = tiers[ti], tm = V5631_TIER[tr];
    var list = V5631_SKILLS.filter(function (s) { return s.tier === tr; });
    html += '<div class="v5631-bag-sec" style="color:' + tm.color + '">' + tm.name + ' 스킬북 <span style="opacity:.75;font-weight:800">' + list.length + '</span><i></i><small>보유 · 학습</small></div>';
    for (var i = 0; i < list.length; i++) {
      var sk = list[i];
      var cnt = v5631BookCount(sk.bookId);
      var learned = v5631IsLearned(c, sk);
      var usable = v5631CanUseClass(c, sk);
      var btn;
      if (learned) btn = '<button class="v5631-bbtn learned" type="button" disabled>습득 완료</button>';
      else if (usable && cnt > 0) btn = '<button class="v5631-bbtn" type="button" data-v5631-learn="' + sk.id + '" data-v5631-book="' + sk.bookId + '">배우기</button>';
      else if (!usable) btn = '<button class="v5631-bbtn" type="button" disabled>' + escHtml(sk.jobText) + ' 전용</button>';
      else btn = '<button class="v5631-bbtn" type="button" disabled>스킬북 없음</button>';
      html += '<div class="v5631-brow' + (learned ? ' learned' : '') + '" style="--vc:' + tm.color + '">' +
        '<img class="bic" src="' + sk.icon + '" alt="" draggable="false">' +
        '<div class="v5631-btx"><div class="v5631-bnm">' + escHtml(sk.name) + ' 스킬북 <span class="enh">×' + cnt + '</span><small>' + tm.name + ' · ' + escHtml(sk.jobText) + '</small></div>' +
        '<div class="v5631-bsub">' + escHtml(sk.desc) + '</div></div>' + btn + '</div>';
    }
  }
  /* v90 합성 재료 스킬북(기존 29종) — 보유분만 간단히 */
  try {
    var legacy = [];
    var all = (CS && CS.synth && CS.synth.books()) ? CS.synth.books() : [];
    for (var ai = 0; ai < all.length; ai++) { var b = all[ai]; if (!b || V5631_BOOK_SKILL[b.id]) continue; var bc = v5631BookCount(b.id); if (bc > 0) legacy.push({ name: b.name, grade: b.grade, count: bc }); }
    if (legacy.length) {
      html += '<div class="v5631-bag-sec" style="color:#cfd6e2">합성 재료 스킬북 (v90) <span style="opacity:.75;font-weight:800">' + legacy.length + '</span><i></i><small>보유</small></div>';
      for (var li = 0; li < legacy.length; li++) {
        var lb = legacy[li], ltm = V5631_TIER[['common', 'uncommon', 'rare', 'epic', 'legend'][lb.grade] || 'common'];
        html += '<div class="v5631-brow"><div class="v5631-btx"><div class="v5631-bnm">' + escHtml(lb.name) + ' <span class="enh">×' + lb.count + '</span><small>' + ltm.name + '</small></div></div></div>';
      }
    }
  } catch (eL) {}
  sheetBody.innerHTML = html;
  sheetFoot.innerHTML = '<span class="hud-sub">📖 공용 스킬북 1권씩 지급 완료 · [배우기] = 1권 소모 · 영구 습득 → 4칸 스킬 슬롯 자동 장착</span><button class="btn primary" type="button" data-act="close">닫기</button>';
}
var _v5631OrigRenderBagSheet = renderBagSheet;
renderBagSheet = function () {
  var sub = state.bagTab || 'bag';
  if (sub === 'books') { try { return v5631RenderBooksTab(); } catch (e) { return _v5631OrigRenderBagSheet.apply(this, arguments); } }
  var r = _v5631OrigRenderBagSheet.apply(this, arguments);
  try {
    if (sheetTabs && !sheetTabs.querySelector('[data-bagtab="books"]')) {
      sheetTabs.insertAdjacentHTML('beforeend', '<button class="tabbtn" type="button" data-bagtab="books">📖 스킬북</button>');
    }
  } catch (e2) {}
  return r;
};

/* ── 11) 클릭 처리 (도감 칩/행 · [배우기] — 가방 + D안 휠 공용) ── */
function v5631AfterLearn(u) {
  try { if (state.sheet === 'bag') renderSheet(); } catch (e) {}
  try { var gw = document.getElementById('gearWheel'); if (gw && !gw.hidden) renderGearWheel(); } catch (e2) {}
}
document.addEventListener('click', function (ev) {
  try {
    var tg = ev.target; if (!tg || !tg.closest) return;
    var chip = tg.closest('[data-v5631-tier]');
    if (chip) { V5631_UI.tier = chip.dataset.v5631Tier || 'mine'; try { renderGearWheel(); } catch (e) {} return; }
    var row = tg.closest('[data-v5631-skill]');
    if (row) { V5631_UI.sel = row.dataset.v5631Skill; try { renderGearWheel(); } catch (e2) {} return; }
    var btn = tg.closest('[data-v5631-learn]');
    if (btn) {
      var inWheel = !!btn.closest('#gearWheel');
      var c = null;
      if (inWheel) { try { c = wheelWearer(); } catch (e3) {} }
      else { try { c = compById(state.bagWearer || 'karina'); } catch (e4) {} }
      if (!c) return;
      var r = v5631Learn(c, btn.dataset.v5631Book);
      if (r && r.ok) {
        try { V5631_UI.sel = r.skillId || V5631_UI.sel; } catch (e5) {}
        v5631AfterLearn();
      }
      return;
    }
  } catch (e) {}
}, true);

/* ── 12) 검증 API — window.__JIU3D__.v5631 ── */
(function () {
  function attach() {
    try {
      var A = window.__JIU3D__; if (!A) return;
      var _my = {
        info: function () {
          var byTier = {}; V5631_ALL.forEach(function (s) { byTier[s.tier] = (byTier[s.tier] || 0) + 1; });
          var booksOwned = {}; V5631_SKILLS.forEach(function (s) { booksOwned[s.id] = { bookId: s.bookId, name: s.name + ' 스킬북', count: v5631BookCount(s.bookId), tier: s.tier }; });
          return {
            version: V5631.VERSION, iconVer: V5631.ICON_VER, catalog: V5631_ALL.length, byTier: byTier,
            consts: Object.assign({}, V5631),
            booksGranted: save ? (save.v5631BooksGranted || null) : null,
            booksOwned: booksOwned,
            flipbooks: v5631Flipbooks(),
            tier: V5631_UI.tier, sel: V5631_UI.sel,
            css: !!document.getElementById('v5631Css'),
          };
        },
        catalog: function (tier) { return V5631_ALL.filter(function (s) { return !tier || s.tier === tier; }).map(function (s) { return { id: s.id, name: s.name, tier: s.tier, tierName: V5631_TIER[s.tier].name, jobText: s.jobText, icon: s.icon, mp: s.mp, cdSec: s.cdSec, desc: s.desc, bookId: s.bookId || null, passive: !!s.passive, owner: s.owner || null }; }); },
        learnedOf: function (cid) { var c = compById(cid || (state.bagWearer || 'karina')); if (!c) return null; return { cid: c.id, key: c.key, name: c.name, cls: v5631ClassOf(c), learned: V5631_SKILLS.filter(function (s) { return v5631IsLearned(c, s); }).map(function (s) { return s.id; }) }; },
        learn: function (cid, bookId) { var c = compById(cid); if (!c) return { error: 'no_comp' }; var r = v5631Learn(c, bookId); v5631AfterLearn(); return r; },
        learnSkill: function (cid, skillId) { var sk = V5631_BY_ID[skillId]; if (!sk) return { error: 'no_skill' }; return _my.learn(cid, sk.bookId); },
        bookCount: function (bookId) { return v5631BookCount(bookId); },
        grantAll: function () { return v5631GrantAllBooks(); },
        bagBooks: function () { return V5631_SKILLS.map(function (s) { return { id: s.id, name: s.name, tier: s.tier, bookId: s.bookId, count: v5631BookCount(s.bookId) }; }); },
        codexState: function () { return { tier: V5631_UI.tier, sel: V5631_UI.sel, rows: document.querySelectorAll('#v5631Codex .v5631-row').length, chips: document.querySelectorAll('#v5631Codex .v5631-chip').length, open: !!document.getElementById('v5631Codex') }; },
        setTier: function (t) { V5631_UI.tier = t || 'mine'; try { renderGearWheel(); } catch (e) {} return V5631_UI.tier; },
        selectSkill: function (id) { V5631_UI.sel = id || null; try { renderGearWheel(); } catch (e) {} return V5631_UI.sel; },
        shadowMemory: function () { return v5631ShadowMemory(); },
        setShadowMem: function (rec) { try { save.v5631ShadowMem = rec; saveNow(); return true; } catch (e) { return false; } },
        clearShadowMem: function () { try { delete save.v5631ShadowMem; saveNow(); return true; } catch (e) { return false; } },
        shadowScale: function (cl, ml) { return v5631ShadowScale(cl, ml); },
        lastShadow: function () { return state.lastV5631ShadowSummon || null; },
        shadowUnits: function () { return (state.v5631ShadowUnits || []).map(function (u) { return { id: u.id, kind: u.kind, alive: u.alive, hp: Math.round(u.hp), hpMax: Math.round(u.hpMax), atk: u.atk, x: +u.x.toFixed(3), z: +u.z.toFixed(3), expT: +(u.expT || 0).toFixed(2), hits: u.hits || 0, moving: !!u.moving, attackT: +(u.attackT || -1).toFixed(2), target: u.target ? (u.target.variant || u.target.kind) : null }; }); },
        clearShadowUnits: function () { (state.v5631ShadowUnits || []).slice().forEach(function (u) { v5631RemoveShadowUnit(u, false); }); return true; },
        lastCast: function () { return state.lastV5631Cast || null; },
        stepShadow: function (dt, n) { for (var i = 0; i < (n || 1); i++) { try { v5631UpdateShadowUnits(Number(dt) || 0.05, (typeof state.clockT === 'number' ? state.clockT : performance.now() / 1000)); } catch (e) {} } return _my.shadowUnits(); },
        /* 직접 시전 테스트: cid 캐릭터의 4칸/학습 스킬을 대상에게 발동 (dealAllyHit 경로) */
        castNow: function (cid, skillId) { try { var c = compById(cid); if (!c) return { error: 'no_comp' }; var u = partyUnits.find(function (x) { return x && x.comp && x.comp.id === c.id; }) || karinaUnit; if (!u) return { error: 'no_unit' }; var e = (A.v5628 && A.v5628.nearestEnemyTo) ? A.v5628.nearestEnemyTo(u) : nearestEnemy(u, 6); if (!e) return { error: 'no_enemy' }; var hs = v5631SkillDef(skillId) || HERO_ACTIVE_SKILLS[skillId]; if (!hs) return { error: 'no_skilldef' }; if (!u.heroCd) u.heroCd = {}; u.heroCd[skillId] = hs.cdMs / 1000; u.mp = Math.max(0, u.mp - (hs.mp || 0)); var pc = u.castSkill, ph = u.castHeroSkill, ps = u.skillName; u.castSkill = true; u.castHeroSkill = skillId; u.skillName = hs.name; try { dealAllyHit(u, e, true); } finally { u.castSkill = pc; u.castHeroSkill = ph; u.skillName = ps; } return { ok: true, skillId: skillId, target: { id: e.id, kind: e.variant || e.kind, hp: Math.round(e.hp), hpMax: Math.round(e.hpMax), stunT: +(e.stunT || 0).toFixed(2) }, lastCast: state.lastV5631Cast || null, lastShadow: state.lastV5631ShadowSummon || null }; } catch (err) { return { error: String(err && err.message || err) }; } },
        slots: function (cid) { var c = compById(cid || 'karina'); if (!c) return null; var u = partyUnits.find(function (x) { return x && x.comp && x.comp.id === c.id; }) || { comp: c, skillCd: 0, heroCd: {} }; return heroSkillSlots(c, u).map(function (s) { return { id: s.id, name: s.name, kind: s.kind, icon: s.icon || null, mp: s.mp, cd: s.cd, cdMax: s.cdMax, tip: s.tip }; }); },
        defs: function (cid) { var c = compById(cid || 'karina'); if (!c) return null; return (skillDefsOf(c) || []).map(function (d) { return { id: d.id, name: d.name, mp: d.mp }; }); },
        /* v5.6.31 P0: ① 고블린 동굴 입구 → boss_island 포탈 · walk 마스크 실측 헬퍼 */
        portal: function () { try { var z = zoneAtWorld(portalPos ? portalPos.x : 0, portalPos ? portalPos.z : 0); return { map: state.map, zone: z ? { id: z.id, name: z.name, lvMin: z.lvMin, lvMax: z.lvMax } : null, pos: portalPos ? { x: +portalPos.x.toFixed(3), z: +portalPos.z.toFixed(3), u: PORTAL.u, v: PORTAL.v, r: PORTAL.r } : null, portalCd: state.portalCd || 0 }; } catch (e) { return { error: String(e && e.message || e) }; } },
        worldToMask: function (x, z) { try { var u = worldToBgU(x), v = bgVFromZ(z); return { x: x, z: z, u: +u.toFixed(5), v: v == null ? null : +v.toFixed(5), px: Math.floor(u * MASK_W), py: v == null ? null : Math.floor(v * MASK_H), val: islandMaskValueAt(x, z), blocked: islandMaskBlocked(x, z, 0.13) }; } catch (e) { return { error: String(e && e.message || e) }; } },
        maskAtUV: function (u, v) { try { return islandMaskValueAtUV(u, v); } catch (e) { return -1; } },
        bgInfo: function () { try { var b = state.island.bg || {}; return { kx: b.kx, kz: b.kz, bx: b.bx, by: b.by, bgW: b.bgW, bgH: b.bgH, anchorV: b.anchorV, rows: b.rows, maskW: MASK_W, maskH: MASK_H, mapKey: maskMapKey, xMin: state.island.xMin, xMax: state.island.xMax, zMin: state.island.zMin, zMax: state.island.zMax, xCamMin: state.island.xCamMin, xCamMax: state.island.xCamMax, camZTop: state.island.camZTop, camZBot: state.island.camZBot }; } catch (e) { return { error: String(e && e.message || e) }; } },
        maskDump: function (cx, cy, half, step) { try { var out = { cx: cx, cy: cy, half: half, step: step, w: MASK_W, h: MASK_H, rows: [] }; var rows = ISLAND_MASK_ROWS; if (!rows) return { error: 'mask_not_loaded' }; for (var y = cy - half; y <= cy + half; y += step) { var s = ''; for (var x = cx - half; x <= cx + half; x += step) { if (y < 0 || y >= MASK_H || x < 0 || x >= MASK_W) { s += '.'; continue; } var cc = rows[y].charCodeAt(x); s += (cc === 48 ? '#' : (cc === 49 ? ' ' : '+')); } out.rows.push(s); } return out; } catch (e) { return { error: String(e && e.message || e) }; } },
        walkBlockedAt: function (x, z) { try { return islandMaskBlocked(x, z, 0.13); } catch (e) { return null; } },
        warp: function (x, z) { try { if (typeof A.v5630.warp === 'function') { A.v5630.warp(x, z); return true; } } catch (e) {} return false; },
        bossBarInfo: function () { return Object.assign({ state: state.v5631BossBar || null, pins: state.v5631BossPins || [] }, (function () { try { return { bosses: enemies.filter(function (e) { return e && !e.dying && e.enemyDef && e.enemyDef.boss; }).map(function (e) { return { name: e.enemyDef.name, kind: e.variant || e.kind, x: +e.x.toFixed(2), z: +e.z.toFixed(2), lv: e.enemyLvl, hp: Math.round(e.hp), hpMax: Math.round(e.hpMax) }; }) }; } catch (e) { return {}; } })()); },
        warpUV: function (u, v) { try { var b = state.island.bg || {}; if (!b.kx || !b.kz) return { error: 'nobg' }; var x = clampPosAt ? clampPosAt(b.xCamMin + (u * b.bgW - window.innerWidth / 2) / b.kx, 0.96 + (v - b.anchorV) * b.bgH / b.kz) : null; var xx = b.xCamMin + (u * b.bgW - window.innerWidth / 2) / b.kx; var zz = 0.96 + (v - b.anchorV) * b.bgH / b.kz; xx = Math.max(state.island.xMin, Math.min(state.island.xMax, xx)); if (typeof A.v5630.warp === 'function') A.v5630.warp(xx, zz); return { x: +xx.toFixed(3), z: +zz.toFixed(3) }; } catch (e) { return { error: String(e && e.message || e) }; } },
        autoMoveBossRoom: function () { try { return autoMoveToZone('boss_island', '보스룸'); } catch (e) { return { error: String(e && e.message || e) }; } },
        canLearn: function (cid, skillId) { var c = compById(cid); var sk = V5631_BY_ID[skillId]; if (!c || !sk) return null; return { cid: c.id, key: c.key, cls: v5631ClassOf(c), skillId: skillId, can: v5631CanUseClass(c, sk), jobText: sk.jobText }; },
      };
      A.v5631 = _my;
      state.v5631Ready = true;
    } catch (e) { try { window.__errors && window.__errors.push('v5631api:' + (e && e.message)); } catch (e2) {} }
  }
  try { v5631InjectCss(); } catch (e0) {}
  setTimeout(attach, 0);
})();
