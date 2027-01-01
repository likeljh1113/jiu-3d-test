(function () {
  'use strict';

  var CDX_UI_VERSION = 'cdx-ui-1.0.0-v56';

  /* ── 몬스터 등급 6단 (일반 · 변종 · 정예 · 중간보스 · 보스 · 전설) ───── */
  var RANK = {
    normal:    { key:'normal',    name:'일반',     color:'#cfd6e2' },
    variant:   { key:'variant',   name:'변종',     color:'#5fe08a' },
    elite:     { key:'elite',     name:'정예',     color:'#4aa2ff' },
    semi_boss: { key:'semi_boss', name:'중간보스', color:'#ff4d57' },
    boss:      { key:'boss',      name:'보스',     color:'#c07cff' },
    legend:    { key:'legend',    name:'전설',     color:'#ffd25a' }
  };
  var RANK_ALIAS = { common:'normal', normal:'normal', variant:'variant', elite:'elite', midboss:'semi_boss', semi_boss:'semi_boss', semiBoss:'semi_boss', boss:'boss', legend:'legend', hidden:'legend' };
  var RANK_ORDER = { normal:0, variant:1, elite:2, semi_boss:3, boss:4, legend:5 };

  /* ── 지역 13곳 (BIBLE 2026-12-28 오리지널 지역명 · essences_all_monsters.json region_key 기준) ──
     필터 칩 5개(지역 그룹): 전체 | ① 태초의 섬 | ② 잿빛 지하묘지 | ③~⑨ | 보스·전설 */
  var REGIONS = {
    z1:  { id:'z1',  mark:'①', name:'태초의 섬',            group:'g1' },
    z2:  { id:'z2',  mark:'②', name:'잿빛 지하묘지',        group:'g2' },
    z3:  { id:'z3',  mark:'③', name:'여왕의 금빛 회랑',     group:'g3' },
    z4:  { id:'z4',  mark:'④', name:'녹주석 거미 회랑',     group:'g3' },
    z5:  { id:'z5',  mark:'⑤', name:'백은의 성채 폐허',     group:'g3' },
    z6:  { id:'z6',  mark:'⑥', name:'요정의 안개숲',        group:'g3' },
    z7:  { id:'z7',  mark:'⑦', name:'적룡의 협곡',          group:'g3' },
    z8:  { id:'z8',  mark:'⑧', name:'천상의 첨탑',          group:'g3' },
    z9:  { id:'z9',  mark:'⑨', name:'심연의 성소',          group:'g3' },
    zx1: { id:'zx1', mark:'',  name:'확장 · 붉은 안개 협곡', group:'gboss' },
    zx2: { id:'zx2', mark:'',  name:'보스 전용 · 오크 부족 회랑', group:'gboss' },
    zx3: { id:'zx3', mark:'',  name:'보스 전용 · 대패왕의 투기장', group:'gboss' },
    zl:  { id:'zl',  mark:'',  name:'레전드 · 크리처',       group:'gboss' }
  };
  /* core zone id · essence region_key · v90 숫자 zone id -> UI 지역 id */
  var REGION_ALIAS = { island:'z1', catacomb:'z2', golden_hall:'z3', emerald_spider:'z4', silver_citadel:'z5', fairy_forest:'z6', red_dragon:'z7', celestial_spire:'z8', abyss_sanctum:'z9', crimson_canyon:'zx1', orc_hall:'zx2', warlord_arena:'zx3', legend:'zl',
    1:'z1', 2:'z2', 9:'z3', 3:'z5', 10:'z6', 4:'z7', 5:'z8', 6:'z9', 11:'zx1', 7:'zx2', 8:'zx3',
    giran:'z5', dragon_valley:'z7', tower_of_ominous:'z8', abyss_valley:'z9' };
  var REGION_ORDER = ['z1','z2','z3','z4','z5','z6','z7','z8','z9','zx1','zx2','zx3','zl'];
  var GROUP_CHIPS = [ { id:'all', label:'전체' }, { id:'g1', label:'① 태초의 섬' }, { id:'g2', label:'② 잿빛 지하묘지' }, { id:'g3', label:'③~⑨' }, { id:'gboss', label:'보스·전설' } ];
  var GROUP_IDS = ['g1','g2','g3','gboss'];
  /* v5.6.37 (#79357~#79407): 도감 보상 타이트 재조정 — HP · MP · HP 회복 · MP 회복 · 물약 회복 · 추가 피해(ADDDMG) 중심 */
  var STAT_KEYS = ['HP','MP','REGEN','MPREGEN','POTION','ADDDMG','STR','ATK','AC'];
  var STAT_LABEL = { HP:'HP', MP:'MP', REGEN:'HP 회복', MPREGEN:'MP 회복', POTION:'물약 회복', ADDDMG:'추가 피해', STR:'STR', ATK:'ATK', AC:'-AC', DEX:'DEX', INT:'INT', WIS:'WIS', CON:'CON', CHA:'CHA' };
  var POWER_W = { ADDDMG:24, HP:0.25, MP:0.2, REGEN:40, MPREGEN:6, POTION:3.5, ATK:4, STR:2, AC:6 };   /* 전투력 환산 가중치 [제안값] */

  /* ── 단색 선형 SVG 심볼 (유니코드 이모지 0) ───────────────────── */
  var ICON_KEYS = ['slime','goblin','kobalt','orc','skeleton','skeleton_lord','zombie','ghoul','ant','ant_queen','spider','wolf','lycan','darkelf','bugbear','harpy','ogre','drake','lizard','knight','deathknight','golem','troll','wraith','fairy','larva','hound','guardian','octopus','orca','balrog','demon','minotaur','treasure','generic'];
  var SPRITE = `
<svg class="cdx-sprite" aria-hidden="true" focusable="false" width="0" height="0">
  <symbol id="cdx-i-emblem" viewBox="0 0 32 32">
    <path d="M7 6 C10 4.5 13 4.5 16 6 C19 4.5 22 4.5 25 6 L25 25 C22 23.5 19 23.5 16 25 C13 23.5 10 23.5 7 25 Z"/>
    <path d="M16 6 L16 25"/>
    <path d="M10 11 C11.5 10.4 12.8 10.4 14 11"/>
    <path d="M10 15 C11.5 14.4 12.8 14.4 14 15"/>
    <path d="M18 11 C19.2 10.4 20.5 10.4 22 11"/>
    <path d="M18 15 C19.2 14.4 20.5 14.4 22 15"/>
  </symbol>
  <symbol id="cdx-i-orb" viewBox="0 0 32 32">
    <path d="M16 3 L25 11 L16 29 L7 11 Z"/>
    <path d="M7 11 L25 11"/>
    <path d="M16 3 L12 11 L16 29 L20 11 Z"/>
  </symbol>
  <symbol id="cdx-i-power" viewBox="0 0 32 32">
    <path d="M16 3 L19 6 L19 17 L16 20 L13 17 L13 6 Z"/>
    <path d="M9 20 L23 20"/>
    <path d="M16 20 L16 28"/>
    <path d="M13 28 L19 28"/>
  </symbol>
  <symbol id="cdx-i-check" viewBox="0 0 32 32">
    <path d="M6 17 L13 24 L26 8"/>
  </symbol>
  <symbol id="cdx-i-x" viewBox="0 0 32 32">
    <path d="M8 8 L24 24 M24 8 L8 24"/>
  </symbol>
  <symbol id="cdx-i-pin" viewBox="0 0 32 32">
    <path d="M16 4 C20.4 4 24 7.6 24 12 C24 18 16 28 16 28 C16 28 8 18 8 12 C8 7.6 11.6 4 16 4 Z"/>
    <circle cx="16" cy="12" r="2.6"/>
  </symbol>
  <symbol id="cdx-i-slime" viewBox="0 0 32 32">
    <path d="M16 4.5 C22 4.5 27 10.5 27 17.5 C27 23.5 22.5 27 16 27 C9.5 27 5 23.5 5 17.5 C5 10.5 10 4.5 16 4.5 Z"/>
    <circle cx="12.2" cy="16" r="1.6"/><circle cx="19.8" cy="16" r="1.6"/>
    <path d="M12.5 21.5 C14.5 22.6 17.5 22.6 19.5 21.5"/>
    <path d="M10.5 9.5 C11.8 8 13.4 7.3 15 7"/>
  </symbol>
  <symbol id="cdx-i-goblin" viewBox="0 0 32 32">
    <path d="M16 5.5 C20.8 5.5 24.4 9 24.4 13.8 C24.4 18.6 21.2 22.8 16 22.8 C10.8 22.8 7.6 18.6 7.6 13.8 C7.6 9 11.2 5.5 16 5.5 Z"/>
    <path d="M7.6 12.5 L3 8.5 L6.8 16"/>
    <path d="M24.4 12.5 L29 8.5 L25.2 16"/>
    <path d="M11.3 12.8 L14.3 14.2 M20.7 12.8 L17.7 14.2"/>
    <path d="M12.2 18.3 L19.8 18.3"/>
    <path d="M14 18.3 L14.6 20.4 L15.6 18.3 M18 18.3 L17.4 20.4 L16.4 18.3"/>
    <path d="M16 22.8 L16 27"/>
  </symbol>
  <symbol id="cdx-i-kobalt" viewBox="0 0 32 32">
    <path d="M5.5 18 C6.2 13 10.2 9.5 16 9.5 C21 9.5 25.2 11.8 26.4 16.4 C27 19.8 24.2 23 20 23.4 L10 23.4 C7.2 23 5.7 21 5.5 18 Z"/>
    <path d="M21.5 10.5 L26.5 5 L24.2 12"/>
    <circle cx="12.6" cy="15.2" r="1.5"/>
    <path d="M8.5 19.6 L20 19.6"/>
    <path d="M9.5 23.4 L8 26.5 M14 23.4 L14 26.5 M18.5 23.4 L19 26.5"/>
  </symbol>
  <symbol id="cdx-i-orc" viewBox="0 0 32 32">
    <path d="M7 10 C9 6.5 12 5 16 5 C20 5 23 6.5 25 10 L26 16 C26 21 22 25.2 16 25.2 C10 25.2 6 21 6 16 Z"/>
    <path d="M10 11.8 L15 12.8 M22 11.8 L17 12.8"/>
    <circle cx="12" cy="14.2" r="1.1"/><circle cx="20" cy="14.2" r="1.1"/>
    <path d="M10.8 18.8 L12.2 23 L13.8 19.4 M21.2 18.8 L19.8 23 L18.2 19.4"/>
    <path d="M14.8 20.5 L17.2 20.5"/>
  </symbol>
  <symbol id="cdx-i-skeleton" viewBox="0 0 32 32">
    <path d="M16 4 C21.5 4 26 8 26 13.5 C26 17 24 19.4 21.4 20.7 L21.4 24.5 C21.4 26 20.2 27 18.7 27 L13.3 27 C11.8 27 10.6 26 10.6 24.5 L10.6 20.7 C8 19.4 6 17 6 13.5 C6 8 10.5 4 16 4 Z"/>
    <circle cx="12.1" cy="13.8" r="2"/><circle cx="19.9" cy="13.8" r="2"/>
    <path d="M16 16.2 L14.6 19.2 L17.4 19.2 Z"/>
    <path d="M13 23 L13 26.2 M16 23 L16 26.2 M19 23 L19 26.2"/>
  </symbol>
  <symbol id="cdx-i-skeleton_lord" viewBox="0 0 32 32">
    <path d="M11 6 L12.6 3 L14.6 5.2 L16 2 L17.4 5.2 L19.4 3 L21 6 Z"/>
    <path d="M16 7 C20.8 7 24.5 10.4 24.5 15.4 C24.5 18.6 22.6 20.8 20.2 21.9 L20.2 25 C20.2 26.2 19.2 27 17.8 27 L14.2 27 C12.8 27 11.8 26.2 11.8 25 L11.8 21.9 C9.4 20.8 7.5 18.6 7.5 15.4 C7.5 10.4 11.2 7 16 7 Z"/>
    <circle cx="12.5" cy="15.4" r="1.8"/><circle cx="19.5" cy="15.4" r="1.8"/>
    <path d="M16 17.3 L14.8 19.8 L17.2 19.8 Z"/>
    <path d="M13.6 23.4 L13.6 26 M16 23.4 L16 26 M18.4 23.4 L18.4 26"/>
  </symbol>
  <symbol id="cdx-i-zombie" viewBox="0 0 32 32">
    <path d="M16 5 C21 5 25.4 8.5 25.4 14 C25.4 17.5 23.4 20 20.8 21.2 L20.8 24.5 C20.8 26 19.6 27 18.1 27 L13.9 27 C12.4 27 11.2 26 11.2 24.5 L11.2 21.2 C8.6 20 6.6 17.5 6.6 14 C6.6 8.5 11 5 16 5 Z"/>
    <path d="M10.5 12.5 L14 15 M14 12.5 L10.5 15"/>
    <circle cx="20" cy="13.8" r="1.7"/>
    <path d="M16.2 6 L15 9 L17 11 L15.6 13.2"/>
    <path d="M12 22 L20 22"/>
    <path d="M13 22 L13 25.4 M16 22 L16 25.8 M19 22 L19 25.4"/>
  </symbol>
  <symbol id="cdx-i-ghoul" viewBox="0 0 32 32">
    <path d="M11 15 C11 12.2 13 10.6 16 10.6 C19 10.6 21 12.2 21 15 L21 20 C21 24 19 26.6 16 26.6 C13 26.6 11 24 11 20 Z"/>
    <path d="M11 15.5 L8.8 6.5 M14.4 12 L14 4 M17.6 12 L18 4 M21 15.5 L23.2 6.5"/>
    <path d="M21 19.5 L26 15.5"/>
    <path d="M13 22.5 C14.5 23.5 17.5 23.5 19 22.5"/>
  </symbol>
  <symbol id="cdx-i-ant" viewBox="0 0 32 32">
    <circle cx="16" cy="20.5" r="5.2"/><circle cx="16" cy="13.5" r="3.4"/><circle cx="16" cy="7.4" r="2.6"/>
    <path d="M15.2 5.2 L12.2 2.4 M16.8 5.2 L19.8 2.4"/>
    <path d="M11.2 18.5 L6.2 15.5 M11.2 21.5 L6 24.5 M20.8 18.5 L25.8 15.5 M20.8 21.5 L26 24.5"/>
  </symbol>
  <symbol id="cdx-i-ant_queen" viewBox="0 0 32 32">
    <path d="M11 5.5 L12.4 2.6 L14.4 4.8 L16 1.6 L17.6 4.8 L19.6 2.6 L21 5.5 Z"/>
    <circle cx="16" cy="8.6" r="2.6"/><circle cx="16" cy="14.6" r="3.5"/><circle cx="16" cy="21.6" r="5.4"/>
    <path d="M11 19.5 L6 16.5 M11 22.5 L6 25.5 M21 19.5 L26 16.5 M21 22.5 L26 25.5"/>
  </symbol>
  <symbol id="cdx-i-spider" viewBox="0 0 32 32">
    <ellipse cx="16" cy="19" rx="5.6" ry="6.6"/><circle cx="16" cy="10" r="3.2"/>
    <path d="M11 15.5 L4.8 10.5 M10.8 19 L3.8 19 M11.2 22 L5 26.5 M12.5 24.5 L9 29.5"/>
    <path d="M21 15.5 L27.2 10.5 M21.2 19 L28.2 19 M20.8 22 L27 26.5 M19.5 24.5 L23 29.5"/>
  </symbol>
  <symbol id="cdx-i-wolf" viewBox="0 0 32 32">
    <path d="M6.5 12 L10.6 4.8 L14.4 10.4 C15.4 10.1 16.6 10.1 17.6 10.4 L21.4 4.8 L25.5 12 C26 17 23.8 22 19.4 24 L14.2 26.8 L13.8 22.2 C10 20.2 7 16.6 6.5 12 Z"/>
    <circle cx="14" cy="14.6" r="1.3"/>
    <path d="M13.8 22.2 L18.4 21.6"/>
    <path d="M18.4 21.6 L18.4 24"/>
  </symbol>
  <symbol id="cdx-i-lycan" viewBox="0 0 32 32">
    <path d="M20.5 4 C13.5 6.5 9.5 11.5 9.5 17 C9.5 22.5 13 26.5 18.5 27 C14.5 24 12.5 20.5 12.5 16.5 C12.5 11.5 15.5 7.5 20.5 4 Z"/>
    <path d="M21 9 L26.5 5 M22.4 14 L28.5 11 M22.4 19 L28.5 18"/>
  </symbol>
  <symbol id="cdx-i-darkelf" viewBox="0 0 32 32">
    <path d="M16 4 C21.5 4 25.5 8.5 25.5 15 C25.5 20 23 24 20.5 26.5 L11.5 26.5 C9 24 6.5 20 6.5 15 C6.5 8.5 10.5 4 16 4 Z"/>
    <path d="M11.8 13 C11.8 17 13.4 19.6 16 20.6 C18.6 19.6 20.2 17 20.2 13 C18.6 12.2 13.4 12.2 11.8 13 Z"/>
    <path d="M13.4 15 L15 16.2 M18.6 15 L17 16.2"/>
    <path d="M3.5 27.5 L8.5 22.5 M28.5 27.5 L23.5 22.5"/>
  </symbol>
  <symbol id="cdx-i-bugbear" viewBox="0 0 32 32">
    <circle cx="8.6" cy="8.8" r="2.6"/><circle cx="23.4" cy="8.8" r="2.6"/>
    <path d="M16 6.5 C21.5 6.5 25.5 10.5 25.5 16 C25.5 21.5 21.5 26 16 26 C10.5 26 6.5 21.5 6.5 16 C6.5 10.5 10.5 6.5 16 6.5 Z"/>
    <path d="M10.8 12.2 L13.6 13.2 M21.2 12.2 L18.4 13.2"/>
    <circle cx="12.4" cy="14.6" r="1.1"/><circle cx="19.6" cy="14.6" r="1.1"/>
    <path d="M13.4 18.6 C13.4 17.4 14.5 17 16 17 C17.5 17 18.6 17.4 18.6 18.6 C18.6 20.6 17.5 22.2 16 22.2 C14.5 22.2 13.4 20.6 13.4 18.6 Z"/>
    <path d="M14.2 21.8 L14.6 24 L15.4 22.2 M17.8 21.8 L17.4 24 L16.6 22.2"/>
  </symbol>
  <symbol id="cdx-i-harpy" viewBox="0 0 32 32">
    <path d="M4 20 C8 9 17 5 27 5 C24 9 23 12 23 15 C20.5 14 18.5 14.5 17 16 C19 16.5 20.5 17.5 21.5 19 C18 19 15.5 20.5 14 23 C11 24 7 23 4 20 Z"/>
    <path d="M9.5 16.5 L16 10 M12 19.5 L20 12"/>
  </symbol>
  <symbol id="cdx-i-ogre" viewBox="0 0 32 32">
    <path d="M18 4.5 C20.8 4.5 22.4 6.3 22.4 9 L21.2 17.2 L14.8 17.2 L13.6 9 C13.6 6.3 15.2 4.5 18 4.5 Z"/>
    <path d="M15.8 17.2 L14.8 28 L17.8 28 L16.8 17.2"/>
    <path d="M18 3 L18 1.4 M23.2 6.8 L25.2 5.8 M12.8 6.8 L10.8 5.8"/>
    <path d="M24 13 L27.5 12.5 M10.5 13 L7 12.5"/>
  </symbol>
  <symbol id="cdx-i-drake" viewBox="0 0 32 32">
    <path d="M5.5 16 C7.5 10 12.5 6.8 18.8 6.8 L26 3 L24.5 10 C26 12 26.6 14 26 16 C24 20 20 23 14 23 L6.8 25.2 L9 19 C7.5 18.2 6.2 17.2 5.5 16 Z"/>
    <circle cx="17" cy="12.4" r="1.3"/>
    <path d="M18.8 6.8 L21 2.4"/>
    <path d="M9.5 19.2 C12 18.2 14.5 18.2 16.5 19.2"/>
    <path d="M22.5 15.5 L26 14.5"/>
  </symbol>
  <symbol id="cdx-i-lizard" viewBox="0 0 32 32">
    <path d="M13 9.5 C17 9.5 19.4 12.2 19.4 15.6 C19.4 19.6 16.4 22.6 12.4 22.6 C9 22.6 6.8 19.8 6.8 16.4 C6.8 12.4 9.4 9.5 13 9.5 Z"/>
    <path d="M19.2 18.5 C22 20.4 24.2 22.6 25.4 26.4"/>
    <circle cx="11" cy="13.4" r="1.2"/>
    <path d="M9.5 9.8 L11 7.2 M13.2 9 L14.6 6.4 M16.6 9.4 L18.2 7"/>
  </symbol>
  <symbol id="cdx-i-knight" viewBox="0 0 32 32">
    <path d="M10 8 C10 5.5 12.5 4 16 4 C19.5 4 22 5.5 22 8 L23 19 C23 23 20 26.5 16 27 C12 26.5 9 23 9 19 Z"/>
    <path d="M11 12.6 L21 12.6 M11 16.4 L21 16.4"/>
    <path d="M16 4 C17 1.6 20 1 22 2"/>
    <path d="M13 20 L13 24.2 M16 20 L16 24.6 M19 20 L19 24.2"/>
  </symbol>
  <symbol id="cdx-i-deathknight" viewBox="0 0 32 32">
    <path d="M16 3 L16 29"/>
    <path d="M14.4 6 L16 3 L17.6 6"/>
    <path d="M11.5 23 L20.5 23"/>
    <path d="M11 9.5 C11 7 13 5.5 16 5.5 C19 5.5 21 7 21 9.5 L21.6 17.5 C21.6 21 19 23.6 16 24.2 C13 23.6 10.4 21 10.4 17.5 Z"/>
    <path d="M12.6 13.5 L15.2 15 M19.4 13.5 L16.8 15"/>
  </symbol>
  <symbol id="cdx-i-golem" viewBox="0 0 32 32">
    <path d="M12 4 L20 4 L20 11.2 L12 11.2 Z"/>
    <path d="M6 14 L26 14 L24.4 26.4 L7.6 26.4 Z"/>
    <path d="M16 14.4 L15 19 L17.2 23"/>
    <path d="M13.2 7.4 L13.2 8 M18.8 7.4 L18.8 8"/>
    <path d="M10.5 18 L12.5 18 M19.5 21 L21 21"/>
  </symbol>
  <symbol id="cdx-i-troll" viewBox="0 0 32 32">
    <path d="M11 6.5 C11 4.2 13 3 16 3 C19 3 21 4.2 21 6.5 L22 14 C22 18 19.5 20.6 16 20.6 C12.5 20.6 10 18 10 14 Z"/>
    <path d="M5 29 C6 24 10.5 21 16 21 C21.5 21 26 24 27 29"/>
    <path d="M11.5 18.4 L12.6 16.6 L13.6 18.6 M20.5 18.4 L19.4 16.6 L18.4 18.6"/>
    <circle cx="13" cy="11.6" r="1.1"/><circle cx="19" cy="11.6" r="1.1"/>
  </symbol>
  <symbol id="cdx-i-wraith" viewBox="0 0 32 32">
    <path d="M16 4 C21 4 24.5 8 24.5 14 C24.5 19 22 23 22 27 C20 25.5 18 25.5 16 27 C14 25.5 12 25.5 10 27 C10 23 7.5 19 7.5 14 C7.5 8 11 4 16 4 Z"/>
    <circle cx="12.8" cy="14" r="1.6"/><circle cx="19.2" cy="14" r="1.6"/>
    <path d="M14.2 19.4 C15.3 20.3 16.7 20.3 17.8 19.4"/>
  </symbol>
  <symbol id="cdx-i-fairy" viewBox="0 0 32 32">
    <path d="M16 9.5 L19.2 15.8 L16 22.2 L12.8 15.8 Z"/>
    <path d="M12.8 14 C8.2 8.2 4 8 4 12.8 C4 16.8 8 19 12.8 18 Z"/>
    <path d="M19.2 14 C23.8 8.2 28 8 28 12.8 C28 16.8 24 19 19.2 18 Z"/>
    <path d="M16 6 L16 3.4 M8.5 22.5 L6.8 24.2 M23.5 22.5 L25.2 24.2"/>
  </symbol>
  <symbol id="cdx-i-larva" viewBox="0 0 32 32">
    <circle cx="7" cy="22.4" r="3.4"/><circle cx="12" cy="20.2" r="3.3"/><circle cx="17" cy="17.6" r="3.1"/><circle cx="21.4" cy="14.2" r="2.9"/><circle cx="25" cy="10.2" r="2.6"/>
    <path d="M25.2 8.2 L27.2 5.4 M23.2 9.4 L22.6 6"/>
    <path d="M4.5 27.5 L29 27.5"/>
  </symbol>
  <symbol id="cdx-i-hound" viewBox="0 0 32 32">
    <path d="M8 10.5 L11 5.2 L15 9.2 C16 9 17 9 18 9.2 L22 5.2 L24 10.5 C24.6 14.8 23 19 20 21.2 L20 26.4 L12 26.4 L12 21.2 C9.4 19 8.3 14.8 8 10.5 Z"/>
    <circle cx="13.2" cy="13.4" r="1.2"/><circle cx="19" cy="13.4" r="1.2"/>
    <path d="M14 20.4 L18 20.4 M16 17.6 L16 19.8"/>
    <path d="M14.4 22 L14.4 25 M17.6 22 L17.6 25"/>
  </symbol>
  <symbol id="cdx-i-guardian" viewBox="0 0 32 32">
    <path d="M16 4.5 L25.5 8 L24.6 17.6 C23.6 22.4 20.4 26 16 27.6 C11.6 26 8.4 22.4 7.4 17.6 L6.5 8 Z"/>
    <path d="M6.5 8 C3.8 6.2 2.6 4.2 3 2.6 C5 3 7 4.4 8.6 6.4 M25.5 8 C28.2 6.2 29.4 4.2 29 2.6 C27 3 25 4.4 23.4 6.4"/>
    <path d="M16 10.5 L16 21.5 M12.2 14 L19.8 14"/>
  </symbol>
  <symbol id="cdx-i-octopus" viewBox="0 0 32 32">
    <path d="M16 4 C21.2 4 25 8 25 13 C25 17 22.2 19 22 21 L10 21 C9.8 19 7 17 7 13 C7 8 10.8 4 16 4 Z"/>
    <circle cx="12.6" cy="13.2" r="1.5"/><circle cx="19.4" cy="13.2" r="1.5"/>
    <path d="M10 21 C8.4 24.6 6.4 26.8 4.4 27.2 M13 21 C12 24.8 11 27.6 9.8 29 M19 21 C20 24.8 21 27.6 22.2 29 M22 21 C23.6 24.6 25.6 26.8 27.6 27.2"/>
  </symbol>
  <symbol id="cdx-i-orca" viewBox="0 0 32 32">
    <path d="M4 17 C8 11 15 9 21 11 L26 6 L26 13 C28 15 29 17 29 19 L25 20 C23 24 18 26 12 25 C8 24 5 21 4 17 Z"/>
    <circle cx="10.5" cy="17" r="1.2"/>
    <path d="M15 18 L13 23"/>
    <path d="M8 28 L24 28"/>
  </symbol>
  <symbol id="cdx-i-balrog" viewBox="0 0 32 32">
    <path d="M16 3 C19 7 23 9 23 15 C23 16.5 24.5 17.5 25.5 18 C24.5 23 21 27 16 27 C11 27 7.5 23 6.5 18 C7.5 17.5 9 16.5 9 15 C9 13 10 11.5 11 10 C11.5 12 12.5 12.5 13 12 C13 9 14.5 6 16 3 Z"/>
    <path d="M16 14 C18 16 19 18 18.5 21 C17.8 23.5 16.5 24 16 24 C15.5 24 14.2 23.5 13.5 21 C13 18 14.5 16.5 16 14 Z"/>
    <path d="M12.6 15.2 L14.4 16.4 M19.4 15.2 L17.6 16.4"/>
  </symbol>
  <symbol id="cdx-i-demon" viewBox="0 0 32 32">
    <path d="M16 7 C21 7 24.5 10 24.5 15 C24.5 19 22.6 22.2 19.6 23.6 L19.6 27 L12.4 27 L12.4 23.6 C9.4 22.2 7.5 19 7.5 15 C7.5 10 11 7 16 7 Z"/>
    <path d="M8.6 10 C5.6 8 4.2 5.6 4.6 3.2 C7 4.6 9.4 6.2 11.4 8.2 M23.4 10 C26.4 8 27.8 5.6 27.4 3.2 C25 4.6 22.6 6.2 20.6 8.2"/>
    <path d="M10.6 13.4 L14.4 15 M21.4 13.4 L17.6 15"/>
    <path d="M12.6 21.8 L13.4 25 L14.6 22.2 M19.4 21.8 L18.6 25 L17.4 22.2"/>
  </symbol>
  <symbol id="cdx-i-minotaur" viewBox="0 0 32 32">
    <path d="M9.2 12.6 C9.2 9.2 12 7 16 7 C20 7 22.8 9.2 22.8 12.6 L22 20.8 C20.6 24.4 18.6 26 16 26 C13.4 26 11.4 24.4 10 20.8 Z"/>
    <path d="M9.4 11.4 C6.4 9.4 4.4 6.4 4.2 3.4 C7.2 4.4 9.6 6.4 11.6 8.8 M22.6 11.4 C25.6 9.4 27.6 6.4 27.8 3.4 C24.8 4.4 22.4 6.4 20.4 8.8"/>
    <circle cx="12.6" cy="14.2" r="1.2"/><circle cx="19.4" cy="14.2" r="1.2"/>
    <circle cx="16" cy="21" r="2"/>
    <path d="M14.4 21 L17.6 21"/>
  </symbol>
  <symbol id="cdx-i-treasure" viewBox="0 0 32 32">
    <path d="M4.5 12.5 L27.5 12.5 L27.5 25.5 L4.5 25.5 Z"/>
    <path d="M4.5 12.5 C4.5 9 7.2 6.5 10.5 6.5 L21.5 6.5 C24.8 6.5 27.5 9 27.5 12.5"/>
    <path d="M9 12.5 L9 25.5 M23 12.5 L23 25.5"/>
    <path d="M14 16 L18 16 L18 20 L14 20 Z"/>
    <path d="M16 16 L16 18.4"/>
  </symbol>
  <symbol id="cdx-i-generic" viewBox="0 0 32 32">
    <path d="M16 5 L26 16 L16 27 L6 16 Z"/>
    <path d="M16 11 L21 16 L16 21 L11 16 Z"/>
  </symbol>
</svg>`;

  /* ── 유틸 ───────────────────────────────────────────────────── */
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return ({ '&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;', "'":'&#39;' })[c]; }); }
  function escAttr(s) { return esc(s).replace(/`/g, '&#96;'); }
  function toInt(v, d) { var n = Math.floor(Number(v)); return isFinite(n) ? n : (d == null ? 0 : d); }
  function signed(v) { var n = Number(v) || 0; n = Math.round(n * 100) / 100; return (n > 0 ? '+' : '') + n; }
  function fmtVal(v) { var n = Math.round((Number(v) || 0) * 100) / 100; return String(n); }
  function normalizeRank(r) { r = String(r == null ? 'normal' : r); return RANK_ALIAS[r] || 'normal'; }
  function normalizeRegion(r) {
    if (r == null) return 'zl';
    var k = String(r);
    if (REGIONS[k]) return k;
    if (REGION_ALIAS[k]) return REGION_ALIAS[k];
    return 'zl';
  }
  function iconOf(key) { return (ICON_KEYS.indexOf(key) >= 0) ? key : 'generic'; }
  var DEC_KEYS = { REGEN: 1, MPREGEN: 1, POTION: 1 };
  function powerOf(bonus) {
    var b = bonus || {}, s = 0;
    Object.keys(b).forEach(function (k) { s += (Number(b[k]) || 0) * (POWER_W[k] || 0); });
    return Math.round(s);
  }
  function normalizeBonus(b) {
    var out = {};
    if (!b || typeof b !== 'object') return out;
    Object.keys(b).forEach(function (k) {
      var kk = String(k).toUpperCase();
      if (kk === 'DEF' || kk === 'ARMOR') kk = 'AC';
      if (kk === 'POWER' || kk === 'CP') return;
      var v = Number(b[k]);
      if (!(isFinite(v) && v !== 0)) return;
      out[kk] = DEC_KEYS[kk] ? (Math.round(v * 100) / 100) : Math.round(v);
    });
    return out;
  }
  /* v5.6.12 (#62923·#62958): 정수 4단계 마일스톤 1 · 5 · 10 · 50 */
  var MILESTONES = [1, 5, 10, 50];
  function normalizeMilestones(ms, total) {
    var t = Math.max(0, toInt(total, 0));
    if (Array.isArray(ms) && ms.length) {
      return ms.map(function (x, i) {
        var n = Math.max(1, toInt(x && x.n, MILESTONES[i] || 1));
        return { step: i, n: n, bonus: normalizeBonus(x && x.bonus), reached: !!(x && x.reached), claimed: !!(x && x.claimed) };
      });
    }
    return MILESTONES.map(function (n, i) { return { step: i, n: n, bonus: {}, reached: t >= n, claimed: false }; });
  }
  /* v5.6.26: 등급별 원정 정수 확률 — 일반 0.8 · 변종 0.5 · 정예 1.2 · 준보스 5 · 보스 20 */
  function expedDropOf(dp, rank) {
    var R = { normal: 0.8, variant: 0.5, elite: 1.2, semi_boss: 5, boss: 20 };
    if (rank && R[rank] != null) return R[rank];
    var d = Number(dp) || 0; if (d === 1.5) return 0.8; if (d === 2.5) return 1.2; if (d === 10) return 5; if (d === 40) return 20;
    return Math.round(d * 5) / 10;
  }
  function normalizeMonster(m) {
    m = m || {};
    var rank = normalizeRank(m.rank != null ? m.rank : m.grade);
    var rk = RANK[rank];
    var target = Math.max(1, toInt(m.target != null ? m.target : m.registerGoal, 50));
    var registered = Math.max(0, Math.min(target, toInt(m.registered, 0)));
    var total = Math.max(registered, toInt(m.total, registered));
    var owned = Math.max(0, toInt(m.owned, 0));
    var milestones = normalizeMilestones(m.milestones, total);
    var claimedAny = milestones.some(function (x) { return x.claimed; }) || !!m.claimed;
    var claimable = milestones.some(function (x) { return x.reached && !x.claimed; });
    var claimedCount = milestones.filter(function (x) { return x.claimed; }).length;
    var reachedCount = milestones.filter(function (x) { return x.reached; }).length;
    var discovered = (m.discovered != null) ? !!m.discovered : (total > 0 || owned > 0 || claimedAny || toInt(m.kills, 0) > 0);
    var dropRaw = (m.dropPct != null ? m.dropPct : m.drop_rate);
    var dropPct = (dropRaw != null && isFinite(Number(dropRaw))) ? Math.max(0, Number(dropRaw)) : 0;
    var expRaw = (m.expedDropPct != null ? m.expedDropPct : m.exped_drop_rate);
    var expd = (expRaw != null && isFinite(Number(expRaw))) ? Math.max(0, Number(expRaw)) : expedDropOf(dropPct, rank);
    var regionId = normalizeRegion(m.region != null ? m.region : (m.region_key != null ? m.region_key : m.zone));
    return {
      id: String(m.id != null ? m.id : (m.monsterId || m.monster_id || '')),
      name: String(m.name || m.monster_name || m.id || '???'),
      rank: rank, rankName: String(m.rankName || m.rank_name || rk.name), rankColor: rk.color,
      region: regionId,
      group: GROUP_IDS.indexOf(m.group) >= 0 ? m.group : (REGIONS[regionId] ? REGIONS[regionId].group : 'gboss'),
      spawn: String(m.spawn || m.region_name || ''),
      expedition: (m.expedition != null) ? !!m.expedition : true,
      icon: iconOf(String(m.icon || m.icon_key || 'generic')),
      essenceName: String(m.essenceName || m.essence_name || m.tokenName || '정수'),
      lore: String(m.lore || m.lore_1line || ''),
      target: target, registered: registered, total: total, owned: owned, claimed: claimedAny, discovered: discovered,
      milestones: milestones, claimable: claimable, claimedCount: claimedCount, reachedCount: reachedCount,
      kills: Math.max(0, toInt(m.kills, 0)),
      dropPct: dropPct, expedDropPct: expd,
      bonus: normalizeBonus((milestones[0] && milestones[0].bonus) || m.bonus || m.bonus_stat)
    };
  }
  function computeSummary(list) {
    var total = list.length, completed = 0, discovered = 0, claimable = 0, ready = 0, claimed = 0;
    var bonus = {};
    for (var i = 0; i < list.length; i++) {
      var m = list[i];
      var ms = m.milestones || [];
      if (ms.length && ms.every(function (x) { return x.reached; })) completed++;
      if (m.discovered) discovered++;
      ms.forEach(function (x) {
        if (x.reached && !x.claimed) claimable++;
        if (x.claimed) {
          claimed++;
          Object.keys(x.bonus || {}).forEach(function (k) { bonus[k] = Math.round(((bonus[k] || 0) + Number(x.bonus[k])) * 100) / 100; });
        }
      });
      if (m.owned > 0 && ms.some(function (x) { return !x.reached; })) ready++;
    }
    return { total: total, completed: completed, discovered: discovered, claimable: claimable, ready: ready, claimed: claimed, bonus: bonus, power: powerOf(bonus) };
  }

  /* ── 셸 (renderCodexSheet 내부에서 1회 생성) ──────────────────── */
  var SHELL = `
<div class="cdx-wrap">
  <header class="cdx-head">
    <div class="cdx-head-l">
      <span class="cdx-emblem" aria-hidden="true"><svg viewBox="0 0 32 32"><use href="#cdx-i-emblem"/></svg></span>
      <div class="cdx-head-t">
        <div class="cdx-kicker">《JIU ONLINE》 · MONSTER CODEX</div>
        <h1 class="cdx-title">도감</h1>
      </div>
    </div>
    <div class="cdx-head-r">
      <span class="cdx-found">발견 <b id="cdxFoundN">0</b>/<span id="cdxFoundT">0</span></span>
      <span class="cdx-ver">v5.6 UI</span>
    </div>
  </header>

  <section class="cdx-sum" aria-label="누적 영구 보너스 요약">
    <div class="cdx-sum-row" id="cdxSumRow"></div>
    <div class="cdx-gauge" aria-hidden="true"><i id="cdxGaugeFill"></i></div>
  </section>

  <nav class="cdx-tabs" role="tablist" aria-label="도감 탭">
    <button type="button" class="cdx-tab cdx-is-on" role="tab" aria-selected="true" data-cdx-tab="all">전체 몬스터 <em id="cdxTabAllN">0</em></button>
    <button type="button" class="cdx-tab" role="tab" aria-selected="false" data-cdx-tab="ready">등록 가능 <em id="cdxTabReadyN">0</em></button>
    <button type="button" class="cdx-tab" role="tab" aria-selected="false" data-cdx-tab="reward">완성 보상 <em id="cdxTabRewardN">0</em></button>
  </nav>

  <div class="cdx-body">
    <main class="cdx-main" aria-label="몬스터 목록">
      <div class="cdx-chips" id="cdxChips" role="group" aria-label="지역 필터"></div>
      <div class="cdx-grid-wrap" id="cdxGridWrap"></div>
    </main>
    <aside class="cdx-sheet" id="cdxSheet" aria-label="몬스터 상세">
      <span class="cdx-sheet-grab" aria-hidden="true"></span>
      <button type="button" class="cdx-sheet-x" data-cdx-act="close-sheet" aria-label="상세 닫기"><svg viewBox="0 0 32 32" aria-hidden="true"><use href="#cdx-i-x"/></svg></button>
      <div class="cdx-sheet-body" id="cdxSheetBody"></div>
    </aside>
  </div>
</div>
<div class="cdx-backdrop" id="cdxBackdrop"></div>
<div class="cdx-toast" id="cdxToast" role="status" aria-live="polite"></div>`;

  /* ── 메인: renderCodexSheet(rootEl, api) ─────────────────────── */
  function renderCodexSheet(rootEl, api) {
    if (!rootEl) throw new Error('renderCodexSheet: rootEl is required');
    if (!api || typeof api.getMonsters !== 'function') throw new Error('renderCodexSheet: api.getMonsters is required');
    api = api || {};

    var state = {
      tab: (api.initialTab === 'ready' || api.initialTab === 'reward') ? api.initialTab : 'all',
      region: (api.initialRegion && (api.initialRegion === 'all' || GROUP_IDS.indexOf(api.initialRegion) >= 0)) ? api.initialRegion : 'all',
      selectedId: api.initialSelectedId || null,
      sheetOpen: !!api.initialSheetOpen
    };
    var toastTimer = 0;

    rootEl.classList.add('cdx-root');
    rootEl.innerHTML = SPRITE + SHELL;

    function q(id) { return rootEl.querySelector('#' + id); }
    var els = {
      sumRow: q('cdxSumRow'), gauge: q('cdxGaugeFill'), foundN: q('cdxFoundN'), foundT: q('cdxFoundT'),
      tabAllN: q('cdxTabAllN'), tabReadyN: q('cdxTabReadyN'), tabRewardN: q('cdxTabRewardN'),
      tabs: Array.prototype.slice.call(rootEl.querySelectorAll('[data-cdx-tab]')),
      chips: q('cdxChips'), gridWrap: q('cdxGridWrap'), sheet: q('cdxSheet'), sheetBody: q('cdxSheetBody'),
      backdrop: q('cdxBackdrop'), toast: q('cdxToast')
    };

    function isMobile() { try { return window.matchMedia('(max-width:859px)').matches; } catch (e) { return false; } }
    function getList() { return (api.getMonsters() || []).map(normalizeMonster); }
    function findIn(list, id) { for (var i = 0; i < list.length; i++) if (list[i].id === id) return list[i]; return null; }

    /* ── 헤더 요약 ── */
    function renderSummary(list, sm) {
      var pct = sm.total ? Math.round(sm.completed / sm.total * 100) : 0;
      var sumChips = '';
      ['HP','MP','REGEN','MPREGEN','POTION','ADDDMG'].forEach(function (k) {
        if (!sm.bonus[k]) return;
        sumChips += '<span class="cdx-dot">·</span><span class="cdx-stat">' + (STAT_LABEL[k] || k) + ' <b>' + signed(sm.bonus[k]) + '</b></span>';
      });
      els.sumRow.innerHTML =
        '<span class="cdx-sum-done">완성 <b>' + sm.completed + '</b><i>/</i>' + sm.total + '</span>' +
        '<span class="cdx-dot">·</span>' +
        '<span class="cdx-sum-pow"><svg class="cdx-ico-pow" viewBox="0 0 32 32" aria-hidden="true"><use href="#cdx-i-power"/></svg>전투력 <b>+' + sm.power + '</b></span>' +
        sumChips +
        '<span class="cdx-sum-pct">' + pct + '%</span>';
      els.gauge.style.width = pct + '%';
      els.foundN.textContent = String(sm.discovered);
      els.foundT.textContent = String(sm.total);
    }

    /* ── 탭 ── */
    function renderTabs(sm) {
      els.tabAllN.textContent = String(sm.total);
      els.tabReadyN.textContent = String(sm.ready);
      els.tabRewardN.textContent = String(sm.claimable);
      els.tabRewardN.classList.toggle('cdx-is-hot', sm.claimable > 0);
      els.tabs.forEach(function (b) {
        var on = b.getAttribute('data-cdx-tab') === state.tab;
        b.classList.toggle('cdx-is-on', on);
        b.setAttribute('aria-selected', on ? 'true' : 'false');
      });
    }

    /* ── 지역 칩 ── */
    function renderChips() {
      var html = '';
      GROUP_CHIPS.forEach(function (c) {
        html += '<button type="button" class="cdx-chip' + (state.region === c.id ? ' cdx-is-on' : '') + '" data-cdx-region="' + c.id + '" aria-pressed="' + (state.region === c.id ? 'true' : 'false') + '">' + esc(c.label) + '</button>';
      });
      els.chips.innerHTML = html;
    }

    function inRegion(m) {
      if (state.region === 'all') return true;
      return m.group === state.region;
    }
    function filtered(list) {
      return list.filter(function (m) {
        if (!inRegion(m)) return false;
        var ms = m.milestones || [];
        if (state.tab === 'ready') return m.owned > 0 && ms.some(function (x) { return !x.reached; });
        if (state.tab === 'reward') return ms.some(function (x) { return x.reached && !x.claimed; }) || (m.claimedCount || 0) > 0;
        return true;
      });
    }

    /* ── 카드 — v5.6.12: 정수 4단계 마일스톤 1/5/10/50 미니 표시 ── */
    function cardHtml(m) {
      var ms = (m.milestones && m.milestones.length) ? m.milestones : normalizeMilestones(null, m.total);
      var undisc = !m.discovered;
      var allDone = ms.length > 0 && ms.every(function (x) { return x.claimed; });
      var anyReached = ms.some(function (x) { return x.reached; });
      var claim = ms.some(function (x) { return x.reached && !x.claimed; });
      var ready = !claim && m.owned > 0 && ms.some(function (x) { return !x.reached; });
      var isEmpty = m.discovered && !anyReached && m.owned === 0 && !claim;
      var cls = 'cdx-card';
      if (undisc) cls += ' cdx-is-undisc';
      else if (isEmpty) cls += ' cdx-is-empty';
      if (ready) cls += ' cdx-is-ready';
      if (claim) cls += ' cdx-is-claim';
      if (allDone) cls += ' cdx-is-done';
      if (m.id === state.selectedId) cls += ' cdx-is-sel';

      var badge = '';
      if (ready) badge = '<span class="cdx-card-badge">등록</span>';
      else if (claim) badge = '<span class="cdx-card-badge cdx-card-badge-claim">보상</span>';
      else if (allDone) badge = '<span class="cdx-card-seal" aria-hidden="true"><svg viewBox="0 0 32 32"><use href="#cdx-i-check"/></svg></span>';

      var pct = undisc ? 0 : Math.min(100, Math.max(0, Math.round(m.total / 50 * 100)));
      var name = undisc ? '???' : esc(m.name);
      var msMini = ms.map(function (x) { return '<i class="' + (x.claimed ? 'is-c' : (x.reached ? 'is-r' : '')) + '">' + x.n + '</i>'; }).join('');
      var num = undisc
        ? '<span class="cdx-card-num">미발견</span>'
        : '<span class="cdx-card-num">정수 <b>' + m.total + '</b>/50<span class="cdx-ms-mini" aria-hidden="true">' + msMini + '</span></span>';

      return '<button type="button" class="' + cls + '" style="--cdx-rc:' + m.rankColor + '" data-cdx-card="' + escAttr(m.id) + '" aria-label="' + escAttr(undisc ? '미발견 몬스터' : m.name) + '">' +
        badge +
        '<span class="cdx-card-ico"><svg viewBox="0 0 32 32" aria-hidden="true"><use href="#cdx-i-' + m.icon + '"/></svg></span>' +
        '<span class="cdx-card-name">' + name + '</span>' +
        '<span class="cdx-card-bar"><i style="width:' + pct + '%"></i></span>' +
        num + '</button>';
    }

    function emptyHtml(title, sub) {
      return '<div class="cdx-empty"><svg viewBox="0 0 32 32" aria-hidden="true"><use href="#cdx-i-orb"/></svg><b>' + esc(title) + '</b><span>' + esc(sub) + '</span></div>';
    }

    function renderGrid(list) {
      var items = filtered(list);
      var html = '';
      if (state.tab === 'reward') {
        if (!items.length) {
          html = emptyHtml('수령할 마일스톤 보상이 아직 없습니다', '정수를 모아 1 · 5 · 10 · 50개 단계를 달성하면 영구 보너스를 받을 수 있습니다');
        } else {
          var claimable = items.filter(function (m) { return m.claimable; });
          var done = items.filter(function (m) { return !m.claimable && (m.claimedCount || 0) > 0; });
          html += '<div class="cdx-sec-head"><span>수령 대기</span><b>' + claimable.length + '</b></div>';
          html += claimable.length ? '<div class="cdx-grid">' + claimable.map(cardHtml).join('') + '</div>' : '<div class="cdx-sec-note">수령 대기 중인 보상이 없습니다.</div>';
          html += '<div class="cdx-sec-head"><span>수령 완료</span><b>' + done.length + '</b></div>';
          html += done.length ? '<div class="cdx-grid">' + done.map(cardHtml).join('') + '</div>' : '<div class="cdx-sec-note">아직 수령한 보상이 없습니다.</div>';
        }
      } else if (state.tab === 'ready') {
        if (!items.length) html = emptyHtml('등록 가능한 정수가 없습니다', '사냥과 원정으로 정수를 모으면 여기에 표시됩니다');
        else html = '<div class="cdx-sec-note">보유 중인 정수를 도감에 등록할 수 있습니다 — 카드를 눌러 상세에서 등록하세요.</div><div class="cdx-grid">' + items.map(cardHtml).join('') + '</div>';
      } else {
        if (!items.length) html = emptyHtml('이 지역의 몬스터가 없습니다', '다른 지역 필터를 선택해 보세요');
        else html = '<div class="cdx-grid">' + items.map(cardHtml).join('') + '</div>';
      }
      els.gridWrap.innerHTML = html;
    }

    /* ── 상세 시트 ── */
    function bonusText(bonus) {
      var parts = [];
      Object.keys(bonus || {}).forEach(function (k) {
        if (bonus[k]) parts.push((STAT_LABEL[k] || k) + ' ' + signed(bonus[k]) + (k === 'POTION' ? '%' : ''));
      });
      return parts.join(' · ');
    }
    function bonusChips(bonus) {
      var h = '';
      Object.keys(bonus || {}).forEach(function (k) {
        if (!bonus[k]) return;
        h += '<span class="cdx-bchip"><i>' + esc(STAT_LABEL[k] || k) + '</i><b>' + signed(bonus[k]) + (k === 'POTION' ? '%' : '') + '</b></span>';
      });
      return h;
    }

    function sheetHtml(m) {
      var rk = RANK[m.rank] || RANK.normal;
      var reg = REGIONS[m.region] || REGIONS.zl;
      var locName = (reg.mark ? reg.mark + ' ' : '') + reg.name;
      var tag = m.expedition ? '<span class="cdx-tag">원정 포함</span>' : '';

      if (!m.discovered) {
        return '' +
          '<div class="cdx-hero cdx-hero-undisc">' +
            '<div class="cdx-hero-ico"><svg viewBox="0 0 32 32" aria-hidden="true"><use href="#cdx-i-' + m.icon + '"/></svg></div>' +
            '<div class="cdx-hero-txt">' +
              '<div class="cdx-hero-rank" style="color:#737b84">미발견</div>' +
              '<h2 class="cdx-hero-name">???</h2>' +
              '<div class="cdx-hero-loc"><svg viewBox="0 0 32 32" aria-hidden="true"><use href="#cdx-i-pin"/></svg><span>' + esc(locName) + '</span>' + tag + '</div>' +
            '</div>' +
          '</div>' +
          '<div class="cdx-ess">' +
            '<div class="cdx-ess-head"><span class="cdx-ess-orb"><svg viewBox="0 0 32 32" aria-hidden="true"><use href="#cdx-i-orb"/></svg></span><span class="cdx-ess-name">???의 정수</span></div>' +
            '<p class="cdx-ess-lore">아직 모습을 드러내지 않았다. 이 지역에서 정수를 처음 얻으면 도감에 새겨진다.</p>' +
            '<div class="cdx-ess-meta"><span>출현 <b>' + esc(m.spawn || locName) + '</b></span></div>' +
          '</div>' +
          '<div class="cdx-bonus">' +
            '<div class="cdx-bonus-head"><span>영구 보너스</span></div>' +
            '<div class="cdx-bonus-undisc">미발견 — 정수를 얻으면 능력치가 공개됩니다.</div>' +
          '</div>' +
          '<div class="cdx-act">' +
            '<div class="cdx-act-note">이 지역에서 정수를 처음 얻으면 발견됩니다</div>' +
            '<button type="button" class="cdx-btn" disabled>미발견</button>' +
            debugHtml() +
          '</div>';
      }

      var ms = (m.milestones && m.milestones.length) ? m.milestones : normalizeMilestones(null, m.total);
      var claimableMs = ms.filter(function (x) { return x.reached && !x.claimed; });
      var pendingMs = ms.filter(function (x) { return !x.reached; });
      var nextClaim = claimableMs[0] || null;
      var allDone = ms.length > 0 && ms.every(function (x) { return x.claimed; });
      var msHtml = ms.map(function (x, i) {
        var prev = i === 0 ? 0 : ms[i - 1].n;
        var span = Math.max(1, x.n - prev);
        var frac = Math.min(1, Math.max(0, (m.total - prev) / span));
        var st = x.claimed ? 'done' : (x.reached ? 'ready' : 'wait');
        var bchips = bonusChips(x.bonus);
        if (!bchips) bchips = '<span class="cdx-bonus-undisc">보너스 없음</span>';
        var stTxt = x.claimed ? '수령 완료' : (x.reached ? '달성 · 수령 가능' : ('앞으로 ' + Math.max(0, x.n - m.total) + '개'));
        var claimBtn = (x.reached && !x.claimed) ? '<button type="button" class="cdx-btn cdx-btn-gold cdx-btn-claim cdx-ms-claim" data-cdx-act="claim" data-cdx-tier="' + i + '">보상 받기</button>' : '';
        return '<div class="cdx-ms-row cdx-ms-' + st + '" data-cdx-ms="' + i + '" data-cdx-ms-n="' + x.n + '">' +
          '<div class="cdx-ms-head"><span class="cdx-ms-n">' + x.n + '개</span><span class="cdx-ms-bar"><i style="width:' + Math.round(frac * 100) + '%"></i></span><span class="cdx-ms-st">' + stTxt + '</span></div>' +
          '<div class="cdx-ms-b">' + bchips + '</div>' + claimBtn +
        '</div>';
      }).join('');

      var actType = 'register', label = '정수 등록', disabled = false, cls = 'cdx-btn cdx-btn-gold', note = '', icon = '', btnTier = '';
      if (nextClaim) {
        actType = 'claim'; label = '보상 받기 (' + nextClaim.n + '개 단계)'; cls = 'cdx-btn cdx-btn-gold cdx-btn-claim'; btnTier = String(nextClaim.step);
        note = nextClaim.n + '개 달성 — 영구 보너스 <b>' + bonusText(nextClaim.bonus) + '</b> 를 받으세요';
      } else if (m.owned > 0 && pendingMs.length) {
        note = '보유 정수 <b>' + m.owned + '</b> · 누적 <b>' + m.total + '</b>/50 — [정수 등록]으로 마일스톤을 채우세요';
      } else if (!pendingMs.length) {
        actType = 'done'; label = allDone ? '마일스톤 완성' : '모두 수령 완료'; disabled = true; cls = 'cdx-btn cdx-btn-done';
        note = '1 · 5 · 10 · 50개 마일스톤을 모두 달성했습니다';
        icon = '<svg viewBox="0 0 32 32" aria-hidden="true"><use href="#cdx-i-check"/></svg>';
      } else {
        disabled = true; cls = 'cdx-btn';
        note = '보유 정수가 없습니다 — 처치·원정으로 모으세요';
      }
      var regBtn = (m.owned > 0 && pendingMs.length) ? '<button type="button" class="cdx-btn cdx-btn-gold" data-cdx-act="register">정수 등록 (' + m.owned + ' 보유)</button>' : '';
      var mainBtn = (actType === 'done')
        ? ('<button type="button" class="' + cls + '" disabled>' + icon + label + '</button>')
        : ('<button type="button" class="' + cls + '" data-cdx-act="' + actType + '"' + (btnTier !== '' ? ' data-cdx-tier="' + btnTier + '"' : '') + (disabled ? ' disabled' : '') + '>' + icon + label + '</button>');

      return '' +
        '<div class="cdx-hero">' +
          '<div class="cdx-hero-ico" style="--cdx-rc:' + rk.color + '"><svg viewBox="0 0 32 32" aria-hidden="true"><use href="#cdx-i-' + m.icon + '"/></svg></div>' +
          '<div class="cdx-hero-txt">' +
            '<div class="cdx-hero-rank" style="color:' + rk.color + '">' + esc(m.rankName || rk.name) + '</div>' +
            '<h2 class="cdx-hero-name">' + esc(m.name) + '</h2>' +
            '<div class="cdx-hero-loc"><svg viewBox="0 0 32 32" aria-hidden="true"><use href="#cdx-i-pin"/></svg><span>' + esc(locName + ' · ' + (m.spawn || '전 지역')) + '</span>' + tag + '</div>' +
          '</div>' +
        '</div>' +
        '<div class="cdx-ess" style="--cdx-rc:' + rk.color + '">' +
          '<div class="cdx-ess-head">' +
            '<span class="cdx-ess-orb"><svg viewBox="0 0 32 32" aria-hidden="true"><use href="#cdx-i-orb"/></svg></span>' +
            '<span class="cdx-ess-name">' + esc(m.essenceName) + '</span>' +
            '<span class="cdx-ess-drop">드롭 <b>' + m.dropPct + '%</b></span>' +
          '</div>' +
          '<p class="cdx-ess-lore">' + esc(m.lore) + '</p>' +
          '<div class="cdx-ess-prog"><div class="cdx-pips" aria-hidden="true">' + ms.map(function (x) { return '<span class="cdx-pip' + (x.reached ? ' cdx-is-on' : '') + '"></span>'; }).join('') + '</div><div class="cdx-ess-count"><b>' + m.total + '</b> / 50</div></div>' +
          '<div class="cdx-ess-meta"><span>처치 <b>' + m.kills + '</b>회</span><span>보유 <b>' + m.owned + '</b></span><span>원정 귀환 <b>' + m.expedDropPct + '%</b></span></div>' +
        '</div>' +
        '<div class="cdx-bonus">' +
          '<div class="cdx-bonus-head"><span>정수 마일스톤 1 · 5 · 10 · 50</span><em>1단계 <b>' + bonusText((ms[0] && ms[0].bonus) || m.bonus) + '</b></em></div>' +
          '<div class="cdx-ms-list">' + msHtml + '</div>' +
        '</div>' +
        '<div class="cdx-act">' +
          '<div class="cdx-act-note">' + note + '</div>' +
          '<div class="cdx-act-btns">' + regBtn + mainBtn + '</div>' +
          debugHtml() +
        '</div>';
    }

    function debugHtml() {
      if (typeof api.debugGrant !== 'function') return '';
      return '<button type="button" class="cdx-debug" data-cdx-act="grant">+ 정수 1개 시험 지급 · 프로토타입 전용</button>';
    }

    function renderSheet(list) {
      var m = state.selectedId ? findIn(list, state.selectedId) : null;
      if (!m && list.length) { state.selectedId = list[0].id; m = list[0]; }
      els.sheetBody.innerHTML = m ? sheetHtml(m) : emptyHtml('선택된 몬스터가 없습니다', '카드를 눌러 상세를 보세요');
      applySheetOpen();
    }
    function applySheetOpen() {
      var open = !!state.sheetOpen && isMobile();
      els.sheet.classList.toggle('cdx-is-open', open);
      els.backdrop.classList.toggle('cdx-is-open', open);
    }

    /* ── 토스트 ── */
    function showToast(text) {
      els.toast.innerHTML = '<svg viewBox="0 0 32 32" aria-hidden="true"><use href="#cdx-i-check"/></svg><span>' + esc(text) + '</span>';
      els.toast.classList.add('cdx-is-on');
      if (toastTimer) clearTimeout(toastTimer);
      toastTimer = setTimeout(function () { els.toast.classList.remove('cdx-is-on'); }, 2100);
    }

    /* ── 렌더 ── */
    function render() {
      var list = getList();
      if (!state.selectedId) state.selectedId = (findIn(list, 'kartoon') ? 'kartoon' : (list[0] ? list[0].id : null));
      var sm = computeSummary(list);
      renderSummary(list, sm);
      renderTabs(sm);
      renderChips();
      renderGrid(list);
      renderSheet(list);
    }

    /* ── 액션 ── */
    function doRegister(id) {
      if (typeof api.register !== 'function') return;
      var res = api.register(id, 1);
      if (!res || res.ok === false) { showToast('등록할 정수가 없습니다'); return; }
      render();
      var list = getList(); var cur = findIn(list, id);
      if (cur) {
        var hit = (cur.milestones || []).filter(function (x) { return x.n === cur.total; })[0];
        var openM = (cur.milestones || []).filter(function (x) { return x.reached && !x.claimed; })[0];
        if (hit) showToast(hit.n + '개 달성 — ' + cur.essenceName + ' · 보상 받기');
        else showToast(cur.essenceName + ' 등록 (' + cur.total + '/50)');
        if (typeof api.onEvent === 'function') { try { api.onEvent('register', { id: id, registered: cur.registered, total: cur.total, target: cur.target, complete: cur.total >= 50, milestone: hit ? hit.n : null, claimable: !!openM }); } catch (e) {} }
      }
    }
    function doClaim(id, tier) {
      if (typeof api.claim !== 'function') return;
      var res = api.claim(id, tier);
      if (!res || res.ok === false) { showToast('아직 보상을 받을 수 없습니다'); return; }
      render();
      var list = getList(); var cur = findIn(list, id);
      if (cur) {
        var b = res.bonus || cur.bonus || {};
        showToast((res.milestone ? (res.milestone + '개 단계 — ') : '') + '영구 보너스 획득 — ' + bonusText(b));
        if (typeof api.onEvent === 'function') { try { api.onEvent('claim', { id: id, bonus: b, step: res.step, milestone: res.milestone }); } catch (e) {} }
      }
    }
    function doGrant(id) {
      if (typeof api.debugGrant !== 'function') return;
      var res = api.debugGrant(id, 1);
      if (res && res.ok === false) return;
      render();
      var list = getList(); var cur = findIn(list, id);
      if (cur) showToast('시험 지급 — ' + cur.essenceName + ' +1 (보유 ' + cur.owned + ')');
    }

    function onClick(ev) {
      var t = ev.target;
      if (!t || typeof t.closest !== 'function') return;
      var el = t.closest('[data-cdx-act],[data-cdx-tab],[data-cdx-region],[data-cdx-card]');
      if (!el || !rootEl.contains(el)) return;
      if (el.hasAttribute('data-cdx-tab')) {
        var tb = el.getAttribute('data-cdx-tab');
        if (tb === 'all' || tb === 'ready' || tb === 'reward') { state.tab = tb; render(); }
        return;
      }
      if (el.hasAttribute('data-cdx-region')) { state.region = el.getAttribute('data-cdx-region'); render(); return; }
      if (el.hasAttribute('data-cdx-card')) {
        state.selectedId = el.getAttribute('data-cdx-card');
        if (isMobile()) state.sheetOpen = true;
        render();
        return;
      }
      var act = el.getAttribute('data-cdx-act');
      if (act === 'close-sheet') { state.sheetOpen = false; applySheetOpen(); return; }
      if (act === 'register') { doRegister(state.selectedId); return; }
      if (act === 'claim') { doClaim(state.selectedId, el.getAttribute('data-cdx-tier')); return; }
      if (act === 'grant') { doGrant(state.selectedId); return; }
    }
    function onBackdrop(ev) { if (ev.target === els.backdrop) { state.sheetOpen = false; applySheetOpen(); } }

    rootEl.addEventListener('click', onClick);
    els.backdrop.addEventListener('click', onBackdrop);

    render();

    return {
      refresh: render,
      getState: function () { return { tab: state.tab, region: state.region, selectedId: state.selectedId, sheetOpen: state.sheetOpen }; },
      setTab: function (t) { state.tab = t; render(); },
      setRegion: function (r) { state.region = r; render(); },
      select: function (id, open) { state.selectedId = id; if (open) state.sheetOpen = true; render(); },
      openSheet: function () { state.sheetOpen = true; applySheetOpen(); },
      closeSheet: function () { state.sheetOpen = false; applySheetOpen(); }
    };
  }

  /* ── v5.6 어댑터: index.html + jiu3d_codex_synth_core.js + essences_all_monsters.json ────────
     opts = {
       save: 3D 세이브 객체,                       // CS.codex.registerToken/claimCodexBonus 에 전달
       pendingEssences: {몬스터id: 보유 정수 수},   // 미등록 보유 정수 가방 (호스트 관리 · 없으면 save.codexEssenceBag 사용)
       applyMasterRoster: true,                    // essence 마스터 153종을 CS.codex.setRoster 로 주입 (기본 true)
       iconOf: function(entry){ return 'drake'; }, // 선택 — icon_key -> SVG 아이콘 키 커스터마이즈
       onEvent, onChanged, onBonusApplied          // 호스트 훅
     } */
  function essenceEntriesOf(json) {
    if (Array.isArray(json)) return json;
    if (json && typeof json === 'object') return json.essences || json.monsters || json.items || json.list || [];
    return [];
  }
  var ICON_BY_KIND = { slime:'slime', goblin:'goblin', kobalt:'kobalt', orc:'orc', skeleton:'skeleton', zombie:'zombie', ghoul:'ghoul', ant:'ant', spider:'spider', wolf:'wolf', lycan:'lycan', werewolf:'wolf', darkelf:'darkelf', bugbear:'bugbear', harpy:'harpy', ogre:'ogre', drake:'drake', lizard:'lizard', scorpion:'spider', imp:'demon', succubus:'demon', knight:'knight', ice:'wraith', wraith:'wraith', golem:'golem', troll:'troll', deathknight:'deathknight', minotaur:'minotaur', demon:'demon', magedemon:'wraith', fairy:'fairy', hound:'hound', larva:'larva', guardian:'guardian' };
  var ICON_RULES = [
    [/여왕/, 'ant_queen'], [/유충|벌레|굼벵이/, 'larva'], [/개미/, 'ant'], [/거미|줄|고치|베틀|직조|글라사르|아스트룬|셸롭|바르셰크/, 'spider'],
    [/슬라임|젤리|해파리|수액/, 'slime'], [/고블린/, 'goblin'], [/코볼트/, 'kobalt'], [/오크|카르툰|그룸|크라그|오투바|두다|네루가|간디/, 'orc'],
    [/해골 군주|모르가스/, 'skeleton_lord'], [/스켈레톤|해골|뼈|골채|뼈/, 'skeleton'], [/좀비/, 'zombie'], [/구울/, 'ghoul'],
    [/드래곤|드레이크|도마뱀|도롱뇽|이그니스/, 'drake'], [/리자드|도마뱀|이무기/, 'lizard'], [/미노타우르스|들소/, 'minotaur'],
    [/발록/, 'balrog'], [/네르갈론|문어|향로|아귀/, 'octopus'], [/칼로다|범고래/, 'orca'], [/사냥개|헬하운드/, 'hound'],
    [/라이칸/, 'lycan'], [/늑대|사슴/, 'wolf'], [/버그베어|성채 거상|곰/, 'bugbear'], [/하피|날개|새|왜가리|나방|성가대/, 'harpy'],
    [/오우거/, 'ogre'], [/트롤/, 'troll'], [/망령|유령|해파리|제사|사제|수녀|순례|성가|세라프|씨눈|거울눈/, 'wraith'],
    [/요정|정령|떡잎|꽃|포자|버섯|등불|별똥|성운|천칭|강아지풀/, 'fairy'], [/골렘|석상|거신|거상|골|인형|관지기|봉인/, 'golem'],
    [/기사|근위|파수병|세라프|아르칸|심판자|가고일/, 'knight'], [/사멸의|흑요석 망령/, 'deathknight'], [/보물|수레|어깨|상자/, 'treasure'],
    [/악마|임프|마귀|서큐버스|아자젤|대종|가고일/, 'demon'], [/수호|파수|성인|가디언|등껍질/, 'guardian']
  ];
  function guessIcon(id, name, kind) {
    if (kind && ICON_BY_KIND[kind]) return ICON_BY_KIND[kind];
    var s = String(id || '') + ' ' + String(name || '');
    for (var i = 0; i < ICON_RULES.length; i++) if (ICON_RULES[i][0].test(s)) return ICON_RULES[i][1];
    return 'generic';
  }
  function parseRegionLv(lv) {
    var s = String(lv || ''); var m = /(\d+)\s*~\s*(\d+)/.exec(s);
    if (m) return [Number(m[1]), Number(m[2])];
    m = /(\d+)\s*\+/.exec(s); if (m) return [Number(m[1]), 99];
    m = /(\d+)/.exec(s); if (m) return [Number(m[1]), Number(m[1])];
    return [1, 99];
  }
  /* essence 마스터(153종) -> 코어 codex.setRoster 용 {monsters, zones}.
     코어 보스 tier 경계(recMax<=20 1단 · <=45 2단 · 그 외 3단)를 essence register_goal 에 맞춰 보정한다
     (예: king_bugbear — 은빛 성채 Lv.41~46, 마스터 목표 2개 -> recMax 45 로 보정). */
  function buildRosterFromEssences(essenceJson) {
    var list = essenceEntriesOf(essenceJson); if (!list.length) return null;
    var metaByKey = {};
    ((essenceJson && essenceJson.regions) || []).forEach(function (r) { if (r && r.key) metaByKey[String(r.key)] = r; });
    var TG = { normal:'common', variant:'variant', elite:'elite', semi_boss:'midboss', boss:'boss', legend:'boss' };
    var zones = [], zoneByKey = {}, monsters = {};
    list.forEach(function (e) {
      var id = String(e.monster_id || e.monsterId || ''); if (!id) return;
      var rank = String(e.rank || 'normal');
      monsters[id] = { id: id, name: String(e.monster_name || id), name3d: String(e.monster_name || id), boss: rank === 'boss', tokenGrade: TG[rank] || 'common', kind: '' };
      var key = String(e.region_key || 'legend');
      var z = zoneByKey[key];
      if (!z) {
        var meta = metaByKey[key] || {}; var nm = String(meta.name || key); var lv = parseRegionLv(meta.lv);
        z = zoneByKey[key] = { id: key, mark: '', name: nm, name3d: nm, recLv: lv[0], recMax: lv[1], bossOnly: (key === 'orc_hall' || key === 'warlord_arena'), mobs: [], boss: '', bosses: [], desc: '', _goal: 0 };
        zones.push(z);
      }
      if (rank === 'boss' || rank === 'legend') {
        z.bosses.push(id); if (!z.boss) z.boss = id;
        if (rank === 'boss' && Number(e.register_goal) > 0) z._goal = Number(e.register_goal);
      } else z.mobs.push(id);
    });
    zones.forEach(function (z) {
      var g = z._goal; delete z._goal; if (!g) return;
      if (g === 2 && z.recMax > 45) z.recMax = 45;
      if (g === 1 && z.recMax <= 45) z.recMax = 46;
      if (g === 3 && z.recMax > 20) z.recMax = 20;
    });
    return { monsters: monsters, zones: zones };
  }
  function cdxApiFromV56(CS, essenceJson, opts) {
    opts = opts || {};
    var save = opts.save || null;
    var pending = opts.pendingEssences || (save ? (save.codexEssenceBag = save.codexEssenceBag || {}) : {});
    var essenceList = essenceEntriesOf(essenceJson);
    var byMonster = {};
    essenceList.forEach(function (e) { if (e && (e.monster_id || e.monsterId)) byMonster[String(e.monster_id || e.monsterId)] = e; });
    var regionLv = {};
    ((essenceJson && essenceJson.regions) || []).forEach(function (r) { if (r && r.key) regionLv[String(r.key)] = r.lv || ''; });

    var masterOn = false;
    if (essenceList.length && opts.applyMasterRoster !== false && CS && CS.codex && typeof CS.codex.setRoster === 'function') {
      try { var roster = buildRosterFromEssences(essenceJson); if (roster) masterOn = !!CS.codex.setRoster(roster); } catch (e) { masterOn = false; }
    }

    function parseBonus(b) {
      var out = {};
      if (!b) return out;
      if (typeof b === 'string') {
        b.split(/[,|\/·]/).forEach(function (seg) {
          var m = /(AC|STR|ATK|HP|MP|DEF)\s*([+-]?\d+)/i.exec(seg);
          if (m) out[m[1].toUpperCase() === 'DEF' ? 'AC' : m[1].toUpperCase()] = Number(m[2]);
        });
        return out;
      }
      if (Array.isArray(b)) { b.forEach(function (x) { if (x && x.stat) { var k = String(x.stat).toUpperCase(); out[k === 'DEF' ? 'AC' : k] = Number(x.value != null ? x.value : x.amount); } }); return out; }
      Object.keys(b).forEach(function (k) { var kk = String(k).toUpperCase(); if (kk === 'POWER' || kk === 'CP') return; out[kk === 'DEF' || kk === 'ARMOR' ? 'AC' : kk] = Number(b[k]) || 0; });
      return out;
    }
    function pctOf(v, fallback) {
      if (v == null || v === '') return fallback;
      var n = Number(v); if (!isFinite(n)) return fallback;
      return Math.round(n <= 1 ? n * 100 : n);
    }
    function rankOf(grade, ex) {
      var r = ex && ex.rank ? String(ex.rank) : '';
      if (r === 'semi_boss' || r === 'legend' || r === 'boss' || r === 'elite' || r === 'variant' || r === 'normal') return r;
      if (grade === 'boss') return 'boss';
      if (grade === 'midboss') return 'semi_boss';
      if (grade === 'elite') return 'elite';
      if (grade === 'variant') return 'variant';
      return 'normal';
    }
    function kindOf(id) { try { var m = (CS && CS.codex && CS.codex.monster) ? CS.codex.monster(id) : null; return (m && m.kind) || ''; } catch (e) { return ''; } }

    /* essence 마스터(153종) 기준 목록 — 3D 세이브 상태(tokens · claimed · kills) + pending 가방을 합친다 */
    function getMasterMonsters() {
      var st = (CS && CS.codex && typeof CS.codex.state === 'function') ? (CS.codex.state() || {}) : {};
      var killsMap = st.kills || {}, tokensMap = st.tokens || {}, claimedTiersMap = st.claimedTiers || {};
      var zord = {}; REGION_ORDER.forEach(function (id, i) { zord[id] = i; });
      var out = essenceList.map(function (e, i) {
        var id = String(e.monster_id || e.monsterId || '');
        var rank = rankOf(e.rank, e);
        var rec = tokensMap[id] || {};
        var total = Math.max(0, Math.floor(Number(rec.total != null ? rec.total : rec.n) || 0));
        var tdef = (CS && CS.codex && typeof CS.codex.tokenDef === 'function') ? CS.codex.tokenDef(id) : null;
        var cm = claimedTiersMap[id] || {};
        var mdefs = (tdef && Array.isArray(tdef.milestones) && tdef.milestones.length) ? tdef.milestones : null;
        var milestones = mdefs ? mdefs.map(function (mm, mi) {
          var n = Math.max(1, Number(mm.n) || 1);
          return { step: mi, n: n, bonus: normalizeBonus(mm.bonus), reached: total >= n, claimed: cm[mi] === true };
        }) : normalizeMilestones(null, total);
        var dp = (tdef && tdef.dropPct != null) ? Number(tdef.dropPct) : (Number(e.drop_rate) || 0);
        var claimedAny = milestones.some(function (x) { return x.claimed; });
        var claimable = milestones.some(function (x) { return x.reached && !x.claimed; });
        var allReached = milestones.every(function (x) { return x.reached; });
        var claimedCount = milestones.filter(function (x) { return x.claimed; }).length;
        var reachedCount = milestones.filter(function (x) { return x.reached; }).length;
        var kills = Number(killsMap[id] || 0);
        var owned = Math.max(0, Math.floor(Number(pending[id] || 0)));
        var iconKey = (typeof opts.iconOf === 'function') ? opts.iconOf(e) : '';
        if (!iconKey) iconKey = (ICON_KEYS.indexOf(e.icon_key) >= 0) ? e.icon_key : guessIcon(id, e.monster_name, kindOf(id));
        return {
          id: id, name: e.monster_name || id, rank: rank, rankName: e.rank_name || (RANK[rank] || RANK.normal).name,
          region: e.region_key || 'legend',
          spawn: regionLv[e.region_key] || e.lv_hint || '',
          expedition: true, icon: iconKey,
          essenceName: e.essence_name || '', lore: e.lore_1line || '',
          target: 50, total: total, registered: Math.min(50, total), milestones: milestones,
          dropPct: dp, expedDropPct: (tdef && tdef.expedDropPct != null) ? Number(tdef.expedDropPct) : expedDropOf(dp, rank),
          bonus: normalizeBonus((milestones[0] && milestones[0].bonus) || e.bonus_stat),
          owned: owned, claimed: claimedAny, claimedCount: claimedCount, reachedCount: reachedCount, complete: allReached, claimable: claimable,
          discovered: !!(kills > 0 || total > 0 || owned > 0 || claimedAny), kills: kills, _i: i
        };
      });
      out.sort(function (a, b) {
        var za = (zord[normalizeRegion(a.region)] != null) ? zord[normalizeRegion(a.region)] : 99;
        var zb = (zord[normalizeRegion(b.region)] != null) ? zord[normalizeRegion(b.region)] : 99;
        if (za !== zb) return za - zb;
        var ro = (RANK_ORDER[a.rank] || 0) - (RANK_ORDER[b.rank] || 0); if (ro) return ro;
        return a._i - b._i;
      });
      out.forEach(function (m) { delete m._i; });
      return out;
    }

    /* fallback: essence JSON 없음 -> 코어 tokenList (현재 로스터만) */
    function getTokenListMonsters() {
      var zones = CS.codex.zoneList();
      var zi = {}; zones.forEach(function (z) { CS.codex.zoneEntries(z.id).forEach(function (en) { if (!zi[en.id]) zi[en.id] = z; }); });
      var list = CS.codex.tokenList();
      var out = list.map(function (t) {
        var m = CS.codex.monster(t.monsterId) || {};
        var z = zi[t.monsterId] || null;
        var ex = byMonster[t.monsterId] || {};
        var owned = Math.max(0, Math.floor(Number(pending[t.monsterId] || 0)));
        var reg = Math.max(0, Math.min(Number(t.target || 1), Number(t.registered || 0)));
        var tms = (t.milestones && t.milestones.length) ? t.milestones : normalizeMilestones(null, t.total || reg);
        return {
          id: t.monsterId, name: ex.monster_name || m.name3d || m.name || t.monsterId,
          rank: rankOf(t.grade, ex), rankName: ex.rank_name || t.gradeName,
          region: (z && z.id != null) ? z.id : 'zl', spawn: z ? (z.name3d || z.name) : '', expedition: true,
          icon: ex.icon_key || ICON_BY_KIND[m.kind] || guessIcon(t.monsterId, m.name3d || m.name, m.kind),
          essenceName: ex.essence_name || t.tokenName, lore: ex.lore_1line || m.desc3d || '',
          target: 50, total: t.total || reg, registered: t.registered != null ? t.registered : reg,
          milestones: tms.map(function (mm, mi) { return { step: mi, n: mm.n, bonus: normalizeBonus(mm.bonus), reached: !!mm.reached, claimed: !!mm.claimed }; }),
          dropPct: Number(t.dropPct != null ? t.dropPct : (ex.drop_rate || 0)), expedDropPct: (t.expedDropPct != null) ? Number(t.expedDropPct) : expedDropOf(Number(t.dropPct != null ? t.dropPct : (ex.drop_rate || 0)), rankOf(t.grade, ex)),
          bonus: normalizeBonus((tms[0] && tms[0].bonus) || ex.bonus_stat || t.bonus),
          owned: owned, claimed: !!(t.claimedCount > 0), claimedCount: t.claimedCount || 0, reachedCount: t.reachedCount || 0,
          complete: !!t.complete, claimable: !!t.claimable,
          discovered: !!(t.kills > 0 || reg > 0 || owned > 0 || t.claimedCount > 0), kills: Number(t.kills || 0)
        };
      });
      var zord = {}; zones.forEach(function (z, i) { zord[String(z.id)] = i; });
      out.sort(function (a, b) {
        var za = (zord[String(a.region)] != null) ? zord[String(a.region)] : 99;
        var zb = (zord[String(b.region)] != null) ? zord[String(b.region)] : 99;
        if (za !== zb) return za - zb;
        return (RANK_ORDER[a.rank] || 0) - (RANK_ORDER[b.rank] || 0);
      });
      return out;
    }

    return {
      getMonsters: function () { return essenceList.length ? getMasterMonsters() : getTokenListMonsters(); },
      register: function (id, count) {
        var r = CS.codex.registerToken(save, id, count || 1);
        if (r && r.ok) {
          var took = (r.added != null) ? r.added : 1;
          if (pending[id] != null) pending[id] = Math.max(0, pending[id] - took);
          if (typeof opts.onChanged === 'function') { try { opts.onChanged('register', r); } catch (e) {} }
          return { ok: true, added: r.added, after: r.after, total: r.total, target: r.target, complete: r.complete, bonus: r.bonus, milestones: r.milestones };
        }
        return { ok: false, error: (r && r.error) || 'FAIL' };
      },
      claim: function (id, tier) {
        var r = CS.codex.claimCodexBonus(save, id, tier);
        if (r && r.ok) {
          if (typeof opts.onBonusApplied === 'function') { try { opts.onBonusApplied(r, byMonster[id] || null); } catch (e) {} }
          if (typeof opts.onChanged === 'function') { try { opts.onChanged('claim', r); } catch (e) {} }
          return { ok: true, bonus: r.bonus, step: r.step, milestone: r.milestone, bonusTotal: r.bonusTotal };
        }
        return { ok: false, error: (r && r.error) || 'FAIL' };
      },
      onEvent: opts.onEvent || null,
      pendingEssences: pending,
      masterRosterApplied: masterOn
    };
  }

  window.renderCodexSheet = renderCodexSheet;
  window.CodexUI = { version: CDX_UI_VERSION, renderCodexSheet: renderCodexSheet, apiFromV56: cdxApiFromV56, buildRosterFromEssences: buildRosterFromEssences, computeSummary: computeSummary, RANK: RANK, REGIONS: REGIONS };

  /* ══════════════════════════════════════════════════════════════
     DEMO 부트 — data-demo="1" 인 독립 실행 루트에서만 동작.
     인게임(#codexMount, data-demo 없음)에서는 실행되지 않는다.
     ══════════════════════════════════════════════════════════════ */
  var DEMO_REGIONS = [{"id":"z1","mark":"①","name":"태초의 섬","group":"g1","groupLabel":"① 태초의 섬","lv":"Lv.1~20"},{"id":"z2","mark":"②","name":"잿빛 지하묘지","group":"g2","groupLabel":"② 잿빛 지하묘지","lv":"Lv.20~35"},{"id":"z3","mark":"③","name":"여왕의 금빛 회랑","group":"g3","groupLabel":"③~⑨","lv":"Lv.29~34"},{"id":"z4","mark":"④","name":"녹주석 거미 회랑","group":"g3","groupLabel":"③~⑨","lv":"Lv.35~40"},{"id":"z5","mark":"⑤","name":"백은의 성채 폐허","group":"g3","groupLabel":"③~⑨","lv":"Lv.41~46"},{"id":"z6","mark":"⑥","name":"요정의 안개숲","group":"g3","groupLabel":"③~⑨","lv":"Lv.47~50"},{"id":"z7","mark":"⑦","name":"적룡의 협곡","group":"g3","groupLabel":"③~⑨","lv":"Lv.51~54"},{"id":"z8","mark":"⑧","name":"천상의 첨탑","group":"g3","groupLabel":"③~⑨","lv":"Lv.55~57"},{"id":"z9","mark":"⑨","name":"심연의 성소","group":"g3","groupLabel":"③~⑨","lv":"Lv.58~60"},{"id":"zx1","mark":"","name":"확장 · 붉은 안개 협곡","group":"gboss","groupLabel":"보스·전설","lv":"Lv.60+"},{"id":"zx2","mark":"","name":"보스 전용 · 오크 부족 회랑","group":"gboss","groupLabel":"보스·전설","lv":"Lv.6~10"},{"id":"zx3","mark":"","name":"보스 전용 · 대패왕의 투기장","group":"gboss","groupLabel":"보스·전설","lv":"Lv.17~24"},{"id":"zl","mark":"","name":"레전드 · 크리처","group":"gboss","groupLabel":"보스·전설","lv":"Lv.60+"}];
  var DEMO_MONSTERS = [{"id":"slime","name":"슬라임","rank":"normal","rankName":"일반","region":"z1","group":"g1","spawn":"Lv.1~20","expedition":true,"icon":"slime","essenceName":"슬라임의 푸른 정수","lore":"태초의 섬 첫 들판을 굴러다니는 푸른 젤리 — 오염된 세계수의 첫 열매가 흘린 가장 옅은 수액이다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":10,"claimed":true,"discovered":true,"kills":31,"src_icon_key":"orb_jelly","src_color":"#5fd06a"},{"id":"goblin","name":"고블린","rank":"normal","rankName":"일반","region":"z1","group":"g1","spawn":"Lv.1~20","expedition":true,"icon":"goblin","essenceName":"고블린의 탁한 정수","lore":"목검을 끼고 열매 껍질 사이를 기어 다니는 교활한 첫 주민 — 탁한 수액이 피처럼 돈다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":2,"registered":1,"claimed":false,"discovered":true,"kills":6,"src_icon_key":"cleaver","src_color":"#7da94b"},{"id":"kobalt","name":"코볼트","rank":"normal","rankName":"일반","region":"z1","group":"g1","spawn":"Lv.1~20","expedition":true,"icon":"kobalt","essenceName":"코볼트의 청동빛 정수","lore":"비늘 꼬리를 가진 겁 많은 파충류 족속 — 오염된 열매의 껍질을 갉아 청동빛 정수를 품는다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":10,"claimed":true,"discovered":true,"kills":31,"src_icon_key":"scale","src_color":"#c9a24b"},{"id":"orc","name":"오크","rank":"normal","rankName":"일반","region":"z1","group":"g1","spawn":"Lv.1~20","expedition":true,"icon":"orc","essenceName":"오크의 붉은 정수","lore":"들판을 떠도는 호전적인 오크 병사 — 붉게 물든 정수는 세계수 열매의 진액이 굳은 것이다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":1,"registered":0,"claimed":false,"discovered":true,"kills":2,"src_icon_key":"fist","src_color":"#6fa34a"},{"id":"knoll","name":"놀","rank":"normal","rankName":"일반","region":"z1","group":"g1","spawn":"Lv.1~20","expedition":true,"icon":"wolf","essenceName":"놀의 누런 정수","lore":"하이에나 머리의 흉포한 들개 인간 — 태초의 섬 구 로스터에서 이어져 온 사냥꾼이다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":10,"claimed":true,"discovered":true,"kills":31,"src_icon_key":"hyena_fang","src_color":"#8b6b4a"},{"id":"wolf","name":"들늑대","rank":"normal","rankName":"일반","region":"z1","group":"g1","spawn":"Lv.1~20","expedition":true,"icon":"wolf","essenceName":"들늑대의 잿빛 정수","lore":"무리 지어 사냥하는 회색 늑대 — 세계수 열매의 잔향을 맡고 들판을 누빈다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":10,"claimed":true,"discovered":true,"kills":31,"src_icon_key":"wolf_paw","src_color":"#6e5c4b"},{"id":"orc_scout","name":"오크 정찰병","rank":"normal","rankName":"일반","region":"z1","group":"g1","spawn":"Lv.1~20","expedition":true,"icon":"orc","essenceName":"오크 정찰병의 연녹 정수","lore":"두건을 두르고 앞장서는 오크 정찰병 — 열매가 떨어진 자리를 가장 먼저 살핀다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":10,"claimed":true,"discovered":true,"kills":31,"src_icon_key":"hooded_eye","src_color":"#7cab52"},{"id":"orc_archer","name":"오크 궁수","rank":"normal","rankName":"일반","region":"z1","group":"g1","spawn":"Lv.1~20","expedition":true,"icon":"orc","essenceName":"오크 궁수의 깃화살 정수","lore":"조잡한 단궁으로 노려쏘는 오크 궁수 — 깃화살 끝에 연녹 정수를 묻혔다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":10,"claimed":true,"discovered":true,"kills":31,"src_icon_key":"short_bow","src_color":"#6a9a45"},{"id":"orc_warrior","name":"오크 전사","rank":"normal","rankName":"일반","region":"z1","group":"g1","spawn":"Lv.1~20","expedition":true,"icon":"orc","essenceName":"오크 전사의 철도끼 정수","lore":"전투 도끼를 휘두르는 오크 정예 전사 — 붉은 정수가 도끼날에 엉켜 있다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":10,"claimed":true,"discovered":true,"kills":31,"src_icon_key":"battle_axe","src_color":"#5c8f3a"},{"id":"z1_pod_wail","name":"꼬투리울음","rank":"normal","rankName":"일반","region":"z1","group":"g1","spawn":"Lv.1~20","expedition":true,"icon":"ghoul","essenceName":"꼬투리울음의 첫울음 정수","lore":"태초의 섬에서 처음 떨어진 열매가 스스로 껍질을 찢고 울음을 터뜨린 첫 울음.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":1,"registered":3,"claimed":false,"discovered":true,"kills":11,"src_icon_key":"split_pod","src_color":"#86a84f"},{"id":"z1_sap_hump","name":"진물등","rank":"normal","rankName":"일반","region":"z1","group":"g1","spawn":"Lv.1~20","expedition":true,"icon":"slime","essenceName":"진물등의 호박수액 정수","lore":"세계수의 상처에서 흘러내린 수액을 뒤집어쓴 새끼 짐승 — 등에 호박 수액 혹을 얹었다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":10,"claimed":true,"discovered":true,"kills":31,"src_icon_key":"sap_hump","src_color":"#e0a53a"},{"id":"semi_early_kotur","name":"뿌리 꼬투르","rank":"normal","rankName":"일반","region":"z1","group":"g1","spawn":"Lv.1~20","expedition":true,"icon":"spider","essenceName":"뿌리 꼬투르의 뿌리 정수","lore":"세계수 가지에서 가장 먼저 떨어진 첫 열매 — 태초의 섬 열매 몹들이 모두 여기서 태어났다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":true,"kills":1,"src_icon_key":"root_pod","src_color":"#8a6a3a"},{"id":"hard_slime","name":"산성 슬라임","rank":"variant","rankName":"변종","region":"z1","group":"g1","spawn":"Lv.1~20","expedition":true,"icon":"slime","essenceName":"산성 슬라임의 형광 정수","lore":"형광 라임 독액을 머금은 단단한 슬라임 — 껍질만큼은 세계수의 수액이 굳어 단단해졌다.","target":7,"dropPct":1.0,"expedDropPct":0.5,"bonus":{"ATK":1},"owned":0,"registered":7,"claimed":true,"discovered":true,"kills":22,"src_icon_key":"acid_drop","src_color":"#a8e04a"},{"id":"poison_goblin","name":"독 고블린","rank":"variant","rankName":"변종","region":"z1","group":"g1","spawn":"Lv.1~20","expedition":true,"icon":"goblin","essenceName":"독 고블린의 독녹 정수","lore":"독녹색 독주머니를 찬 고블린 — 열매의 독기를 먼저 맛본 자가 살아남았다.","target":7,"dropPct":1.0,"expedDropPct":0.5,"bonus":{"ATK":1},"owned":0,"registered":7,"claimed":true,"discovered":true,"kills":22,"src_icon_key":"venom_flask","src_color":"#7dff6a"},{"id":"mine_kobalt","name":"광산 코볼트","rank":"variant","rankName":"변종","region":"z1","group":"g1","spawn":"Lv.1~20","expedition":true,"icon":"kobalt","essenceName":"광산 코볼트의 철광 정수","lore":"철광 곡괭이와 안전모를 단 광산 코볼트 — 세계수의 뿌리를 캐다 철광 정수를 얻었다.","target":7,"dropPct":1.0,"expedDropPct":0.5,"bonus":{"ATK":1},"owned":2,"registered":0,"claimed":false,"discovered":true,"kills":3,"src_icon_key":"pickaxe","src_color":"#ffcf5a"},{"id":"hobgoblin","name":"홉고블린","rank":"variant","rankName":"변종","region":"z1","group":"g1","spawn":"Lv.1~20","expedition":true,"icon":"goblin","essenceName":"홉고블린의 핏빛 정수","lore":"상위 고블린 — 핑크 자홍빛 껍질과 큰 도끼에 핏빛 정수가 번쩍인다.","target":7,"dropPct":1.0,"expedDropPct":0.5,"bonus":{"ATK":1},"owned":1,"registered":2,"claimed":false,"discovered":true,"kills":8,"src_icon_key":"great_axe","src_color":"#ff8a3d"},{"id":"flame_kobalt","name":"화염 코볼트","rank":"variant","rankName":"변종","region":"z1","group":"g1","spawn":"Lv.1~20","expedition":true,"icon":"kobalt","essenceName":"화염 코볼트의 적열 정수","lore":"주황빛 적열 비늘의 코볼트 — 열매의 불씨를 품어 숨결이 달아오른다.","target":7,"dropPct":1.0,"expedDropPct":0.5,"bonus":{"ATK":1},"owned":1,"registered":0,"claimed":false,"discovered":true,"kills":2,"src_icon_key":"flame_scale","src_color":"#ff7a3d"},{"id":"gold_slime","name":"황금 슬라임","rank":"variant","rankName":"변종","region":"z1","group":"g1","spawn":"Lv.1~20","expedition":true,"icon":"slime","essenceName":"황금 슬라임의 황금 정수","lore":"어디서든 반짝이는 황금 슬라임 — 잡으면 루멘 대박, 세상에서 가장 귀한 정수를 품었다.","target":7,"dropPct":1.0,"expedDropPct":0.5,"bonus":{"ATK":1},"owned":1,"registered":0,"claimed":false,"discovered":true,"kills":2,"src_icon_key":"gold_coin","src_color":"#ffd25a"},{"id":"elite_kobalt","name":"코볼트 두목","rank":"elite","rankName":"정예","region":"z1","group":"g1","spawn":"Lv.1~20","expedition":true,"icon":"kobalt","essenceName":"코볼트 두목의 강철 정수","lore":"강철 투구와 장창을 갖춘 코볼트 두목 — 오염된 열매를 지키는 첫 정예다.","target":5,"dropPct":2.5,"expedDropPct":1.2,"bonus":{"STR":1,"HP":15},"owned":0,"registered":5,"claimed":true,"discovered":true,"kills":16,"src_icon_key":"steel_helm","src_color":"#7fd8ff"},{"id":"goblin_chief","name":"고블린 족장","rank":"elite","rankName":"정예","region":"z1","group":"g1","spawn":"Lv.1~20","expedition":true,"icon":"goblin","essenceName":"고블린 족장의 진홍 정수","lore":"황금 가시 왕관을 쓴 고블린 족장 — 진홍빛 정수에 열매의 원한이 서려 있다.","target":5,"dropPct":2.5,"expedDropPct":1.2,"bonus":{"STR":1,"HP":15},"owned":0,"registered":5,"claimed":true,"discovered":true,"kills":16,"src_icon_key":"spiked_crown","src_color":"#ff3b30"},{"id":"z1_cotyledon_blade","name":"떡잎칼날","rank":"elite","rankName":"정예","region":"z1","group":"g1","spawn":"Lv.1~20","expedition":true,"icon":"fairy","essenceName":"떡잎칼날의 떡잎 정수","lore":"열매에서 처음 자란 떡잎이 너무 커져, 제 몸을 가위로 만든 정원의 파수꾼.","target":5,"dropPct":2.5,"expedDropPct":1.2,"bonus":{"STR":1,"HP":15},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"seed_blade","src_color":"#9bd65a"},{"id":"z1_seed_eye","name":"씨눈","rank":"elite","rankName":"정예","region":"z1","group":"g1","spawn":"Lv.1~20","expedition":true,"icon":"wraith","essenceName":"씨눈의 감시 정수","lore":"땅에 닿지 못한 채 가지에서 눈을 뜬 열매 — 뿌리 없는 열매의 마지막 감시자.","target":5,"dropPct":2.5,"expedDropPct":1.2,"bonus":{"STR":1,"HP":15},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"seed_eye","src_color":"#c8e06a"},{"id":"goblin_warchief","name":"고블린 대족장","rank":"semi_boss","rankName":"준보스","region":"z1","group":"g1","spawn":"Lv.1~20","expedition":true,"icon":"goblin","essenceName":"고블린 대족장의 탐욕 정수","lore":"황금 가시 왕관과 대형 무기를 든 고블린 대족장 — 북부 성문과 오크 야영지를 호령한다.","target":3,"dropPct":10,"expedDropPct":5,"bonus":{"STR":1,"ATK":1,"HP":20},"owned":0,"registered":3,"claimed":false,"discovered":true,"kills":10,"src_icon_key":"war_banner","src_color":"#ffb347"},{"id":"z1_pod_matriarch","name":"꼬투리 대모","rank":"semi_boss","rankName":"준보스","region":"z1","group":"g1","spawn":"Lv.1~20","expedition":true,"icon":"ant_queen","essenceName":"꼬투리 대모의 꼬투리 정수","lore":"태초의 섬 열매 몹들의 어미 — 발밑은 이미 뿌리로 걷는다. 열매 몹의 첫 번째 복선.","target":3,"dropPct":10,"expedDropPct":5,"bonus":{"STR":1,"ATK":1,"HP":20},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"pod_crown","src_color":"#b07a3a"},{"id":"kartoon","name":"카르툰","rank":"boss","rankName":"보스","region":"z1","group":"g1","spawn":"Lv.1~20","expedition":true,"icon":"orc","essenceName":"카르툰의 오염된 정수","lore":"태초의 섬 오크 무리의 거대한 족장 — 붉은 전장 도끼에 세계수의 오염이 서려 있다.","target":3,"dropPct":40,"expedDropPct":20,"bonus":{"STR":1,"ATK":1,"AC":-1,"HP":20},"owned":2,"registered":1,"claimed":false,"discovered":true,"kills":6,"src_icon_key":"orc_skull","src_color":"#ff5a4d"},{"id":"skeleton","name":"스켈레톤","rank":"normal","rankName":"일반","region":"z2","group":"g2","spawn":"Lv.20~35","expedition":true,"icon":"skeleton","essenceName":"스켈레톤의 하얀 정수","lore":"무너진 묘지를 지키는 뼈 병사 — 세계수의 마른 뿌리가 뼈 사이를 파고들었다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":10,"claimed":true,"discovered":true,"kills":31,"src_icon_key":"bone","src_color":"#e6ddc4"},{"id":"zombie","name":"좀비","rank":"normal","rankName":"일반","region":"z2","group":"g2","spawn":"Lv.20~35","expedition":true,"icon":"zombie","essenceName":"좀비의 썩은 정수","lore":"느리지만 끈질기게 다가오는 시체 괴물 — 썩은 정수에서 잿빛 포자가 풍긴다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":10,"claimed":true,"discovered":true,"kills":31,"src_icon_key":"rot_hand","src_color":"#6f8f6a"},{"id":"ghoul","name":"구울","rank":"normal","rankName":"일반","region":"z2","group":"g2","spawn":"Lv.20~35","expedition":true,"icon":"ghoul","essenceName":"구울의 보랏빛 정수","lore":"시체를 먹고 달려드는 굶주린 식인귀 — 보랏빛 정수가 핏빛으로 번들거린다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":10,"claimed":true,"discovered":true,"kills":31,"src_icon_key":"claw","src_color":"#8a7a9a"},{"id":"giant_ant","name":"거대 개미","rank":"normal","rankName":"일반","region":"z2","group":"g2","spawn":"Lv.20~35","expedition":true,"icon":"ant","essenceName":"거대 개미의 동굴 정수","lore":"동굴 깊은 곳의 거대한 병정 개미 — 세계수 뿌리를 갉아 먹고 살이 쪘다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":10,"claimed":true,"discovered":true,"kills":31,"src_icon_key":"ant_mandible","src_color":"#9a5a2a"},{"id":"giant_spider","name":"거대 거미","rank":"normal","rankName":"일반","region":"z2","group":"g2","spawn":"Lv.20~35","expedition":true,"icon":"spider","essenceName":"거대 거미의 거미줄 정수","lore":"끈적한 거미줄 사이를 기어 다니는 맹독 거미 — 검푸른 정수가 독니 끝에 맺혔다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":true,"kills":1,"src_icon_key":"web","src_color":"#4a3a5c"},{"id":"orc_spear","name":"오크 창병","rank":"normal","rankName":"일반","region":"z2","group":"g2","spawn":"Lv.20~35","expedition":true,"icon":"orc","essenceName":"오크 창병의 창날 정수","lore":"긴 창을 앞세워 찌르는 오크 창병 — 묘지 깊은 곳에서 무리를 지키던 구 로스터다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":true,"kills":1,"src_icon_key":"orc_spear","src_color":"#5c8f3a"},{"id":"orc_axe","name":"오크 도끼병","rank":"normal","rankName":"일반","region":"z2","group":"g2","spawn":"Lv.20~35","expedition":true,"icon":"orc","essenceName":"오크 도끼병의 양손도끼 정수","lore":"양손 도끼를 휘두르는 오크 도끼병 — 묘지의 구 로스터에서 이어져 온 강자다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":true,"kills":1,"src_icon_key":"orc_axe","src_color":"#5a8a36"},{"id":"orc_mage","name":"오크 마법사","rank":"normal","rankName":"일반","region":"z2","group":"g2","spawn":"Lv.20~35","expedition":true,"icon":"orc","essenceName":"오크 마법사의 영혼불꽃 정수","lore":"뼈 지팡이에 영혼 불꽃을 담아 쏘는 오크 마법사 — 보랏빛 정수가 지팡이에 흐른다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":true,"kills":1,"src_icon_key":"bone_staff","src_color":"#8760c4"},{"id":"z2_tallow_pilgrim","name":"촛농 순례자","rank":"normal","rankName":"일반","region":"z2","group":"g2","spawn":"Lv.20~35","expedition":true,"icon":"wraith","essenceName":"촛농 순례자의 촛농 정수","lore":"만년 촛불이 재에 덮인 세계수 뿌리 열매에 스며들어 태어난 촛농 순례자.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"tallow_candle","src_color":"#d9c08a"},{"id":"z2_ash_wing","name":"잿날개","rank":"normal","rankName":"일반","region":"z2","group":"g2","spawn":"Lv.20~35","expedition":true,"icon":"harpy","essenceName":"잿날개의 잿깃 정수","lore":"무덤의 만장이 잿빛 포자에 감염돼 깃을 얻고 날아오르기 시작했다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"ash_feather","src_color":"#8a8f96"},{"id":"skeleton_soldier","name":"스켈레톤 병사","rank":"variant","rankName":"변종","region":"z2","group":"g2","spawn":"Lv.20~35","expedition":true,"icon":"skeleton","essenceName":"스켈레톤 병사의 백철 정수","lore":"낡은 투구와 검을 걸친 스켈레톤 병사 — 백철 정수에 묘지의 한기가 서려 있다.","target":7,"dropPct":1.0,"expedDropPct":0.5,"bonus":{"ATK":1},"owned":0,"registered":7,"claimed":true,"discovered":true,"kills":22,"src_icon_key":"rusty_helm","src_color":"#cfd6e2"},{"id":"plague_zombie","name":"역병 좀비","rank":"variant","rankName":"변종","region":"z2","group":"g2","spawn":"Lv.20~35","expedition":true,"icon":"zombie","essenceName":"역병 좀비의 포자 정수","lore":"등에 초록 독낭을 얹은 역병 좀비 — 세계수 뿌리의 역병 포자를 몸에 키운다.","target":7,"dropPct":1.0,"expedDropPct":0.5,"bonus":{"ATK":1},"owned":0,"registered":7,"claimed":true,"discovered":true,"kills":22,"src_icon_key":"plague_sac","src_color":"#a4ff5a"},{"id":"venom_ghoul","name":"맹독 구울","rank":"variant","rankName":"변종","region":"z2","group":"g2","spawn":"Lv.20~35","expedition":true,"icon":"ghoul","essenceName":"맹독 구울의 맹독 정수","lore":"등줄기에 독가시가 솟은 맹독 구울 — 긴 독 발톱에 맹독 정수가 맺혔다.","target":7,"dropPct":1.0,"expedDropPct":0.5,"bonus":{"ATK":1},"owned":1,"registered":2,"claimed":false,"discovered":true,"kills":8,"src_icon_key":"venom_spine","src_color":"#b6ff4d"},{"id":"skeleton_lancer","name":"해골 창병","rank":"variant","rankName":"변종","region":"z2","group":"g2","spawn":"Lv.20~35","expedition":true,"icon":"skeleton","essenceName":"해골 창병의 창끝 정수","lore":"긴 창을 바꿔 든 해골 창병 — 창끝 푸른 정수에 저승의 냉기가 돌았다.","target":7,"dropPct":1.0,"expedDropPct":0.5,"bonus":{"ATK":1},"owned":1,"registered":0,"claimed":false,"discovered":true,"kills":2,"src_icon_key":"bone_spear","src_color":"#7fd8ff"},{"id":"tomb_warden","name":"무덤 수호자","rank":"variant","rankName":"변종","region":"z2","group":"g2","spawn":"Lv.20~35","expedition":true,"icon":"wraith","essenceName":"무덤 수호자의 청동사슬 정수","lore":"부서진 청동 갑옷 파편과 사슬을 두른 무덤 수호자 — 묘지를 지키는 야수형 구울이다.","target":7,"dropPct":1.0,"expedDropPct":0.5,"bonus":{"ATK":1},"owned":0,"registered":7,"claimed":true,"discovered":true,"kills":22,"src_icon_key":"tomb_chain","src_color":"#c08a35"},{"id":"ant_soldier","name":"거대 개미 병사","rank":"variant","rankName":"변종","region":"z2","group":"g2","spawn":"Lv.20~35","expedition":true,"icon":"ant","essenceName":"거대 개미 병사의 붉은턱 정수","lore":"날카로운 턱을 가진 거대 개미 돌격병 — 붉은 갑각에 맹독 정수가 돈다.","target":7,"dropPct":1.0,"expedDropPct":0.5,"bonus":{"ATK":1},"owned":0,"registered":0,"claimed":false,"discovered":true,"kills":1,"src_icon_key":"red_mandible","src_color":"#b8462a"},{"id":"cursed_knight","name":"저주받은 기사","rank":"elite","rankName":"정예","region":"z2","group":"g2","spawn":"Lv.20~35","expedition":true,"icon":"knight","essenceName":"저주받은 기사의 저주 정수","lore":"낡은 중갑과 너덜너덜한 망토의 저주받은 기사 — 보라 저주 정수가 갑옷을 감싼다.","target":5,"dropPct":2.5,"expedDropPct":1.2,"bonus":{"STR":1,"HP":15},"owned":1,"registered":0,"claimed":false,"discovered":true,"kills":2,"src_icon_key":"cursed_armor","src_color":"#a879ff"},{"id":"treasure_warden","name":"보물지기","rank":"elite","rankName":"정예","region":"z2","group":"g2","spawn":"Lv.20~35","expedition":true,"icon":"treasure","essenceName":"보물지기의 황금 정수","lore":"황금 투구와 깃발을 단 보물지기 — 석실의 보물을 지키며 황금 정수를 품는다.","target":5,"dropPct":2.5,"expedDropPct":1.2,"bonus":{"STR":1,"HP":15},"owned":1,"registered":0,"claimed":false,"discovered":true,"kills":2,"src_icon_key":"golden_flag","src_color":"#ffd25a"},{"id":"z2_coffin_back","name":"관지기","rank":"elite","rankName":"정예","region":"z2","group":"g2","spawn":"Lv.20~35","expedition":true,"icon":"golem","essenceName":"관지기의 관뚜껑 정수","lore":"지하묘지의 관들이 뿌리를 타고 뭉쳐, 관을 등껍질 삼은 수호 짐승이 되었다.","target":5,"dropPct":2.5,"expedDropPct":1.2,"bonus":{"STR":1,"HP":15},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"coffin_shell","src_color":"#6a5a4a"},{"id":"z2_stained_saint","name":"색유리 성인","rank":"elite","rankName":"정예","region":"z2","group":"g2","spawn":"Lv.20~35","expedition":true,"icon":"guardian","essenceName":"색유리 성인의 색유리 정수","lore":"예배당의 색유리 성인이 잿빛 진액을 먹고 스스로 걸어 내려왔다.","target":5,"dropPct":2.5,"expedDropPct":1.2,"bonus":{"STR":1,"HP":15},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"glass_saint","src_color":"#5aa0d8"},{"id":"z2_great_bell","name":"장송 대종","rank":"semi_boss","rankName":"준보스","region":"z2","group":"g2","spawn":"Lv.20~35","expedition":true,"icon":"demon","essenceName":"장송 대종의 장송종 정수","lore":"오염된 뿌리가 장송 종탑을 삼켜 종 자체가 사냥꾼으로 깨어났다 — 종소리에 잿가루가 들썩인다.","target":3,"dropPct":10,"expedDropPct":5,"bonus":{"STR":1,"ATK":1,"HP":20},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"mourning_bell","src_color":"#b08a3a"},{"id":"morgas_boss","name":"피의 모르가스","rank":"boss","rankName":"보스","region":"z2","group":"g2","spawn":"Lv.20~35","expedition":true,"icon":"skeleton_lord","essenceName":"모르가스의 오염된 정수","lore":"잿빛 지하묘지의 지배자 — 청록 왕의 망토와 푸른 영혼 불꽃이 타오른다.","target":2,"dropPct":40,"expedDropPct":20,"bonus":{"STR":2,"ATK":1,"AC":-1,"HP":30},"owned":1,"registered":0,"claimed":false,"discovered":true,"kills":2,"src_icon_key":"soul_flame","src_color":"#c07cff"},{"id":"amber_worker_ant","name":"호박 일개미","rank":"normal","rankName":"일반","region":"z3","group":"g3","spawn":"Lv.29~34","expedition":true,"icon":"ant","essenceName":"호박 일개미의 호박 정수","lore":"호박빛 껍질의 일개미 — 세계수의 굳은 수액을 나르며 회랑을 지킨다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":10,"claimed":true,"discovered":true,"kills":31,"src_icon_key":"amber_ant","src_color":"#d9952f"},{"id":"glow_larva","name":"발광 유충","rank":"normal","rankName":"일반","region":"z3","group":"g3","spawn":"Lv.29~34","expedition":true,"icon":"larva","essenceName":"발광 유충의 발광 정수","lore":"몸에서 호박빛을 뿜는 발광 유충 — 굳어 가는 세계수 수액을 먹고 자란다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":10,"claimed":true,"discovered":true,"kills":31,"src_icon_key":"glow_larva","src_color":"#ffd15a"},{"id":"z3_amber_porter","name":"호박 어깨","rank":"normal","rankName":"일반","region":"z3","group":"g3","spawn":"Lv.29~34","expedition":true,"icon":"ant","essenceName":"호박 어깨의 수액 정수","lore":"세계수의 굳은 수액을 먹어 치우는 회랑의 일꾼 — 등에 진 호박 속에 오염된 꿀이 절반쯤 차 있다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":true,"kills":1,"src_icon_key":"amber_pot","src_color":"#e0a02a"},{"id":"z3_egg_courier","name":"알나르미","rank":"normal","rankName":"일반","region":"z3","group":"g3","spawn":"Lv.29~34","expedition":true,"icon":"ant","essenceName":"알나르미의 알품 정수","lore":"여왕의 알을 옮기는 시종 — 알을 떨어뜨리면 벌을 받기에 품에 넣으면 절대 놓지 않는다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"egg_carrier","src_color":"#f0c060"},{"id":"soldier_ant","name":"병정 개미","rank":"variant","rankName":"변종","region":"z3","group":"g3","spawn":"Lv.29~34","expedition":true,"icon":"ant","essenceName":"병정 개미의 호박빛 정수","lore":"굵은 턱과 단단한 껍질의 병정 개미 — 호박빛 갑각에 금빛 정수가 든다.","target":7,"dropPct":1.0,"expedDropPct":0.5,"bonus":{"ATK":1},"owned":1,"registered":0,"claimed":false,"discovered":true,"kills":2,"src_icon_key":"amber_fang","src_color":"#c9782c"},{"id":"z3_gold_fang_guard","name":"금니 근위","rank":"elite","rankName":"정예","region":"z3","group":"g3","spawn":"Lv.29~34","expedition":true,"icon":"ant","essenceName":"금니 근위의 금니 정수","lore":"여왕의 회랑을 지키는 금니 근위 — 굳은 수액을 먹어 갑각이 금속처럼 단단해졌다.","target":5,"dropPct":2.5,"expedDropPct":1.2,"bonus":{"STR":1,"HP":15},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"gold_fang","src_color":"#ffcf4a"},{"id":"z3_amber_sealed","name":"호박 봉인수","rank":"elite","rankName":"정예","region":"z3","group":"g3","spawn":"Lv.29~34","expedition":true,"icon":"golem","essenceName":"호박 봉인수의 봉인 정수","lore":"굳어 버린 수액 속에 갇힌 고대의 무언가 — 호박이 익어 갈수록 그림자가 크게 꿈틀댄다.","target":5,"dropPct":2.5,"expedDropPct":1.2,"bonus":{"STR":1,"HP":15},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"sealed_amber","src_color":"#c98a2a"},{"id":"z3_egg_wagon","name":"금관 알수레","rank":"semi_boss","rankName":"준보스","region":"z3","group":"g3","spawn":"Lv.29~34","expedition":true,"icon":"treasure","essenceName":"금관 알수레의 부화 정수","lore":"여왕의 알을 전선으로 나르는 살아 있는 수레 — 알이 부화할 때마다 갑각 무리가 불어난다.","target":3,"dropPct":10,"expedDropPct":5,"bonus":{"STR":1,"ATK":1,"HP":20},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"egg_wagon","src_color":"#f2b33d"},{"id":"amber_queen_ant_boss","name":"호박 여왕개미","rank":"boss","rankName":"보스","region":"z3","group":"g3","spawn":"Lv.29~34","expedition":true,"icon":"ant_queen","essenceName":"호박 여왕개미의 오염된 정수","lore":"금빛 회랑 깊은 둥지를 다스리는 호박 여왕개미 — 거대한 호박빛 낭군을 품었다.","target":2,"dropPct":40,"expedDropPct":20,"bonus":{"STR":2,"ATK":1,"AC":-1,"HP":30},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"amber_crown","src_color":"#ffbe4a"},{"id":"venom_spiderling","name":"독거미 새끼","rank":"normal","rankName":"일반","region":"z4","group":"g3","spawn":"Lv.35~40","expedition":true,"icon":"spider","essenceName":"독거미 새끼의 녹주석독 정수","lore":"녹주석 결정 틈에서 태어난 독거미 새끼 — 에메랄드 독낭에 검푸른 정수가 찼다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":true,"kills":1,"src_icon_key":"spiderling","src_color":"#35c98a"},{"id":"z4_loom_spider","name":"베틀거미","rank":"normal","rankName":"일반","region":"z4","group":"g3","spawn":"Lv.35~40","expedition":true,"icon":"spider","essenceName":"베틀거미의 베틀 정수","lore":"세계수 뿌리를 감싼 녹주석 결정에서 자란 베틀거미 — 회랑 천장에 거대한 베틀을 걸었다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":true,"kills":1,"src_icon_key":"loom_hook","src_color":"#3fae7a"},{"id":"z4_emerald_sac","name":"녹주석 알집","rank":"normal","rankName":"일반","region":"z4","group":"g3","spawn":"Lv.35~40","expedition":true,"icon":"spider","essenceName":"녹주석 알집의 결정 정수","lore":"녹주석 회랑의 결정 틈에서 알을 품는 거미 — 새끼들이 결정을 갉아 먹고 자란다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"emerald_sac","src_color":"#5fd68a"},{"id":"silverweb_spinner","name":"은거미줄 방직꾼","rank":"variant","rankName":"변종","region":"z4","group":"g3","spawn":"Lv.35~40","expedition":true,"icon":"spider","essenceName":"은거미줄 방직꾼의 은실 정수","lore":"은빛 필리그리 문양의 방직꾼 — 녹주석 회랑의 천장에 은실 베틀을 건다.","target":7,"dropPct":1.0,"expedDropPct":0.5,"bonus":{"ATK":1},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"silver_web","src_color":"#b8d8d0"},{"id":"cocoon_stalker","name":"고치 추적자","rank":"elite","rankName":"정예","region":"z4","group":"g3","spawn":"Lv.35~40","expedition":true,"icon":"spider","essenceName":"고치 추적자의 고치 정수","lore":"등에 갈라진 연보라 고치와 뼈 갈비를 진 추적자 — 어깨에 고치 파편을 달았다.","target":5,"dropPct":2.5,"expedDropPct":1.2,"bonus":{"STR":1,"HP":15},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"cocoon","src_color":"#b39ddb"},{"id":"z4_silk_weaver","name":"녹실 직조자","rank":"elite","rankName":"정예","region":"z4","group":"g3","spawn":"Lv.35~40","expedition":true,"icon":"spider","essenceName":"녹실 직조자의 녹실 정수","lore":"회랑의 거미줄을 짜는 사제 — 뿌리에서 뽑아낸 녹빛 수액을 저주받은 실로 뽑는다.","target":5,"dropPct":2.5,"expedDropPct":1.2,"bonus":{"STR":1,"HP":15},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"green_silk","src_color":"#7ee0a8"},{"id":"z4_mirror_eye","name":"거울눈","rank":"elite","rankName":"정예","region":"z4","group":"g3","spawn":"Lv.35~40","expedition":true,"icon":"wraith","essenceName":"거울눈의 거울빛 정수","lore":"결정 거울에 비친 빛을 먹고 자란 거미 — 눈에 비친 것을 회랑 곳곳에 되비춘다.","target":5,"dropPct":2.5,"expedDropPct":1.2,"bonus":{"STR":1,"HP":15},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"mirror_eye","src_color":"#6fd8c8"},{"id":"semi_mid_glasor","name":"유리뿌리 글라사르","rank":"elite","rankName":"정예","region":"z4","group":"g3","spawn":"Lv.35~40","expedition":true,"icon":"spider","essenceName":"유리뿌리 글라사르의 유리 정수","lore":"세계수 뿌리가 성채의 유리와 거미 회랑의 결정을 삼켜 굳어 버린 모습 — 중반의 뿌리 준보스.","target":5,"dropPct":2.5,"expedDropPct":1.2,"bonus":{"STR":1,"HP":15},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"glass_root","src_color":"#9fd8c0"},{"id":"z4_emerald_loom_mother","name":"녹주석 베틀모","rank":"semi_boss","rankName":"준보스","region":"z4","group":"g3","spawn":"Lv.35~40","expedition":true,"icon":"spider","essenceName":"녹주석 베틀모의 베틀돔 정수","lore":"녹주석 회랑의 주인 — 돔 속에 뿌리에서 뽑아낸 녹빛 열매를 감아 두었다.","target":3,"dropPct":10,"expedDropPct":5,"bonus":{"STR":1,"ATK":1,"HP":20},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"emerald_dome","src_color":"#2fbf8a"},{"id":"abyssal_broodmother_boss","name":"심연의 어미거미","rank":"boss","rankName":"보스","region":"z4","group":"g3","spawn":"Lv.35~40","expedition":true,"icon":"spider","essenceName":"심연의 어미거미의 오염된 정수","lore":"녹주석 거미 회랑의 보스 — 은빛 가시 왕관과 에메랄드 결정 알집으로 둥지를 지킨다.","target":2,"dropPct":40,"expedDropPct":20,"bonus":{"STR":2,"ATK":1,"AC":-1,"HP":30},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"broodmother","src_color":"#1f9d6b"},{"id":"werewolf","name":"늑대인간","rank":"normal","rankName":"일반","region":"z5","group":"g3","spawn":"Lv.41~46","expedition":true,"icon":"wolf","essenceName":"늑대인간의 달빛 정수","lore":"달빛 아래 흉폭해진 늑대인간 전사 — 백은 성채의 폐허를 밤마다 누빈다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":true,"kills":1,"src_icon_key":"moon_fang","src_color":"#56493e"},{"id":"lycanthrope","name":"라이칸스로프","rank":"normal","rankName":"일반","region":"z5","group":"g3","spawn":"Lv.41~46","expedition":true,"icon":"lycan","essenceName":"라이칸스로프의 은빛달 정수","lore":"저주에 걸린 반인반수의 추격자 — 은빛 정수에 저주의 달빛이 어렸다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":10,"claimed":true,"discovered":true,"kills":31,"src_icon_key":"cursed_pelt","src_color":"#6e5c4b"},{"id":"darkelf","name":"다크엘프","rank":"normal","rankName":"일반","region":"z5","group":"g3","spawn":"Lv.41~46","expedition":true,"icon":"darkelf","essenceName":"다크엘프의 그림자 정수","lore":"그림자처럼 파고들어 쌍단검으로 덮치는 지하 세계의 엘프 — 검은 정수가 단검에 맺혔다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":10,"claimed":true,"discovered":true,"kills":31,"src_icon_key":"twin_dagger","src_color":"#3b3352"},{"id":"darkelf_archer","name":"다크엘프 궁수","rank":"normal","rankName":"일반","region":"z5","group":"g3","spawn":"Lv.41~46","expedition":true,"icon":"darkelf","essenceName":"다크엘프 궁수의 저주깃 정수","lore":"저주받은 활로 원거리에서 노려오는 다크엘프 궁수 — 자줏빛 깃을 잊지 않았다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"dark_bow","src_color":"#2c2742"},{"id":"bugbear","name":"버그베어","rank":"normal","rankName":"일반","region":"z5","group":"g3","spawn":"Lv.41~46","expedition":true,"icon":"bugbear","essenceName":"버그베어의 곰발톱 정수","lore":"몽둥이를 든 거구의 곰-고블린 야수 — 곰빛 정수가 몽둥이 끝에 뭉쳐 있다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":true,"kills":1,"src_icon_key":"bear_club","src_color":"#8a6a3a"},{"id":"harpy","name":"하피","rank":"normal","rankName":"일반","region":"z5","group":"g3","spawn":"Lv.41~46","expedition":true,"icon":"harpy","essenceName":"하피의 자줏깃 정수","lore":"폐허 위를 날아다니며 발톱으로 덮치는 마녀 — 자줏빛 깃 정수를 품었다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":true,"kills":1,"src_icon_key":"harpy_feather","src_color":"#c77b9a"},{"id":"ogre","name":"오우거","rank":"normal","rankName":"일반","region":"z5","group":"g3","spawn":"Lv.41~46","expedition":true,"icon":"ogre","essenceName":"오우거의 무쇠몽둥이 정수","lore":"커다란 철퇴를 끌고 다니는 식인 거인 — 무쇠빛 정수가 묵직하게 뭉쳐 있다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":true,"kills":1,"src_icon_key":"iron_maul","src_color":"#8a9a6a"},{"id":"orc_shaman","name":"오크 주술사","rank":"normal","rankName":"일반","region":"z5","group":"g3","spawn":"Lv.41~46","expedition":true,"icon":"orc","essenceName":"오크 주술사의 해골부적 정수","lore":"해골 부적을 흔들며 저주를 내리는 오크 주술사 — 자줏빛 정수가 부적에 깃들었다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"skull_charm","src_color":"#a85a8a"},{"id":"orc_atuba","name":"아투바 오크","rank":"normal","rankName":"일반","region":"z5","group":"g3","spawn":"Lv.41~46","expedition":true,"icon":"orc","essenceName":"아투바 오크의 홍도색 정수","lore":"붉은 전투 도색을 바른 아투바 부족의 광전사 — 성채 폐허의 구 로스터에서 이어졌다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"red_warpaint","src_color":"#b84a32"},{"id":"orc_duda","name":"두다-마라 오크","rank":"normal","rankName":"일반","region":"z5","group":"g3","spawn":"Lv.41~46","expedition":true,"icon":"orc","essenceName":"두다-마라 오크의 청방패 정수","lore":"청색 도색과 원형 방패로 버티는 두다-마라 부족 전사 — 푸른 정수가 방패에 서렸다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"round_shield","src_color":"#4f7d8a"},{"id":"z5_silver_stag","name":"백은 사슴","rank":"normal","rankName":"일반","region":"z5","group":"g3","spawn":"Lv.41~46","expedition":true,"icon":"wolf","essenceName":"백은 사슴의 은촛대 정수","lore":"성채 연회장의 은 촛대가 뿌리에 감염되어 사슴의 몸을 얻었다 — 촛불은 꺼지지 않는다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"silver_candlestick","src_color":"#d0d8e2"},{"id":"z5_silver_choir","name":"은관 성가대","rank":"normal","rankName":"일반","region":"z5","group":"g3","spawn":"Lv.41~46","expedition":true,"icon":"wraith","essenceName":"은관 성가대의 은성물 정수","lore":"예배당의 은 성물함이 뿌리의 진액을 마시고 합창을 시작했다 — 노래는 무너진 벽을 따라 부른다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"silver_reliquary","src_color":"#b8c4d8"},{"id":"z5_mirror_warden","name":"은거울 파수","rank":"elite","rankName":"정예","region":"z5","group":"g3","spawn":"Lv.41~46","expedition":true,"icon":"guardian","essenceName":"은거울 파수의 은거울 정수","lore":"거울 홀의 은거울이 세계수 뿌리를 받아들여 스스로 선 파수꾼 — 공격을 그대로 되비춘다.","target":5,"dropPct":2.5,"expedDropPct":1.2,"bonus":{"STR":1,"HP":15},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"silver_mirror","src_color":"#cfe0f0"},{"id":"z5_silver_marionette","name":"백은 나무인형","rank":"elite","rankName":"정예","region":"z5","group":"g3","spawn":"Lv.41~46","expedition":true,"icon":"golem","essenceName":"백은 나무인형의 은실 정수","lore":"성채의 은 장식들이 뿌리의 실로 묶여 하나의 인형이 되었다 — 실을 쥔 주인은 이미 사라졌다.","target":5,"dropPct":2.5,"expedDropPct":1.2,"bonus":{"STR":1,"HP":15},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"silver_string","src_color":"#a8b4c8"},{"id":"z5_silver_colossus","name":"백은 성채 거상","rank":"semi_boss","rankName":"준보스","region":"z5","group":"g3","spawn":"Lv.41~46","expedition":true,"icon":"golem","essenceName":"백은 성채 거상의 뿌리씨앗 정수","lore":"무너진 성채의 탑이 통째로 깨어난 거상 — 가슴의 은빛 열매는 세계수가 심어 둔 뿌리 씨앗이다.","target":3,"dropPct":10,"expedDropPct":5,"bonus":{"STR":1,"ATK":1,"HP":20},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"silver_heart","src_color":"#9fb2cc"},{"id":"king_bugbear","name":"킹 버그베어","rank":"boss","rankName":"보스","region":"z5","group":"g3","spawn":"Lv.41~46","expedition":true,"icon":"bugbear","essenceName":"킹 버그베어의 오염된 정수","lore":"백은의 성채 폐허(옛 기란 성채 폐허)의 옛 보스 — 버그베어 무리의 왕이 대지에 균열을 낸다.","target":2,"dropPct":40,"expedDropPct":20,"bonus":{"STR":2,"ATK":1,"AC":-1,"HP":30},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"bugbear_crown","src_color":"#a85a2a"},{"id":"mist_fae","name":"안개 요정","rank":"normal","rankName":"일반","region":"z6","group":"g3","spawn":"Lv.47~50","expedition":true,"icon":"fairy","essenceName":"안개 요정의 안갯날개 정수","lore":"로즈핑크 안개 날개를 펼치고 정령 창을 휘두르는 요정 — 안개숲의 경계를 지킨다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":1,"registered":0,"claimed":false,"discovered":true,"kills":2,"src_icon_key":"fae_wing","src_color":"#e8b0e2"},{"id":"crystal_sprite","name":"수정 정령","rank":"normal","rankName":"일반","region":"z6","group":"g3","spawn":"Lv.47~50","expedition":true,"icon":"fairy","essenceName":"수정 정령의 수정핵 정수","lore":"시안 수정 파편을 코어로 떠다니는 정령 — 은빛 룬 오라를 두른 수정 정수다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":true,"kills":1,"src_icon_key":"crystal_core","src_color":"#7ee0ff"},{"id":"briar_golem","name":"가시 덩굴 골렘","rank":"normal","rankName":"일반","region":"z6","group":"g3","spawn":"Lv.47~50","expedition":true,"icon":"golem","essenceName":"가시 덩굴 골렘의 가시덩굴 정수","lore":"이끼와 연보라 꽃, 푸른 수정이 박힌 고대 숲 석상 골렘 — 가시 덩굴이 온몸을 감았다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"briar_heart","src_color":"#8fae7a"},{"id":"z6_lantern_cap","name":"등불갓","rank":"normal","rankName":"일반","region":"z6","group":"g3","spawn":"Lv.47~50","expedition":true,"icon":"larva","essenceName":"등불갓의 등불 정수","lore":"세계수 뿌리 끝에 돋은 발광 버섯이 안개 수분을 머금고 걷기 시작했다 — 갓이 꺼지면 숲이 옅어진다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"lantern_mushroom","src_color":"#8ff0b0"},{"id":"z6_feather_moth","name":"깃나방","rank":"normal","rankName":"일반","region":"z6","group":"g3","spawn":"Lv.47~50","expedition":true,"icon":"fairy","essenceName":"깃나방의 눈알무늬 정수","lore":"안개숲의 빛나는 꽃가루를 먹고 자란 나방 — 날개의 눈알 무늬가 시선을 붙잡는다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"moth_wing","src_color":"#c8a8f0"},{"id":"z6_mist_heron","name":"안개 왜가리","rank":"elite","rankName":"정예","region":"z6","group":"g3","spawn":"Lv.47~50","expedition":true,"icon":"harpy","essenceName":"안개 왜가리의 안개깃 정수","lore":"안개를 마시고 키가 커진 왜가리 — 미동 없이 서 있으면 버드나무와 구별되지 않는다.","target":5,"dropPct":2.5,"expedDropPct":1.2,"bonus":{"STR":1,"HP":15},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"heron_feather","src_color":"#9fd8d0"},{"id":"z6_spore_matriarch","name":"포자 대모","rank":"elite","rankName":"정예","region":"z6","group":"g3","spawn":"Lv.47~50","expedition":true,"icon":"fairy","essenceName":"포자 대모의 포자 정수","lore":"안개숲 깊은 곳의 버섯 대모 — 갓 아래 떨어지는 포자 하나하나가 작은 등불갓이 된다.","target":5,"dropPct":2.5,"expedDropPct":1.2,"bonus":{"STR":1,"HP":15},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"spore_crown","src_color":"#b8e89a"},{"id":"z6_mist_serpent","name":"안개 이무기","rank":"semi_boss","rankName":"준보스","region":"z6","group":"g3","spawn":"Lv.47~50","expedition":true,"icon":"lizard","essenceName":"안개 이무기의 숨결 정수","lore":"세계수 뿌리의 숨결이 뭉쳐 뱀이 되었다 — 등줄기 버섯이 꺼지면 숲이 어두워진다.","target":3,"dropPct":10,"expedDropPct":5,"bonus":{"STR":1,"ATK":1,"HP":20},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"mist_serpent","src_color":"#7fd0c8"},{"id":"grove_warden_boss","name":"숲의 수호자","rank":"boss","rankName":"보스","region":"z6","group":"g3","spawn":"Lv.47~50","expedition":true,"icon":"guardian","essenceName":"숲의 수호자의 오염된 정수","lore":"안개숲의 보스 — 사슴뿔 고대 수호 정령, 가슴의 푸른 수정 핵이 라벤더빛으로 빛난다.","target":1,"dropPct":40,"expedDropPct":20,"bonus":{"STR":3,"ATK":2,"AC":-2,"HP":50},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"antler_heart","src_color":"#8cbeff"},{"id":"canyon_imp","name":"화염 임프","rank":"normal","rankName":"일반","region":"z7","group":"g3","spawn":"Lv.51~54","expedition":true,"icon":"demon","essenceName":"화염 임프의 불티 정수","lore":"작은 날개로 날아다니며 불덩이를 던지는 화염 임프 — 협곡의 불티를 먹고 자랐다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"ember_imp","src_color":"#ff7a3d"},{"id":"lizardman","name":"리자드맨","rank":"normal","rankName":"일반","region":"z7","group":"g3","spawn":"Lv.51~54","expedition":true,"icon":"lizard","essenceName":"리자드맨의 초록비늘 정수","lore":"비늘 갑옷을 두른 용의 계곡 파충류 전사 — 초록 정수가 비늘 사이로 흐른다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":true,"kills":1,"src_icon_key":"lizard_scale","src_color":"#5ea36e"},{"id":"lizardman_warrior","name":"리자드맨 전사","rank":"normal","rankName":"일반","region":"z7","group":"g3","spawn":"Lv.51~54","expedition":true,"icon":"lizard","essenceName":"리자드맨 전사의 창비늘 정수","lore":"창을 든 리자드맨 돌격대 — 협곡의 구 로스터를 지탱하는 전사다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"lizard_spear","src_color":"#4f8f60"},{"id":"drake","name":"드레이크","rank":"normal","rankName":"일반","region":"z7","group":"g3","spawn":"Lv.51~54","expedition":true,"icon":"drake","essenceName":"드레이크의 불길 정수","lore":"불길을 뿜는 비룡 — 날카로운 발톱이 위험하다. 붉은 정수가 숨결에 섞여 있다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":true,"kills":1,"src_icon_key":"drake_claw","src_color":"#c64c36"},{"id":"scorpion","name":"전갈","rank":"normal","rankName":"일반","region":"z7","group":"g3","spawn":"Lv.51~54","expedition":true,"icon":"spider","essenceName":"전갈의 맹독침 정수","lore":"맹독 침을 노리는 거대 사막 전갈 — 독초록 정수가 침끝에 응어리졌다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"scorpion_sting","src_color":"#6a8a3a"},{"id":"imp","name":"임프","rank":"normal","rankName":"일반","region":"z7","group":"g3","spawn":"Lv.51~54","expedition":true,"icon":"demon","essenceName":"임프의 불덩이 정수","lore":"작은 날개로 날아다니며 불덩이를 던지는 악마 — 불티빛 정수가 손끝에 맺힌다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"imp_ember","src_color":"#c84a3a"},{"id":"orc_neruga","name":"네루가 오크","rank":"normal","rankName":"일반","region":"z7","group":"g3","spawn":"Lv.51~54","expedition":true,"icon":"orc","essenceName":"네루가 오크의 미늘흉갑 정수","lore":"무쇠 흉갑과 미늘창을 갖춘 네루가 부족의 중장 전사 — 강철 정수가 흉갑에 깃들었다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"iron_plate","src_color":"#55606e"},{"id":"orc_gandi","name":"간디 오크","rank":"normal","rankName":"일반","region":"z7","group":"g3","spawn":"Lv.51~54","expedition":true,"icon":"orc","essenceName":"간디 오크의 황금가면 정수","lore":"황금 가면과 대검을 두른 간디 부족의 호위 전사 — 황금 정수가 가면을 빛낸다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"gold_mask","src_color":"#7a6a3a"},{"id":"z7_cinder_salamander","name":"홍비늘 도롱뇽","rank":"normal","rankName":"일반","region":"z7","group":"g3","spawn":"Lv.51~54","expedition":true,"icon":"lizard","essenceName":"홍비늘 도롱뇽의 숯비늘 정수","lore":"협곡 바닥의 붉은 뼈 사이에서 태어난 도롱뇽 — 비늘 하나하나가 작은 숯처럼 달아오른다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"cinder_scale","src_color":"#e0522e"},{"id":"z7_bone_picker","name":"골채집꾼","rank":"normal","rankName":"일반","region":"z7","group":"g3","spawn":"Lv.51~54","expedition":true,"icon":"skeleton","essenceName":"골채집꾼의 뼈바구니 정수","lore":"적룡의 부서진 뼈를 주워 모으는 협곡의 청소부 — 갈비뼈 우리 속에 탄 뼈가 가득하다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"bone_basket","src_color":"#c8b8a0"},{"id":"cinder_drake","name":"재빛 드레이크","rank":"variant","rankName":"변종","region":"z7","group":"g3","spawn":"Lv.51~54","expedition":true,"icon":"drake","essenceName":"재빛 드레이크의 재날개 정수","lore":"재와 용암을 뒤집어쓴 재빛 드레이크 — 날개 끝마다 불티가 부스러진다.","target":7,"dropPct":1.0,"expedDropPct":0.5,"bonus":{"ATK":1},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"cinder_wing","src_color":"#c64c36"},{"id":"lizardman_lord","name":"리자드맨 로드","rank":"variant","rankName":"변종","region":"z7","group":"g3","spawn":"Lv.51~54","expedition":true,"icon":"lizard","essenceName":"리자드맨 로드의 황금장식 정수","lore":"황금 장식을 두른 파충류 부족장 — 금빛 정수가 장식마다 반짝인다.","target":7,"dropPct":1.0,"expedDropPct":0.5,"bonus":{"ATK":1},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"gold_scale","src_color":"#3f7a52"},{"id":"fire_drake","name":"화염 드레이크","rank":"variant","rankName":"변종","region":"z7","group":"g3","spawn":"Lv.51~54","expedition":true,"icon":"drake","essenceName":"화염 드레이크의 용암숨결 정수","lore":"용암 같은 숨결을 내뿜는 붉은 비룡 — 불꽃 정수가 뱃속에서 끓는다.","target":7,"dropPct":1.0,"expedDropPct":0.5,"bonus":{"ATK":1},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"fire_breath","src_color":"#ff7a2a"},{"id":"orc_brute","name":"오크 투사","rank":"variant","rankName":"변종","region":"z7","group":"g3","spawn":"Lv.51~54","expedition":true,"icon":"orc","essenceName":"오크 투사의 가시철퇴 정수","lore":"가시 철퇴를 멘 거구의 오크 투사 — 한 방이 묵직한 만큼 정수도 무겁다.","target":7,"dropPct":1.0,"expedDropPct":0.5,"bonus":{"ATK":1},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"spiked_mace","src_color":"#4f8a3a"},{"id":"obsidian_dragon_knight","name":"흑요석 용기사","rank":"elite","rankName":"정예","region":"z7","group":"g3","spawn":"Lv.51~54","expedition":true,"icon":"deathknight","essenceName":"흑요석 용기사의 흑요석 정수","lore":"흑요석 갑주를 두른 용기사 — 적룡의 뼈로 벼린 대검에 불꽃 정수가 서렸다.","target":5,"dropPct":2.5,"expedDropPct":1.2,"bonus":{"STR":1,"HP":15},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"obsidian_blade","src_color":"#5a3a4a"},{"id":"orc_captain","name":"오크 대장","rank":"elite","rankName":"정예","region":"z7","group":"g3","spawn":"Lv.51~54","expedition":true,"icon":"orc","essenceName":"오크 대장의 뿔투구 정수","lore":"뿔 달린 투구와 붉은 망토를 두른 오크 부대 대장 — 진홍 정수가 망토에 서렸다.","target":5,"dropPct":2.5,"expedDropPct":1.2,"bonus":{"STR":1,"HP":15},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"horned_helm","src_color":"#a8402a"},{"id":"z7_red_horn_bull","name":"적뿔 들소","rank":"elite","rankName":"정예","region":"z7","group":"g3","spawn":"Lv.51~54","expedition":true,"icon":"minotaur","essenceName":"적뿔 들소의 적뿔 정수","lore":"협곡의 붉은 흙을 먹고 자란 들소 — 뿔에는 적룡의 이빨이 박혀 단단해졌다.","target":5,"dropPct":2.5,"expedDropPct":1.2,"bonus":{"STR":1,"HP":15},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"red_horn","src_color":"#b83a2a"},{"id":"z7_magma_shell","name":"화산 등껍질","rank":"elite","rankName":"정예","region":"z7","group":"g3","spawn":"Lv.51~54","expedition":true,"icon":"guardian","essenceName":"화산 등껍질의 용암 정수","lore":"협곡 깊은 곳의 거대 거북 — 등에 얹힌 뿌리 조각이 불을 먹어 작은 화산이 되었다.","target":5,"dropPct":2.5,"expedDropPct":1.2,"bonus":{"STR":1,"HP":15},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"magma_shell","src_color":"#ff6a2a"},{"id":"z7_rib_colossus","name":"홍골 거신","rank":"semi_boss","rankName":"준보스","region":"z7","group":"g3","spawn":"Lv.51~54","expedition":true,"icon":"golem","essenceName":"홍골 거신의 홍골 정수","lore":"적룡의 가장 큰 갈비가 세계수 열기에 살아남아 거신이 되었다 — 심장은 붉게 탄 열매다.","target":3,"dropPct":10,"expedDropPct":5,"bonus":{"STR":1,"ATK":1,"HP":20},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"rib_cage","src_color":"#c8322a"},{"id":"semi_late_astrun","name":"별삼킨 아스트룬","rank":"semi_boss","rankName":"준보스","region":"z7","group":"g3","spawn":"Lv.51~54","expedition":true,"icon":"spider","essenceName":"별삼킨 아스트룬의 별핵 정수","lore":"천상의 첨탑을 뚫고 올라간 뿌리의 꼭대기 — 별을 통째로 삼킨 후반의 최종 준보스.","target":3,"dropPct":10,"expedDropPct":5,"bonus":{"STR":1,"ATK":1,"HP":20},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"star_heart","src_color":"#c8a45c"},{"id":"drakros_boss","name":"적룡 드라크로스","rank":"boss","rankName":"보스","region":"z7","group":"g3","spawn":"Lv.51~54","expedition":true,"icon":"drake","essenceName":"드라크로스의 오염된 정수","lore":"적룡의 협곡을 지배하는 적룡 — 옛 안타라스가 새 이름으로 다시 깨어났다.","target":1,"dropPct":40,"expedDropPct":20,"bonus":{"STR":3,"ATK":2,"AC":-2,"HP":50},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"dragon_eye","src_color":"#a8321e"},{"id":"drake_lord","name":"화염의 군주 이그니스","rank":"boss","rankName":"보스","region":"z7","group":"g3","spawn":"Lv.51~54","expedition":true,"icon":"drake","essenceName":"이그니스의 오염된 정수","lore":"용의 계곡 깊은 화구를 지키는 화염의 군주 이그니스 — 불길이 몸을 감싸고 숨결을 뿜는다.","target":1,"dropPct":40,"expedDropPct":20,"bonus":{"STR":3,"ATK":2,"AC":-2,"HP":50},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"flame_lord","src_color":"#d8582a"},{"id":"ivory_sentinel","name":"상아 파수병","rank":"normal","rankName":"일반","region":"z8","group":"g3","spawn":"Lv.55~57","expedition":true,"icon":"knight","essenceName":"상아 파수병의 상아창 정수","lore":"상아 빛 갑주와 창을 든 첨탑의 파수병 — 별빛 정수가 창끝에 매달렸다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"ivory_spear","src_color":"#e8dcc0"},{"id":"gilded_gargoyle","name":"도금 석상병","rank":"normal","rankName":"일반","region":"z8","group":"g3","spawn":"Lv.55~57","expedition":true,"icon":"demon","essenceName":"도금 석상병의 도금석 정수","lore":"도금된 석상병 — 첨탑의 문을 지키다 깨어난 가고일이다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"gargoyle","src_color":"#c8a45c"},{"id":"succubus","name":"서큐버스","rank":"normal","rankName":"일반","region":"z8","group":"g3","spawn":"Lv.55~57","expedition":true,"icon":"demon","essenceName":"서큐버스의 매혹 정수","lore":"매혹의 아우라로 다가와 발톱으로 영혼을 빨아들이는 악마 — 자줏빛 정수가 매혹을 품었다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"succubus_charm","src_color":"#c85a8a"},{"id":"black_knight","name":"블랙 나이트","rank":"normal","rankName":"일반","region":"z8","group":"g3","spawn":"Lv.55~57","expedition":true,"icon":"knight","essenceName":"블랙 나이트의 흑판금 정수","lore":"검은 판금을 두른 타락한 기사 — 보라빛 정수가 판금 틈에서 새어 나온다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"black_plate","src_color":"#3a3a4c"},{"id":"ice_demon","name":"아이스 데몬","rank":"normal","rankName":"일반","region":"z8","group":"g3","spawn":"Lv.55~57","expedition":true,"icon":"demon","essenceName":"아이스 데몬의 서리창 정수","lore":"얼음 창을 날리는 북방의 상급 악마 — 서리빛 정수가 창에 얼어붙었다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"ice_lance","src_color":"#7fd0ff"},{"id":"wraith","name":"망령","rank":"normal","rankName":"일반","region":"z8","group":"g3","spawn":"Lv.55~57","expedition":true,"icon":"wraith","essenceName":"망령의 원한 정수","lore":"탑의 원한이 깃들어 목을 조르는 반투명 망령 — 창백한 정수만이 또렷하다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"wraith_veil","src_color":"#9a8acc"},{"id":"stone_golem","name":"스톤 골렘","rank":"normal","rankName":"일반","region":"z8","group":"g3","spawn":"Lv.55~57","expedition":true,"icon":"golem","essenceName":"스톤 골렘의 룬석 정수","lore":"고대 룬이 새겨진 거대 석상 — 룬빛 정수가 문양 사이에서 빛난다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"rune_stone","src_color":"#8a8a94"},{"id":"troll","name":"트롤","rank":"normal","rankName":"일반","region":"z8","group":"g3","spawn":"Lv.55~57","expedition":true,"icon":"troll","essenceName":"트롤의 재생 정수","lore":"상처가 금세 아무는 재생력 높은 거인 — 이끼빛 정수가 살을 메운다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"moss_heart","src_color":"#6a9a7a"},{"id":"z8_nebula_jelly","name":"성운 해파리","rank":"normal","rankName":"일반","region":"z8","group":"g3","spawn":"Lv.55~57","expedition":true,"icon":"slime","essenceName":"성운 해파리의 성운 정수","lore":"첨탑의 별빛을 머금은 해파리 — 별자리의 씨앗을 몸에 넣고 별을 흘리며 떠다닌다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"nebula_jelly","src_color":"#8a7aff"},{"id":"z8_comet_bird","name":"별똥새","rank":"normal","rankName":"일반","region":"z8","group":"g3","spawn":"Lv.55~57","expedition":true,"icon":"harpy","essenceName":"별똥새의 별똥깃 정수","lore":"별똥별이 깃을 얻어 별똥새가 된다 — 꼬리가 짧아지면 다시 하늘로 돌아간다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"comet_feather","src_color":"#ffe08a"},{"id":"fallen_seraph","name":"타락한 세라프","rank":"elite","rankName":"정예","region":"z8","group":"g3","spawn":"Lv.55~57","expedition":true,"icon":"guardian","essenceName":"타락한 세라프의 타락날개 정수","lore":"타락한 세라프 — 타락 전의 날개는 아직 빛나지만 정수는 이미 검게 물들었다.","target":5,"dropPct":2.5,"expedDropPct":1.2,"bonus":{"STR":1,"HP":15},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"fallen_wing","src_color":"#cfd8ff"},{"id":"z8_libra_warden","name":"천칭 파수","rank":"elite","rankName":"정예","region":"z8","group":"g3","spawn":"Lv.55~57","expedition":true,"icon":"guardian","essenceName":"천칭 파수의 천칭 정수","lore":"첨탑의 별자리 저울을 지키는 청동 파수 — 저울이 기울면 그 무게만큼 별을 떨어뜨린다.","target":5,"dropPct":2.5,"expedDropPct":1.2,"bonus":{"STR":1,"HP":15},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"libra_scale","src_color":"#c8b070"},{"id":"z8_eclipse_priest","name":"월식 사제","rank":"elite","rankName":"정예","region":"z8","group":"g3","spawn":"Lv.55~57","expedition":true,"icon":"wraith","essenceName":"월식 사제의 월식 정수","lore":"월식이 일어날 때만 모습을 드러내는 사제 — 얼굴 없는 원반 속에서 별이 삼켜진다.","target":5,"dropPct":2.5,"expedDropPct":1.2,"bonus":{"STR":1,"HP":15},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"eclipse_disc","src_color":"#5a4a8a"},{"id":"z8_armillary_colossus","name":"천구 거신","rank":"semi_boss","rankName":"준보스","region":"z8","group":"g3","spawn":"Lv.55~57","expedition":true,"icon":"golem","essenceName":"천구 거신의 천구 정수","lore":"첨탑의 심장부에 걸려 있던 천구의가 별열매를 품고 깨어났다 — 별빛 핵은 세계수가 삼킨 별의 씨앗이다.","target":3,"dropPct":10,"expedDropPct":5,"bonus":{"STR":1,"ATK":1,"HP":20},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"armillary","src_color":"#b8a050"},{"id":"arkan_boss","name":"심판자 아르칸","rank":"boss","rankName":"보스","region":"z8","group":"g3","spawn":"Lv.55~57","expedition":true,"icon":"knight","essenceName":"아르칸의 오염된 정수","lore":"천상의 첨탑을 지키는 심판자 — 옛 커츠가 아르칸이라는 새 이름으로 다시 섰다.","target":1,"dropPct":40,"expedDropPct":20,"bonus":{"STR":3,"ATK":2,"AC":-2,"HP":50},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"judge_scales","src_color":"#4a2a2a"},{"id":"abyss_acolyte","name":"심연의 사제","rank":"normal","rankName":"일반","region":"z9","group":"g3","spawn":"Lv.58~60","expedition":true,"icon":"wraith","essenceName":"심연의 사제의 흑보라 정수","lore":"심연의 성소를 섬기는 사제 — 흑보라 로브에 별의 재가 묻어 있다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"abyss_robe","src_color":"#6a4a9a"},{"id":"obsidian_wraith","name":"흑요석 망령 기사","rank":"normal","rankName":"일반","region":"z9","group":"g3","spawn":"Lv.58~60","expedition":true,"icon":"deathknight","essenceName":"흑요석 망령 기사의 망령 정수","lore":"흑요석 갑주를 두른 망령 기사 — 칠흑 검에 망령의 정기가 서렸다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"obsidian_scythe","src_color":"#3a2a5a"},{"id":"minotaur","name":"미노타우르스","rank":"normal","rankName":"일반","region":"z9","group":"g3","spawn":"Lv.58~60","expedition":true,"icon":"minotaur","essenceName":"미노타우르스의 황동뿔 정수","lore":"미로의 분노가 깃든 소머리 전사 — 황동빛 정수가 뿔에 응어리졌다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"minotaur_horn","src_color":"#8a5a3a"},{"id":"hellhound","name":"헬하운드","rank":"normal","rankName":"일반","region":"z9","group":"g3","spawn":"Lv.58~60","expedition":true,"icon":"hound","essenceName":"헬하운드의 지옥불 정수","lore":"지옥의 불을 머금은 사냥개 — 진홍 정수가 편도 한가득 번들거린다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"hell_flame","src_color":"#5a1a1a"},{"id":"dark_guardian","name":"심연의 파수꾼","rank":"normal","rankName":"일반","region":"z9","group":"g3","spawn":"Lv.58~60","expedition":true,"icon":"guardian","essenceName":"심연의 파수꾼의 심연 정수","lore":"심연 제단을 지키는 어둠의 거신 — 심연의 정기가 온몸에 감돈다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"abyss_guard","src_color":"#3a2a5a"},{"id":"abyss_mage","name":"심연 마도사","rank":"normal","rankName":"일반","region":"z9","group":"g3","spawn":"Lv.58~60","expedition":true,"icon":"wraith","essenceName":"심연 마도사의 심연마력 정수","lore":"심연의 마력으로 영혼을 태우는 술사 — 보랏빛 정수가 지팡이 끝에서 타오른다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"abyss_orb","src_color":"#4a2a6a"},{"id":"z9_abyss_angler","name":"심연아귀","rank":"normal","rankName":"일반","region":"z9","group":"g3","spawn":"Lv.58~60","expedition":true,"icon":"octopus","essenceName":"심연아귀의 인광등불 정수","lore":"심연 성소의 어둠 속에서 등불로 먹이를 부르는 포식자 — 등불은 뿌리 끝에 맺힌 인광열매다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"angler_lure","src_color":"#3a6a8a"},{"id":"z9_void_urchin","name":"공허성게","rank":"normal","rankName":"일반","region":"z9","group":"g3","spawn":"Lv.58~60","expedition":true,"icon":"spider","essenceName":"공허성게의 공허가시 정수","lore":"심연 성소 바닥의 공허가 뭉쳐 굳은 성게 — 가시 하나하나가 빛을 먹어 검다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"void_spine","src_color":"#2a2a4a"},{"id":"death_knight_lord","name":"사멸의 군주","rank":"elite","rankName":"정예","region":"z9","group":"g3","spawn":"Lv.58~60","expedition":true,"icon":"deathknight","essenceName":"사멸의 군주의 사멸 정수","lore":"죽음의 기사들을 이끄는 상급 데스나이트 — 이제 사멸의 군주라 불린다.","target":5,"dropPct":2.5,"expedDropPct":1.2,"bonus":{"STR":1,"HP":15},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"death_helm","src_color":"#24243a"},{"id":"z9_altar_octopus","name":"제단 문어","rank":"elite","rankName":"정예","region":"z9","group":"g3","spawn":"Lv.58~60","expedition":true,"icon":"octopus","essenceName":"제단 문어의 제단룬 정수","lore":"심연 성소의 제단 자체가 문어가 되었다 — 룬이 새긴 머리돔은 뿌리의 오래된 돌이다.","target":5,"dropPct":2.5,"expedDropPct":1.2,"bonus":{"STR":1,"HP":15},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"altar_tentacle","src_color":"#5a3a7a"},{"id":"z9_abyss_lobster","name":"나락 가재","rank":"elite","rankName":"정예","region":"z9","group":"g3","spawn":"Lv.58~60","expedition":true,"icon":"spider","essenceName":"나락 가재의 나락집게 정수","lore":"심연 성소의 흑요석 바닥을 갉아 먹고 자란 거대 갑각류 — 집게로 뿌리의 마디를 부러뜨린다.","target":5,"dropPct":2.5,"expedDropPct":1.2,"bonus":{"STR":1,"HP":15},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"abyss_claw","src_color":"#8a2a3a"},{"id":"azazel","name":"심연 군주 아자젤","rank":"semi_boss","rankName":"준보스","region":"z9","group":"g3","spawn":"Lv.58~60","expedition":true,"icon":"demon","essenceName":"아자젤의 심연 정수","lore":"심연의 성소 중간 보스 — 옛 바포메트가 아자젤이라는 새 이름으로 깨어났다.","target":3,"dropPct":10,"expedDropPct":5,"bonus":{"STR":1,"ATK":1,"HP":20},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"abyss_sword","src_color":"#5a1a1a"},{"id":"z9_abyss_censer","name":"나락 향로","rank":"semi_boss","rankName":"준보스","region":"z9","group":"g3","spawn":"Lv.58~60","expedition":true,"icon":"treasure","essenceName":"나락 향로의 별의재 정수","lore":"심연 성소의 마지막 문지기 — 향로 안에서 타는 것은 뿌리가 삼킨 별의 재이며, 그 재가 심연을 다시 깨운다.","target":3,"dropPct":10,"expedDropPct":5,"bonus":{"STR":1,"ATK":1,"HP":20},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"abyss_censer","src_color":"#7a5a9a"},{"id":"death_knight_boss","name":"사멸의 기사","rank":"boss","rankName":"보스","region":"z9","group":"g3","spawn":"Lv.58~60","expedition":true,"icon":"deathknight","essenceName":"사멸의 기사의 오염된 정수","lore":"심연의 성소 최종 보스 — 칠흑과 진홍 갑주, 붉은 안광. 세계수의 오염이 끝내 도달한 형태다.","target":1,"dropPct":40,"expedDropPct":20,"bonus":{"STR":3,"ATK":2,"AC":-2,"HP":50},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"death_blade","src_color":"#24243a"},{"id":"crimson_hound","name":"진홍 사냥개","rank":"normal","rankName":"일반","region":"zx1","group":"gboss","spawn":"Lv.60+","expedition":true,"icon":"hound","essenceName":"진홍 사냥개의 진홍안개 정수","lore":"진홍 안개를 가르고 달려드는 사냥개 — 발이 빠르다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"crimson_fang","src_color":"#c8322a"},{"id":"bloodstone_golem","name":"혈석 골렘","rank":"normal","rankName":"일반","region":"zx1","group":"gboss","spawn":"Lv.60+","expedition":true,"icon":"golem","essenceName":"혈석 골렘의 혈석 정수","lore":"혈석으로 빚은 골렘 — 묵직한 한 방이 뼈를 부순다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"blood_stone","src_color":"#a02a2a"},{"id":"ash_drake","name":"잿빛 도마뱀","rank":"normal","rankName":"일반","region":"zx1","group":"gboss","spawn":"Lv.60+","expedition":true,"icon":"drake","essenceName":"잿빛 도마뱀의 잿빛 정수","lore":"재와 협곡 바위에 동화된 잿빛 도마뱀 — 빠르게 덮쳐 온다.","target":10,"dropPct":1.5,"expedDropPct":0.8,"bonus":{"HP":10},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"ash_scale","src_color":"#b05a3a"},{"id":"crimson_guardian","name":"크림슨 가디언","rank":"boss","rankName":"보스","region":"zx1","group":"gboss","spawn":"Lv.60+","expedition":true,"icon":"guardian","essenceName":"크림슨 가디언의 오염된 정수","lore":"붉은 안개 협곡 끝을 지키는 진홍의 수호자 — 진홍빛 갑주와 청록 균열이 맞부딪힌다.","target":1,"dropPct":40,"expedDropPct":20,"bonus":{"STR":3,"ATK":2,"AC":-2,"HP":50},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"crimson_armor","src_color":"#ff3a2a"},{"id":"orc_chieftain","name":"오크 족장 그룸","rank":"boss","rankName":"보스","region":"zx2","group":"gboss","spawn":"Lv.6~10","expedition":true,"icon":"orc","essenceName":"그룸의 오염된 정수","lore":"오크 부족 회랑을 다스리는 초중급 보스 — 전투 도끼와 함성으로 달려든다.","target":3,"dropPct":40,"expedDropPct":20,"bonus":{"STR":1,"ATK":1,"AC":-1,"HP":20},"owned":0,"registered":3,"claimed":true,"discovered":true,"kills":10,"src_icon_key":"orc_totem","src_color":"#4f8a3a"},{"id":"orc_warlord","name":"오크 대패왕 크라그","rank":"boss","rankName":"보스","region":"zx3","group":"gboss","spawn":"Lv.17~24","expedition":true,"icon":"orc","essenceName":"크라그의 오염된 정수","lore":"대패왕의 투기장을 지배하는 중상급 보스 — 거대 대검으로 모든 것을 베어 넘긴다.","target":2,"dropPct":40,"expedDropPct":20,"bonus":{"STR":2,"ATK":1,"AC":-1,"HP":30},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"warlord_blade","src_color":"#7a2a1e"},{"id":"death_knight","name":"데스나이트","rank":"legend","rankName":"레전드","region":"zl","group":"gboss","spawn":"Lv.60+","expedition":true,"icon":"deathknight","essenceName":"데스나이트의 오염된 정수","lore":"레전드 보스 — 망령의 검을 휘두르는 죽음의 기사, 흑철의 왕관이 뿌리처럼 뻗어 있다.","target":1,"dropPct":40,"expedDropPct":20,"bonus":{"STR":3,"ATK":3,"AC":-2,"HP":80},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"legend_death","src_color":"#2f2f40"},{"id":"balrog","name":"발록","rank":"legend","rankName":"레전드","region":"zl","group":"gboss","spawn":"Lv.60+","expedition":true,"icon":"balrog","essenceName":"발록의 오염된 정수","lore":"레전드 보스 — 화염 악마 군주, 흑요석 갑주 틈마다 지옥불이 타오른다.","target":1,"dropPct":40,"expedDropPct":20,"bonus":{"STR":3,"ATK":3,"AC":-2,"HP":80},"owned":0,"registered":0,"claimed":false,"discovered":true,"kills":1,"src_icon_key":"legend_flame","src_color":"#d8582a"},{"id":"abyssal_octopus","name":"바다옥의 간수 · 네르갈론","rank":"legend","rankName":"레전드","region":"zl","group":"gboss","spawn":"Lv.60+","expedition":true,"icon":"octopus","essenceName":"네르갈론의 오염된 정수","lore":"크리처 — 바다옥의 간수 네르갈론. 청동 촉수로 심연의 바다옥을 지킨다.","target":1,"dropPct":40,"expedDropPct":20,"bonus":{"STR":3,"ATK":3,"AC":-2,"HP":80},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"tentacle","src_color":"#2e7d8a"},{"id":"abyssal_orca","name":"백골의 포효 · 칼로다","rank":"legend","rankName":"레전드","region":"zl","group":"gboss","spawn":"Lv.60+","expedition":true,"icon":"orca","essenceName":"칼로다의 오염된 정수","lore":"크리처 — 백골의 포효 칼로다. 백골 갑주를 두른 범고래 괴수, 포효가 바다를 갈린다.","target":1,"dropPct":40,"expedDropPct":20,"bonus":{"STR":3,"ATK":3,"AC":-2,"HP":80},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"orca_skull","src_color":"#cfd8e0"},{"id":"chitin_shelob","name":"흑갑의 포식자 · 바르셰크","rank":"legend","rankName":"레전드","region":"zl","group":"gboss","spawn":"Lv.60+","expedition":true,"icon":"spider","essenceName":"바르셰크의 오염된 정수","lore":"크리처 — 흑갑의 포식자 바르셰크. 갑각 포식자로 거미 회랑의 옛 공포를 계승했다.","target":1,"dropPct":40,"expedDropPct":20,"bonus":{"STR":3,"ATK":3,"AC":-2,"HP":80},"owned":0,"registered":0,"claimed":false,"discovered":false,"kills":0,"src_icon_key":"carapace","src_color":"#4a3a2a"}];

  function bootDemo(root) {
    var monsters = JSON.parse(JSON.stringify(DEMO_MONSTERS));
    var params = {};
    try {
      var sp = new URLSearchParams(window.location.search || '');
      sp.forEach(function (v, k) { params[k] = v; });
    } catch (e) {}
    function byId(id) { for (var i = 0; i < monsters.length; i++) if (monsters[i].id === id) return monsters[i]; return null; }
    var api = {
      getMonsters: function () { return monsters; },
      register: function (id, count) {
        var m = byId(id);
        if (!m || !(m.owned > 0) || m.registered >= m.target) return { ok: false, error: 'NO_ESSENCE' };
        var add = Math.min(count || 1, m.owned, m.target - m.registered);
        m.owned -= add; m.registered += add; m.discovered = true;
        return { ok: true, added: add, after: m.registered, target: m.target, complete: m.registered >= m.target };
      },
      claim: function (id) {
        var m = byId(id);
        if (!m || m.claimed || m.registered < m.target) return { ok: false, error: 'NOT_READY' };
        m.claimed = true;
        return { ok: true, bonus: m.bonus };
      },
      debugGrant: function (id, count) {
        var m = byId(id); if (!m) return { ok: false };
        var add = Math.max(1, Math.floor(count || 1));
        m.owned += add; m.discovered = true; if (!m.kills) m.kills = 1;
        return { ok: true, owned: m.owned };
      }
    };
    var ctrl = renderCodexSheet(root, {
      getMonsters: api.getMonsters, register: api.register, claim: api.claim, debugGrant: api.debugGrant,
      initialTab: params.tab || 'all',
      initialRegion: params.region || 'all',
      initialSelectedId: params.sel || null,
      initialSheetOpen: params.sheet === '1'
    });
    window.CodexPrototype = { controller: ctrl, api: api, monsters: monsters, regions: DEMO_REGIONS };
  }

  function boot() {
    var root = document.getElementById('cdxRoot');
    if (root && root.getAttribute('data-demo') === '1') bootDemo(root);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
