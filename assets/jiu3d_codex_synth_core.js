/* ============================================================================
   《JIU ONLINE》 3D (jiu3d_v5_save) — v90 «도감 · 합성 · 일일 퀘스트» 코어 모듈
   jiu3d_codex_synth_core.js  ·  VERSION 1.0.0-v90  ·  의존성 0 (브라우저 / quickjs)

   구 2D 《지우 온라인》(v90 · work/aden-idle-rpg/parts) 의 세 시스템을 그대로
   추출한 순수 로직 모듈이다.

     1) 몬스터 도감 (codex) — v90 03_data.html MONSTERS 73종 · ZONES 11곳(04zi_v90 신규 3지역 포함)
        · 지역별 도감 목록/집계(종 수 · 보스 수 · 발견 수 · 격파 수) · 처치 카운트(도감작)
        · 3D 공식 명칭 개명표(RENAME_3D · BIBLE 2026-12-28)로 표시 이름 변환
        · 성향(pers/trait) 데이터와 성향 도감(전체 목록)은 넣지 않는다 (v87 #36816 인게임 비공개 원칙)
     2) 합성 (synth) — v90 05_engine.html 합성 시스템
        · 아바타 합성: 같은 등급 4장 -> 상위 등급 1장 · 실패 시 같은 등급 1장 반환
        · 스킬북 합성: 같은 등급 3권 -> 상위 등급 1권 · 실패 시 같은 등급 1권 반환
        · 확률 일반->매직 45% · 매직->희귀 30% · 희귀->영웅 18% · 영웅->전설 10% · 전설->히든 5%
        · 천장 전 등급 10회 통일(v49) · 합성 대기함 80칸 · 일괄 합성 최대 10회(v49)
     3) 일일 퀘스트 (quest) — data_20261227_daily_quest_engine + BIBLE 2026-12-27 잠금 규칙
        · 매일 00:00 KST 후보 5장(날짜 시드 고정) · 하루 3회 하사 · 몰아주기 제한 0
        · 등급 확률 일반 45% · 매직 35% · 희귀 15% · 영웅 4% · 전설 0.95% · 히든 0.05%
        · 부여 시점부터 개별 타이머 2 / 4 / 8 / 12 / 24 / 24시간
        · 완료 보상 상자: 루멘 1.0x · 아이템 0.6x 반영 완료값 · 자기 등급 상한 · 스킬북 -1등급 · 대박 x3
        · 소환권은 일반/고급/희귀 3종까지만 · 봉인·불가 미션 자동 제외

   저장 방식
     · 키 = STORAGE_KEY = 'jiu3d_v5_codex_synth' (별도 키 1개 · jiu3d_v5_save 무수정).
     · 호스트가 configure({ storage: <저장소 객체> }) 로 브라우저 저장소를 주입한다.
       (모듈 소스에 브라우저 전역 문자열 0 — quickjs 정적 검사 통과. 주입 없으면 메모리 저장.)
     · 초기화: Jiu3dCodexSynth.configure({ storage: ... }); Jiu3dCodexSynth.load();
     · 변경 시 자동 저장(autoSave:true) · load() 는 모든 값을 sanitize -> 잘못된 값은 기본값 복구.

   표기 규칙
     · [v90 원본] : parts/*.html · daily_quest_engine.js 에서 그대로 옮긴 상수·공식·문구
     · [3D 명칭]  : BIBLE 2026-12-28 확정 개명(태초의 섬 · 잿빛 지하묘지 · 루멘 등)을 적용한 표시 문자열
     · [3D 보강]  : 3D 이식용으로 추가한 함수·상수
     · [제안값]   : 도감 처치 단계(CODEX_MILESTONES)처럼 이식용으로 제안하는 수치
   ============================================================================ */
var Jiu3dCodexSynth = (function () {
  'use strict';

  var VERSION = '1.0.0-v90';
  var SCHEMA = 'jiu3d_v5_codex_synth';
  var STORAGE_KEY = 'jiu3d_v5_codex_synth';

  /* ─────────────────────────────────────────────────────────────────────────
     0. 설정 (호스트가 configure 로 주입 · 전부 선택)
     ───────────────────────────────────────────────────────────────────────── */
  var CONFIG = {
    now: null,        /* function(){ return ms } (없으면 Date.now) */
    storage: null,    /* { getItem(k), setItem(k,v), removeItem(k) } (없으면 메모리) */
    rng: null,        /* function(){ return 0..1 } (없으면 Math.random) */
    books: null,      /* 스킬북 목록 재정의 [{id,name,skill,grade}] (없으면 v90 BOOKS 29종) */
    hooks: {},        /* makeAvatar / autoAssignAvatar / onReward / onSynth / onToast */
    autoSave: true
  };
  var MEM_STORE = {};
  var S = null;

  function configure(cfg) {
    cfg = cfg || {};
    if (cfg.now !== undefined) CONFIG.now = (typeof cfg.now === 'function') ? cfg.now : null;
    if (cfg.storage !== undefined) CONFIG.storage = cfg.storage;
    if (cfg.rng !== undefined) CONFIG.rng = (typeof cfg.rng === 'function') ? cfg.rng : null;
    if (cfg.autoSave !== undefined) CONFIG.autoSave = !!cfg.autoSave;
    if (cfg.books !== undefined) CONFIG.books = (Array.isArray(cfg.books) && cfg.books.length) ? cfg.books : null;
    if (cfg.hooks) { Object.keys(cfg.hooks).forEach(function (k) { CONFIG.hooks[k] = cfg.hooks[k]; }); }
    return CONFIG;
  }
  function resetConfig() {
    CONFIG.now = null; CONFIG.storage = null; CONFIG.rng = null; CONFIG.hooks = {}; CONFIG.autoSave = true; CONFIG.books = null;
    MEM_STORE = {}; S = null;
    UI = { tab: 'avatar', avGrade: 'common', bkGrade: 0, selAv: [], selBk: [], result: null, batch: null };
  }
  function nowOf(opt) { return (opt && typeof opt === 'number' && isFinite(opt)) ? opt : (CONFIG.now ? CONFIG.now() : Date.now()); }
  function hook(name) { var h = CONFIG.hooks && CONFIG.hooks[name]; return (typeof h === 'function') ? h : null; }
  function clone(o) { return o == null ? o : JSON.parse(JSON.stringify(o)); }
  function num0(v, def) { var n = Number(v); return (isFinite(n)) ? n : (def == null ? 0 : def); }
  function str(v, max) { var s = (v == null ? '' : String(v)); return max ? s.slice(0, max) : s; }
  function rand01() {
    var r = CONFIG.rng ? Number(CONFIG.rng()) : Math.random();
    if (!(r >= 0)) return 0;
    if (r >= 1) return 0.999999999;
    return r;
  }

  function storageGet(k) {
    if (CONFIG.storage && typeof CONFIG.storage.getItem === 'function') { try { return CONFIG.storage.getItem(k); } catch (e) { return null; } }
    return Object.prototype.hasOwnProperty.call(MEM_STORE, k) ? MEM_STORE[k] : null;
  }
  function storageSet(k, v) {
    if (CONFIG.storage && typeof CONFIG.storage.setItem === 'function') { try { CONFIG.storage.setItem(k, v); return true; } catch (e) { return false; } }
    MEM_STORE[k] = v; return true;
  }
  function storageRemove(k) {
    if (CONFIG.storage && typeof CONFIG.storage.removeItem === 'function') { try { CONFIG.storage.removeItem(k); return true; } catch (e) { return false; } }
    delete MEM_STORE[k]; return true;
  }

  /* ─────────────────────────────────────────────────────────────────────────
     1. 등급 공통 상수 [v90 원본] — BIBLE 등급 색 확정(일반~히든)
     ───────────────────────────────────────────────────────────────────────── */
  var GRADE_KEYS = ['common', 'uncommon', 'rare', 'epic', 'legend', 'hidden'];
  var RARITIES = {
    common:   { key: 'common',   name: '일반', rank: 0, color: '#cfd6e2' },
    uncommon: { key: 'uncommon', name: '매직', rank: 1, color: '#5fe08a' },
    rare:     { key: 'rare',     name: '희귀', rank: 2, color: '#4aa2ff' },
    epic:     { key: 'epic',     name: '영웅', rank: 3, color: '#ff4d57' },
    legend:   { key: 'legend',   name: '전설', rank: 4, color: '#c07cff' },
    hidden:   { key: 'hidden',   name: '히든', rank: 5, color: '#ffd25a' }
  };
  /* 스킬북 등급 0~4 [v90 원본] TIER_NAMES · TIER_COLORS */
  var TIER_NAMES = ['일반', '매직', '희귀', '영웅', '전설'];
  var TIER_COLORS = ['#cfd6e2', '#5fe08a', '#4aa2ff', '#ff4d57', '#c07cff'];

  /* ─────────────────────────────────────────────────────────────────────────
     2. v90 원본 데이터 — 03_data.html MONSTERS · ZONES · BOOKS + 04zi_v90.html 신규 3지역·12종
        (work/aden-idle-rpg/parts 에서 기계 추출 · 수치는 원문 그대로)
     ───────────────────────────────────────────────────────────────────────── */
  /* [v90 원본] parts/03_data.html MONSTERS + 04zi_v90.html 신규 12종 (73종) */
  var V90_MONSTERS = {
    "slime": {"id": "slime", "name": "슬라임", "kind": "slime", "hp": 60, "atk": 5, "exp": 6, "aden": 3, "spd": 60, "atkMs": 1450, "r": 12, "desc": "초원을 굴러다니는 끈적한 젤리 괴물.", "col": "#5fd06a", "col2": "#1f6b3a"},
    "goblin": {"id": "goblin", "name": "고블린", "kind": "goblin", "hp": 68, "atk": 6, "exp": 8, "aden": 4, "spd": 92, "atkMs": 1150, "r": 14, "desc": "목검을 든 교활한 소형 야수인간.", "col": "#7da94b", "col2": "#3c5a22"},
    "kobalt": {"id": "kobalt", "name": "코볼트", "kind": "kobalt", "hp": 77, "atk": 7, "exp": 10, "aden": 5, "spd": 96, "atkMs": 1150, "r": 14, "desc": "비늘 꼬리를 가진 겁 많은 파충류 족속.", "col": "#c9a24b", "col2": "#6b4a1a"},
    "knoll": {"id": "knoll", "name": "놀", "kind": "knoll", "hp": 117, "atk": 11, "exp": 25, "aden": 9, "spd": 96, "atkMs": 1100, "r": 15, "desc": "하이에나 머리의 흉포한 들개 인간.", "col": "#8b6b4a", "col2": "#463020"},
    "orc": {"id": "orc", "name": "오크", "kind": "orc", "hp": 95, "atk": 9, "exp": 16, "aden": 7, "spd": 94, "atkMs": 1450, "r": 16, "desc": "들판을 떠도는 호전적인 오크 병사.", "col": "#6fa34a", "col2": "#344f20"},
    "wolf": {"id": "wolf", "name": "들늑대", "kind": "wolf", "hp": 131, "atk": 12, "exp": 31, "aden": 10, "spd": 122, "atkMs": 1050, "r": 15, "desc": "무리 지어 사냥하는 회색 늑대.", "col": "#6e5c4b", "col2": "#2d231a"},
    "orc_chief": {"id": "orc_chief", "name": "오크 족장 카르툰", "kind": "orc", "hp": 6000, "atk": 28, "exp": 260, "aden": 130, "spd": 92, "atkMs": 1800, "r": 24, "boss": true, "desc": "말하는 섬 오크 무리의 거대한 족장. 붉은 전장판을 내리찍는다.", "col": "#4f8a3a", "col2": "#1f3514"},
    "skeleton": {"id": "skeleton", "name": "스켈레톤", "kind": "skeleton", "hp": 460, "atk": 12, "exp": 110, "aden": 14, "spd": 100, "atkMs": 1350, "r": 15, "desc": "무너진 던전을 지키는 뼈 병사.", "col": "#e6ddc4", "col2": "#7a6a4a"},
    "skeleton_soldier": {"id": "skeleton_soldier", "name": "스켈레톤 병사", "kind": "skeleton", "hp": 550, "atk": 15, "exp": 200, "aden": 17, "spd": 104, "atkMs": 1350, "r": 16, "desc": "낡은 투구와 검을 걸친 스켈레톤 정예.", "col": "#cfd6e2", "col2": "#4a4a5c"},
    "zombie": {"id": "zombie", "name": "좀비", "kind": "zombie", "hp": 430, "atk": 11, "exp": 90, "aden": 13, "spd": 74, "atkMs": 1650, "r": 16, "desc": "느리지만 끈질기게 다가오는 시체 괴물.", "col": "#6f8f6a", "col2": "#3a4a36"},
    "ghoul": {"id": "ghoul", "name": "구울", "kind": "zombie", "hp": 580, "atk": 16, "exp": 240, "aden": 18, "spd": 108, "atkMs": 1150, "r": 15, "desc": "시체를 먹고 달려드는 굶주린 식인귀.", "col": "#8a7a9a", "col2": "#3a2a46"},
    "giant_ant": {"id": "giant_ant", "name": "거대 개미", "kind": "ant", "hp": 490, "atk": 13, "exp": 135, "aden": 15, "spd": 110, "atkMs": 1150, "r": 15, "desc": "동굴 깊은 곳의 거대한 병정 개미.", "col": "#9a5a2a", "col2": "#4a2410"},
    "ant_soldier": {"id": "ant_soldier", "name": "거대 개미 병사", "kind": "ant", "hp": 730, "atk": 20, "exp": 460, "aden": 22, "spd": 114, "atkMs": 1100, "r": 17, "desc": "날카로운 턱을 가진 거대 개미 돌격병.", "col": "#b8462a", "col2": "#5a1a0e"},
    "giant_spider": {"id": "giant_spider", "name": "거대 거미", "kind": "spider", "hp": 520, "atk": 14, "exp": 165, "aden": 16, "spd": 110, "atkMs": 1150, "r": 16, "desc": "끈적한 거미줄 사이를 기어 다니는 맹독 거미.", "col": "#4a3a5c", "col2": "#1e1628"},
    "orc_warrior": {"id": "orc_warrior", "name": "오크 전사", "kind": "orc", "hp": 150, "atk": 13, "exp": 40, "aden": 12, "spd": 96, "atkMs": 1400, "r": 18, "desc": "전투 도끼를 휘두르는 오크 정예 전사. 말하는 섬에서는 드물게 나타난다.", "col": "#5c8f3a", "col2": "#263a16"},
    "skeleton_lord": {"id": "skeleton_lord", "name": "해골 군주 모르가스", "kind": "skeleton", "hp": 14000, "atk": 46, "exp": 2200, "aden": 310, "spd": 94, "atkMs": 1900, "r": 26, "boss": true, "desc": "글루디오 던전의 지배자. 푸른 영혼 불꽃이 타오른다.", "col": "#d8ccff", "col2": "#3a2a5a"},
    "lycanthrope": {"id": "lycanthrope", "name": "라이칸스로프", "kind": "lycan", "hp": 600, "atk": 17, "exp": 380, "aden": 33, "spd": 128, "atkMs": 1050, "r": 18, "desc": "저주에 걸린 반인반수의 추격자.", "col": "#6e5c4b", "col2": "#2c231a"},
    "werewolf": {"id": "werewolf", "name": "늑대인간", "kind": "werewolf", "hp": 645, "atk": 18, "exp": 430, "aden": 35, "spd": 124, "atkMs": 1100, "r": 19, "desc": "달빛 아래 흉폭해진 늑대인간 전사.", "col": "#56493e", "col2": "#1d1813"},
    "darkelf": {"id": "darkelf", "name": "다크엘프", "kind": "darkelf", "hp": 735, "atk": 20, "exp": 530, "aden": 39, "spd": 112, "atkMs": 1350, "r": 17, "desc": "그림자처럼 파고들어 쌍단검으로 덮치는 지하 세계의 엘프.", "col": "#3b3352", "col2": "#b28aff"},
    "darkelf_archer": {"id": "darkelf_archer", "name": "다크엘프 궁수", "kind": "darkelf", "hp": 690, "atk": 19, "exp": 480, "aden": 37, "spd": 108, "atkMs": 1300, "r": 17, "range": "ranged", "desc": "저주받은 활로 원거리에서 노려온다.", "col": "#2c2742", "col2": "#ff7a9a"},
    "bugbear": {"id": "bugbear", "name": "버그베어", "kind": "bugbear", "hp": 1070, "atk": 25, "exp": 880, "aden": 49, "spd": 88, "atkMs": 1450, "r": 20, "desc": "몽둥이를 든 거구의 곰-고블린 야수.", "col": "#8a6a3a", "col2": "#3d2a14"},
    "harpy": {"id": "harpy", "name": "하피", "kind": "harpy", "hp": 1000, "atk": 24, "exp": 800, "aden": 47, "spd": 134, "atkMs": 1050, "r": 16, "desc": "폐허 위를 날아다니며 발톱으로 덮치는 마녀.", "col": "#c77b9a", "col2": "#5a2a42"},
    "ogre": {"id": "ogre", "name": "오우거", "kind": "ogre", "hp": 1170, "atk": 27, "exp": 970, "aden": 52, "spd": 78, "atkMs": 1600, "r": 27, "desc": "커다란 철퇴를 끌고 다니는 식인 거인.", "col": "#8a9a6a", "col2": "#3e4a2a"},
    "king_bugbear": {"id": "king_bugbear", "name": "킹 버그베어", "kind": "bugbear", "hp": 20000, "atk": 58, "exp": 5200, "aden": 775, "spd": 96, "atkMs": 1950, "r": 28, "boss": true, "desc": "버그베어 무리의 왕. 대지에 균열을 일으킨다.", "col": "#a85a2a", "col2": "#4a1a0a"},
    "lizardman": {"id": "lizardman", "name": "리자드맨", "kind": "lizard", "hp": 1130, "atk": 25, "exp": 900, "aden": 95, "spd": 100, "atkMs": 1350, "r": 18, "desc": "비늘 갑옷을 두른 용의 계곡 파충류 전사.", "col": "#5ea36e", "col2": "#23523a"},
    "lizardman_warrior": {"id": "lizardman_warrior", "name": "리자드맨 전사", "kind": "lizard", "hp": 1200, "atk": 26, "exp": 1000, "aden": 100, "spd": 102, "atkMs": 1350, "r": 19, "desc": "창을 든 리자드맨 돌격대.", "col": "#4f8f60", "col2": "#7a3a2a"},
    "lizardman_lord": {"id": "lizardman_lord", "name": "리자드맨 로드", "kind": "lizard", "hp": 1320, "atk": 27, "exp": 1120, "aden": 106, "spd": 100, "atkMs": 1350, "r": 21, "desc": "황금 장식을 두른 파충류 부족장.", "col": "#3f7a52", "col2": "#c89b3c"},
    "drake": {"id": "drake", "name": "드레이크", "kind": "drake", "hp": 1770, "atk": 33, "exp": 1950, "aden": 140, "spd": 120, "atkMs": 1200, "r": 31, "desc": "불길을 뿜는 비룡. 날카로운 발톱이 위험하다.", "col": "#c64c36", "col2": "#6c1e1a"},
    "fire_drake": {"id": "fire_drake", "name": "화염 드레이크", "kind": "drake", "hp": 1950, "atk": 36, "exp": 2200, "aden": 152, "spd": 124, "atkMs": 1250, "r": 33, "range": "ranged", "desc": "용암 같은 숨결을 내뿜는 붉은 비룡.", "col": "#ff7a2a", "col2": "#8a1e0e"},
    "scorpion": {"id": "scorpion", "name": "전갈", "kind": "scorpion", "hp": 1040, "atk": 24, "exp": 800, "aden": 90, "spd": 116, "atkMs": 1150, "r": 17, "desc": "맹독 침을 노리는 거대 사막 전갈.", "col": "#6a8a3a", "col2": "#2a3a14"},
    "imp": {"id": "imp", "name": "임프", "kind": "imp", "hp": 950, "atk": 23, "exp": 700, "aden": 85, "spd": 128, "atkMs": 1050, "r": 15, "range": "ranged", "desc": "작은 날개로 날아다니며 불덩이를 던지는 악마.", "col": "#c84a3a", "col2": "#4a1210"},
    "antaras": {"id": "antaras", "name": "고대 드레이크 안타라스", "kind": "drake", "hp": 22200, "atk": 180, "exp": 5200, "aden": 2600, "spd": 102, "atkMs": 1600, "r": 32, "range": "ranged", "boss": true, "lv": 93, "ac": -99, "mr": 99, "desc": "용의 계곡을 지배하는 고대 드레이크. 거대한 화염 숨결과 장판이 모든 것을 태운다.", "col": "#a8321e", "col2": "#3a0e0a", "autoGuard": true},
    "succubus": {"id": "succubus", "name": "서큐버스", "kind": "succubus", "hp": 2250, "atk": 26, "exp": 3300, "aden": 310, "spd": 126, "atkMs": 1100, "r": 18, "desc": "매혹의 아우라로 다가와 발톱으로 영혼을 빨아들이는 악마.", "col": "#c85a8a", "col2": "#4a1a32"},
    "black_knight": {"id": "black_knight", "name": "블랙 나이트", "kind": "knight", "hp": 2450, "atk": 27, "exp": 3600, "aden": 335, "spd": 100, "atkMs": 1400, "r": 21, "desc": "검은 판금을 두른 타락한 기사.", "col": "#3a3a4c", "col2": "#b28aff"},
    "ice_demon": {"id": "ice_demon", "name": "아이스 데몬", "kind": "ice", "hp": 2650, "atk": 28, "exp": 3900, "aden": 360, "spd": 100, "atkMs": 1400, "r": 20, "range": "ranged", "desc": "얼음 창을 날리는 북방의 상급 악마.", "col": "#7fd0ff", "col2": "#1e3a6a"},
    "wraith": {"id": "wraith", "name": "망령", "kind": "wraith", "hp": 2050, "atk": 25, "exp": 3000, "aden": 285, "spd": 118, "atkMs": 1150, "r": 17, "desc": "탑의 원한이 깃들어 차가운 손길로 목을 조르는 반투명 망령.", "col": "#9a8acc", "col2": "#241a3a"},
    "stone_golem": {"id": "stone_golem", "name": "스톤 골렘", "kind": "golem", "hp": 2850, "atk": 29, "exp": 4200, "aden": 390, "spd": 68, "atkMs": 1650, "r": 24, "desc": "고대 룬이 새겨진 거대 석상.", "col": "#8a8a94", "col2": "#3a3a44"},
    "troll": {"id": "troll", "name": "트롤", "kind": "troll", "hp": 3100, "atk": 31, "exp": 4600, "aden": 420, "spd": 80, "atkMs": 1600, "r": 22, "desc": "상처가 금세 아무는 재생력 높은 거인.", "col": "#6a9a7a", "col2": "#2a4a3a"},
    "death_knight": {"id": "death_knight", "name": "데스나이트", "kind": "deathknight", "hp": 3400, "atk": 33, "exp": 5000, "aden": 460, "spd": 104, "atkMs": 1400, "r": 22, "desc": "망령의 검을 휘두르는 죽음의 기사.", "col": "#2f2f40", "col2": "#b28aff"},
    "kurts": {"id": "kurts", "name": "탑의 수호자 커츠", "kind": "knight", "hp": 54000, "atk": 70, "exp": 11000, "aden": 6250, "spd": 102, "atkMs": 1900, "r": 33, "boss": true, "desc": "오만의 탑 정상에 홀로 서 있는 도전자들의 벽. 거대한 검격과 장판을 쏟아낸다.", "col": "#4a2a2a", "col2": "#ffb24a"},
    "minotaur": {"id": "minotaur", "name": "미노타우르스", "kind": "minotaur", "hp": 4150, "atk": 36, "exp": 6600, "aden": 610, "spd": 98, "atkMs": 1500, "r": 29, "desc": "미로의 분노가 깃든 소머리 전사.", "col": "#8a5a3a", "col2": "#3a2010"},
    "death_knight_lord": {"id": "death_knight_lord", "name": "데스나이트 로드", "kind": "deathknight", "hp": 4950, "atk": 39, "exp": 8000, "aden": 720, "spd": 106, "atkMs": 1400, "r": 24, "desc": "죽음의 기사들을 이끄는 상급 데스나이트.", "col": "#24243a", "col2": "#8d6aff"},
    "hellhound": {"id": "hellhound", "name": "헬하운드", "kind": "wolf", "hp": 3550, "atk": 34, "exp": 5600, "aden": 520, "spd": 140, "atkMs": 1000, "r": 19, "desc": "지옥의 불을 머금은 사냥개.", "col": "#5a1a1a", "col2": "#ff5a2a"},
    "dark_guardian": {"id": "dark_guardian", "name": "심연의 파수꾼", "kind": "demon", "hp": 4500, "atk": 37, "exp": 7200, "aden": 660, "spd": 94, "atkMs": 1500, "r": 24, "desc": "심연 제단을 지키는 어둠의 거신.", "col": "#3a2a5a", "col2": "#8dffb0"},
    "abyss_mage": {"id": "abyss_mage", "name": "심연 마도사", "kind": "magedemon", "hp": 3850, "atk": 35, "exp": 6100, "aden": 560, "spd": 100, "atkMs": 1350, "r": 19, "range": "ranged", "desc": "심연의 마력으로 영혼을 태우는 술사.", "col": "#4a2a6a", "col2": "#ff7a5a"},
    "bahomet": {"id": "bahomet", "name": "심연의 군주 바포메트", "kind": "demon", "hp": 57000, "atk": 88, "exp": 16000, "aden": 14000, "spd": 104, "atkMs": 2000, "r": 38, "range": "ranged", "boss": true, "desc": "심연의 제단에 봉인된 최종 보스. 모든 것을 삼키는 업화가 쏟아진다.", "col": "#5a1a1a", "col2": "#ffb24a"},
    "orc_scout": {"id": "orc_scout", "name": "오크 정찰병", "kind": "orc_scout", "hp": 86, "atk": 8, "exp": 13, "aden": 6, "spd": 102, "atkMs": 1200, "r": 14, "desc": "두건을 두르고 앞장서서 살피는 오크 정찰병.", "col": "#7cab52", "col2": "#35521f"},
    "orc_archer": {"id": "orc_archer", "name": "오크 궁수", "kind": "orc_archer", "hp": 105, "atk": 10, "exp": 20, "aden": 8, "spd": 96, "atkMs": 1300, "r": 15, "range": "ranged", "desc": "조잡한 단궁으로 원거리에서 노려쏘는 오크 궁수.", "col": "#6a9a45", "col2": "#2e471c"},
    "orc_spear": {"id": "orc_spear", "name": "오크 창병", "kind": "orc_spear", "hp": 650, "atk": 18, "exp": 335, "aden": 20, "spd": 98, "atkMs": 1350, "r": 17, "desc": "긴 창을 앞세워 찌르는 오크 창병.", "col": "#5c8f3a", "col2": "#263a16"},
    "orc_axe": {"id": "orc_axe", "name": "오크 도끼병", "kind": "orc_axe", "hp": 685, "atk": 19, "exp": 395, "aden": 21, "spd": 96, "atkMs": 1400, "r": 18, "desc": "양손 도끼를 휘두르는 오크 도끼병.", "col": "#5a8a36", "col2": "#243814"},
    "orc_mage": {"id": "orc_mage", "name": "오크 마법사", "kind": "orc_mage", "hp": 615, "atk": 17, "exp": 285, "aden": 19, "spd": 94, "atkMs": 1450, "r": 16, "range": "ranged", "desc": "뼈 지팡이에 영혼 불꽃을 담아 쏘는 오크 마법사.", "col": "#8760c4", "col2": "#3a2660"},
    "orc_shaman": {"id": "orc_shaman", "name": "오크 주술사", "kind": "orc_shaman", "hp": 930, "atk": 23, "exp": 720, "aden": 45, "spd": 98, "atkMs": 1350, "r": 17, "range": "ranged", "desc": "해골 부적을 흔들며 저주를 내리는 오크 주술사.", "col": "#a85a8a", "col2": "#4a2040"},
    "orc_atuba": {"id": "orc_atuba", "name": "아투바 오크", "kind": "orc_atuba", "hp": 865, "atk": 22, "exp": 650, "aden": 43, "spd": 102, "atkMs": 1250, "r": 18, "desc": "붉은 전투 도색을 바른 아투바 부족의 광전사.", "col": "#b84a32", "col2": "#4a1610"},
    "orc_duda": {"id": "orc_duda", "name": "두다-마라 오크", "kind": "orc_duda", "hp": 800, "atk": 21, "exp": 590, "aden": 41, "spd": 94, "atkMs": 1400, "r": 18, "desc": "청색 도색과 원형 방패로 버티는 두다-마라 부족 전사.", "col": "#4f7d8a", "col2": "#1e3540"},
    "orc_neruga": {"id": "orc_neruga", "name": "네루가 오크", "kind": "orc_neruga", "hp": 1470, "atk": 29, "exp": 1390, "aden": 118, "spd": 96, "atkMs": 1450, "r": 20, "desc": "무쇠 흉갑과 미늘창을 갖춘 네루가 부족의 중장 전사.", "col": "#55606e", "col2": "#1f2630"},
    "orc_gandi": {"id": "orc_gandi", "name": "간디 오크", "kind": "orc_gandi", "hp": 1380, "atk": 28, "exp": 1250, "aden": 112, "spd": 100, "atkMs": 1400, "r": 20, "desc": "황금 가면과 대검을 두른 간디 부족의 호위 전사.", "col": "#7a6a3a", "col2": "#33290f"},
    "orc_brute": {"id": "orc_brute", "name": "오크 투사", "kind": "orc_brute", "hp": 1560, "atk": 30, "exp": 1540, "aden": 124, "spd": 86, "atkMs": 1600, "r": 22, "desc": "거구의 어깨에 가시 철퇴를 멘 오크 투사. 한 방이 묵직하다.", "col": "#4f8a3a", "col2": "#1c3010"},
    "orc_captain": {"id": "orc_captain", "name": "오크 대장", "kind": "orc_captain", "hp": 1650, "atk": 31, "exp": 1700, "aden": 130, "spd": 98, "atkMs": 1400, "r": 21, "desc": "뿔 달린 투구와 붉은 망토를 두른 오크 부대 대장.", "col": "#a8402a", "col2": "#3a120a"},
    "orc_chieftain": {"id": "orc_chieftain", "name": "오크 족장 그룸", "kind": "orc_chief", "hp": 8000, "atk": 38, "exp": 520, "aden": 420, "spd": 94, "atkMs": 1800, "r": 27, "boss": true, "desc": "오크 부족 회랑을 다스리는 초중급 보스. 전투 도끼와 함성으로 달려든다.", "col": "#4f8a3a", "col2": "#1f3514"},
    "orc_warlord": {"id": "orc_warlord", "name": "오크 대패왕 크라그", "kind": "orc_warlord", "hp": 23000, "atk": 52, "exp": 5200, "aden": 2400, "spd": 100, "atkMs": 1950, "r": 33, "boss": true, "desc": "대패왕의 투기장을 지배하는 중상급 보스. 거대 대검을 쥐고 모든 것을 베어 넘긴다.", "col": "#7a2a1e", "col2": "#2a0e08"},
    "drake_lord": {"id": "drake_lord", "name": "화염의 군주 이그니스", "kind": "drake", "hp": 36000, "atk": 64, "exp": 4600, "aden": 1300, "spd": 100, "atkMs": 1850, "r": 30, "range": "ranged", "boss": true, "desc": "용의 계곡 깊은 화구를 지키는 드레이크의 군주. 불길이 몸을 감싸고 숨결을 뿜는다.", "col": "#d8582a", "col2": "#3a0e0a"},
    "amber_worker_ant": {"id": "amber_worker_ant", "name": "호박 일개미", "kind": "ant", "hp": 640, "atk": 17, "exp": 340, "aden": 30, "spd": 116, "atkMs": 1100, "r": 15, "desc": "호박빛 껍질의 일개미. 빠르게 달려들어 둥지를 지킨다.", "col": "#d9952f", "col2": "#5a3410"},
    "soldier_ant": {"id": "soldier_ant", "name": "병정개미", "kind": "ant", "hp": 820, "atk": 21, "exp": 480, "aden": 38, "spd": 108, "atkMs": 1250, "r": 18, "desc": "굵은 턱을 가진 병정개미. 단단한 껍질로 무리 앞에 선다.", "col": "#c9782c", "col2": "#4a2408"},
    "glow_larva": {"id": "glow_larva", "name": "발광 유충", "kind": "larva", "hp": 540, "atk": 16, "exp": 300, "aden": 27, "spd": 74, "atkMs": 1500, "r": 16, "desc": "몸에서 호박빛을 뿜는 유충. 느리지만 끈질기게 달라붙는다.", "col": "#ffd15a", "col2": "#6a4a12"},
    "amber_queen_ant": {"id": "amber_queen_ant", "name": "여왕개미", "kind": "ant", "hp": 18500, "atk": 54, "exp": 4600, "aden": 700, "spd": 96, "atkMs": 1900, "r": 29, "boss": true, "desc": "호박 개미굴 깊은 둥지를 다스리는 여왕. 거대한 몸과 호박빛 낭군으로 둥지를 지킨다.", "col": "#ffbe4a", "col2": "#5a300c"},
    "crystal_sprite": {"id": "crystal_sprite", "name": "수정 정령", "kind": "fairy", "hp": 1150, "atk": 27, "exp": 1150, "aden": 60, "spd": 120, "atkMs": 1200, "r": 17, "desc": "시안 수정 파편을 코어로 떠다니는 정령. 은빛 룬 오라를 두른다.", "col": "#7ee0ff", "col2": "#2a4a66"},
    "mist_fae": {"id": "mist_fae", "name": "안개 요정", "kind": "fairy", "hp": 1250, "atk": 28, "exp": 1300, "aden": 66, "spd": 124, "atkMs": 1150, "r": 17, "desc": "로즈핑크 안개 날개를 펼치고 정령 창을 휘두르는 요정.", "col": "#e8b0e2", "col2": "#5a3a66"},
    "briar_golem": {"id": "briar_golem", "name": "덩굴 골렘", "kind": "golem", "hp": 1750, "atk": 31, "exp": 1600, "aden": 80, "spd": 76, "atkMs": 1600, "r": 24, "desc": "이끼와 연보라 꽃, 푸른 수정이 박힌 고대 숲 석상 골렘.", "col": "#8fae7a", "col2": "#2c3a22"},
    "grove_warden": {"id": "grove_warden", "name": "숲의 수호자", "kind": "fairy", "hp": 34000, "atk": 66, "exp": 5600, "aden": 1250, "spd": 98, "atkMs": 1900, "r": 32, "boss": true, "desc": "사슴뿔 고대 수호 정령. 가슴 푸른 수정 핵이 라벤더·시안빛으로 빛난다.", "col": "#8cbeff", "col2": "#2a3a5a"},
    "crimson_hound": {"id": "crimson_hound", "name": "진홍 사냥개", "kind": "hound", "hp": 5600, "atk": 44, "exp": 9500, "aden": 850, "spd": 138, "atkMs": 1000, "r": 19, "desc": "진홍 안개를 가르고 달려드는 사냥개. 발이 빠르다.", "col": "#c8322a", "col2": "#3a0c0a"},
    "bloodstone_golem": {"id": "bloodstone_golem", "name": "혈석 골렘", "kind": "golem", "hp": 7200, "atk": 49, "exp": 11500, "aden": 980, "spd": 70, "atkMs": 1650, "r": 25, "desc": "혈석으로 빚은 골렘. 묵직한 한 방이 뼈를 부순다.", "col": "#a02a2a", "col2": "#3a0e10"},
    "ash_drake": {"id": "ash_drake", "name": "잿빛 도마뱀", "kind": "drake", "hp": 6300, "atk": 47, "exp": 10500, "aden": 900, "spd": 122, "atkMs": 1200, "r": 30, "desc": "재와 협곡 바위에 동화된 잿빛 도마뱀. 빠르게 덮쳐 온다.", "col": "#b05a3a", "col2": "#3a1a10"},
    "crimson_guardian": {"id": "crimson_guardian", "name": "크림슨 가디언", "kind": "guardian", "hp": 88000, "atk": 96, "exp": 26000, "aden": 16000, "spd": 100, "atkMs": 2000, "r": 36, "boss": true, "desc": "붉은 안개 협곡 끝을 지키는 진홍의 수호자. 진홍빛 갑주와 청록 균열이 맞부딪힌다.", "col": "#ff3a2a", "col2": "#4a0a0a"}
  };

  /* [v90 원본] parts/03_data.html ZONES + 04zi_v90.html 신규 3지역(9·10·11) — 안전지대 0 아덴 마을 제외 */
  var V90_ZONES = {
    "1": {"id": 1, "mark": "①", "name": "말하는 섬 들판", "recLv": 1, "recMax": 7, "mobs": ["slime", "goblin", "kobalt", "knoll", "orc", "orc_scout", "orc_archer", "wolf"], "boss": "orc_chief", "desc": "해 질 녘 초원. 몬스터가 순하게 돌아다니며 첫 장비를 흘린다."},
    "2": {"id": 2, "mark": "②", "name": "글루디오 던전", "recLv": 8, "recMax": 16, "mobs": ["skeleton", "skeleton_soldier", "zombie", "ghoul", "giant_ant", "ant_soldier", "giant_spider", "orc_spear", "orc_axe", "orc_mage"], "boss": "skeleton_lord", "desc": "횃불이 흔들리는 석조 던전. 뼈와 시체 몬스터가 스킬북을 흘린다."},
    "3": {"id": 3, "mark": "④", "name": "기란 성채 폐허", "recLv": 17, "recMax": 28, "mobs": ["lycanthrope", "werewolf", "darkelf", "darkelf_archer", "bugbear", "harpy", "ogre", "orc_shaman", "orc_atuba", "orc_duda"], "boss": "king_bugbear", "desc": "무너진 성벽과 텅 빈 망루. 원거리 몬스터가 거리를 두고 노려온다."},
    "4": {"id": 4, "mark": "⑥", "name": "용의 계곡", "recLv": 29, "recMax": 43, "mobs": ["lizardman", "lizardman_warrior", "lizardman_lord", "drake", "fire_drake", "scorpion", "imp", "orc_neruga", "orc_gandi", "orc_brute", "orc_captain"], "boss": "drake_lord", "bosses": ["drake_lord", "antaras"], "desc": "용암이 흐르는 붉은 계곡. 드레이크의 숨결 장판을 피해야 한다."},
    "5": {"id": 5, "mark": "⑦", "name": "오만의 탑", "recLv": 44, "recMax": 58, "mobs": ["succubus", "black_knight", "ice_demon", "wraith", "stone_golem", "troll", "death_knight"], "boss": "kurts", "desc": "자줏빛 룬이 새긴 흑요석 탑. 강적들의 장판이 촘촘해진다."},
    "6": {"id": 6, "mark": "⑧", "name": "심연의 제단", "recLv": 59, "recMax": 75, "mobs": ["minotaur", "death_knight_lord", "hellhound", "dark_guardian", "abyss_mage", "death_knight"], "boss": "bahomet", "desc": "붉은 달 아래 열린 심연의 제단. 최종 보스 바포메트가 기다린다."},
    "7": {"id": 7, "mark": "", "name": "오크 부족 회랑", "recLv": 6, "recMax": 10, "mobs": ["orc_scout", "orc", "orc_archer", "orc_warrior"], "boss": "orc_chieftain", "bossOnly": true, "desc": "오크 족장 그룸이 부족 전사들을 이끄는 전용 보스존. 리젠 4시간(2지역 티어)."},
    "8": {"id": 8, "mark": "", "name": "대패왕의 투기장", "recLv": 17, "recMax": 24, "mobs": ["orc_gandi", "orc_neruga", "orc_brute", "orc_captain"], "boss": "orc_warlord", "bossOnly": true, "desc": "오크 대패왕 크라그가 최정예 오크를 거느린 전용 보스존. 리젠 16시간(4지역 티어)."},
    "9": {"id": 9, "mark": "③", "name": "개미굴", "recLv": 17, "recMax": 26, "mobs": ["amber_worker_ant", "soldier_ant", "glow_larva"], "boss": "amber_queen_ant", "desc": "호박빛 수정이 박힌 거대한 지하 개미굴. 호박 일개미와 병정개미 무리가 길을 지키고, 깊은 둥지의 여왕개미가 보스로 기다린다."},
    "10": {"id": 10, "mark": "⑤", "name": "요정의 안개숲", "recLv": 27, "recMax": 40, "mobs": ["crystal_sprite", "mist_fae", "briar_golem"], "boss": "grove_warden", "desc": "연보라 안개가 흐르는 고대 숲. 수정 정령과 안개 요정이 떠다니고, 덩굴 골렘 너머 숲의 수호자가 뿌리 깊은 자리를 지킨다."},
    "11": {"id": 11, "mark": "⑨", "name": "붉은 안개 협곡", "recLv": 76, "recMax": 92, "mobs": ["crimson_hound", "bloodstone_golem", "ash_drake"], "boss": "crimson_guardian", "desc": "진홍빛 호수와 청록 균열이 맞부딪는 붉은 안개 협곡. 진홍 사냥개와 혈석 골렘이 길을 막고, 크림슨 가디언이 협곡 끝을 지킨다."}
  };

  /* [v90 원본] parts/03_data.html BOOKS 29종 (등급 0 일반 ~ 4 전설) */
  var V90_BOOKS = [
    {"id": "book_fireball", "name": "파이어볼 스킬북", "skill": "fireball", "grade": 0, "price": 600},
    {"id": "book_triple", "name": "삼중 사격 스킬북", "skill": "tripleShot", "grade": 1, "price": 900},
    {"id": "book_ironwall", "name": "철벽 스킬북", "skill": "ironWall", "grade": 1, "price": 900},
    {"id": "book_whirl", "name": "회전 베기 스킬북", "skill": "whirlwind", "grade": 2, "price": 1500},
    {"id": "book_drain", "name": "흡혈의 일격 스킬북", "skill": "bloodStrike", "grade": 2, "price": 1500},
    {"id": "book_meteor", "name": "메테오 스킬북", "skill": "meteor", "grade": 3, "price": 3200},
    {"id": "book_shadow", "name": "그림자 습격 스킬북", "skill": "shadowStrike", "grade": 3, "price": 2800},
    {"id": "book_skeleton", "name": "해골 소환 스킬북", "skill": "skeletonSummon", "grade": 3, "price": 3200},
    {"id": "book_twin", "name": "쌍검 난무 스킬북", "skill": "twinBlades", "grade": 4, "price": 4800},
    {"id": "book_illusion", "name": "환영 미궁 스킬북", "skill": "illusionMaze", "grade": 4, "price": 5200},
    {"id": "book_shadow_raise", "name": "그림자 소환 스킬북", "skill": "shadowRaise", "grade": 4, "price": 5600},
    {"id": "book_mageBolt", "name": "마력탄 스킬북", "skill": "mageBolt", "grade": 0, "price": 400},
    {"id": "book_frostShard", "name": "냉기 파편 스킬북", "skill": "frostShard", "grade": 3, "price": 3400},
    {"id": "book_holyBarrage", "name": "성광 연발 스킬북", "skill": "holyBarrage", "grade": 4, "price": 5600},
    {"id": "book_cc_lordDread", "name": "왕의 위압 스킬북", "skill": "cc_lordDread", "grade": 3, "price": 3200},
    {"id": "book_cc_shieldCrash", "name": "방패 강타 스킬북", "skill": "cc_shieldCrash", "grade": 3, "price": 3200},
    {"id": "book_cc_vineBind", "name": "덩굴 속박 스킬북", "skill": "cc_vineBind", "grade": 3, "price": 3200},
    {"id": "book_cc_bindingArrow", "name": "결박 화살 스킬북", "skill": "cc_bindingArrow", "grade": 3, "price": 3400},
    {"id": "book_cc_frostChain", "name": "빙결의 사슬 스킬북", "skill": "cc_frostChain", "grade": 3, "price": 3400},
    {"id": "book_cc_darkSilence", "name": "어둠의 침묵 스킬북", "skill": "cc_darkSilence", "grade": 3, "price": 3400},
    {"id": "book_cc_dragonShock", "name": "용린 충격파 스킬북", "skill": "cc_dragonShock", "grade": 3, "price": 3400},
    {"id": "book_cc_shadowPowder", "name": "그림자 분말 스킬북", "skill": "cc_shadowPowder", "grade": 3, "price": 3200},
    {"id": "book_cc_wavePalm", "name": "파동 장타 스킬북", "skill": "cc_wavePalm", "grade": 3, "price": 3200},
    {"id": "book_cc_judgeBrand", "name": "심판의 낙인 스킬북", "skill": "cc_judgeBrand", "grade": 3, "price": 3400},
    {"id": "book_cc_rageRoar", "name": "분노의 포효 스킬북", "skill": "cc_rageRoar", "grade": 3, "price": 3200},
    {"id": "book_cc_graveBind", "name": "망자의 속박 스킬북", "skill": "cc_graveBind", "grade": 3, "price": 3400},
    {"id": "book_cc_flashRigid", "name": "일섬 경직 스킬북", "skill": "cc_flashRigid", "grade": 3, "price": 3600},
    {"id": "book_cc_mirageVeil", "name": "환혹의 장막 스킬북", "skill": "cc_mirageVeil", "grade": 3, "price": 3400},
    {"id": "book_cc_holyHush", "name": "신성한 정적 스킬북", "skill": "cc_holyHush", "grade": 3, "price": 3400}
  ];

  var V90_BOOK_BY = {};
  V90_BOOKS.forEach(function (b) { V90_BOOK_BY[b.id] = b; });

  /* v90 최종 지역 순서
     · V90_ZONE_ORDER  : v90 codex loop (ZONE_MAX 11 · 숫자 1..11) [v90 원본]
     · V90_STORY_ORDER : ①~⑨ 스토리 마크 순서 (1,2,9,3,10,4,5,6,11) [v90 04zi_v90 월드맵]
     · V90_BOSS_ONLY   : 보스 전용존 7(오크 부족 회랑) · 8(대패왕의 투기장) [v90 원본]
     · CODEX_ZONE_ORDER: 3D 도감 표시 순서 [3D 보강] ①~⑨ 다음에 보스 전용존 7·8 */
  var V90_ZONE_ORDER = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11];
  var V90_STORY_ORDER = [1, 2, 9, 3, 10, 4, 5, 6, 11];
  var V90_BOSS_ONLY = [7, 8];
  var CODEX_ZONE_ORDER = [1, 2, 9, 3, 10, 4, 5, 6, 11, 7, 8];

  /* 3D 공식 지역명 [3D 명칭] — BIBLE 2026-12-28 확정 개명(#43075~#43361)
     말하는 섬 -> 태초의 섬 · 글루디오 던전 -> 잿빛 지하묘지 · 개미굴 -> 여왕의 금빛 회랑 ·
     기란 성채 폐허 -> 백은의 성채 폐허 · 요정의 안개숲 유지 · 용의 계곡 -> 적룡의 협곡 ·
     오만의 탑 -> 천상의 첨탑 · 심연의 제단 -> 심연의 성소 · 붉은 안개 협곡 유지 */
  var ZONE_NAME_3D = {
    1: '태초의 섬', 2: '잿빛 지하묘지', 3: '백은의 성채 폐허', 4: '적룡의 협곡', 5: '천상의 첨탑', 6: '심연의 성소',
    7: '오크 부족 회랑', 8: '대패왕의 투기장', 9: '여왕의 금빛 회랑', 10: '요정의 안개숲', 11: '붉은 안개 협곡'
  };

  /* 문자열 개명표 [3D 명칭] — 긴 문구부터 차례대로 치환한다. 화폐 아덴 -> 루멘 포함. */
  var RENAME_3D = [
    ['고대 드레이크 안타라스', '고대 드래곤 드라크로스'],
    ['탑의 수호자 커츠', '탑의 수호자 아르칸'],
    ['심연의 군주 바포메트', '심연의 군주 아자젤'],
    ['데스나이트 로드', '사멸의 군주'],
    ['데스나이트', '사멸의 기사'],
    ['해골 군주 모르가스', '피의 모르가스'],
    ['안타라스', '드라크로스'],
    ['커츠', '아르칸'],
    ['바포메트', '아자젤'],
    ['말하는 섬 들판', '태초의 섬'],
    ['말하는 섬', '태초의 섬'],
    ['글루디오 던전', '잿빛 지하묘지'],
    ['글루디오', '잿빛 지하묘지'],
    ['기란 성채 폐허', '백은의 성채 폐허'],
    ['기란 폐허', '백은의 성채 폐허'],
    ['기란', '백은의 성채'],
    ['용의 계곡', '적룡의 협곡'],
    ['오만의 탑', '천상의 첨탑'],
    ['심연의 제단', '심연의 성소'],
    ['개미굴', '여왕의 금빛 회랑'],
    ['아덴', '루멘']
  ];
  function to3D(text) {
    var s = (text == null ? '' : String(text));
    for (var i = 0; i < RENAME_3D.length; i++) {
      if (s.indexOf(RENAME_3D[i][0]) >= 0) s = s.split(RENAME_3D[i][0]).join(RENAME_3D[i][1]);
    }
    return s.split('(\u2605)').join('').split('\u2605').join('');
  }

  /* ─────────────────────────────────────────────────────────────────────────
     3. 몬스터 도감 (codex)
        [v90 원본] 06_ui.html renderCodexSub 몬스터 도감:
          for zi = 1..ZONE_MAX: z.mark + z.name + (zone.cleared[zi] ? '격파' : '')
            z.mobs + [z.boss] + (zoneBossRoster(zi) 의 추가 보스) 각각
            이름 · HP · ATK · Lv · AC · MR · BOSS 표시
        [v90 원본] 05_engine.html zoneBossRoster(zi):
          z.bosses 가 있으면 그 목록(MONSTERS 에 있는 id 만) · z.boss 가 없으면 []
          · z.boss 가 목록에 없으면 맨 앞에 삽입
        [3D 보강] 로스터 교체(setRoster) — 3D 의 ENEMY_DEFS·구역 pool 을 그대로 넣을 수 있다.
     ───────────────────────────────────────────────────────────────────────── */
  var ROSTER = null;   /* null = v90 기본 로스터 */

  function rosterBosses(z, monsters) {
    var out = [];
    if (!z || !z.boss) return out;
    if (Array.isArray(z.bosses) && z.bosses.length) {
      for (var i = 0; i < z.bosses.length; i++) if (monsters[z.bosses[i]]) out.push(z.bosses[i]);
    } else if (monsters[z.boss]) {
      out.push(z.boss);
    }
    if (out.indexOf(z.boss) < 0 && monsters[z.boss]) out.unshift(z.boss);
    return out;
  }

  function normZone(z, monsters, idx) {
    var id = (typeof z.id === 'number') ? z.id : (Number(z.id) || z.id);
    var mobs = Array.isArray(z.mobs) ? z.mobs.filter(function (m) { return typeof m === 'string' && m; }) : [];
    var o = {
      id: id,
      mark: (id === 7 || id === 8) ? '' : str(z.mark, 4),   /* v90 보스 전용존 마크(해골 심볼)는 3D 이모지 0 원칙상 빈 문자열 */
      name: str(z.name, 60) || String(id),
      name3d: str(z.name3d, 60) || (ZONE_NAME_3D[id] || to3D(str(z.name, 60))),
      recLv: (z.recLv != null) ? num0(z.recLv, 1) : 1,
      recMax: (z.recMax != null) ? num0(z.recMax, 1) : 99,
      bossOnly: !!z.bossOnly,
      mobs: mobs,
      boss: (typeof z.boss === 'string') ? z.boss : '',
      bosses: [],
      desc: str(z.desc, 400)
    };
    o.bosses = rosterBosses({ boss: o.boss, bosses: z.bosses }, monsters);
    o.order = (typeof z.order === 'number') ? z.order : idx;
    return o;
  }

  function normalizeMonster(m, fallbackId) {
    if (!m || typeof m !== 'object') return null;
    var id = str(m.id || fallbackId, 64); if (!id) return null;
    return {
      id: id, name: str(m.name || id, 60), name3d: str(m.name3d, 60) || to3D(str(m.name || id, 60)),
      kind: str(m.kind || m.model || m.race, 24) || '', hp: num0(m.hp, null), atk: num0(m.atk, null),
      exp: num0(m.exp, null), aden: num0(m.aden != null ? m.aden : m.lumen, null),
      spd: num0(m.spd != null ? m.spd : m.speed, null), atkMs: num0(m.atkMs, null), r: num0(m.r, null),
      range: (typeof m.range === 'string') ? m.range : '', boss: !!m.boss, lv: (m.lv != null) ? num0(m.lv, null) : null,
      ac: (m.ac != null) ? num0(m.ac, null) : null, mr: (m.mr != null) ? num0(m.mr, null) : null,
      elite: !!m.elite, midBoss: !!m.midBoss, variant: !!m.variant, tokenGrade: str(m.tokenGrade, 12),
      desc: str(m.desc, 400) || '', desc3d: str(m.desc3d, 400) || to3D(str(m.desc, 400) || ''),
      col: str(m.col, 16) || '', col2: str(m.col2, 16) || ''
    };
  }

  function buildV90Roster() {
    var monsters = {};
    Object.keys(V90_MONSTERS).forEach(function (k) {
      var e = normalizeMonster(V90_MONSTERS[k], k);
      if (e) monsters[e.id] = e;
    });
    var zones = [];
    for (var i = 0; i < CODEX_ZONE_ORDER.length; i++) {
      var id = CODEX_ZONE_ORDER[i];
      var z = V90_ZONES[String(id)];
      if (!z) continue;
      zones.push(normZone(z, monsters, i));
    }
    return { monsters: monsters, zones: zones };
  }

  function normalizeRoster(input) {
    if (!input || typeof input !== 'object') return null;
    var srcM = (input.monsters && typeof input.monsters === 'object') ? input.monsters : null;
    if (!srcM || !Array.isArray(input.zones)) return null;
    var monsters = {};
    Object.keys(srcM).forEach(function (k) {
      var e = normalizeMonster(srcM[k], k);
      if (e) monsters[e.id] = e;
    });
    var zones = [];
    for (var i = 0; i < input.zones.length; i++) {
      var z = input.zones[i]; if (!z || typeof z !== 'object') continue;
      if (z.safe) continue;
      var nz = normZone(z, monsters, i);
      if (nz.mobs.length || nz.bosses.length) zones.push(nz);
    }
    return { monsters: monsters, zones: zones };
  }

  function activeRoster() { return ROSTER || (ROSTER = buildV90Roster()); }
  function setRoster(roster) { var r = normalizeRoster(roster); if (!r) return false; ROSTER = r; return true; }
  function resetRoster() { ROSTER = null; return true; }
  function rosterSnapshot() { return clone(activeRoster()); }

  function codexZoneOf(zoneId) {
    var zs = activeRoster().zones;
    for (var i = 0; i < zs.length; i++) if (String(zs[i].id) === String(zoneId)) return zs[i];
    return null;
  }
  function codexMonsterOf(id) { var r = activeRoster(); return r.monsters[String(id)] || null; }

  function codexZoneRosterIds(z, monsters) {
    var ids = [], seen = {};
    var all = (z.mobs || []).concat(z.bosses || []);
    for (var i = 0; i < all.length; i++) {
      var id = all[i];
      if (!id || seen[id] || !monsters[id]) continue;
      seen[id] = true; ids.push(id);
    }
    return ids;
  }

  /* 도감 처치 단계 [제안값] — v90 원문에 없는 3D 보강(처치 카운트 도감작 표시용) */
  var CODEX_MILESTONES = [1, 10, 50, 100];
  var CODEX_TIER_NAMES = ['미발견', '발견', '추적', '숙련', '정복'];
  function milestoneOf(kills) {
    var k = Math.max(0, Math.floor(Number(kills) || 0));
    var tier = 0;
    for (var i = 0; i < CODEX_MILESTONES.length; i++) if (k >= CODEX_MILESTONES[i]) tier = i + 1;
    return { tier: tier, name: CODEX_TIER_NAMES[tier], next: (tier < CODEX_MILESTONES.length) ? CODEX_MILESTONES[tier] : 0 };
  }

  /* ─────────────────────────────────────────────────────────────────────────
     도감 «정수 (Essence)» 드롭 · 등록 도감작 · 달성 영구 능력치
     [3D 보강 · 2026-12-29 마스터 #55114 · #55139] — 세계수 오염 컨셉
       · 몬스터마다 고유 한글 정수명 (예: 슬라임의 푸른 정수 · 고블린의 탁한 정수 · 오크의 붉은 정수 · 카르툰의 오염된 정수)
       · 등급 5단: 일반 · 변종 · 정예 · 중간보스 · 보스 — 등급별 드롭률 · 등록 목표 수량 · 영구 능력치(+N 정수)
       · 기본 처치 드롭(rollTokenDrop · onKillToken) + 원정 귀환 보상 연동(grantExpeditionTokens)
       · 등록: registerToken(save, monsterId, count) · 달성 능력치 수령: claimCodexBonus(save, monsterId)
       · 수치는 v90 원문에 없는 3D 보강이므로 모두 [제안값] 표기
     ───────────────────────────────────────────────────────────────────────── */
  var TOKEN_LABEL = '정수';
  var EXPED_TOKEN_RATE_MUL = 0.5;   /* 원정 귀환 정수 드롭 배수 (기본 처치 드롭률 0.5배) */
  /* v5.6.12 (#62923·#62958·#62965): 도감 정수 4단계 마일스톤 1/5/10/50 + 하드코어 드랍률 확정
     · 드랍률 (v5.6.26): 일반 1.5%(원정 0.8) · 변종 1.0%(0.5) · 정예 2.5%(1.2) · 중간보스 10%(5) · 보스 40%(20)
     · 모든 몬스터: 1개 · 5개 · 10개 · 50개 누적 달성마다 각 단계 영구 능력치를 각각 상승(중첩) */
  var TOKEN_MILESTONES = [1, 5, 10, 50];
  var TOKEN_GRADE_ORDER = ['common', 'variant', 'elite', 'midboss', 'boss'];
  var TOKEN_GRADE_INFO = {
    common:  { key: 'common',  name: '일반',     target: 50, dropPct: 1.5,  expedPct: 0.8, bonus: { HP: 1 } },
    variant: { key: 'variant', name: '변종',     target: 50, dropPct: 1.0,  expedPct: 0.5, bonus: { HP: 1 } },
    elite:   { key: 'elite',   name: '정예',     target: 50, dropPct: 2.5,  expedPct: 1.2, bonus: { HP: 1 } },
    midboss: { key: 'midboss', name: '중간보스', target: 50, dropPct: 10.0, expedPct: 5.0, bonus: { HP: 1 } },
    boss:    { key: 'boss',    name: '보스',     target: 50, dropPct: 40.0, expedPct: 20.0, bonus: { HP: 2 } }
  };
  /* v5.6.37 (#79357·#79369·#79376·#79390·#79400·#79404·#79407): 도감 보상 타이트 재조정 — «스토리·관계» 수준
     · 개별 공격력(+ATK/+STR/-AC) 과잉 보상 전면 제거 (구: ATK 합 +300 · STR +318 · HP +835 · AC -181)
     · 개별/중간 단계(1·5·10개) = HP · MP · HP 회복(REGEN) · MP 회복(MPREGEN) · 물약 회복(POTION %) 소량 분산
     · 50개 달성 마일스톤 = 추가 데미지 +1 (ADDDMG, 스킬 배율·치명타에 안 뻥튀기되는 고정 +1)
     · 전 153종 올클리어 누적: HP +171 · MP +48 · HP 회복 +4.2 · MP 회복 +4.28 · 물약 회복 +10% · 추가 피해 +153 */
  var TOKEN_MILESTONE_BONUS = {
    common:  [ { HP: 1 }, { REGEN: 0.04 }, { MPREGEN: 0.04 }, { ADDDMG: 1 } ],
    variant: [ { HP: 1 }, { POTION: 0.2 }, { MP: 1 }, { ADDDMG: 1 } ],
    elite:   [ { HP: 1 }, { REGEN: 0.04 }, { POTION: 0.1 }, { ADDDMG: 1 } ],
    midboss: [ { HP: 1 }, { MP: 1 }, { MPREGEN: 0.1 }, { ADDDMG: 1 } ],
    boss:    [ { HP: 2 }, { MP: 1 }, { POTION: 0.2 }, { ADDDMG: 1 } ],
    legend:  [ { HP: 2 }, { MP: 1 }, { POTION: 0.2 }, { ADDDMG: 1 } ]
  };
  /* 보스 정수 tier — 지역 recMax 기준(<=20 1단 · <=45 2단 · 그 이상 3단) [제안값]
     보스 도감 등록 목표 1~3개 · 능력치는 +STR / +ATK / -AC / +HP 정수(+N) */
  var TOKEN_BOSS_TIERS = [
    null,
    { tier: 1, maxRecLv: 20,  target: 3, bonus: { STR: 1, ATK: 1, AC: -1, HP: 3 } },
    { tier: 2, maxRecLv: 45,  target: 2, bonus: { STR: 2, ATK: 1, AC: -1, HP: 4 } },
    { tier: 3, maxRecLv: 999, target: 1, bonus: { STR: 3, ATK: 1, AC: -2, HP: 6 } }
  ];
  /* 몬스터 kind 별 정수 수식어 [제안값] — v90 kind · 3D race('undead') 포함 */
  var TOKEN_ADJ_BY_KIND = {
    slime: '푸른', goblin: '탁한', kobalt: '청동빛', knoll: '누런', orc: '붉은', wolf: '잿빛',
    skeleton: '하얀', zombie: '썩은', ghoul: '보랏빛', ant: '호박빛', spider: '검푸른',
    lycan: '은빛', werewolf: '잿빛', darkelf: '검은', bugbear: '곰빛', harpy: '자줏빛', ogre: '무쇠빛',
    lizard: '초록', drake: '불꽃빛', scorpion: '독초록', imp: '불티빛', succubus: '자줏빛', knight: '검은',
    ice: '서리빛', wraith: '창백한', golem: '룬빛', troll: '이끼빛', deathknight: '심연의', minotaur: '황동빛',
    demon: '심연의', magedemon: '보랏빛', fairy: '안갯빛', hound: '진홍', larva: '발광하는', guardian: '진홍', undead: '창백한'
  };

  function tokenGradeOf(m) {
    if (!m) return 'common';
    if (m.tokenGrade && TOKEN_GRADE_INFO[m.tokenGrade]) return m.tokenGrade;
    if (m.boss) return 'boss';
    if (m.midBoss) return 'midboss';
    if (m.elite) return 'elite';
    if (m.variant) return 'variant';
    return 'common';
  }
  function tokenBossTierOf(monsterId, m) {
    var r = activeRoster(); var maxRec = -1;
    for (var i = 0; i < r.zones.length; i++) {
      var z = r.zones[i];
      if (z.bosses && z.bosses.indexOf(monsterId) >= 0) maxRec = Math.max(maxRec, num0(z.recMax, 0));
    }
    var lv = (maxRec >= 0) ? maxRec : num0(m && m.lv, 0);
    if (lv <= 20) return 1;
    if (lv <= 45) return 2;
    return 3;
  }
  function tokenNameOf(m, grade) {
    var nm = str((m && (m.name3d || m.name)) || (m && m.id) || '', 60);
    if (grade === 'boss') {
      var parts = nm.split(' '); var short = parts[parts.length - 1] || nm;
      return short + '의 오염된 ' + TOKEN_LABEL;
    }
    var k = str(m && m.kind, 24);
    var adj = TOKEN_ADJ_BY_KIND[k] || TOKEN_ADJ_BY_KIND[k.split('_')[0]] || '빛나는';
    return nm + '의 ' + adj + ' ' + TOKEN_LABEL;
  }
  function tokenMilestonesFor(grade) {
    var g = TOKEN_MILESTONE_BONUS[grade] ? grade : 'common';
    var arr = TOKEN_MILESTONE_BONUS[g] || TOKEN_MILESTONE_BONUS.common;
    var out = [];
    for (var i = 0; i < TOKEN_MILESTONES.length; i++) out.push({ step: i, n: TOKEN_MILESTONES[i], bonus: clone(arr[i] || {}) });
    return out;
  }
  function tokenRecTotal(rec) {
    if (!rec) return 0;
    var t = Math.floor(Number(rec.total));
    if (isFinite(t) && t >= 0) return t;
    return Math.max(0, Math.floor(Number(rec.n) || 0));
  }
  function tokenClaimedMap(st, id) {
    if (!st.claimedTiers || typeof st.claimedTiers !== 'object') st.claimedTiers = {};
    var cm = st.claimedTiers[id];
    if (!cm || typeof cm !== 'object') { cm = {}; st.claimedTiers[id] = cm; }
    return cm;
  }
  function tokenReachedCount(total) { var n = 0; for (var i = 0; i < TOKEN_MILESTONES.length; i++) if (total >= TOKEN_MILESTONES[i]) n++; return n; }
  function tokenDefOf(monsterId) {
    var id = str(monsterId, 64); var m = codexMonsterOf(id); if (!m) return null;
    var grade = tokenGradeOf(m);
    var gi = TOKEN_GRADE_INFO[grade] || TOKEN_GRADE_INFO.common;
    var ms = tokenMilestonesFor(grade);
    var tname = tokenNameOf(m, grade);
    return {
      monsterId: id, monsterName: m.name3d, name: tname, tokenName: tname, essenceName: tname, label: TOKEN_LABEL,
      grade: grade, gradeName: gi.name, target: TOKEN_MILESTONES[TOKEN_MILESTONES.length - 1], dropPct: gi.dropPct, expedDropPct: gi.expedPct,
      bonus: clone(ms[0].bonus), milestones: ms, boss: grade === 'boss', tier: grade === 'boss' ? tokenBossTierOf(id, m) : 0
    };
  }
  function rosterMonsterIds() {
    var r = activeRoster(); var ids = [], seen = {};
    for (var i = 0; i < r.zones.length; i++) {
      var list = codexZoneRosterIds(r.zones[i], r.monsters);
      for (var j = 0; j < list.length; j++) if (!seen[list[j]]) { seen[list[j]] = true; ids.push(list[j]); }
    }
    Object.keys(r.monsters).forEach(function (k) { if (!seen[k]) { seen[k] = true; ids.push(k); } });
    return ids;
  }
  function codexTokenList() {
    var st = ensure().codex; var out = [];
    if (!st.tokens || typeof st.tokens !== 'object') st.tokens = {};
    if (!st.claimedTiers || typeof st.claimedTiers !== 'object') st.claimedTiers = {};
    rosterMonsterIds().forEach(function (id) {
      var def = tokenDefOf(id); if (!def) return;
      var rec = (st.tokens && st.tokens[id]) || { n: 0, total: 0 };
      var total = tokenRecTotal(rec);
      var cm = (st.claimedTiers && st.claimedTiers[id]) || {};
      var ms = def.milestones.map(function (mm, i) { return { step: i, n: mm.n, bonus: clone(mm.bonus), reached: total >= mm.n, claimed: cm[i] === true }; });
      var claimedCount = 0; ms.forEach(function (x) { if (x.claimed) claimedCount++; });
      var reachedCount = tokenReachedCount(total);
      out.push({
        monsterId: id, tokenName: def.tokenName, grade: def.grade, gradeName: def.gradeName, target: def.target, dropPct: def.dropPct, expedDropPct: def.expedDropPct,
        bonus: clone(def.bonus), tier: def.tier, registered: Math.min(def.target, total), total: total, milestones: ms,
        complete: reachedCount >= TOKEN_MILESTONES.length, allClaimed: claimedCount >= TOKEN_MILESTONES.length,
        claimable: ms.some(function (x) { return x.reached && !x.claimed; }),
        claimed: claimedCount > 0, claimedCount: claimedCount, reachedCount: reachedCount,
        kills: Math.max(0, Math.floor(st.kills[id] || 0))
      });
    });
    return out;
  }
  function codexBonusTotal() {
    var st = ensure().codex; var total = {};
    rosterMonsterIds().forEach(function (id) {
      var def = tokenDefOf(id); if (!def) return;
      var cm = (st.claimedTiers && st.claimedTiers[id]) || {};
      def.milestones.forEach(function (mm, i) {
        if (cm[i] !== true) return;
        Object.keys(mm.bonus).forEach(function (k) { total[k] = (total[k] || 0) + mm.bonus[k]; });
      });
    });
    return total;
  }
  function codexTokenSummary() {
    var list = codexTokenList();
    var registeredSpecies = 0, completed = 0, claimed = 0, claimable = 0;
    list.forEach(function (t) {
      if (t.registered > 0) registeredSpecies++;
      if (t.complete) completed++;
      claimed += t.claimedCount || 0;
      claimable += (t.milestones || []).filter(function (x) { return x.reached && !x.claimed; }).length;
    });
    return {
      label: TOKEN_LABEL, speciesTotal: list.length, registeredSpecies: registeredSpecies, completed: completed, claimed: claimed, claimable: claimable,
      unclaimed: claimable, milestones: TOKEN_MILESTONES.slice(), bonusTotal: codexBonusTotal(), list: list
    };
  }
  function applyCodexBonusToSave(save, bonus, monsterId) {
    if (!save || typeof save !== 'object') return null;
    if (!save.codexBonus || typeof save.codexBonus !== 'object') save.codexBonus = {};
    Object.keys(bonus).forEach(function (k) { save.codexBonus[k] = num0(save.codexBonus[k], 0) + bonus[k]; });
    if (!save.codexClaimed || typeof save.codexClaimed !== 'object') save.codexClaimed = {};
    save.codexClaimed[monsterId] = true;
    return clone(save.codexBonus);
  }

  /* 정수 등록 — registerToken(save, monsterId, count): 누적 total += count · n = min(50, 누적) (4단계 마일스톤 1/5/10/50) */
  function codexRegisterToken(save, monsterId, count) {
    var id = str(monsterId, 64);
    var def = tokenDefOf(id);
    if (!def) return { ok: false, error: 'UNKNOWN_MONSTER', monsterId: id };
    var add = Math.max(1, Math.floor(Number(count) || 1));
    var st = ensure().codex;
    if (!st.tokens || typeof st.tokens !== 'object') st.tokens = {};
    if (!st.claimed || typeof st.claimed !== 'object') st.claimed = {};
    if (!st.claimedTiers || typeof st.claimedTiers !== 'object') st.claimedTiers = {};
    var rec = st.tokens[id];
    if (!rec || typeof rec !== 'object') rec = { n: 0, total: 0 };
    var maxN = TOKEN_MILESTONES[TOKEN_MILESTONES.length - 1];
    var totalBefore = tokenRecTotal(rec);
    rec.total = totalBefore + add;
    rec.n = Math.min(maxN, totalBefore + add);
    st.tokens[id] = rec;
    if (save && typeof save === 'object') {
      if (!save.codexTokens || typeof save.codexTokens !== 'object') save.codexTokens = {};
      save.codexTokens[id] = rec.n;
    }
    persist();
    var total = rec.total;
    var ms = def.milestones.map(function (mm, i) { return { step: i, n: mm.n, bonus: clone(mm.bonus), reached: total >= mm.n, claimed: ((st.claimedTiers[id] || {})[i] === true) }; });
    var beforeC = Math.min(def.target, totalBefore), afterC = Math.min(def.target, total);
    return {
      ok: true, monsterId: id, tokenName: def.tokenName, essenceName: def.tokenName, grade: def.grade, gradeName: def.gradeName,
      target: def.target, before: beforeC, after: afterC, added: afterC - beforeC, total: total, totalBefore: totalBefore,
      complete: total >= maxN, reachedCount: tokenReachedCount(total), milestones: ms, claimedTiers: clone(st.claimedTiers[id] || {}), bonus: clone(def.bonus)
    };
  }

  /* 단계별 영구 능력치 수령 — claimCodexBonus(save, monsterId, step?): step 생략 시 가장 낮은 «달성·미수령» 단계 1개 */
  function codexClaimBonus(save, monsterId, step) {
    var id = str(monsterId, 64);
    var def = tokenDefOf(id);
    if (!def) return { ok: false, error: 'UNKNOWN_MONSTER', monsterId: id };
    var st = ensure().codex;
    if (!st.tokens || typeof st.tokens !== 'object') st.tokens = {};
    if (!st.claimed || typeof st.claimed !== 'object') st.claimed = {};
    if (!st.claimedTiers || typeof st.claimedTiers !== 'object') st.claimedTiers = {};
    var rec = st.tokens[id] || { n: 0, total: 0 };
    var total = tokenRecTotal(rec);
    var cm = tokenClaimedMap(st, id);
    var idx = -1;
    if (step != null && step !== '') {
      idx = Math.floor(Number(step));
      if (!(idx >= 0 && idx < def.milestones.length)) return { ok: false, error: 'BAD_TIER', monsterId: id, tokenName: def.tokenName, steps: TOKEN_MILESTONES.slice() };
    } else {
      for (var i = 0; i < def.milestones.length; i++) if (total >= def.milestones[i].n && cm[i] !== true) { idx = i; break; }
      if (idx < 0) return { ok: false, error: (total < def.milestones[0].n ? 'NOT_COMPLETE' : 'ALREADY_CLAIMED'), monsterId: id, tokenName: def.tokenName, total: total };
    }
    var mm = def.milestones[idx];
    if (total < mm.n) return { ok: false, error: 'NOT_COMPLETE', monsterId: id, tokenName: def.tokenName, step: idx, milestone: mm.n, required: mm.n, total: total };
    if (cm[idx] === true) return { ok: false, error: 'ALREADY_CLAIMED', monsterId: id, tokenName: def.tokenName, step: idx, milestone: mm.n, bonus: clone(mm.bonus) };
    cm[idx] = true;
    st.claimedTiers[id] = cm;
    var applied = false, saveBonus = null;
    var h = hook('applyCodexBonus');
    if (h) { try { saveBonus = h(save, clone(mm.bonus), id, clone(def), idx); applied = true; } catch (e) { saveBonus = null; } }
    else if (save && typeof save === 'object') { saveBonus = applyCodexBonusToSave(save, mm.bonus, id); applied = true; }
    var allClaimed = true; for (var j = 0; j < def.milestones.length; j++) if (cm[j] !== true) allClaimed = false;
    if (allClaimed) st.claimed[id] = true;
    persist();
    return {
      ok: true, monsterId: id, tokenName: def.tokenName, essenceName: def.tokenName, grade: def.grade, gradeName: def.gradeName,
      step: idx, tierIndex: idx, milestone: mm.n, required: mm.n, target: def.target, bonus: clone(mm.bonus), applied: applied, saveBonus: saveBonus,
      bonusTotal: codexBonusTotal(), claimedTiers: clone(cm), allClaimed: allClaimed
    };
  }

  /* 기본 처치 드롭 판정 — rollTokenDrop(monsterId, rand) */
  function codexRollTokenDrop(monsterId, rand) {
    var id = str(monsterId, 64);
    var def = tokenDefOf(id);
    if (!def) return { ok: false, error: 'UNKNOWN_MONSTER', monsterId: id };
    var r;
    if (typeof rand === 'function') r = Number(rand());
    else if (typeof rand === 'number' && isFinite(rand)) r = rand;
    else r = rand01();
    if (!(r >= 0)) r = 0; if (r >= 1) r = 0.999999999;
    var dropped = (r * 100) < def.dropPct;
    return { ok: true, monsterId: id, tokenName: def.tokenName, essenceName: def.tokenName, grade: def.grade, gradeName: def.gradeName, dropped: dropped, count: dropped ? 1 : 0, chancePct: def.dropPct, roll: Math.round(r * 1000) / 1000 };
  }

  /* 처치 1마리 → 드롭 판정 + 즉시 등록 — onKillToken(save, monsterId, rand) */
  function codexOnKillToken(save, monsterId, rand) {
    var r = codexRollTokenDrop(monsterId, rand);
    if (!r.ok || !r.dropped) return r;
    var reg = codexRegisterToken(save, monsterId, 1);
    if (!reg.ok) return reg;
    return {
      ok: true, monsterId: reg.monsterId, tokenName: r.tokenName, essenceName: r.tokenName, grade: r.grade, gradeName: r.gradeName,
      dropped: true, count: 1, chancePct: r.chancePct, roll: r.roll,
      before: reg.before, after: reg.after, total: reg.total, target: reg.target, complete: reg.complete, reachedCount: reg.reachedCount, milestones: reg.milestones
    };
  }

  /* 원정 귀환 보상 연동 — grantExpeditionTokens(save, opts, rand) */
  function codexGrantExpeditionTokens(save, opts, rand) {
    opts = opts || {};
    var mult = (opts.mult != null && isFinite(Number(opts.mult))) ? Math.max(0, Number(opts.mult)) : EXPED_TOKEN_RATE_MUL;
    var killMap = {};
    if (opts.killsByMonster && typeof opts.killsByMonster === 'object') {
      killMap = opts.killsByMonster;
    } else if (Array.isArray(opts.monsterIds) && opts.monsterIds.length) {
      var total = Math.max(0, Math.floor(Number(opts.kills) || 0)); var n = opts.monsterIds.length;
      var base = Math.floor(total / n), rem = total % n;
      for (var i = 0; i < n; i++) killMap[opts.monsterIds[i]] = base + (i < rem ? 1 : 0);
    }
    var rf = (typeof rand === 'function') ? rand : rand01;
    var drops = [], totalAdded = 0;
    Object.keys(killMap).forEach(function (id) {
      var def = tokenDefOf(id); if (!def) return;
      var k = Math.max(0, Math.floor(Number(killMap[id]) || 0)); if (!k) return;
      var exp = k * ((opts.mult != null && isFinite(Number(opts.mult))) ? (def.dropPct / 100) * mult : ((def.expedDropPct != null ? def.expedDropPct : def.dropPct * 0.5) / 100));
      var cnt = Math.floor(exp); var frac = exp - cnt;
      if (frac > 0 && Number(rf()) < frac) cnt++;
      if (cnt <= 0) return;
      var reg = codexRegisterToken(save, id, cnt);
      if (!reg.ok) return;
      totalAdded += reg.added;
      drops.push({ monsterId: id, tokenName: def.tokenName, grade: def.grade, kills: k, count: cnt, before: reg.before, after: reg.after, total: reg.total, target: def.target, complete: reg.complete, milestones: reg.milestones });
    });
    return { ok: true, mult: mult, total: totalAdded, drops: drops };
  }

  function codexTokenRegistered(monsterId) {
    var id = str(monsterId, 64); var st = ensure().codex;
    var def = tokenDefOf(id); if (!def) return 0;
    var rec = (st.tokens && st.tokens[id]) || {};
    return Math.min(def.target, tokenRecTotal(rec));
  }
  function codexTokenClaimed(monsterId) {
    var id = str(monsterId, 64); var st = ensure().codex; var def = tokenDefOf(id); if (!def) return false;
    var rec = (st.tokens && st.tokens[id]) || {}; var total = tokenRecTotal(rec); var cm = (st.claimedTiers && st.claimedTiers[id]) || {};
    for (var i = 0; i < def.milestones.length; i++) if (total >= def.milestones[i].n && cm[i] !== true) return false;
    return total >= TOKEN_MILESTONES[0];
  }
  function codexTokenReset() { S.codex.tokens = {}; S.codex.claimed = {}; S.codex.claimedTiers = {}; persist(); return true; }

  function codexEntry(id, zoneId) {
    var monsters = activeRoster().monsters;
    var m = monsters[id]; if (!m) return null;
    var st = ensure().codex;
    var k = Math.max(0, Math.floor(st.kills[id] || 0));
    var ms = milestoneOf(k);
    return {
      id: id, name: m.name, name3d: m.name3d, boss: !!m.boss, kind: m.kind,
      hp: m.hp, atk: m.atk, exp: m.exp, aden: m.aden, lv: m.lv, ac: m.ac, mr: m.mr,
      desc: m.desc, desc3d: m.desc3d,
      kills: k, discovered: k > 0, tier: ms.tier, tierName: ms.name, nextMilestone: ms.next,
      cleared: !!(zoneId != null && st.cleared[String(zoneId)])
    };
  }

  function codexZoneEntries(zoneId) {
    var z = codexZoneOf(zoneId); if (!z) return [];
    var monsters = activeRoster().monsters;
    var ids = codexZoneRosterIds(z, monsters);
    var out = [];
    for (var i = 0; i < ids.length; i++) { var e = codexEntry(ids[i], z.id); if (e) out.push(e); }
    return out;
  }

  function codexZoneList() {
    var r = activeRoster();
    var out = [];
    for (var i = 0; i < r.zones.length; i++) {
      var z = r.zones[i];
      var ids = codexZoneRosterIds(z, r.monsters);
      var bosses = 0;
      for (var j = 0; j < ids.length; j++) if (r.monsters[ids[j]].boss) bosses++;
      out.push({
        id: z.id, mark: z.mark, name: z.name, name3d: z.name3d, recLv: z.recLv, recMax: z.recMax,
        bossOnly: !!z.bossOnly, total: ids.length, bosses: bosses, mobs: ids.length - bosses,
        boss: z.boss, bossesList: z.bosses.slice(), desc: z.desc
      });
    }
    return out;
  }

  function codexSummary() {
    var st = ensure().codex;
    var r = activeRoster();
    var seen = {}, total = 0, bosses = 0, discovered = 0, bossDiscovered = 0, killsTotal = 0, clearedZones = 0;
    var zones = [];
    for (var i = 0; i < r.zones.length; i++) {
      var z = r.zones[i];
      var ids = codexZoneRosterIds(z, r.monsters);
      var zBoss = 0, zDisc = 0, zBossDisc = 0;
      for (var j = 0; j < ids.length; j++) {
        var id = ids[j], m = r.monsters[id], k = Math.max(0, Math.floor(st.kills[id] || 0));
        if (m.boss) { zBoss++; if (k > 0) zBossDisc++; }
        if (k > 0) zDisc++;
        if (!seen[id]) {
          seen[id] = true; total++; killsTotal += k;
          if (m.boss) bosses++;
          if (k > 0) { discovered++; if (m.boss) bossDiscovered++; }
        }
      }
      var cleared = !!st.cleared[String(z.id)];
      if (cleared) clearedZones++;
      zones.push({
        id: z.id, mark: z.mark, name: z.name, name3d: z.name3d, recLv: z.recLv, recMax: z.recMax, bossOnly: !!z.bossOnly,
        total: ids.length, bosses: zBoss, mobs: ids.length - zBoss, discovered: zDisc, bossDiscovered: zBossDisc, cleared: cleared
      });
    }
    return {
      zoneCount: r.zones.length, speciesTotal: total, bossTotal: bosses, mobTotal: total - bosses,
      discovered: discovered, bossDiscovered: bossDiscovered, undiscovered: total - discovered,
      discoveredPct: total ? Math.round(discovered / total * 1000) / 10 : 0,
      clearedZones: clearedZones, killsTotal: killsTotal, zones: zones
    };
  }

  function codexRecordKill(monsterId, n) {
    var id = str(monsterId, 64); if (!id) return { ok: false, reason: 'bad_id' };
    var add = Math.max(1, Math.floor(Number(n) || 1));
    var st = ensure().codex;
    var prev = Math.max(0, Math.floor(st.kills[id] || 0));
    st.kills[id] = Math.min(1000000000, prev + add);
    var ms = milestoneOf(st.kills[id]);
    persist();
    return { ok: true, id: id, kills: st.kills[id], first: prev === 0, known: !!codexMonsterOf(id), tier: ms.tier, tierName: ms.name };
  }

  /* 보스 처치 — 보스 카운트 +1, 그 지역 보스가 전부 발견되면 격파(cleared) 표시 */
  function codexRecordBossKill(zoneId, bossId) {
    var z = codexZoneOf(zoneId);
    var bid = str(bossId, 64) || (z ? z.boss : '');
    if (!bid) return { ok: false, reason: 'bad_boss' };
    var r = codexRecordKill(bid, 1);
    var cleared = false;
    if (z) {
      var st = ensure().codex;
      var allSeen = z.bosses.length > 0;
      for (var i = 0; i < z.bosses.length; i++) if (!(st.kills[z.bosses[i]] > 0)) allSeen = false;
      if (allSeen) { st.cleared[String(z.id)] = true; cleared = true; persist(); }
    }
    r.cleared = cleared; r.zoneId = z ? z.id : zoneId;
    return r;
  }

  function codexSetCleared(zoneId, v) {
    var st = ensure().codex; var k = str(zoneId, 16);
    if (!k) return false;
    if (v === false) delete st.cleared[k]; else st.cleared[k] = true;
    persist(); return true;
  }
  function codexKills(id) { var st = ensure().codex; return Math.max(0, Math.floor(st.kills[String(id)] || 0)); }
  function codexIsDiscovered(id) { return codexKills(id) > 0; }
  function codexReset() { S.codex = defaultCodex(); persist(); return S.codex; }

  /* ─────────────────────────────────────────────────────────────────────────
     4. 합성 (synth) — [v90 원본] 05_engine.html 2635~2940 · 06_ui.html 6000~6200
        · SYNTH_KEY jiu_synth_v1 -> 모듈 저장 상태 S.synth
        · SYNTH_AV_CHAIN 5단계(4장) · SYNTH_BOOK_CHAIN 5등급(3권) · 천장 전 등급 10회
        · 합성 대기함 SYNTH_BOX_MAX 80 · 일괄 합성 SYNTH_BATCH_MAX 10회
     ───────────────────────────────────────────────────────────────────────── */
  var SYNTH_BOX_MAX = 80;
  var SYNTH_BATCH_MAX = 10;
  var SYNTH_AV_COST = 4;
  var SYNTH_BOOK_COST = 3;
  var SYNTH_LOG_MAX = 30;
  var SYNTH_AV_CHAIN = [
    { grade: 'common',   next: 'uncommon', chance: 45, pity: 10 },
    { grade: 'uncommon', next: 'rare',     chance: 30, pity: 10 },
    { grade: 'rare',     next: 'epic',     chance: 18, pity: 10 },
    { grade: 'epic',     next: 'legend',   chance: 10, pity: 10 },
    { grade: 'legend',   next: 'hidden',   chance: 5,  pity: 10 }
  ];
  var SYNTH_BOOK_CHAIN = [
    { grade: 0, next: 1, chance: 45, pity: 10 },
    { grade: 1, next: 2, chance: 30, pity: 10 },
    { grade: 2, next: 3, chance: 18, pity: 10 },
    { grade: 3, next: 4, chance: 10, pity: 10 },
    { grade: 4, next: 5, chance: 5,  pity: 10 }   /* next 5 = 히든(스킬북 없음) -> 최고 등급 안내 */
  ];
  var UI = { tab: 'avatar', avGrade: 'common', bkGrade: 0, selAv: [], selBk: [], result: null, batch: null };

  function emptyPity() {
    var p = { av: {}, book: {} };
    SYNTH_AV_CHAIN.forEach(function (s) { p.av[s.grade] = 0; });
    SYNTH_BOOK_CHAIN.forEach(function (s) { p.book[s.grade] = 0; });
    return p;
  }
  function defaultSynth() { return { v: 1, seq: 0, box: [], books: {}, pity: emptyPity(), log: [] }; }
  function ensureSynth() { var s = ensure(); if (!s.synth) s.synth = defaultSynth(); return s.synth; }
  function newSid(st) {
    st.seq = (st.seq || 0) + 1;
    return 'sy' + nowOf(null).toString(36) + (st.seq).toString(36);
  }
  function avChainOf(grade) {
    for (var i = 0; i < SYNTH_AV_CHAIN.length; i++) if (SYNTH_AV_CHAIN[i].grade === grade) return SYNTH_AV_CHAIN[i];
    return null;
  }
  function activeBooks() { return (CONFIG.books && CONFIG.books.length) ? CONFIG.books : V90_BOOKS; }
  function bookOf(id) {
    var bs = activeBooks();
    for (var i = 0; i < bs.length; i++) if (bs[i].id === id) return bs[i];
    return null;
  }
  function bookCatalog() { return clone(activeBooks()); }
  function synthBookIdOfGrade(grade) {
    var bs = activeBooks();
    for (var i = 0; i < bs.length; i++) if (bs[i].grade === grade) return bs[i].id;
    return null;
  }

  function boxByGrade(grade) {
    var box = ensureSynth().box || [];
    if (!grade) return box.slice();
    return box.filter(function (x) { return x && x.rarity === grade; });
  }

  function synthAddAvatar(avatar) {
    if (!avatar || typeof avatar !== 'object') return null;
    var st = ensureSynth();
    if (!RARITIES[avatar.rarity]) return null;
    if (st.box.length >= SYNTH_BOX_MAX) return null;
    var a = clone(avatar);
    var sid = str(a.sid, 40);
    if (!sid || st.box.some(function (x) { return x.sid === sid; })) sid = newSid(st);
    a.sid = sid;
    st.box.push(a);
    persist();
    return clone(a);
  }
  function synthAddBook(bookId, n) {
    var b = bookOf(bookId); if (!b) return null;
    var add = Math.max(1, Math.floor(Number(n) || 1));
    var st = ensureSynth();
    st.books[b.id] = Math.min(9999, (st.books[b.id] || 0) + add);
    persist();
    return st.books[b.id];
  }
  function synthBookCount(bookId) { return Math.max(0, Math.floor(ensureSynth().books[bookId] || 0)); }
  function synthRemoveBook(bookId, n) {
    var st = ensureSynth(); var cur = Math.max(0, Math.floor(st.books[bookId] || 0));
    var take = Math.max(0, Math.floor(Number(n) || 0));
    if (take > cur) return false;
    if (cur - take <= 0) delete st.books[bookId]; else st.books[bookId] = cur - take;
    persist(); return true;
  }

  function synthAvGradeInfo() {
    var st = ensureSynth();
    return SYNTH_AV_CHAIN.map(function (c) {
      return {
        grade: c.grade, name: (RARITIES[c.grade] || {}).name || c.grade, color: (RARITIES[c.grade] || {}).color || '#cfd6e2',
        next: c.next, nextName: (RARITIES[c.next] || {}).name || c.next, nextColor: (RARITIES[c.next] || {}).color || '#cfd6e2',
        chance: c.chance, pityMax: c.pity, pity: Math.max(0, st.pity.av[c.grade] || 0), count: boxByGrade(c.grade).length
      };
    });
  }

  function synthBookGradeInfo() {
    var st = ensureSynth();
    var books = activeBooks();
    var out = [];
    for (var g = 0; g <= 4; g++) {
      var list = [], total = 0, spare = 0;
      for (var i = 0; i < books.length; i++) {
        var b = books[i]; if (b.grade !== g) continue;
        var c = Math.max(0, Math.floor(st.books[b.id] || 0));
        if (c < 1) continue;
        list.push({ id: b.id, name: b.name, skillName: b.skill || '', grade: g, count: c, spare: Math.max(0, c - 1), color: TIER_COLORS[g] });
        total += c; spare += Math.max(0, c - 1);
      }
      var nextOk = g < 4;
      out.push({
        grade: g, name: TIER_NAMES[g] || String(g), color: TIER_COLORS[g] || '#cfd6e2',
        next: g + 1, nextName: nextOk ? TIER_NAMES[g + 1] : '히든',
        chance: SYNTH_BOOK_CHAIN[g].chance, pityMax: SYNTH_BOOK_CHAIN[g].pity, pity: Math.max(0, st.pity.book[g] || 0),
        total: total, spare: spare, list: list, canCombine: nextOk
      });
    }
    return out;
  }

  /* 선택(UI) — [v90 원본] 06_ui.html synth-pick-av / synth-pick-book 핸들러 */
  function synthSetTab(kind) { UI.tab = (kind === 'book') ? 'book' : 'avatar'; UI.result = null; return UI.tab; }
  function synthSetAvGrade(grade) {
    if (RARITIES[grade] && grade !== 'hidden') { UI.avGrade = grade; UI.selAv = []; return true; }
    return false;
  }
  function synthSetBkGrade(grade) { UI.bkGrade = Math.max(0, Math.min(4, parseInt(grade, 10) || 0)); UI.selBk = []; return UI.bkGrade; }
  function synthPickAvatar(sid) {
    sid = str(sid, 40);
    var ix = UI.selAv.indexOf(sid);
    if (ix >= 0) { UI.selAv.splice(ix, 1); return { ok: true, action: 'removed', sel: UI.selAv.slice() }; }
    if (UI.selAv.length >= SYNTH_AV_COST) return { ok: false, reason: 'full', sel: UI.selAv.slice() };
    var av = null, box = ensureSynth().box;
    for (var i = 0; i < box.length; i++) if (box[i].sid === sid) { av = box[i]; break; }
    if (!av) return { ok: false, reason: 'missing', sel: UI.selAv.slice() };
    if (UI.selAv.length && av.rarity !== UI.avGrade) return { ok: false, reason: 'mixed', sel: UI.selAv.slice() };
    UI.avGrade = av.rarity; UI.selAv.push(sid);
    return { ok: true, action: 'added', sel: UI.selAv.slice() };
  }
  function synthPickBook(id) {
    id = str(id, 64);
    var info = synthBookGradeInfo()[UI.bkGrade == null ? 0 : UI.bkGrade];
    var row = null;
    (info ? info.list : []).forEach(function (x) { if (x.id === id) row = x; });
    if (!row) return { ok: false, reason: 'grade', sel: UI.selBk.slice() };
    var have = 0;
    for (var i = 0; i < UI.selBk.length; i++) if (UI.selBk[i] === id) have++;
    if (have > 0) { UI.selBk.splice(UI.selBk.indexOf(id), 1); return { ok: true, action: 'removed', sel: UI.selBk.slice() }; }
    if (UI.selBk.length >= SYNTH_BOOK_COST) return { ok: false, reason: 'full', sel: UI.selBk.slice() };
    if (have >= row.count) return { ok: false, reason: 'short', sel: UI.selBk.slice() };
    UI.selBk.push(id);
    return { ok: true, action: 'added', sel: UI.selBk.slice() };
  }
  /* v5.6.4: 합성 안전장치 훅 — 편성/원정/잠금(자물쇠) ON 영웅은 자동 선택·일괄 합성에서 무조건 제외 */
  function synthAvExcluded(av) {
    var h = hook('synthExcludeAvatar');
    if (typeof h !== 'function') return false;
    try { return !!h(av); } catch (e) { return false; }
  }
  function synthFillAvatars(grade) {
    if (grade) UI.avGrade = grade;
    var pool = boxByGrade(UI.avGrade || 'common').filter(function (x) { return !synthAvExcluded(x); });
    UI.selAv = pool.slice(0, SYNTH_AV_COST).map(function (x) { return x.sid; });
    return UI.selAv.slice();
  }
  function synthFillBooks(grade) {
    if (grade != null) UI.bkGrade = Math.max(0, Math.min(4, grade));
    var info = synthBookGradeInfo()[UI.bkGrade == null ? 0 : UI.bkGrade];
    if (!info) { UI.selBk = []; return []; }
    var picks = [], need = SYNTH_BOOK_COST;
    var rows = info.list.slice().sort(function (a, b) { return (b.spare - a.spare) || (a.count - b.count) || (a.id < b.id ? -1 : 1); });
    rows.forEach(function (r) { for (var i = 0; i < r.spare && need > 0; i++) { picks.push(r.id); need--; } });
    UI.selBk = picks.slice(0, SYNTH_BOOK_COST);
    return UI.selBk.slice();
  }
  function synthClearSelection() { UI.selAv = []; UI.selBk = []; return true; }
  function synthCloseResult() { UI.result = null; return true; }
  function synthCloseBatch() { if (UI.batch) UI.batch.open = false; UI.batch = null; return true; }

  /* 아바타 합성 1회 — [v90 원본] synthDoAvatars 그대로 */
  function synthDoAvatars(opts) {
    opts = opts || {};
    var st = ensureSynth();
    var sel = (UI.selAv || []).slice();
    if (sel.length !== SYNTH_AV_COST) return { ok: false, reason: 'need4' };
    var picked = [], grade = null, uniq = {};
    for (var i = 0; i < sel.length; i++) { if (uniq[sel[i]]) return { ok: false, reason: 'dup' }; uniq[sel[i]] = 1; }
    for (var j = 0; j < sel.length; j++) {
      var it = null;
      for (var k = 0; k < st.box.length; k++) if (st.box[k].sid === sel[j]) { it = st.box[k]; break; }
      if (!it) return { ok: false, reason: 'missing' };
      if (!grade) grade = it.rarity; else if (it.rarity !== grade) return { ok: false, reason: 'mixed' };
      picked.push(it);
    }
    var chain = avChainOf(grade);
    if (!chain) return { ok: false, reason: 'max' };
    st.box = st.box.filter(function (x) { return sel.indexOf(x.sid) < 0; });
    var p0 = Math.max(0, st.pity.av[grade] || 0);
    var forced = (p0 + 1 >= chain.pity);
    var rollRaw = rand01() * 100;
    var success = forced || rollRaw < chain.chance;
    var got = null, auto = null;
    if (success) {
      st.pity.av[grade] = 0;
      var mk = hook('makeAvatar');
      if (mk) { try { got = mk(chain.next, { kind: 'av', grade: grade, forced: forced }); } catch (e) { got = null; } }
      if (!got || typeof got !== 'object') got = { name: (RARITIES[chain.next] || {}).name || chain.next };
      got = clone(got);
      got.rarity = chain.next;
      if (!got.name) got.name = (RARITIES[chain.next] || {}).name || chain.next;
      got.sid = newSid(st);
      st.box.push(got);
      var aa = hook('autoAssignAvatar');
      if (aa) {
        try { auto = aa(clone(got), { grade: grade, next: chain.next, forced: forced }); } catch (e2) { auto = null; }
        if (auto && auto.placed) st.box = st.box.filter(function (x) { return x.sid !== got.sid; });
      }
    } else {
      st.pity.av[grade] = p0 + 1;
      st.box.push(picked[0]);   /* 실패 시 동일 등급 1장 반환 */
    }
    UI.selAv = [];
    var res = {
      ok: true, success: success, forced: forced, kind: 'av', grade: grade, next: success ? chain.next : grade,
      chance: chain.chance, pityBefore: p0, pityMax: chain.pity, pityAfter: Math.max(0, st.pity.av[grade] || 0),
      roll: Math.round(rollRaw * 10) / 10,
      name: success ? got.name : (picked[0].name || ''), rarity: success ? chain.next : grade,
      avatar: success ? clone(got) : clone(picked[0]),
      auto: (success && auto && auto.placed) ? { slot: auto.slot || '', label: auto.label || '', swappedOut: auto.swappedOut || '', msg: auto.msg || '' } : null
    };
    st.log.push({ t: nowOf(null), ok: success, kind: 'av', grade: grade, next: res.next, name: res.name, rarity: res.rarity });
    if (st.log.length > SYNTH_LOG_MAX) st.log = st.log.slice(-SYNTH_LOG_MAX);
    UI.result = res;
    persist();
    try { var onS = hook('onSynth'); if (onS) onS(clone(res)); } catch (e3) {}
    return res;
  }

  /* 스킬북 합성 1회 — [v90 원본] synthDoBooks 그대로 */
  function synthDoBooks(opts) {
    opts = opts || {};
    var st = ensureSynth();
    var sel = (UI.selBk || []).slice();
    if (sel.length !== SYNTH_BOOK_COST) return { ok: false, reason: 'need3' };
    var need = {}, grade = null;
    for (var i = 0; i < sel.length; i++) {
      var b = bookOf(sel[i]); if (!b) return { ok: false, reason: 'missing' };
      if (grade === null) grade = b.grade; else if (b.grade !== grade) return { ok: false, reason: 'mixed' };
      need[sel[i]] = (need[sel[i]] || 0) + 1;
    }
    var ks = Object.keys(need);
    for (var k = 0; k < ks.length; k++) { if ((st.books[ks[k]] || 0) < need[ks[k]]) return { ok: false, reason: 'short' }; }
    if (grade >= 4) return { ok: false, reason: 'max' };
    var chain = SYNTH_BOOK_CHAIN[grade];
    ks.forEach(function (id) { st.books[id] = (st.books[id] || 0) - need[id]; if (st.books[id] <= 0) delete st.books[id]; });
    var p0 = Math.max(0, st.pity.book[grade] || 0);
    var forced = (p0 + 1 >= chain.pity);
    var rollRaw = rand01() * 100;
    var success = forced || rollRaw < chain.chance;
    var got = null;
    if (success) {
      st.pity.book[grade] = 0;
      var pool = activeBooks().filter(function (x) { return x.grade === chain.next; });
      if (!pool.length) pool = [{ id: 'book_g' + chain.next, name: TIER_NAMES[chain.next] + ' 스킬북', skill: '', grade: chain.next }];
      got = pool[Math.floor(rand01() * pool.length)] || pool[0];
      st.books[got.id] = (st.books[got.id] || 0) + 1;
    } else {
      st.pity.book[grade] = p0 + 1;
      st.books[sel[0]] = (st.books[sel[0]] || 0) + 1;   /* 실패 시 동일 등급 1권 반환 */
    }
    UI.selBk = [];
    var firstBook = bookOf(sel[0]);
    var res = {
      ok: true, success: success, forced: forced, kind: 'book', grade: grade, next: success ? chain.next : grade,
      chance: chain.chance, pityBefore: p0, pityMax: chain.pity, pityAfter: Math.max(0, st.pity.book[grade] || 0),
      roll: Math.round(rollRaw * 10) / 10,
      name: success ? got.name : (firstBook ? firstBook.name : ''), bookId: success ? got.id : sel[0], rarity: success ? chain.next : grade
    };
    st.log.push({ t: nowOf(null), ok: success, kind: 'book', grade: grade, next: res.next, name: res.name, rarity: res.rarity });
    if (st.log.length > SYNTH_LOG_MAX) st.log = st.log.slice(-SYNTH_LOG_MAX);
    UI.result = res;
    persist();
    try { var onS = hook('onSynth'); if (onS) onS(clone(res)); } catch (e3) {}
    return res;
  }

  /* 일괄 합성 (아바타) — 같은 등급 4장씩 최대 10회(40장) [v90 원본] synthBatchAvatars */
  function synthBatchAvatars(grade, maxRounds, opts) {
    grade = grade || UI.avGrade || 'common';
    var chain = avChainOf(grade);
    if (!chain) return { ok: false, reason: 'max' };
    var cap = (maxRounds == null) ? SYNTH_BATCH_MAX : Math.max(1, Math.min(SYNTH_BATCH_MAX, Math.floor(maxRounds) || SYNTH_BATCH_MAX));
    var used = {}, results = [], roundN = 0, okN = 0, failN = 0, forcedN = 0, autoN = 0;
    for (var r = 1; r <= cap; r++) {
      var avail = boxByGrade(grade).filter(function (x) { return !used[x.sid] && !synthAvExcluded(x); });
      if (avail.length < SYNTH_AV_COST) break;
      var four = avail.slice(0, SYNTH_AV_COST).map(function (x) { return x.sid; });
      four.forEach(function (sid) { used[sid] = 1; });
      UI.selAv = four;
      var one = synthDoAvatars(opts);
      if (!one || !one.ok) break;
      roundN++;
      if (one.success) { okN++; if (one.auto) autoN++; } else failN++;
      if (one.forced) forcedN++;
      results.push(one);
    }
    UI.selAv = [];
    var remainPool = boxByGrade(grade);
    var batch = {
      open: true, kind: 'av', grade: grade, gradeName: (RARITIES[grade] || {}).name || grade,
      next: chain.next, nextName: (RARITIES[chain.next] || {}).name || chain.next,
      results: results, rounds: roundN, okN: okN, failN: failN, forcedN: forcedN, autoN: autoN,
      remaining: remainPool.length, maxRounds: cap, need: SYNTH_AV_COST
    };
    UI.batch = batch;
    return { ok: roundN > 0, reason: roundN > 0 ? '' : 'need4', batch: batch, rounds: roundN, results: results };
  }

  /* 일괄 합성 (스킬북) — 같은 등급 3권씩(여분 우선) 최대 10회(30권) [v90 원본] synthBatchBooks */
  function synthBatchBooks(grade, maxRounds, opts) {
    if (grade == null) grade = (UI.bkGrade == null ? 0 : UI.bkGrade);
    grade = Math.max(0, Math.min(4, grade));
    if (grade >= 4) return { ok: false, reason: 'max' };
    var chain = SYNTH_BOOK_CHAIN[grade];
    var cap = (maxRounds == null) ? SYNTH_BATCH_MAX : Math.max(1, Math.min(SYNTH_BATCH_MAX, Math.floor(maxRounds) || SYNTH_BATCH_MAX));
    var results = [], roundN = 0, okN = 0, failN = 0, forcedN = 0;
    for (var r = 1; r <= cap; r++) {
      var info = synthBookGradeInfo()[grade];
      if (!info) break;
      var rows = info.list.slice().sort(function (a, b) { return (b.spare - a.spare) || (a.count - b.count) || (a.id < b.id ? -1 : 1); });
      var picks = [], need = SYNTH_BOOK_COST;
      rows.forEach(function (row) { for (var i = 0; i < row.spare && need > 0; i++) { picks.push(row.id); need--; } });
      if (picks.length < SYNTH_BOOK_COST) break;
      UI.selBk = picks.slice(0, SYNTH_BOOK_COST);
      var one = synthDoBooks(opts);
      if (!one || !one.ok) break;
      roundN++;
      if (one.success) okN++; else failN++;
      if (one.forced) forcedN++;
      results.push(one);
    }
    UI.selBk = [];
    var info2 = synthBookGradeInfo()[grade];
    var remainSpare = info2 ? info2.spare : 0;
    var batch = {
      open: true, kind: 'book', grade: grade, gradeName: TIER_NAMES[grade] || String(grade),
      next: chain.next, nextName: TIER_NAMES[Math.min(4, chain.next)] || (chain.next >= 5 ? '히든' : ''),
      results: results, rounds: roundN, okN: okN, failN: failN, forcedN: forcedN, autoN: 0,
      remaining: remainSpare, maxRounds: cap, need: SYNTH_BOOK_COST
    };
    UI.batch = batch;
    return { ok: roundN > 0, reason: roundN > 0 ? '' : 'need3', batch: batch, rounds: roundN, results: results };
  }

  function synthSetPity(kind, grade, n) {
    var st = ensureSynth();
    var v = Math.max(0, Math.min(999, Math.floor(Number(n) || 0)));
    if (kind === 'book') { if (!Object.prototype.hasOwnProperty.call(st.pity.book, grade)) return null; st.pity.book[grade] = v; }
    else { if (!Object.prototype.hasOwnProperty.call(st.pity.av, grade)) return null; st.pity.av[grade] = v; }
    persist();
    return clone(st.pity);
  }
  function synthClearPity() { S.synth.pity = emptyPity(); persist(); return clone(S.synth.pity); }
  function synthClearBox() { S.synth.box = []; persist(); return 0; }
  function synthReset() { S.synth = defaultSynth(); UI = { tab: 'avatar', avGrade: 'common', bkGrade: 0, selAv: [], selBk: [], result: null, batch: null }; persist(); return S.synth; }
  function synthState() { return clone(ensureSynth()); }
  function synthResult() { return clone(UI.result); }
  function synthBatch() { return clone(UI.batch); }
  function synthSelection() { return { tab: UI.tab, avGrade: UI.avGrade, bkGrade: UI.bkGrade, selAv: UI.selAv.slice(), selBk: UI.selBk.slice() }; }

  /* ─────────────────────────────────────────────────────────────────────────
     5. 일일 퀘스트 (quest)
        [v90 원본] data_20261227_daily_quest_engine/daily_quest_engine.js (VERSION 1.0.0-v89)
          + BIBLE 2026-12-27 잠금 규칙(#37925~#38065 · #38151~#38164)
        · 상태는 모듈 저장 상태 S.quest 하나 (engine 의 state 인자 제거 -> 모듈 내부 상태)
        · 후보/보상 문구는 [3D 명칭] rename 적용 (태초의 섬 · 잿빛 지하묘지 · 루멘 · 드라크로스 · 피의 모르가스)
        · zone id 는 engine 원문 그대로(talking_island · gludio ...) + objective.zone3d 로 3D 맵 id 동봉
     ───────────────────────────────────────────────────────────────────────── */
  /* [v90 원본] daily_quest_engine.js 잠금 상수 · 보상표 (3D 명칭 개명 적용) */
  var QUEST_GRADE_ORDER = ["common", "uncommon", "rare", "epic", "legend", "hidden"];
  var Q_GRADE_INFO = {"common": {"key": "common", "name": "일반", "rank": 0, "weightBp": 4500, "weightPct": 45, "durationHours": 2, "color": "#cfd6e2", "luckyPips": 1, "jackpot": {"num": 1, "den": 6}}, "uncommon": {"key": "uncommon", "name": "매직", "rank": 1, "weightBp": 3500, "weightPct": 35, "durationHours": 4, "color": "#5fe08a", "luckyPips": 2, "jackpot": {"num": 2, "den": 6}}, "rare": {"key": "rare", "name": "희귀", "rank": 2, "weightBp": 1500, "weightPct": 15, "durationHours": 8, "color": "#4aa2ff", "luckyPips": 3, "jackpot": {"num": 3, "den": 6}}, "epic": {"key": "epic", "name": "영웅", "rank": 3, "weightBp": 400, "weightPct": 4, "durationHours": 12, "color": "#ff4d57", "luckyPips": 4, "jackpot": {"num": 4, "den": 6}}, "legend": {"key": "legend", "name": "전설", "rank": 4, "weightBp": 95, "weightPct": 0.95, "durationHours": 24, "color": "#c07cff", "luckyPips": 5, "jackpot": {"num": 5, "den": 6}}, "hidden": {"key": "hidden", "name": "히든", "rank": 5, "weightBp": 5, "weightPct": 0.05, "durationHours": 24, "color": "#ffd25a", "luckyPips": 6, "jackpot": {"num": 6, "den": 6}}};
  var JACKPOT_LADDER = {"common": {"num": 1, "den": 6}, "uncommon": {"num": 2, "den": 6}, "rare": {"num": 3, "den": 6}, "epic": {"num": 4, "den": 6}, "legend": {"num": 5, "den": 6}, "hidden": {"num": 6, "den": 6}};
  var BOOK_GRADE_NAMES = ["일반", "매직", "희귀", "영웅", "전설"];
  var SUMMON_SCROLL_KINDS = {"normal": {"kind": "normal", "name": "일반 소환권", "grade": "common", "gameKey": "normal"}, "high": {"kind": "high", "name": "고급 소환권", "grade": "uncommon", "gameKey": "high"}, "rare": {"kind": "rare", "name": "희귀 소환권", "grade": "rare", "gameKey": "hero"}};
  var FORBIDDEN_SCROLL_NAMES = ["영웅 소환권", "전설 소환권", "히든 소환권"];
  var ROLE_ORDER = ["leader", "party", "chief", "member"];
  var ROLE_INFO = {"leader": {"key": "leader", "name": "리더"}, "party": {"key": "party", "name": "파티원"}, "chief": {"key": "chief", "name": "조장"}, "member": {"key": "member", "name": "조원"}};
  var QUEST_ZONES = [{"id": "talking_island", "name": "말하는 섬 들판", "name3d": "태초의 섬", "map3d": "island", "mark": "①"}, {"id": "gludio", "name": "글루디오 던전", "name3d": "잿빛 지하묘지", "map3d": "catacomb", "mark": "②"}, {"id": "giran", "name": "기란 성채 폐허", "name3d": "백은의 성채 폐허", "map3d": null, "mark": "⑤"}, {"id": "dragon_valley", "name": "용의 계곡", "name3d": "적룡의 협곡", "map3d": null, "mark": "⑥"}, {"id": "tower_of_ominous", "name": "오만의 탑", "name3d": "천상의 첨탑", "map3d": null, "mark": "⑦"}, {"id": "abyss_valley", "name": "심연의 제단", "name3d": "심연의 성소", "map3d": null, "mark": "⑧"}];
  var METRIC_INFO = {"kills": {"key": "kills", "name": "처치 수", "unit": "마리", "event": "몬스터 처치 시 +1"}, "no_potion_kills": {"key": "no_potion_kills", "name": "무물약 처치 수", "unit": "마리", "event": "물약 미복용 상태로 처치한 수 (물약 복용 시 0으로 리셋)"}, "solo_kills": {"key": "solo_kills", "name": "솔로 처치 수", "unit": "마리", "event": "동료 없이(솔로) 처치 시 +1"}, "no_death_kills": {"key": "no_death_kills", "name": "노데스 처치 수", "unit": "마리", "event": "사망 없이 처치한 수 (사망 시 0으로 리셋)"}, "elite_kills": {"key": "elite_kills", "name": "정예 처치 수", "unit": "마리", "event": "정예 몬스터 처치 시 +1"}, "boss_clears": {"key": "boss_clears", "name": "보스 처치 수", "unit": "마리", "event": "지역 보스 처치 시 +1"}, "boss_clear_sec": {"key": "boss_clear_sec", "name": "보스 처치 제한시간", "unit": "초", "event": "보스 첫 타격~처치까지 걸린 시간(초) ≤ target 이면 달성"}, "aden_earned": {"key": "aden_earned", "name": "루멘 획득량", "unit": "루멘", "event": "사냥으로 얻은 루멘 누적"}, "enchant_success": {"key": "enchant_success", "name": "강화 성공 횟수", "unit": "회", "event": "장비 강화 성공 시 +1"}};
  var LOCKED_ADEN = {"common": 800, "uncommon": 2000, "rare": 4000, "epic": 7500, "legend": 12000, "hidden": 25000};
  var LOCKED_HOURS = {"common": 2, "uncommon": 4, "rare": 8, "epic": 12, "legend": 24, "hidden": 24};
  var LOCKED_WEIGHT_BP = {"common": 4500, "uncommon": 3500, "rare": 1500, "epic": 400, "legend": 95, "hidden": 5};
  var QUEST_POOL = [
    {"id": "c_kill_30", "grade": "common", "metric": "kills", "target": 30, "unit": "마리", "zone": "talking_island", "zone3d": "island", "title": "들판 몬스터 30마리 처치", "desc": "태초의 섬에서 몬스터를 30마리 처치", "titleV90": "들판 몬스터 30마리 처치", "descV90": "말하는 섬 들판에서 몬스터를 30마리 처치"},
    {"id": "c_kill_45", "grade": "common", "metric": "kills", "target": 45, "unit": "마리", "title": "몬스터 45마리 처치", "desc": "어느 사냥터에서든 몬스터를 45마리 처치", "titleV90": "몬스터 45마리 처치", "descV90": "어느 사냥터에서든 몬스터를 45마리 처치"},
    {"id": "c_aden_500", "grade": "common", "metric": "aden_earned", "target": 500, "unit": "루멘", "title": "루멘 500 벌기", "desc": "사냥으로 루멘을 500 모으기", "titleV90": "아덴 500 벌기", "descV90": "사냥으로 아덴을 500 모으기"},
    {"id": "c_no_death_15", "grade": "common", "metric": "no_death_kills", "target": 15, "unit": "마리", "title": "죽지 않고 15마리 처치", "desc": "한 번도 쓰러지지 않고 몬스터를 15마리 처치", "titleV90": "죽지 않고 15마리 처치", "descV90": "한 번도 쓰러지지 않고 몬스터를 15마리 처치"},
    {"id": "c_elite_1", "grade": "common", "metric": "elite_kills", "target": 1, "unit": "마리", "title": "정예 몬스터 1마리 처치", "desc": "정예 몬스터를 1마리 처치", "titleV90": "정예 몬스터 1마리 처치", "descV90": "정예 몬스터를 1마리 처치"},
    {"id": "c_kill_gludio_25", "grade": "common", "metric": "kills", "target": 25, "unit": "마리", "zone": "gludio", "zone3d": "catacomb", "title": "잿빛 지하묘지 25마리 처치", "desc": "잿빛 지하묘지에서 몬스터를 25마리 처치", "titleV90": "글루디오 25마리 처치", "descV90": "글루디오 던전에서 몬스터를 25마리 처치"},
    {"id": "u_no_potion_20", "grade": "uncommon", "metric": "no_potion_kills", "target": 20, "unit": "마리", "title": "물약 없이 20마리 처치", "desc": "물약을 하나도 쓰지 않고 몬스터를 20마리 처치", "titleV90": "물약 없이 20마리 처치", "descV90": "물약을 하나도 쓰지 않고 몬스터를 20마리 처치"},
    {"id": "u_solo_25", "grade": "uncommon", "metric": "solo_kills", "target": 25, "unit": "마리", "title": "혼자서 25마리 처치", "desc": "동료 없이 혼자서 몬스터를 25마리 처치", "titleV90": "혼자서 25마리 처치", "descV90": "동료 없이 혼자서 몬스터를 25마리 처치"},
    {"id": "u_no_death_25", "grade": "uncommon", "metric": "no_death_kills", "target": 25, "unit": "마리", "title": "노데스 25마리 처치", "desc": "한 번도 쓰러지지 않고 몬스터를 25마리 처치", "titleV90": "노데스 25마리 처치", "descV90": "한 번도 쓰러지지 않고 몬스터를 25마리 처치"},
    {"id": "u_elite_2", "grade": "uncommon", "metric": "elite_kills", "target": 2, "unit": "마리", "title": "정예 2마리 처치", "desc": "정예 몬스터를 2마리 처치", "titleV90": "정예 2마리 처치", "descV90": "정예 몬스터를 2마리 처치"},
    {"id": "u_aden_1200", "grade": "uncommon", "metric": "aden_earned", "target": 1200, "unit": "루멘", "title": "루멘 1,200 벌기", "desc": "사냥으로 루멘을 1,200 모으기", "titleV90": "아덴 1,200 벌기", "descV90": "사냥으로 아덴을 1,200 모으기"},
    {"id": "u_enchant_1", "grade": "uncommon", "metric": "enchant_success", "target": 1, "unit": "회", "title": "장비 강화 1회 성공", "desc": "장비 강화를 1회 성공시키기", "titleV90": "장비 강화 1회 성공", "descV90": "장비 강화를 1회 성공시키기"},
    {"id": "r_solo_35", "grade": "rare", "metric": "solo_kills", "target": 35, "unit": "마리", "title": "솔로로 35마리 처치", "desc": "동료 없이 혼자서 몬스터를 35마리 처치", "titleV90": "솔로로 35마리 처치", "descV90": "동료 없이 혼자서 몬스터를 35마리 처치"},
    {"id": "r_no_death_30", "grade": "rare", "metric": "no_death_kills", "target": 30, "unit": "마리", "title": "노데스로 30마리 처치", "desc": "한 번도 쓰러지지 않고 몬스터를 30마리 처치", "titleV90": "노데스로 30마리 처치", "descV90": "한 번도 쓰러지지 않고 몬스터를 30마리 처치"},
    {"id": "r_elite_4", "grade": "rare", "metric": "elite_kills", "target": 4, "unit": "마리", "title": "정예 4마리 처치", "desc": "정예 몬스터를 4마리 처치", "titleV90": "정예 4마리 처치", "descV90": "정예 몬스터를 4마리 처치"},
    {"id": "r_boss_1", "grade": "rare", "metric": "boss_clears", "target": 1, "unit": "마리", "title": "지역 보스 1마리 처치", "desc": "지역 보스를 1마리 처치", "titleV90": "지역 보스 1마리 처치", "descV90": "지역 보스를 1마리 처치"},
    {"id": "r_aden_2500", "grade": "rare", "metric": "aden_earned", "target": 2500, "unit": "루멘", "title": "루멘 2,500 벌기", "desc": "사냥으로 루멘을 2,500 모으기", "titleV90": "아덴 2,500 벌기", "descV90": "사냥으로 아덴을 2,500 모으기"},
    {"id": "r_enchant_2", "grade": "rare", "metric": "enchant_success", "target": 2, "unit": "회", "title": "장비 강화 2회 성공", "desc": "장비 강화를 2회 성공시키기", "titleV90": "장비 강화 2회 성공", "descV90": "장비 강화를 2회 성공시키기"},
    {"id": "r_kill_giran_30", "grade": "rare", "metric": "kills", "target": 30, "unit": "마리", "zone": "giran", "zone3d": null, "minLevel": 17, "title": "백은의 성채 폐허 30마리 처치", "desc": "백은의 성채 폐허에서 몬스터를 30마리 처치", "titleV90": "기란 폐허 30마리 처치", "descV90": "기란 성채 폐허에서 몬스터를 30마리 처치"},
    {"id": "e_no_death_45", "grade": "epic", "metric": "no_death_kills", "target": 45, "unit": "마리", "title": "노데스로 45마리 처치", "desc": "한 번도 쓰러지지 않고 몬스터를 45마리 처치", "titleV90": "노데스로 45마리 처치", "descV90": "한 번도 쓰러지지 않고 몬스터를 45마리 처치"},
    {"id": "e_solo_50", "grade": "epic", "metric": "solo_kills", "target": 50, "unit": "마리", "title": "솔로로 50마리 처치", "desc": "동료 없이 혼자서 몬스터를 50마리 처치", "titleV90": "솔로로 50마리 처치", "descV90": "동료 없이 혼자서 몬스터를 50마리 처치"},
    {"id": "e_boss_2", "grade": "epic", "metric": "boss_clears", "target": 2, "unit": "마리", "title": "지역 보스 2마리 처치", "desc": "지역 보스를 2마리 처치", "titleV90": "지역 보스 2마리 처치", "descV90": "지역 보스를 2마리 처치"},
    {"id": "e_boss_60s", "grade": "epic", "metric": "boss_clear_sec", "target": 60, "unit": "초", "title": "지역 보스 60초 컷", "desc": "지역 보스를 60초 안에 처치", "titleV90": "지역 보스 60초 컷", "descV90": "지역 보스를 60초 안에 처치"},
    {"id": "e_elite_6", "grade": "epic", "metric": "elite_kills", "target": 6, "unit": "마리", "title": "정예 6마리 처치", "desc": "정예 몬스터를 6마리 처치", "titleV90": "정예 6마리 처치", "descV90": "정예 몬스터를 6마리 처치"},
    {"id": "e_aden_4500", "grade": "epic", "metric": "aden_earned", "target": 4500, "unit": "루멘", "title": "루멘 4,500 벌기", "desc": "사냥으로 루멘을 4,500 모으기", "titleV90": "아덴 4,500 벌기", "descV90": "사냥으로 아덴을 4,500 모으기"},
    {"id": "l_morgas_60s", "grade": "legend", "metric": "boss_clear_sec", "target": 60, "unit": "초", "zone": "gludio", "zone3d": "catacomb", "boss": "skeleton_lord", "boss3d": "morgas_boss", "minLevel": 8, "title": "피의 모르가스 60초 컷", "desc": "잿빛 지하묘지 보스 피의 모르가스를 60초 안에 처치", "titleV90": "해골 군주 모르가스 60초 컷", "descV90": "글루디오 던전 보스 해골 군주 모르가스를 60초 안에 처치"},
    {"id": "l_no_death_60", "grade": "legend", "metric": "no_death_kills", "target": 60, "unit": "마리", "title": "노데스로 60마리 처치", "desc": "한 번도 쓰러지지 않고 몬스터를 60마리 처치", "titleV90": "노데스로 60마리 처치", "descV90": "한 번도 쓰러지지 않고 몬스터를 60마리 처치"},
    {"id": "l_boss_3", "grade": "legend", "metric": "boss_clears", "target": 3, "unit": "마리", "title": "지역 보스 3마리 처치", "desc": "지역 보스를 3마리 처치", "titleV90": "지역 보스 3마리 처치", "descV90": "지역 보스를 3마리 처치"},
    {"id": "l_solo_70", "grade": "legend", "metric": "solo_kills", "target": 70, "unit": "마리", "title": "솔로로 70마리 처치", "desc": "동료 없이 혼자서 몬스터를 70마리 처치", "titleV90": "솔로로 70마리 처치", "descV90": "동료 없이 혼자서 몬스터를 70마리 처치"},
    {"id": "l_elite_8", "grade": "legend", "metric": "elite_kills", "target": 8, "unit": "마리", "title": "정예 8마리 처치", "desc": "정예 몬스터를 8마리 처치", "titleV90": "정예 8마리 처치", "descV90": "정예 몬스터를 8마리 처치"},
    {"id": "l_aden_8000", "grade": "legend", "metric": "aden_earned", "target": 8000, "unit": "루멘", "title": "루멘 8,000 벌기", "desc": "사냥으로 루멘을 8,000 모으기", "titleV90": "아덴 8,000 벌기", "descV90": "사냥으로 아덴을 8,000 모으기"},
    {"id": "h_no_death_100", "grade": "hidden", "metric": "no_death_kills", "target": 100, "unit": "마리", "title": "노데스로 100마리 처치", "desc": "한 번도 쓰러지지 않고 몬스터를 100마리 처치", "titleV90": "노데스로 100마리 처치", "descV90": "한 번도 쓰러지지 않고 몬스터를 100마리 처치"},
    {"id": "h_boss_5", "grade": "hidden", "metric": "boss_clears", "target": 5, "unit": "마리", "title": "지역 보스 5마리 처치", "desc": "지역 보스를 5마리 처치", "titleV90": "지역 보스 5마리 처치", "descV90": "지역 보스를 5마리 처치"},
    {"id": "h_elite_12", "grade": "hidden", "metric": "elite_kills", "target": 12, "unit": "마리", "title": "정예 12마리 처치", "desc": "정예 몬스터를 12마리 처치", "titleV90": "정예 12마리 처치", "descV90": "정예 몬스터를 12마리 처치"},
    {"id": "h_aden_15000", "grade": "hidden", "metric": "aden_earned", "target": 15000, "unit": "루멘", "title": "루멘 15,000 벌기", "desc": "사냥으로 루멘을 15,000 모으기", "titleV90": "아덴 15,000 벌기", "descV90": "사냥으로 아덴을 15,000 모으기"},
    {"id": "h_antaras_60s", "grade": "hidden", "metric": "boss_clear_sec", "target": 60, "unit": "초", "zone": "dragon_valley", "zone3d": null, "boss": "antaras", "boss3d": null, "minLevel": 93, "sealed": true, "title": "드라크로스 60초 컷", "desc": "고대 드래곤 드라크로스를 60초 안에 처치", "titleV90": "안타라스 60초 컷", "descV90": "고대 드레이크 안타라스를 60초 안에 처치"},
    {"id": "h_antaras_solo", "grade": "hidden", "metric": "boss_clears", "target": 1, "unit": "마리", "zone": "dragon_valley", "zone3d": null, "boss": "antaras", "boss3d": null, "minLevel": 93, "sealed": true, "title": "드라크로스 솔로 처치", "desc": "고대 드래곤 드라크로스를 혼자서 처치", "titleV90": "안타라스 솔로 처치", "descV90": "고대 드레이크 안타라스를 혼자서 처치"}
  ];
  var REWARD_TABLE = {"common": {"aden": 800, "items": [{"id": "potion_red", "name": "빨간 물약", "type": "potion", "grade": "common", "qty": 3}, {"id": "summon_normal", "name": "일반 소환권", "type": "summon_scroll", "scrollKind": "normal", "grade": "common", "qty": 1}]}, "uncommon": {"aden": 2000, "items": [{"id": "potion_green", "name": "초록 물약", "type": "potion", "grade": "uncommon", "qty": 2}, {"id": "enchant_scroll", "name": "데이/젤 주문서", "type": "enchant_scroll", "scrollType": "random", "grade": "common", "qty": 1}, {"id": "summon_high", "name": "고급 소환권", "type": "summon_scroll", "scrollKind": "high", "grade": "uncommon", "qty": 1}, {"id": "skill_book", "name": "일반 스킬북", "type": "skill_book", "bookGrade": 0, "grade": "common", "qty": 1}]}, "rare": {"aden": 4000, "items": [{"id": "enchant_scroll", "name": "데이/젤 주문서", "type": "enchant_scroll", "scrollType": "random", "grade": "common", "qty": 1}, {"id": "summon_rare", "name": "희귀 소환권", "type": "summon_scroll", "scrollKind": "rare", "grade": "rare", "qty": 1}, {"id": "equip_rare", "name": "희귀 장비", "type": "equipment", "equipGrade": "rare", "grade": "rare", "qty": 1}, {"id": "skill_book", "name": "매직 스킬북", "type": "skill_book", "bookGrade": 1, "grade": "uncommon", "qty": 1}]}, "epic": {"aden": 7500, "items": [{"id": "blessed_scroll", "name": "축복 데이/젤 주문서", "type": "blessed_scroll", "scrollType": "random", "grade": "epic", "qty": 1}, {"id": "summon_rare", "name": "희귀 소환권", "type": "summon_scroll", "scrollKind": "rare", "grade": "rare", "qty": 1}, {"id": "equip_epic", "name": "영웅 장비", "type": "equipment", "equipGrade": "epic", "grade": "epic", "qty": 1}, {"id": "skill_book", "name": "희귀 스킬북", "type": "skill_book", "bookGrade": 2, "grade": "rare", "qty": 1}]}, "legend": {"aden": 12000, "items": [{"id": "enchant_scroll_weapon", "name": "무기 마법 주문서(데이)", "type": "enchant_scroll", "scrollType": "weapon", "grade": "common", "qty": 2}, {"id": "summon_rare", "name": "희귀 소환권", "type": "summon_scroll", "scrollKind": "rare", "grade": "rare", "qty": 2}, {"id": "equip_legend", "name": "전설 장비", "type": "equipment", "equipGrade": "legend", "grade": "legend", "qty": 1}, {"id": "skill_book", "name": "영웅 스킬북", "type": "skill_book", "bookGrade": 3, "grade": "epic", "qty": 1}]}, "hidden": {"aden": 25000, "items": [{"id": "equip_legend_plus", "name": "전설+ 장비", "type": "equipment", "equipGrade": "legend_plus", "grade": "legend", "qty": 1}, {"id": "revive_scroll", "name": "부활 주문서", "type": "revive_scroll", "grade": "legend", "qty": 1}, {"id": "skill_book", "name": "전설 스킬북", "type": "skill_book", "bookGrade": 4, "grade": "legend", "qty": 1}, {"id": "hidden_passive_ticket", "name": "히든 패시브권", "type": "hidden_passive_ticket", "grade": "hidden", "qty": 1}]}};

  var HOUR_MS = 3600 * 1000;
  var DAY_MS = 24 * HOUR_MS;
  var KST_OFFSET_MS = 9 * HOUR_MS;
  var DAILY_CANDIDATES = 5;          /* [v90 원본] 매일 00:00 KST 후보 5장 */
  var DAILY_LIMIT = 3;               /* [v90 원본] 하루 최대 3개 하사 */
  var PER_CHARACTER_LIMIT = 0;       /* [v90 원본] 0 = 제한 없음 (한 캐릭터에 3개 몰아주기) */
  var JACKPOT_MULTIPLIER = 3;        /* [v90 원본] 대박 x3 (등급 점프 없음) */
  var EQUIP_PLUS_HIDDEN_PCT = 10;    /* [v90 원본] '전설+ 장비' 중 히든 등급 확률 % */
  var BASE_SCALE = { aden: 1.0, item: 0.6 };  /* [v90 원본] 루멘 1.0x · 아이템 0.6x (표 수치는 적용 완료값) */
  var ZONE_3D_TO_QUEST_ZONE = { island: 'talking_island', catacomb: 'gludio' };  /* [3D 보강] 3D 맵 id -> engine zone id */
  var ZONE_IDS = QUEST_ZONES.map(function (z) { return z.id; });
  var QUEST_BY_ID = {};
  QUEST_POOL.forEach(function (q) { QUEST_BY_ID[q.id] = q; });

  function qPad2(n) { return (n < 10 ? '0' : '') + n; }
  function qToMs(ts) {
    if (ts === null || ts === undefined) return nowOf(null);
    if (ts instanceof Date) return ts.getTime();
    if (typeof ts === 'number') return ts;
    if (typeof ts === 'string') { var n = Number(ts); if (!isNaN(n)) return n; var p = Date.parse(ts); if (!isNaN(p)) return p; }
    return nowOf(null);
  }
  function qDayKeyKST(ts) {
    var d = new Date(qToMs(ts) + KST_OFFSET_MS);
    return d.getUTCFullYear() + '-' + qPad2(d.getUTCMonth() + 1) + '-' + qPad2(d.getUTCDate());
  }
  function qDayBoundsKST(dayKeyOrTs) {
    var dk = (typeof dayKeyOrTs === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(dayKeyOrTs)) ? dayKeyOrTs : qDayKeyKST(dayKeyOrTs);
    var p = dk.split('-');
    var start = Date.UTC(+p[0], +p[1] - 1, +p[2], 0, 0, 0) - KST_OFFSET_MS;
    return { dayKey: dk, start: start, end: start + DAY_MS };
  }
  function qMsUntilReset(ts) { var now = qToMs(ts); return qDayBoundsKST(qDayKeyKST(now)).end - now; }
  function qNextResetInfo(ts) {
    var now = qToMs(ts); var b = qDayBoundsKST(qDayKeyKST(now));
    return { dayKey: b.dayKey, resetAt: b.end, remainingMs: b.end - now, nextDayKey: qDayKeyKST(b.end) };
  }
  function qFormatRemaining(ms) {
    var m = Math.max(0, Math.floor((+ms || 0) / 60000)); var h = Math.floor(m / 60);
    return qPad2(h) + ':' + qPad2(m % 60);
  }

  /* 결정론적 RNG — 날짜 시드 고정(같은 날 재접속해도 같은 후보 5장) [v90 원본] */
  function qHash32(s) {
    s = String(s);
    var h = 1779033703 ^ s.length;
    for (var i = 0; i < s.length; i++) {
      h = Math.imul(h ^ s.charCodeAt(i), 3432918353);
      h = (h << 13) | (h >>> 19);
    }
    h = Math.imul(h ^ (h >>> 16), 2246822507);
    h = Math.imul(h ^ (h >>> 13), 3266489909);
    return (h ^ (h >>> 16)) >>> 0;
  }
  function qMulberry32(seed) {
    var a = seed >>> 0;
    return function () {
      a = (a + 0x6D2B79F5) | 0;
      var t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  function qSeedForDay(dayKey) { return qHash32('jiu-daily-quest|' + dayKey); }
  function qClamp01(r) { r = +r; if (!(r >= 0)) return 0; if (r >= 1) return 0.999999999; return r; }

  function qGradeIndexOf(g) { return QUEST_GRADE_ORDER.indexOf(g); }
  function qGradeRank(g) { var info = Q_GRADE_INFO[g]; return info ? info.rank : -1; }
  function qGradeNameOf(g) { var info = Q_GRADE_INFO[g]; return info ? info.name : String(g); }

  /* 등급 확률 추첨 — basis point 정수 가중치 4500/3500/1500/400/95/5 = 10000 [v90 원본] */
  function qRollGrade(rand) {
    rand = (typeof rand === 'function') ? rand : rand01;
    var x = Math.floor(qClamp01(rand()) * 10000);
    var acc = 0;
    for (var i = 0; i < QUEST_GRADE_ORDER.length; i++) {
      acc += Q_GRADE_INFO[QUEST_GRADE_ORDER[i]].weightBp;
      if (x < acc) return QUEST_GRADE_ORDER[i];
    }
    return 'hidden';
  }

  /* 3D 기본 해금 지역 = ① 태초의 섬(talking_island) · ② 잿빛 지하묘지(gludio) [3D 보강] */
  function qDefaultContext() { return { level: 99, unlockedZones: ['talking_island', 'gludio'], sealedBosses: ['antaras'] }; }
  function qContextFrom3D(opts) {
    opts = opts || {};
    var maps = Array.isArray(opts.maps) ? opts.maps : ['island', 'catacomb'];
    var zones = [];
    for (var i = 0; i < maps.length; i++) { var qz = ZONE_3D_TO_QUEST_ZONE[maps[i]]; if (qz && zones.indexOf(qz) < 0) zones.push(qz); }
    return {
      level: (opts.level != null) ? num0(opts.level, 99) : 99,
      unlockedZones: zones,
      sealedBosses: Array.isArray(opts.sealedBosses) ? opts.sealedBosses.slice() : ['antaras']
    };
  }

  function qGetQuest(id) { return QUEST_BY_ID[id] || null; }

  /* 봉인 · 레벨 미달 · 미개방 지역 · 봉인 보스 -> 후보에서 자동 제외 [v90 원본] */
  function qIsQuestEligible(q, ctx) {
    if (!q) return false;
    ctx = ctx || qDefaultContext();
    if (q.sealed) return false;
    if (q.minLevel && (Number(ctx.level) || 0) < q.minLevel) return false;
    if (q.zone && Array.isArray(ctx.unlockedZones) && ctx.unlockedZones.indexOf(q.zone) < 0) return false;
    if (q.boss && Array.isArray(ctx.sealedBosses) && ctx.sealedBosses.indexOf(q.boss) >= 0) return false;
    return true;
  }
  function qEligibleQuests(gradeKey, ctx) {
    var out = [];
    for (var i = 0; i < QUEST_POOL.length; i++) if (QUEST_POOL[i].grade === gradeKey && qIsQuestEligible(QUEST_POOL[i], ctx)) out.push(QUEST_POOL[i]);
    return out;
  }

  function qFmtNum(n) {
    var s = String(Math.floor(Number(n) || 0)); var out = ''; var c = 0;
    for (var i = s.length - 1; i >= 0; i--) {
      out = s.charAt(i) + out; c++;
      if (c % 3 === 0 && i > 0 && s.charAt(i - 1) !== '-') out = ',' + out;
    }
    return out;
  }
  function qBookGradeName(g) { return BOOK_GRADE_NAMES[g] || String(g); }

  /* 보상 미리보기 — [3D 명칭] 통화 표기 '아덴' -> '루멘' */
  function qPreviewReward(gradeKey) {
    if (qGradeIndexOf(gradeKey) < 0) return null;
    var table = REWARD_TABLE[gradeKey];
    var items = [];
    var parts = ['루멘 ' + qFmtNum(table.aden)];
    for (var i = 0; i < table.items.length; i++) {
      var d = table.items[i];
      var nm = d.name;
      if (d.type === 'skill_book') nm = qBookGradeName(d.bookGrade) + ' 스킬북';
      items.push({ id: d.id, name: nm, type: d.type, grade: d.grade, qty: d.qty });
      parts.push(nm + ' ×' + d.qty);
    }
    return { grade: gradeKey, gradeName: Q_GRADE_INFO[gradeKey].name, aden: table.aden, lumen: table.aden, items: items, text: parts.join(' · ') };
  }

  /* 대박 판정 — 등급별 사다리 (기본 1/6 -> 6/6) [v90 원본] */
  function qRollJackpot(gradeKey, rand, ladderOverride) {
    if (qGradeIndexOf(gradeKey) < 0) return false;
    var lad = (ladderOverride && ladderOverride[gradeKey]) || JACKPOT_LADDER[gradeKey];
    rand = (typeof rand === 'function') ? rand : rand01;
    return Math.floor(qClamp01(rand()) * lad.den) < lad.num;
  }

  /* 완료 보상 상자 개봉 — rand 소비 순서: ① 대박 판정 ② 아이템 순서대로 랜덤 선택(주문서 데이/젤 · 전설+ 장비) [v90 원본] */
  function qRollReward(gradeKey, rand, opts) {
    opts = opts || {};
    var gi = qGradeIndexOf(gradeKey);
    if (gi < 0) return null;
    rand = (typeof rand === 'function') ? rand : rand01;
    var info = Q_GRADE_INFO[gradeKey];
    var table = REWARD_TABLE[gradeKey];
    var lad = (opts.jackpotLadder && opts.jackpotLadder[gradeKey]) || JACKPOT_LADDER[gradeKey];
    var jackpot = Math.floor(qClamp01(rand()) * lad.den) < lad.num;
    var mult = jackpot ? JACKPOT_MULTIPLIER : 1;
    var items = [];
    for (var i = 0; i < table.items.length; i++) {
      var d = table.items[i];
      var it = { id: d.id, name: d.name, type: d.type, grade: d.grade, gradeName: qGradeNameOf(d.grade), baseQty: d.qty, qty: d.qty * mult };
      if (d.type === 'summon_scroll') {
        it.scrollKind = d.scrollKind;
        it.gameKey = SUMMON_SCROLL_KINDS[d.scrollKind].gameKey;
      } else if (d.type === 'skill_book') {
        it.bookGrade = d.bookGrade;
        it.bookGradeName = qBookGradeName(d.bookGrade);
        it.name = qBookGradeName(d.bookGrade) + ' 스킬북';
      } else if (d.type === 'enchant_scroll' || d.type === 'blessed_scroll') {
        var st = d.scrollType;
        if (st === 'random') st = qClamp01(rand()) < 0.5 ? 'weapon' : 'armor';
        it.scrollType = st;
        var baseName = st === 'weapon' ? '무기 마법 주문서(데이)' : '갑옷 마법 주문서(젤)';
        it.name = (d.type === 'blessed_scroll' ? '축복 ' : '') + baseName;
        it.id = (d.type === 'blessed_scroll' ? 'blessed_scroll_' : 'enchant_scroll_') + st;
      } else if (d.type === 'equipment') {
        var eg = d.equipGrade;
        if (eg === 'legend_plus') eg = qClamp01(rand()) < (EQUIP_PLUS_HIDDEN_PCT / 100) ? 'hidden' : 'legend';
        it.equipGrade = eg;
        it.grade = eg;
        it.gradeName = qGradeNameOf(eg);
        it.name = qGradeNameOf(eg) + ' 장비';
        it.id = 'equip_' + eg;
      }
      items.push(it);
    }
    return {
      grade: gradeKey, gradeName: info.name, gradeRank: info.rank,
      jackpot: jackpot, multiplier: mult,
      baseAden: table.aden, aden: table.aden * mult, baseLumen: table.aden, lumen: table.aden * mult,
      items: items
    };
  }

  function qDescribeReward(r) {
    if (!r) return '';
    var parts = ['루멘 ' + qFmtNum(r.aden)];
    for (var i = 0; i < r.items.length; i++) parts.push(r.items[i].name + ' ×' + r.items[i].qty);
    return (r.jackpot ? '대박 ×3 — ' : '') + parts.join(' · ');
  }

  /* 보상표 자기검증 — 잠금 규칙 위반 0 이면 ok:true [v90 원본] */
  function qValidateRewardTable() {
    var v = []; var checks = 0;
    function chk(cond, msg) { checks++; if (!cond) v.push(msg); }
    var wsum = 0;
    for (var i = 0; i < QUEST_GRADE_ORDER.length; i++) {
      var g = QUEST_GRADE_ORDER[i];
      var info = Q_GRADE_INFO[g];
      chk(!!info, 'GRADE_INFO missing: ' + g);
      if (info) {
        wsum += info.weightBp;
        chk(info.weightBp === LOCKED_WEIGHT_BP[g], g + ': weightBp ' + info.weightBp + ' != ' + LOCKED_WEIGHT_BP[g]);
        chk(info.durationHours === LOCKED_HOURS[g], g + ': durationHours ' + info.durationHours + ' != ' + LOCKED_HOURS[g]);
      }
      var t = REWARD_TABLE[g];
      chk(!!t, 'REWARD_TABLE missing: ' + g);
      if (!t) continue;
      chk(t.aden === LOCKED_ADEN[g], g + ': aden ' + t.aden + ' != ' + LOCKED_ADEN[g]);
      chk(Object.prototype.toString.call(t.items) === '[object Array]' && t.items.length > 0, g + ': items empty');
      var hasBook = false;
      for (var j = 0; j < t.items.length; j++) {
        var it = t.items[j];
        chk(it.qty > 0 && it.qty === Math.floor(it.qty), g + '/' + it.id + ': qty must be positive int');
        chk(qGradeIndexOf(it.grade) >= 0, g + '/' + it.id + ': unknown item grade ' + it.grade);
        if (it.type === 'skill_book') {
          hasBook = true;
          chk(i >= 1, g + ': 일반 등급에는 스킬북이 없어야 함');
          chk(it.bookGrade === i - 1, g + ': 스킬북은 -1등급이어야 함 (bookGrade ' + it.bookGrade + ')');
          chk(it.grade === QUEST_GRADE_ORDER[it.bookGrade], g + ': 스킬북 등급 불일치');
        } else {
          chk(qGradeIndexOf(it.grade) <= i, g + '/' + it.id + ': 자기 등급 상한 초과 (' + it.grade + ' > ' + g + ')');
        }
        if (it.type === 'summon_scroll') {
          var sk = SUMMON_SCROLL_KINDS[it.scrollKind];
          chk(!!sk, g + '/' + it.id + ': 알 수 없는 소환권 종류 ' + it.scrollKind);
          if (sk) {
            chk(it.name === sk.name, g + '/' + it.id + ': 소환권 이름 불일치 ' + it.name);
            chk(it.grade === sk.grade, g + '/' + it.id + ': 소환권 등급 불일치 ' + it.grade);
          }
        }
        for (var f = 0; f < FORBIDDEN_SCROLL_NAMES.length; f++) {
          chk(String(it.name).indexOf(FORBIDDEN_SCROLL_NAMES[f]) < 0, g + '/' + it.id + ': 금지 소환권 ' + FORBIDDEN_SCROLL_NAMES[f]);
        }
        if (it.type === 'equipment' && it.equipGrade === 'legend_plus') chk(g === 'hidden', g + ': 전설+ 장비는 히든 등급 전용');
      }
      if (i === 0) chk(!hasBook, 'common: 일반 등급에는 스킬북이 없어야 함');
      if (i >= 1) chk(hasBook, g + ': 스킬북이 있어야 함');
    }
    chk(wsum === 10000, '등급 확률 합계 ' + wsum + 'bp != 10000bp (100.00%)');
    chk(JACKPOT_MULTIPLIER === 3, '대박 배율 != 3');
    chk(PER_CHARACTER_LIMIT === 0, '몰아주기 제한 != 0');
    chk(DAILY_LIMIT === 3, '하루 한도 != 3');
    chk(DAILY_CANDIDATES === 5, '후보 수 != 5');
    chk(Object.keys(SUMMON_SCROLL_KINDS).length === 3, '소환권 종류 != 3종');
    for (var k = 1; k < QUEST_GRADE_ORDER.length; k++) {
      var a = JACKPOT_LADDER[QUEST_GRADE_ORDER[k - 1]], b = JACKPOT_LADDER[QUEST_GRADE_ORDER[k]];
      chk(!!a && !!b && a.den === b.den && b.num > a.num, '대박 사다리 단조 증가 아님: ' + QUEST_GRADE_ORDER[k - 1] + ' -> ' + QUEST_GRADE_ORDER[k]);
    }
    var hid = JACKPOT_LADDER.hidden;
    chk(!!hid && hid.num <= hid.den, '히든 대박 확률 > 100%');
    return { ok: v.length === 0, checks: checks, violations: v };
  }

  /* ── 후보 생성 (00:00 KST · 5장 · 날짜 시드 고정) [v90 원본] ── */
  function qMakeCard(dayKey, slot, q, bounds) {
    var g = Q_GRADE_INFO[q.grade];
    return {
      id: 'dq_' + dayKey.replace(/-/g, '') + '_' + slot,
      dayKey: dayKey, slot: slot, questId: q.id,
      grade: q.grade, gradeName: g.name, gradeRank: g.rank, color: g.color,
      title: q.title, desc: q.desc, titleV90: q.titleV90 || q.title, descV90: q.descV90 || q.desc,
      objective: { metric: q.metric, target: q.target, unit: q.unit || '', zone: q.zone || null, zone3d: q.zone3d || null, boss: q.boss || null, boss3d: q.boss3d || null },
      durationHours: g.durationHours, durationMs: g.durationHours * HOUR_MS,
      luckyPips: g.luckyPips, jackpot: { num: JACKPOT_LADDER[q.grade].num, den: JACKPOT_LADDER[q.grade].den },
      expiresAt: bounds.end, rewardPreview: qPreviewReward(q.grade)
    };
  }

  function qGenerateCandidates(dayKeyOrTs, opts) {
    opts = opts || {};
    var dayKey = (typeof dayKeyOrTs === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(dayKeyOrTs)) ? dayKeyOrTs
      : qDayKeyKST(dayKeyOrTs === null || dayKeyOrTs === undefined ? nowOf(null) : dayKeyOrTs);
    var ctx = opts.ctx || qDefaultContext();
    var rand = (typeof opts.rng === 'function') ? opts.rng : qMulberry32(qSeedForDay(dayKey));
    var bounds = qDayBoundsKST(dayKey);
    var used = {}; var cards = [];
    for (var slot = 0; slot < DAILY_CANDIDATES; slot++) {
      var quest = null;
      for (var attempt = 0; attempt < 16; attempt++) {
        var g = qRollGrade(rand);
        var pool = qEligibleQuests(g, ctx);
        if (!pool.length) continue;
        var avail = [];
        for (var i = 0; i < pool.length; i++) if (!used[pool[i].id]) avail.push(pool[i]);
        var pickFrom = avail.length ? avail : pool;
        quest = pickFrom[Math.floor(qClamp01(rand()) * pickFrom.length)];
        break;
      }
      if (!quest) {
        var fallback = qEligibleQuests('common', ctx);
        if (!fallback.length) fallback = [QUEST_BY_ID.c_kill_45];
        quest = fallback[Math.floor(qClamp01(rand()) * fallback.length)];
      }
      used[quest.id] = true;
      cards.push(qMakeCard(dayKey, slot, quest, bounds));
    }
    return { dayKey: dayKey, generatedAt: bounds.start, expiresAt: bounds.end, cards: cards };
  }

  /* ── 상태 · 배정 · 타이머 · 완료 [v90 원본] ── */
  function createQuestState(ts, opts) {
    var now = qToMs(ts === null || ts === undefined ? nowOf(null) : ts);
    var dayKey = qDayKeyKST(now);
    var gen = qGenerateCandidates(dayKey, opts || {});
    return { v: 1, dayKey: dayKey, candidates: gen.cards, candidatesAt: gen.generatedAt, candidatesExpireAt: gen.expiresAt, assignments: [], seq: 0 };
  }

  function qTickOn(state, now) {
    var out = [];
    if (!state || !Array.isArray(state.assignments)) return out;
    for (var i = 0; i < state.assignments.length; i++) {
      var a = state.assignments[i];
      if (a.status === 'active' && now >= a.expiresAt) { a.status = 'expired'; a.expiredAt = now; out.push(a.id); }
    }
    return out;
  }

  /* 00:00 KST 넘어가면 후보 5장을 새로 뽑는다 (진행 중 퀘스트의 개별 타이머는 그대로 유지) */
  function ensureDayOn(state, ts, opts) {
    var now = qToMs(ts === null || ts === undefined ? nowOf(null) : ts);
    var dk = qDayKeyKST(now);
    var expired = qTickOn(state, now);
    if (state.dayKey === dk && state.candidates && state.candidates.length === DAILY_CANDIDATES) {
      return { rolled: false, dayKey: dk, candidates: state.candidates, expired: expired };
    }
    var gen = qGenerateCandidates(dk, opts || {});
    state.dayKey = dk; state.candidates = gen.cards; state.candidatesAt = gen.generatedAt; state.candidatesExpireAt = gen.expiresAt;
    return { rolled: true, dayKey: dk, candidates: state.candidates, expired: expired };
  }

  function qResolveDayRef(ref, state) {
    if (ref === null || ref === undefined) return state.dayKey;
    if (typeof ref === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(ref)) return ref;
    return qDayKeyKST(ref);
  }
  function qDailyUsedOn(state, ref) {
    var dk = qResolveDayRef(ref, state); var n = 0;
    for (var i = 0; i < state.assignments.length; i++) if (state.assignments[i].dayKey === dk) n++;
    return n;
  }
  function qIsValidCharacter(c) {
    return !!c && typeof c === 'object' && (typeof c.id === 'string' || typeof c.id === 'number') &&
      String(c.id).length > 0 && ROLE_ORDER.indexOf(c.role) >= 0;
  }
  function qFindAssignmentOn(state, ref) {
    if (ref && typeof ref === 'object' && ref.id) ref = ref.id;
    if (!state || !Array.isArray(state.assignments)) return null;
    for (var i = 0; i < state.assignments.length; i++) if (state.assignments[i].id === ref) return state.assignments[i];
    return null;
  }

  /* 카드 하사 — 개인 캐릭터 1명 · 몰아주기 제한 없음 · 타이머는 이 순간부터 */
  function qAssign(cardRef, character, ts, opts) {
    opts = opts || {};
    var state = ensure().quest;
    var now = qToMs(ts === null || ts === undefined ? nowOf(null) : ts);
    var dk = qDayKeyKST(now);
    if (state.dayKey !== dk) ensureDayOn(state, now, opts);

    var card = null;
    if (typeof cardRef === 'number') card = state.candidates[cardRef];
    else if (typeof cardRef === 'string') { for (var c = 0; c < state.candidates.length; c++) if (state.candidates[c].id === cardRef) card = state.candidates[c]; }
    else if (cardRef && typeof cardRef === 'object') card = cardRef;
    if (!card) {
      if (typeof cardRef === 'string' && /^dq_\d{8}_\d+$/.test(cardRef)) {
        var cdk = cardRef.slice(3, 7) + '-' + cardRef.slice(7, 9) + '-' + cardRef.slice(9, 11);
        if (cdk !== state.dayKey) return { ok: false, error: 'STALE_CARD' };
      }
      return { ok: false, error: 'INVALID_CARD' };
    }
    if (card.dayKey !== state.dayKey || state.candidates.indexOf(card) < 0) return { ok: false, error: 'STALE_CARD' };
    if (!qIsValidCharacter(character)) return { ok: false, error: 'INVALID_CHARACTER' };
    for (var j = 0; j < state.assignments.length; j++) {
      if (state.assignments[j].cardId === card.id) return { ok: false, error: 'CARD_USED', assignment: state.assignments[j] };
    }
    var used = qDailyUsedOn(state, dk);
    if (used >= DAILY_LIMIT) return { ok: false, error: 'DAILY_LIMIT', used: used, limit: DAILY_LIMIT };

    qTickOn(state, now);
    state.seq = (state.seq || 0) + 1;
    var role = ROLE_INFO[character.role];
    var a = {
      id: 'dqa_' + card.id + '_' + state.seq,
      cardId: card.id, dayKey: dk, questId: card.questId,
      grade: card.grade, gradeName: card.gradeName, title: card.title, desc: card.desc, titleV90: card.titleV90, descV90: card.descV90,
      metric: card.objective.metric, target: card.objective.target, unit: card.objective.unit,
      zone: card.objective.zone || null, zone3d: card.objective.zone3d || null,
      boss: card.objective.boss || null, boss3d: card.objective.boss3d || null,
      character: { id: String(character.id), name: String(character.name || character.id), role: character.role, roleName: role.name },
      assignedAt: now, durationHours: card.durationHours, durationMs: card.durationMs,
      expiresAt: now + card.durationMs, status: 'active', progress: 0, completedAt: null, expiredAt: null, reward: null
    };
    state.assignments.push(a);
    persist();
    return { ok: true, assignment: a, dailyUsed: used + 1, dailyRemaining: DAILY_LIMIT - used - 1 };
  }

  function qProgress(id, delta, ts) {
    var state = ensure().quest;
    var a = qFindAssignmentOn(state, id);
    if (!a) return { ok: false, error: 'ASSIGNMENT_NOT_FOUND' };
    var now = qToMs(ts === null || ts === undefined ? nowOf(null) : ts);
    if (a.status === 'active' && now >= a.expiresAt) { a.status = 'expired'; a.expiredAt = now; }
    if (a.status !== 'active') return { ok: false, error: a.status === 'completed' ? 'ALREADY_COMPLETED' : 'EXPIRED', assignment: a };
    var d = Math.max(0, Math.floor(Number(delta) || 0));
    a.progress = Math.min(a.target, (a.progress || 0) + d);
    persist();
    return { ok: true, assignment: a, progress: a.progress, target: a.target, ready: a.progress >= a.target };
  }

  function qSetProgress(id, value, ts) {
    var state = ensure().quest;
    var a = qFindAssignmentOn(state, id);
    if (!a) return { ok: false, error: 'ASSIGNMENT_NOT_FOUND' };
    var now = qToMs(ts === null || ts === undefined ? nowOf(null) : ts);
    if (a.status === 'active' && now >= a.expiresAt) { a.status = 'expired'; a.expiredAt = now; }
    if (a.status !== 'active') return { ok: false, error: a.status === 'completed' ? 'ALREADY_COMPLETED' : 'EXPIRED', assignment: a };
    var v = Math.max(0, Math.floor(Number(value) || 0));
    a.progress = Math.min(a.target, v);
    persist();
    return { ok: true, assignment: a, progress: a.progress, target: a.target, ready: a.progress >= a.target };
  }

  /* 완료 — 제한시간 안 + 목표 달성 시에만 랜덤 뽑기 보상 상자 개봉 */
  function qComplete(id, ts, opts) {
    opts = opts || {};
    var state = ensure().quest;
    var a = qFindAssignmentOn(state, id);
    if (!a) return { ok: false, error: 'ASSIGNMENT_NOT_FOUND' };
    var now = qToMs(ts === null || ts === undefined ? nowOf(null) : ts);
    if (a.status === 'completed') return { ok: false, error: 'ALREADY_COMPLETED', assignment: a };
    if (a.status === 'expired') return { ok: false, error: 'EXPIRED', assignment: a };
    if (now >= a.expiresAt) { a.status = 'expired'; a.expiredAt = now; persist(); return { ok: false, error: 'EXPIRED', assignment: a }; }
    if (opts.ignoreProgress !== true && (a.progress || 0) < a.target) {
      return { ok: false, error: 'PROGRESS_INCOMPLETE', assignment: a, progress: a.progress, target: a.target };
    }
    var reward = qRollReward(a.grade, (typeof opts.rand === 'function') ? opts.rand : null, opts);
    a.status = 'completed'; a.completedAt = now; a.reward = reward;
    persist();
    try { var onR = hook('onReward'); if (onR) onR(clone(reward), clone(a)); } catch (e) {}
    return { ok: true, assignment: a, reward: reward };
  }

  function qRemainingMs(assignment, ts) {
    var now = qToMs(ts === null || ts === undefined ? nowOf(null) : ts);
    return Math.max(0, assignment.expiresAt - now);
  }
  function qActiveAssignments(ts) {
    var state = ensure().quest;
    qTickOn(state, qToMs(ts === null || ts === undefined ? nowOf(null) : ts));
    var out = [];
    for (var i = 0; i < state.assignments.length; i++) if (state.assignments[i].status === 'active') out.push(state.assignments[i]);
    return out;
  }
  function qSummary(ts) {
    var state = ensure().quest;
    var now = qToMs(ts === null || ts === undefined ? nowOf(null) : ts);
    var dk = qDayKeyKST(now);
    var active = [], completedToday = 0, expiredToday = 0;
    for (var i = 0; i < state.assignments.length; i++) {
      var a = state.assignments[i];
      if (a.status === 'active') active.push(a);
      else if (a.status === 'completed' && a.completedAt && qDayKeyKST(a.completedAt) === dk) completedToday++;
      else if (a.status === 'expired' && a.expiredAt && qDayKeyKST(a.expiredAt) === dk) expiredToday++;
    }
    var used = qDailyUsedOn(state, dk);
    return {
      dayKey: dk, stateDayKey: state.dayKey,
      dailyUsed: used, dailyRemaining: Math.max(0, DAILY_LIMIT - used),
      active: active, completedToday: completedToday, expiredToday: expiredToday,
      candidates: state.candidates
    };
  }

  /* ── 모듈 상태(S.quest) 연결 공개 함수 ── */
  function qEnsureDay(ts, opts) {
    var state = ensure().quest;
    var r = ensureDayOn(state, ts === null || ts === undefined ? nowOf(null) : ts, opts || {});
    if (r.rolled || (r.expired && r.expired.length)) persist();
    return r;
  }
  function qTick(ts) {
    var state = ensure().quest;
    var out = qTickOn(state, qToMs(ts === null || ts === undefined ? nowOf(null) : ts));
    if (out.length) persist();
    return out;
  }
  function qDailyUsed(ref) { var state = ensure().quest; return qDailyUsedOn(state, ref === undefined ? null : ref); }
  function qDailyRemaining(ref) { return Math.max(0, DAILY_LIMIT - qDailyUsed(ref)); }
  function qFindAssignment(ref) {
    var a = qFindAssignmentOn(ensure().quest, ref);
    return a || null;
  }
  function qRestore(saved, ts) { var st = restoreQuestState(saved, ts === null || ts === undefined ? nowOf(null) : ts); ensure().quest = st; persist(); return clone(st); }
  function qReset(ts, opts) { ensure().quest = createQuestState(ts === null || ts === undefined ? nowOf(null) : ts, opts || {}); persist(); return clone(S.quest); }

  /* ─────────────────────────────────────────────────────────────────────────
     N. 상태 · 저장 · 불러오기 — 키 'jiu3d_v5_codex_synth' (별도 키 1개)
        · load() 는 모든 값을 sanitize -> 잘못된 값·손상 JSON·빠진 키는 기본값으로 안전 복구
     ───────────────────────────────────────────────────────────────────────── */
  function defaultCodex() { return { v: 1, kills: {}, cleared: {}, tokens: {}, claimed: {}, claimedTiers: {} }; }

  function defaults(now) {
    var t = (typeof now === 'number' && isFinite(now)) ? now : nowOf(null);
    return { v: 1, schema: SCHEMA, updatedAt: t, codex: defaultCodex(), synth: defaultSynth(), quest: createQuestState(t, {}) };
  }

  function restoreQuestState(saved, ts) {
    var st = saved;
    if (typeof st === 'string') { try { st = JSON.parse(st); } catch (e) { st = null; } }
    if (!st || typeof st !== 'object' || !Array.isArray(st.assignments)) return createQuestState(ts, {});
    if (!Array.isArray(st.candidates)) st.candidates = [];
    if (typeof st.seq !== 'number' || !isFinite(st.seq)) st.seq = 0;
    st.v = 1;
    st.assignments = st.assignments.filter(function (a) { return a && typeof a === 'object' && typeof a.id === 'string'; });
    ensureDayOn(st, ts, {});
    return st;
  }

  function sanitize(raw, now) {
    var t = (typeof now === 'number' && isFinite(now)) ? now : nowOf(null);
    var out = defaults(t);
    if (!raw || typeof raw !== 'object') return out;

    var rc = (raw.codex && typeof raw.codex === 'object') ? raw.codex : {};
    var kills = (rc.kills && typeof rc.kills === 'object') ? rc.kills : {};
    Object.keys(kills).forEach(function (k) {
      var id = str(k, 64); if (!id) return;
      var n = Math.floor(Number(kills[k]));
      if (isFinite(n) && n > 0) out.codex.kills[id] = Math.min(1000000000, n);
    });
    var cleared = (rc.cleared && typeof rc.cleared === 'object') ? rc.cleared : {};
    Object.keys(cleared).forEach(function (k) { var kk = str(k, 16); if (kk && cleared[k]) out.codex.cleared[kk] = true; });
    var rt = (rc.tokens && typeof rc.tokens === 'object') ? rc.tokens : {};
    Object.keys(rt).forEach(function (k) {
      var id = str(k, 64); if (!id) return;
      var v = rt[k]; if (!v || typeof v !== 'object') return;
      var n = Math.floor(Number(v.n)); var tot = Math.floor(Number(v.total));
      if (!(n > 0)) n = 0; if (!(tot > 0)) tot = 0;
      if (n > 0 || tot > 0) out.codex.tokens[id] = { n: Math.min(9999, n), total: Math.min(1000000000, Math.max(tot, n)) };
    });
    var rcl = (rc.claimed && typeof rc.claimed === 'object') ? rc.claimed : {};
    Object.keys(rcl).forEach(function (k) { var id = str(k, 64); if (id && rcl[k]) out.codex.claimed[id] = true; });
    /* v5.6.12: 4단계 마일스톤 수령 맵 — 기존 저장 키 그대로(새 localStorage key 0) */
    var rct = (rc.claimedTiers && typeof rc.claimedTiers === 'object') ? rc.claimedTiers : {};
    Object.keys(rct).forEach(function (k) {
      var id = str(k, 64); var m = rct[k]; if (!id || !m || typeof m !== 'object') return;
      var clean = {};
      for (var ti = 0; ti < TOKEN_MILESTONES.length; ti++) if (m[ti] === true || m[String(ti)] === true) clean[ti] = true;
      if (Object.keys(clean).length) out.codex.claimedTiers[id] = clean;
    });

    var rs = (raw.synth && typeof raw.synth === 'object') ? raw.synth : {};
    var seq = Math.floor(Number(rs.seq)); out.synth.seq = (isFinite(seq) && seq > 0) ? seq : 0;
    if (Array.isArray(rs.box)) {
      var box = [];
      rs.box.forEach(function (x) {
        if (!x || typeof x !== 'object' || !RARITIES[x.rarity]) return;
        var a = clone(x);
        a.sid = str(a.sid, 40);
        if (!a.sid) { out.synth.seq++; a.sid = 'sy' + t.toString(36) + out.synth.seq.toString(36); }
        box.push(a);
      });
      out.synth.box = box.slice(0, SYNTH_BOX_MAX);
    }
    var rb = (rs.books && typeof rs.books === 'object') ? rs.books : {};
    Object.keys(rb).forEach(function (k) {
      var id = str(k, 64); if (!id) return;
      var n = Math.floor(Number(rb[k]));
      if (isFinite(n) && n > 0) out.synth.books[id] = Math.min(9999, n);
    });
    var rp = (rs.pity && typeof rs.pity === 'object') ? rs.pity : {};
    var pav = (rp.av && typeof rp.av === 'object') ? rp.av : {};
    Object.keys(out.synth.pity.av).forEach(function (g) { var n = Math.floor(Number(pav[g])); out.synth.pity.av[g] = (isFinite(n) && n > 0) ? Math.min(999, n) : 0; });
    var pbk = (rp.book && typeof rp.book === 'object') ? rp.book : {};
    Object.keys(out.synth.pity.book).forEach(function (g) { var n = Math.floor(Number(pbk[g])); out.synth.pity.book[g] = (isFinite(n) && n > 0) ? Math.min(999, n) : 0; });
    if (Array.isArray(rs.log)) {
      out.synth.log = rs.log.filter(function (x) { return x && typeof x === 'object'; }).slice(-SYNTH_LOG_MAX).map(function (x) {
        return {
          t: (isFinite(Number(x.t)) ? Math.floor(Number(x.t)) : 0), ok: !!x.ok, kind: (x.kind === 'book' ? 'book' : 'av'),
          grade: (typeof x.grade === 'number' ? x.grade : str(x.grade, 12)),
          next: (typeof x.next === 'number' ? x.next : str(x.next, 12)),
          name: str(x.name, 60), rarity: str(x.rarity, 16)
        };
      });
    }

    out.quest = restoreQuestState(raw.quest, t);
    if (typeof raw.updatedAt === 'number' && isFinite(raw.updatedAt)) out.updatedAt = raw.updatedAt;
    out.schema = SCHEMA; out.v = 1;
    return out;
  }

  function load(opts) {
    opts = opts || {};
    var raw = (opts.raw !== undefined) ? opts.raw : storageGet(STORAGE_KEY);
    var parsed = null;
    if (raw != null && raw !== '') {
      if (typeof raw === 'string') { try { parsed = JSON.parse(raw); } catch (e) { parsed = null; } }
      else if (typeof raw === 'object') parsed = raw;
    }
    S = sanitize(parsed, opts.now);
    return S;
  }
  function deserialize(raw, now) {
    var parsed = null;
    if (raw != null && raw !== '') {
      if (typeof raw === 'string') { try { parsed = JSON.parse(raw); } catch (e) { parsed = null; } }
      else if (typeof raw === 'object') parsed = raw;
    }
    return sanitize(parsed, now);
  }
  function serialize(state) { return JSON.stringify(state || S || defaults(nowOf(null))); }
  function persist() {
    if (!S) return false;
    S.updatedAt = nowOf(null);
    if (!CONFIG.autoSave) return false;
    try { return storageSet(STORAGE_KEY, JSON.stringify(S)); } catch (e) { return false; }
  }
  function save() { return persist(); }
  function ensure() { if (!S) load(); return S; }
  function state() { return ensure(); }
  function snapshot() { return clone(ensure()); }
  function reset(now) { S = defaults((typeof now === 'number') ? now : nowOf(null)); persist(); return S; }
  function removeStored() { return storageRemove(STORAGE_KEY); }

  /* ─────────────────────────────────────────────────────────────────────────
     N+1. 내보내기
     ───────────────────────────────────────────────────────────────────────── */
  return {
    VERSION: VERSION, SCHEMA: SCHEMA, STORAGE_KEY: STORAGE_KEY,

    configure: configure, resetConfig: resetConfig,
    load: load, save: save, reset: reset, removeStored: removeStored,
    serialize: serialize, deserialize: deserialize, sanitize: sanitize, defaults: defaults, state: state, snapshot: snapshot,
    registerToken: codexRegisterToken, claimCodexBonus: codexClaimBonus,   /* 편의 별칭 — codex.registerToken · codex.claimCodexBonus 와 동일 */

    /* 공통 등급 · 3D 명칭 */
    GRADE_KEYS: GRADE_KEYS, RARITIES: RARITIES, TIER_NAMES: TIER_NAMES, TIER_COLORS: TIER_COLORS,
    RENAME_3D: RENAME_3D, ZONE_NAME_3D: ZONE_NAME_3D, to3D: to3D,
    V90_ZONE_ORDER: V90_ZONE_ORDER, V90_STORY_ORDER: V90_STORY_ORDER, V90_BOSS_ONLY: V90_BOSS_ONLY, CODEX_ZONE_ORDER: CODEX_ZONE_ORDER,

    /* 몬스터 도감 (v90 원본 데이터 + 집계 + 처치 카운트) */
    codex: {
      V90_MONSTERS: V90_MONSTERS, V90_ZONES: V90_ZONES,
      CODEX_MILESTONES: CODEX_MILESTONES, CODEX_TIER_NAMES: CODEX_TIER_NAMES,
      milestoneOf: milestoneOf, to3D: to3D,
      resetRoster: resetRoster, setRoster: setRoster, roster: rosterSnapshot,
      zoneList: codexZoneList, zoneEntries: codexZoneEntries, zone: codexZoneOf, monster: codexMonsterOf,
      summary: codexSummary,
      recordKill: codexRecordKill, recordBossKill: codexRecordBossKill, setCleared: codexSetCleared,
      kills: codexKills, isDiscovered: codexIsDiscovered, reset: codexReset,
      /* 정수 (Essence) — 드롭 · 등록 도감작 · 달성 영구 능력치 */
      TOKEN_LABEL: TOKEN_LABEL, EXPED_TOKEN_RATE_MUL: EXPED_TOKEN_RATE_MUL,
      TOKEN_MILESTONES: TOKEN_MILESTONES, TOKEN_MILESTONE_BONUS: TOKEN_MILESTONE_BONUS,
      TOKEN_GRADE_ORDER: TOKEN_GRADE_ORDER, TOKEN_GRADE_INFO: TOKEN_GRADE_INFO, TOKEN_BOSS_TIERS: TOKEN_BOSS_TIERS, TOKEN_ADJ_BY_KIND: TOKEN_ADJ_BY_KIND,
      tokenDef: tokenDefOf, tokenList: codexTokenList, tokenSummary: codexTokenSummary,
      registerToken: codexRegisterToken, claimCodexBonus: codexClaimBonus,
      rollTokenDrop: codexRollTokenDrop, onKillToken: codexOnKillToken, grantExpeditionTokens: codexGrantExpeditionTokens,
      bonusTotal: codexBonusTotal, tokenRegistered: codexTokenRegistered, tokenClaimed: codexTokenClaimed, tokenReset: codexTokenReset,
      state: function () { return clone(ensure().codex); }
    },

    /* 합성 (아바타 4장 / 스킬북 3권 · 천장 10회 · 일괄 10회) */
    synth: {
      AV_CHAIN: SYNTH_AV_CHAIN, BOOK_CHAIN: SYNTH_BOOK_CHAIN,
      BOX_MAX: SYNTH_BOX_MAX, BATCH_MAX: SYNTH_BATCH_MAX, AV_COST: SYNTH_AV_COST, BOOK_COST: SYNTH_BOOK_COST, LOG_MAX: SYNTH_LOG_MAX,
      V90_BOOKS: V90_BOOKS, books: bookCatalog, bookOf: bookOf, bookIdOfGrade: synthBookIdOfGrade,
      boxByGrade: boxByGrade, gradeInfo: synthAvGradeInfo, bookGradeInfo: synthBookGradeInfo,
      addAvatar: synthAddAvatar, addBook: synthAddBook, bookCount: synthBookCount, removeBook: synthRemoveBook,
      setTab: synthSetTab, setAvGrade: synthSetAvGrade, setBkGrade: synthSetBkGrade,
      pickAvatar: synthPickAvatar, pickBook: synthPickBook, fillAvatars: synthFillAvatars, fillBooks: synthFillBooks,
      clearSelection: synthClearSelection, closeResult: synthCloseResult, closeBatch: synthCloseBatch,
      doAvatars: synthDoAvatars, doBooks: synthDoBooks, batchAvatars: synthBatchAvatars, batchBooks: synthBatchBooks,
      setPity: synthSetPity, clearPity: synthClearPity, clearBox: synthClearBox, reset: synthReset,
      result: synthResult, batch: synthBatch, selection: synthSelection, state: synthState
    },

    /* 일일 퀘스트 (하루 3개 · 후보 5장 · 00:00 KST 리셋 · 랜덤 뽑기 보상 상자) */
    quest: {
      DAILY_CANDIDATES: DAILY_CANDIDATES, DAILY_LIMIT: DAILY_LIMIT, PER_CHARACTER_LIMIT: PER_CHARACTER_LIMIT,
      JACKPOT_MULTIPLIER: JACKPOT_MULTIPLIER, EQUIP_PLUS_HIDDEN_PCT: EQUIP_PLUS_HIDDEN_PCT, BASE_SCALE: BASE_SCALE,
      GRADE_ORDER: QUEST_GRADE_ORDER, GRADE_INFO: Q_GRADE_INFO, JACKPOT_LADDER: JACKPOT_LADDER,
      BOOK_GRADE_NAMES: BOOK_GRADE_NAMES, SUMMON_SCROLL_KINDS: SUMMON_SCROLL_KINDS, FORBIDDEN_SCROLL_NAMES: FORBIDDEN_SCROLL_NAMES,
      ROLE_ORDER: ROLE_ORDER, ROLE_INFO: ROLE_INFO, ZONES: QUEST_ZONES, METRIC_INFO: METRIC_INFO,
      QUEST_POOL: QUEST_POOL, REWARD_TABLE: REWARD_TABLE, ZONE_3D_TO_QUEST_ZONE: ZONE_3D_TO_QUEST_ZONE,

      dayKeyKST: qDayKeyKST, dayBoundsKST: qDayBoundsKST, msUntilReset: qMsUntilReset, nextResetInfo: qNextResetInfo, formatRemaining: qFormatRemaining,
      hash32: qHash32, mulberry32: qMulberry32, seedForDay: qSeedForDay,
      gradeIndexOf: qGradeIndexOf, gradeRank: qGradeRank, gradeNameOf: qGradeNameOf, rollGrade: qRollGrade,
      defaultContext: qDefaultContext, contextFrom3D: qContextFrom3D, getQuest: qGetQuest, isQuestEligible: qIsQuestEligible, eligibleQuests: qEligibleQuests,
      generateCandidates: qGenerateCandidates, previewReward: qPreviewReward,
      createState: createQuestState, restore: qRestore, reset: qReset,
      ensureDay: qEnsureDay, tick: qTick, dailyUsed: qDailyUsed, dailyRemaining: qDailyRemaining,
      assign: qAssign, progress: qProgress, setProgress: qSetProgress, complete: qComplete,
      findAssignment: qFindAssignment, remainingMs: qRemainingMs, activeAssignments: qActiveAssignments, summary: qSummary,
      rollJackpot: qRollJackpot, rollReward: qRollReward, describeReward: qDescribeReward, validateRewardTable: qValidateRewardTable,
      state: function () { return clone(ensure().quest); }
    }
  };
})();
if (typeof module !== 'undefined' && module.exports) module.exports = Jiu3dCodexSynth;
