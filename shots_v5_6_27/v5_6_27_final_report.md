# 《JIU ONLINE》 3D · v5.6.27 최종 보고

- 버전: `v5.6.27` (title · `.hud-badge` · `.sheet-kicker` · 동적 문서 타이틀 · `A.v5627.info().version`)
- 배포: `gh-pages` 슬림(`index.html · assets · names_800.json · .nojekyll · shots_v5_6_27/`, 이전 `shots_v5_6_26` 제거) · `main` 로컬 커밋만(origin/main 푸시 안 함)
- 라이브: https://likeljh1113.github.io/jiu-3d-test/
- **0 크레딧** (images 0 · Tripo 0 · videos 0 — 전 항목 로컬 결정적)
- **로컬 검증 82/82 PASS · 오류 0 · 404 0** / **라이브 LIVEPASS True 16/16 · index sha1 일치**

---

## 1. 통합 항목 (브리프 1~7 + steering #71486 · #71504) — 전부 완료

### ① 하단 도크 5종 풀컬러 엠블럼 (#71104 · #71261 · #71283)
- 자산: `work/aden-idle-rpg/art_20261231_dock_3_icons/icons/dock_{potion_red,hideout_inn,auto_leader,auto_off,auto_free}.webp` → `assets/icons/` (256×256 원형 알파, 바이트 200 확인).
- **`AUTO` 3단 슬라이드 내부 한글 라벨 0%**: `v5626AutoSwitchHtml` 이 `<b>` 라벨을 더 이상 렌더하지 않음 → 각 `.as-seg` 안에는 `<img class="as-emblem">` 만. `innerText` = `''` (3/3) · `aria-label`(리더 점사/자동 OFF/각자 도생)로 접근성 유지.
- **AUTO 엠블럼/노브 = 물약·아지트 ×1.30**: 슬라이드 214×74, 세그 70px, 활성 엠블럼 66px × `scale(1.06)` = **70px**, 물약·아지트 54px → **70/54 = 1.296** (실측 `ratio 1.296`). `max-height:480` 에서 44 / 60×56(엠블럼 53px·×1.06).
- **0.8초 전환 토스트**: `#autoToast` (위쪽 중앙, top 12px) — 모드가 **실제로 바뀔 때만** `리더 점사`(금) / `자동 OFF`(회) / `각자 도생`(청록) 표시 후 800ms 뒤 소멸. 같은 모드 재탭 시 미발동(실측 at 값 동일). 도크 하단의 장문 2.5초 토스트(`AUTO 리더 점사` 등)는 제거 → 전환 피드백은 위쪽 토스트 하나.
- **HUD 6px 여백**: `#btnBgm` 이 id 우선순위로 44px 를 덮어 `#hudChip` 높이가 54px 였던 원인을 수정(22px 통일, `max-height:480` 19px) → chip 30px. `v5627SyncHudGap()` 이 `#miniStatus.style.top = round(chip.bottom) + 6` (부팅·리사이즈). 실측 **1280×720 gap 6px** · **780×360 gap 6px**.

### ② 전 6맵 실시간 환경 생동감 (`env_alive_20261231`)
- `assets/env_alive_module_v1.js` (44.6KB) + `assets/env_alive/*_env_v1.png` 7장 + `manifest.json` 복사, `<script src="assets/env_alive_module_v1.js?v=5627">`, rAF `updateIslandAlive` 옆 1줄 `JIU_ENV_ALIVE.frame(t, state.island && state.island.bg, state.map, state.playing && state.view === 'battle')`.
- 캔버스: `#envAlive` z1 (가산광) · `#envFx` z2 (입자), pointer-events none — 캐릭터 `#stage` z2 **아래**에서 빛만 더해짐(상판 위 가산광 0% — 모듈 검증 리포트 `all_ok`).
- 실측 6맵 전부 `ready` · `src mask` · 프레임 진행 · `frame()` 0.1~0.4ms:
  - island(parts 84 · pool water 15,633/fire 1,016/area 3,816) · bridge(300) · highway(1,620) · silver_citadel(1,300) · cherry_path(150) · fairy_forest(160).

### ③ 정식 스킬 아이콘 3배치 17종
- 복사: `elin_shadow_exec` 4(`elin_bow_skill_1`=정밀 사격 · `elin_bow_skill_2`=화살 비 · `seiren_shadow_execution`=그림자 처형 · `bonus_elin_moonlight_arrow`=달빛 화살) + `hidden_finish_7` 8 + `common_5` 5 (17종 256×256 · 200 확인; `bonus_necro_grave_bind`는 복사만).
- `HERO_ICON_VER = '5627'` · `HERO_ICONS` 17키 추가 · `seiren_clone` = `seiren_shadow_execution.webp` 교체 · `KS_ICON_IMG`(KS 4종) · `MS_SKILL_ICON_IMG`(일반 5종 8키 + 엘린) · `skillIconHtml` 이미지 분기.
- 2×2 슬롯 실연결:
  - **검성**: 성광 베기(`blade_holy_slash`, 구 「섬광 검기」 id `ss_flash_blade` 유지) · 불멸의 서약 · 심판의 낙하(`blade_judgment_drop`) · 운명 절단(`blade_fate_cleave`) — 잠금 2칸이 KS 스킬북 `judgment_drop`/`fate_cut` 로 개방.
  - **카리나**: 영혼 수확 + 망자의 손아귀 · 망령 폭발 · 혼백의 군주(미습득 잠금) — **영혼 소환은 패시브 줄(`data-p="summon"`, 기존 아이콘)로 이동**.
  - **엘린**: 정밀 사격 · 화살 비 · 달빛 화살 + 공용 잠금 1칸.
  - **일반 공용**: 강타(normal01_m·normal02_f) · 그림자 비수(assassin_common_f) · 관통 화살(magic03_m·magic04_f) · 화염구(magic05_m_mage·magic06_f_mage) · 관통 찌르기(lancer_common_m) → 메인 스킬 아이콘 WebP.
  - 기사·검사 공용 KS 4종 = WebP 4종(SVG 0): 강철 소용돌이 · 성광 베기 · 심판의 낙하 · 운명 절단.

### ④ ① 태초의 섬 폭포 여울 `walk=0` 교정
- `build_waterfall_fix.py` 를 **현재 라이브 마스크(sha16 `7c4c7a9a`/`4fab16ec`)를 base 로 재실행** → `masks/walkable_mask.png`(sha16 `79307e1e`) · `masks/shade_occl_mask.png`(`3eb18d5b`) · `waterfall_fix_report.json` verdict **ALL OK (8/8)** · `waterfall_fix_compare_board.png` 재생성.
- `assets/maps/island_v2/` 반영 · `MASK_SRC.island.ver = '5627'` (캐시 버스팅).
- **닫힘 13,120px** (tile r5_c1 3,718 · r6_c1 9,277 · r4_c2 91 · r7_c1 27 · r4_c1 5 · r7_c2 2) · **불변식 `walk=0 ∩ shade>8 == 0 px`** · walk255 7,345,036 → 7,331,916.

### ⑤ 저주받은 기사(`cursed_knight`) 오른손 대검 GLB (0 크레딧)
- `JOB_WEAPON.cursed_knight = 'sword'` 1줄 추가 → 기존 `assets/weapons/greatsword_opt.glb` (482,604 B) 가 `RightHand` 소켓에 부착.
- 실측(필드·갤러리): `enemyWeapons()` → `[{'asset':'greatsword','bone':'RightHand','ready':True,'filled':True,'kids':1}]` · 갤러리 `sockets 1`. 필드/클로즈업 캡처 `raw/v5627_30/31_*.png`.

### ⑥ 성향 밸런스 상향 9종 (영웅 너프 0% · 초월자·여신의 사도 유지)
| 성향 | v5.6.27 mods | 실스탯 (v5.6.26 → v5.6.27, CP) |
|---|---|---|
| guardian 수호자 | DEF+2 · HP+20 · ATK+2 · DR+1 | 644 → 727 |
| sageking 성군 | HP+12 · DEF+1 · ATK+2 · 공속+2%(delayMul 0.98) | 641 → 686 |
| destroyer 파멸자 | ATK+3 · 치명+3% · DEF-1 | 627 → 674 |
| traitor 배신자 | ATK+2 · 치명+2.5% · 공속+2%(0.98) · DEF-1 | 583 → 631 |
| sage 현자 | 스킬+5% · EXP+5% · 치명+3% | 577 → 593 |
| devout 광신 | DEF+2 · HP+20 · EXP+3% | 597 → 647 |
| immortal 불멸자 | HP+25 · DEF+2 · DR+1 (+ 전투당 1회 HP1+3초 무적) | 607 → 653 |
| awakened 각성자 | ATK+3 · 치명+4% · 공속+5% (기존 각성 유지) | 675 → 714 |
| fatelord 운명의 주인 | ATK+2 · HP+12 · 치명+4% · 루멘+7.5% · 치명타 피해+25% | 628 → 686 |
| transcendent 초월자 / goddessenvoy 여신의 사도 | **변경 0** (실스탯 baseline 동일) | 767 / 665 유지 |

### ⑦ `불멸자` × `검성 불멸의 서약` 발동 순서 보장 (#71147)
- `damageAlly` 치명상 블록을 **① 불멸자 성향 패시브 → ② KS.interceptLethal(불멸의 서약)** 순으로 교체 + `state.lethalOrder` 로그.
- 회귀 검증 `A.v5627.testImmortalOath()` (검성 리더 + 불멸자, 실제 `damageAlly(999999)` 3연타):
  1. 첫 치명상 → `hp 1 · invulnT 3 · immortalUsed true · sealed false · order ['immortal'] · vowTriggers 0`
  2. 3초 무적 중 두 번째 치명상 → 피해 0 흡수(`absorbed true · sealed false · order ['immortal'] · vowTriggers 0`)
  3. 무적 해제 후 세 번째 치명상 → `sealed true · order ['immortal','oath'] · last 'oath' · vowTriggers 1 · sealedRemainMs 2993`
  - `ok: true`, 테스트 후 원복(검성·성향·HP 84/84). 기존 `A.passiveTest('immortal')` 단독 회귀도 PASS (hpAfter 1 · invulnT 3 · ignoredWhileShield · resetAfterCalm).

### ⑧ steering #71486 · #71504 — `#xrBanner` 컴팩트 미니 카드
- **너비 `min(460px, calc(100vw - 24px))`** · 옵션 단계 rect **460×126** · overlay 0.063 (v5.6.26 700px·0.17~0.24) · 좌상단 수호자 카드(8~248)·미니맵과 겹침 0 (배너 x410~870).
- **기본 3요소만**: ① 헤더 = 리더 이름(검성) · 짧은 제목(`부두 갈림길` — 원 제목의 ` — ` 앞부분) · 타이머 칩 25s · `자세히` ② 한 줄 대사(`pr.question`) ③ 목적지 가로 2칸 = **장소명 큰 글씨**(`서부 해안가` / `부두 초원`) + 특징 1줄(`젖은 모래 · 발길 드문 해안` 등).
  - 모듈 프롬프트에 `zoneName` 이 없어 **호스트가 `ev.crossroad.options` 에서 zoneName 만 발췌**(`V5625.view.zoneNames`)해 표시 — 모듈 파일 무수정. 원래의 `label`(행동 문구)은 버튼 `title` 로 보존.
- **[자세히]** → `.xr-detail` (`hidden` 상태로 DOM 상주: `.xr-kick` · `.xr-open` · `.xr-cues` 3칸 · `.xr-rumor` · `.xr-note`) 펼침, 라벨 `접기`. 기본 화면 텍스트 144자 → 펼침 596자 (스토리 데이터 손실 0%).
- **제한시간 10초 → 25초**: `v5625OpenBanner` `autoMs = Math.max(25000, pr.autoPickMs || 25000)` (실측 autoMs 25000 · 잔여 24.5s). 초기 칩 25.0s.
- **[자세히] 펼친 동안 타이머 일시정지**: `v5625Tick` 이 `detailOpen` 이면 `pausedAt` 고정 후 반환 → 1.2초 대기 후에도 타이머 칩 `22.6` 고정. `접기` → 경과만큼 `deadline` 연장(잔여 ~22.5s 복원), 자동 선택·수동 선택 정상.
- 목적지 클릭 → **이동 모드 2개**(`잡으면서 가기` · `그냥 달려가기`, 성향 기본 태그, 아이콘+이름만 컴팩트 460×101) → 클릭 시 `master · opt_stay_pier · fight` 결과 반영 · 배너 닫힘.

---

## 2. 검증 요약

### 로컬 (Playwright · 1280×720 · `shots_v5_6_27/verify_v5627.py`) — **82/82 PASS**
- A UI/도크/HUD/토스트 19 · B 성향 5 · C 불멸자→서약 7 · D 아이콘 13 · E 환경 생동감 9 · F 저주받은 기사 6 · G 폭포 여울 7 · H xrBanner 16
- 전 단계 콘솔·페이지 오류 0 · HTTP 4xx/5xx 0
- 리포트: `shots_v5_6_27/v5627_verify_report.json`

### 라이브 (`shots_v5_6_27/live_v5627.py`) — **LIVEPASS True 16/16**
- L01 index sha1 일치(`d7fdcdf748967c227e20de0becfd1cc190bb11be`, 2,324,009 B, 46.9s 대기) · L02 자산 40종 200 · L03 변경 자산 sha 일치(16종) · L04 슬림(이전 shots 제거·_work/backup 비공개) · L05~L16 부팅·도크 5종·토스트·아이콘·env·성향·불멸자→서약·xrBanner 460/25초/[자세히] 정지·오류 0·404 0
- 리포트: `shots_v5_6_27/live_v5627_report.json` · 캡처 `live_v5627.png` · `live_v5627_banner.png`

### 보드 (눈검수 완료)
- `shots_v5_6_27/v5_6_27_board.png` (1900×3312) — ① 도크 BEFORE/AFTER 3상태 + 토스트 확대 + 수치 ② 6맵 환경 캡처 ③ 17종 아이콘 스트립 + 미니 상태창 3종(검성/세이렌/카리나) ④ 저주받은 기사 필드/갤러리 ⑤ 폭포 여울 BEFORE→AFTER ⑥ 성향 표 ⑦ 불멸자→서약 3단계 ⑧ xrBanner BEFORE/AFTER(컴팩트·자세히·이동모드)

---

## 3. 산출물 · 커밋

- `shots_v5_6_27/v5_6_27_board.png` · `v5627_verify_report.json` · `live_v5627_report.json` · `v5_6_27_final_report.md`
- `shots_v5_6_27/raw/*.png` (26장 1280×720 + 미니 상태창 크롭 3) · `live_v5627.png` · `live_v5627_banner.png`
- 스크립트: `verify_v5627.py` · `live_v5627.py` · `make_board_v5627.py` · `patch_5627_{a,b,c,d}.py`
- 백업(로컬 전용, 미배포): `shots_v5_6_27/backup/` (v5.6.26 index·섬 마스크 2장) · `_work/` (하네스·프로브·trait 베이스라인)
- `main` (로컬): `6cc8dcd` v5.6.27 통합 (origin/main 푸시 없음)
- `gh-pages`: `b42fb26` 슬림 배포 → 라이브 산출물·최종 보고 갱신 커밋(아래 `git log gh-pages`)
- 폭포 교정 산출물 재생성: `work/aden-idle-rpg/map_01_waterfall_walk_fix_20261231/{masks,waterfall_fix_report.json,waterfall_fix_compare_board.png}`

## 4. 정직한 메모 (판단·차이)
- 비활성 AUTO 엠블럼은 "풀컬러"를 유지하되 `opacity .66 · saturate .78 · brightness .9` 로 살짝 죽여 활성 엠블럼(링+글로우+1.06배)을 강조 — 순수 100% 컬러로 두면 3개가 동시에 밝아 활성 상태 구분이 안 됨.
- `SKILL_NAME.elin` 을 `달빛 화살` → `정밀 사격` 으로 (슬롯 ① 아이콘이 정밀 사격이므로). `달빛 화살` 은 2×2 3칸 잠금 슬롯 이름으로 유지. 검성 주 스킬명 `섬광 검기` → `성광 베기` (KS `sacred_slash` 계승).
- 카리나 2×2 잠금 3칸(망자의 손아귀·망령 폭발·혼백의 군주)은 표시 전용 미습득 슬롯 — 학습 시스템은 기존과 같이 열려 있지 않음(v5.6.26 의 잠금 슬롯 2칸과 동일한 성격). 엘린 2·3칸도 동일.
- 폭포 교정 수치: README 의 원래 기록 13,030px 은 다른 base 기준 — **현재 라이브 base 기준 재실행 결과 13,120px** (불변식 0px 유지).
- 780px 이하 좁은 화면: 배너는 지정대로 `min(460px, calc(100vw - 24px))` 중앙 정렬 — 1280×720 에서 상태창·미니맵·캐릭터 겹침 0, 좁은 화면에서는 중앙 카드가 좌상단 카드와 일부 겹칠 수 있음(기존 700px 대비 점유 절반 이하).
- `#xrBanner` 의 `.xr-kick`(단계 표기)는 기본 카드에서 빠지고 `[자세히]` 안으로 — `banner().kicker` 값은 그대로 읽힌다.
