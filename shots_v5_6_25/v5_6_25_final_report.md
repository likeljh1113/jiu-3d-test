# 《JIU ONLINE》 3D · v5.6.25 — 빈 15평 아지트 · [전투력순] 만석 교체 · 전 6맵 갈림길 서사 · 잡으면서/달려가기 이동 AI · 몬스터 리시 · Z축 ×1.28 · 목록 정렬/등급 필터

- 기준: 라이브 `v5.6.24` (`gh-pages 2f112ba · 235.7MB · 37/37 PASS · LIVEPASS True 12/12`) 위에 통합 패치
- 결과: **로컬 Playwright 63/63 PASS · errors 0 · 404 0 · 0 크레딧** (`Tripo 0 · images 0 · videos 0 · audio_gen 0`)
- 보드: `shots_v5_6_25/v5_6_25_board.png` (1900×3718) · 검증 원본: `shots_v5_6_25/v5625_verify_report.json` · 캡처: `shots_v5_6_25/raw/`
- 패치: `shots_v5_6_25/patch_5625.py` (본체) + `shots_v5_6_25/patch_5625b.py` (리시 #69502·#69514) · 백업 `shots_v5_6_25/backup/`

## 1) 빈 15평 오두막 여관방 + 진짜 내 동료 2D 전신 누끼 동적 배치
- 배경 교체: `assets/hideout/hideout_15p_empty.webp` (147,804B · 1344×756 · 사람 0명, sha1 `df1e90dd…`) — 낯선 NPC 6명이 구워진 기존 배경 폐기.
- 인원 공식: **출격 파티 최대 2명(리더 1 + 파티원 1, PARTY_MAX=1) + 아지트 대기 최대 4명 = 최대 6명**. 나머지 보유 동료는 `[상세 목록]`.
  - 아지트 모듈 `rosterOf(save)` = leader(karina) → party(최대 1) → residentsOf 중 최대 4명. 무대 누끼 · 하단 도크 카드 · 상단 배지가 모두 같은 명단.
  - 상단 배지 `상주 N명` + `출격 P · 대기 S` (실측: `상주 6명 출격 2 · 대기 4`, 보유 12명 중 6명 무대 밖 → restOwned 6).
- 동적 누끼: `assets/fullbody_2d/fb_<key>_cutout.webp` (864×1152) 를 `#agitActors` 레이어에 6개 자연 좌표로 배치, 이름 · `Lv.N · 리더/출격/대기` 태그.
  - 좌표(object-fit:cover 50% 52% 박스와 1:1): ① 침대 앞 30.5% / 59.0% ② 식탁 왼쪽 36.8 / 68.2 ③ 벽난로 곁 51.5 / 52.5 ④ 식탁 오른쪽 60.2 / 63.8 ⑤ 러그·오른쪽 침대 앞 64.8 / 53.2 ⑥ 아치문 앞 71.5 / 72.5.
  - 빈자리는 비움: 파티원 0명이면 5명만 서고 1자리 빔 (실측 actorCount 5 · empty 1). 2등급 이상(체력단련장) 레이아웃에선 누끼 레이어 숨김.
- 실측: H01~H07 · L06 — 누끼 naturalWidth 864 로드 · 6명 distinct 키 · 태그 Lv/역할 · 도크 6장 일치.

## 2) [전투력순] · [등급순] 만석 시 즉시 자동 교체 (#69198)
- `v5616AutoFillParty(by)` 재작성: 풀 = 보유 non-karina 중 전몰·부상·원정·휴식·결투휴식 제외(현 파티 포함).
  - 빈 자리 → 기존처럼 최상위로 채움 (`replaced:false`).
  - **만석(2/2) → 리더(karina) 고정, 나머지 자리를 `v5616SortPool` 최상위로 즉시 교체** (`replaced:true`, `prevNames → names`).
  - 이미 최적이면 `{ok:false, reason:'optimal'}` → 토스트 `이미 최고 전투력 편성입니다` / `이미 최고 등급 편성입니다`.
- UI: [편성] 상단 `원탭 자동 편성` 2버튼 · 아지트 하단 슬림 편성 바 2버튼 모두 같은 경로. 만석 안내 문구를 “만석이어도 [전투력순]·[등급순] = 리더 고정 · 최고 동료로 즉시 교체”로 교체.
- 실측(P01~P05): 도겸(Lv.2 일반) → 검성(Lv.10 히든 · 전투력 1059) 교체 ✓ (`전투력순 교체 — 도겸 → 검성 (편성 2/2)`) · 재탭 `이미 최고 전투력 편성입니다` ✓ · 등급순 나르(일반) → 검성(히든) ✓ · 재탭 `이미 최고 등급 편성입니다` ✓ · 아지트 편성 바 경로 ✓ (리더·파티원 2/2 유지).

## 3) `10초 리더 판단` 반복 블러 모달 억제 (#69250 · #69255)
- ① `seenZones` 를 `localStorage` 키 `jiu3d_v5613_seen_zones_v1` 에 영구 저장 (`v5613SeenZonesLoad/Has/Add/List`). 새로고침 뒤에도 같은 구역 재등장 0 (`evaluate → none` 실측), `v5613.zonesSeen` 도 영구 목록 반환.
- ② 시트/아지트/가방/지휘 열림 중(`v5625UiBlocking`) 구역 진입 판정은 **보류(pendingZone) — 기록도 배너도 보류**, 닫히면 `v5625OnUiClosed()` 가 재개. `v5613LdTick` 의 대기 허락 자동 모달도 열림 중 차단.
- ③ 일반 구역 소문은 블러 모달 대신 **비차단 토스트 1줄** (`V5625.lastRumorToast`). `isBoss` 소문만 기존 모달 유지.
- 실측(X01~X06, X14~X16): 배너 paused true/visible false → 닫으면 재개(타이머 연장) · 아지트 열림 중 pendingZone true · seen 미기록 · evaluate defer → 닫고 0.9초 뒤 배너 재개 ✓ · 일반 소문 5구역 중 4건 토스트 · 블러 모달 0 ✓.

## 4) 전 6맵 스토리·소문 갈림길 서사 팩 통합 (0 크레딧)
- `assets/jiu3d_island_crossroads_v1.js` (41,902B · `window.Jiu3dIslandCrossroads` · ① 태초의 섬 7단계 14구역) · `assets/jiu3d_continent_crossroads_v1.js` (94,610B · `window.Jiu3dContinentCrossroads` · 나머지 5맵 19단계 39구역) — `index.html` 에서 `?v=5625` 로드.
- 호출 시 `map: state.map` 동봉 (island ↔ gateway `ruins` 중복 해소). 맵 별칭: highway→`gateway`, silver_citadel→`silver`, cherry_path→`cherry`, fairy_forest→`fairy`, bridge→`bridge`. 관문길 `gw_ruins` → 모듈 `ruins` 매핑 (`v5625ZoneGameId`).
- **비차단 배너 `#xrBanner`**: 상단 중앙, 폭 ≤700px, 화면 점유 22.6%/22.3% 실측, 오버레이·블러 없음. 냄새·소리·시야 3큐 · 소문 · 질문 · 선택지 2~3 · 10초 카운트다운 · `Lv|레벨|해금|오픈|권장` **0건**(섬·대교 실측). 시트 열림 중 숨김+타이머 정지(보류).
- **10초 미선택 → `autoPickByPersonality`**: 수호자(세이렌 수호자·세이렌) → `opt_stay_pier` · 대담(대담함) → `opt_west_coast` + `travelMode rush`. **보스 옵션 자동 선택 0건** (xr04 에서 `opt_sanctuary` 선택 실측).
- **보스 직접 확인 모달 `#xrBoss`**: 보스 옵션엔 `보스 · 직접 확인` 표기 → 클릭 시 `들어간다 / 물러난다` 모달(bossName 보충: “고블린 대족장”). `물러난다` → 배너 유지, `들어간다` → 이동 모드 단계(bossOk true). `bossConfirmed:true` 로만 resolve.
- 실측(X01~X16, D01~D05): 섬 xr01 `부두 갈림길 — 서쪽 바닷길` · 대교 `cr01_bridge_west` (`대교 서단 — 바다 위 첫 상판`) · 대교 그냥 달려가기 → `br_midwest` 도착 ✓ · `Lv.` 메타 0건.

## 5) [잡으면서 가기] vs [그냥 달려가기] 실제 월드 이동 AI (#69375 · #69389)
- 목적지 선택 → `travelMode: 'fight' | 'rush'` 2버튼(인라인 SVG 검·질주 아이콘, 성향 기본 강조) → `resolveChoice` → `v5625TravelToZone()`.
- `state.v5625Travel` 을 `updateLeaderBattle` 첫머리 훅(`v5625TravelStep`)이 소비, `navMoveTo`(A* 경로, 관문길·대륙 포함)로 실제 주행.
  - **fight**: 인식 반경 5.2 내 적 발견 → 일시 정지·교전·처치(`triggerAllyAttack`) → 처치 후 목표 구역으로 이동 재개 → 도착 시 자동 사냥. (안전구역에선 교전 안 함)
  - **rush**: `target=null` · 공격 모션 중지 · 적/어그로 무시 · 피격에도 안 멈춤 · 속도 ×1.42 질주 → 도착 직후 자동 사냥 재개. 동료도 `updateCompanionBattle` rush 분기로 교전 없이 리더 추종(×1.25).
  - 조작(이동 키·조이스틱) · 맵 변경 · 쓰러짐 시 자동 취소. 목표까지 못 가면 게임시간 제한으로 자동 사냥 복귀.
- 상단 이동 HUD `#xrTravelHud`: `잡으면서 가기 · <구역> 21.4 남음 · 교전 중` / `달려가기 · <구역> 31.2 남음`.
- **실측 (관문길 ruins→guard_post 약 32wu 구간, 20.85wu 주행)**
  - fight: fights 1 · kills 2 · 교전 정지 4.00초(게임) · 주행 10.3초(게임) → `arrived` ok · 도착 후 자동 사냥 재개(target 슬라임 · attackT 0.1) ✓
  - rush: fights 0 · 정지 0.00초 · kills 0 · 최고 3.13wu/s · travelled 17.3wu · 주행 4.8초(게임) → `arrived` ok · 도착 후 자동 사냥 재개 ✓ · 표본 전 구간 target null · attackT −1 (경로에 적 3마리 배치에도 반응 0)
  - 대교(직선 주행) `cr01_bridge_west → br_midwest` 그냥 달려가기 도착 ✓ (D04)

## 6) 몬스터 스폰 자리 어그로 해제·복귀 리시 (#69502 · #69514) — `updateEnemyBattle`
- 리시 반경 `leashR = (e.contBoss || E.isBoss || E.boss) ? 12.0 : (E.elite ? 10.0 : 8.0)`.
- `homeDist > leashR` 또는 `e._returning` → `e.target = null; e.provoked = false; e._returning = true;` → `homeX, homeZ` 로 chase 속도 A* 복귀 → `homeDist < 0.8` 도착 시 `_returning = false`.
- 실측(K01~K03): 독 고블린 선공 어그로(target 세이렌) → 9.2wu 유인 시 homeDist 8.76 > 8.0 · `returning true` · `target null` → homeDist 0.71 도착 · `returning false` (단조 감소 ✓) · 반경 일반 8 / 정예(코볼트 두목) 10 / 보스(고블린 대족장) 12 ✓.

## 7) 45° 직교 Z축 체감 속도 보정 `ISO_Z_SPD_MUL = 1.28` (#69427)
- 리더 수동 이동(키·조이스틱)의 정규화 `dirZ` 와 `navMoveTo` 의 아군(리더·파트너·소환수) `uz` 에만 ×1.28. 적 이동·충돌·경계 검사는 그대로.
- **실측**: 수평(D) 2.202 wu/게임초 · 수직(S) 2.819 wu/게임초 → **Z/X = 1.28 ✓**. 화면 환산(px/월드: X 139.96 · Z 33.62 → px/게임초 X 308.2 · Z 94.8).
  - ※ 게임 배경 매핑상 월드 Z 1단위가 화면에서 X 1단위의 0.24×로 그려져(가로 세로 비 4.16:1), ×1.28 보정 후에도 화면 픽셀 기준 수직 스크롤은 수평의 ~0.31×. 지시된 상수(1.28)는 그대로 적용했으며, 화면상 완전 동등을 원하면 Z 배율을 더 올려야 함(약 ×4 수준) — 판단 필요.

## 8) 전 캐릭터 목록 정렬 5종 + 등급 필터 칩 (#69478 · #69490)
- 공통 바 `v5625ListBarHtml`: 등급 필터 7칩(전체 · 히든 · 전설 · 영웅 · 희귀 · 매직 · 일반, 개수 표시) + 정렬 5칩(등급순 · 전투력순 · 최신 획득순 · 레벨순 · 이름순).
- 적용 4곳: `[동료]`(roster, 기존 상태 필터 유지) · `[편성 → 동료 고르기]`(pick) · `[원정 선택]`(exped) · `[아지트 대원]`(agit — 실측 스냅샷에 등급/레벨/전투력 보강).
- 실측(L01~L14): 최신 획득순 = 보유 역순 ✓ · 전투력순 내림차순 ✓ · 레벨순 ✓ · 이름순 ✓ · 영웅 필터 = 영웅 3명 ✓ · 히든 = 검성+세이렌 ✓ · pick/exped/agit 동일 동작 ✓.

## 검증 요약
| 페이즈 | 내용 | 결과 |
|---|---|---|
| A | 부팅·버전·아지트 누끼 6인·[전투력순]/[등급순] 만석 교체·목록 정렬/등급 필터 | 29/29 PASS |
| B | seenZones 영구·시트/아지트 열림 중 차단(보류)·10초 자동 성격 선택·보스 직접 확인 모달·일반 소문 토스트 | 18/18 PASS |
| C | [잡으면서 가기] vs [그냥 달려가기] 실제 이동 AI (실측 궤적·도착 후 자동 사냥) | 5/5 PASS |
| D | 전 6맵 갈림길(대교·관문길 ruins→gw_ruins)·Z축 ×1.28 픽셀 실측 | 7/7 PASS |
| E | 몬스터 스폰 자리 리시(어그로 해제·복귀·반경 8/10/12) | 4/4 PASS |
| 합계 | | **63/63 PASS · errors 0 · 404 0** |

## 배포 · 라이브 검증
- `gh-pages` 슬림 (commit `295d66f`, 771 files · 232MB): `index.html` · `assets/` · `names_800.json` · `.nojekyll` · `shots_v5_6_25/` — `shots_v5_6_24` 제거, `_work`·`_syntax.html`·`_mods_test.html` 미포함. `index.html` sha1 `759be1d50ceffe7eda5c8df3dbd1f1bd2495b716` (로컬 = gh-pages, 2,214,391B).
- 라이브: `https://likeljh1113.github.io/jiu-3d-test/` — **LIVEPASS True 11/11** (`shots_v5_6_25/live_v5625_report.json` · 캡처 `live_v5625_hideout.png` · `live_v5625_banner.png`)
  - L01 index sha 일치 · L02 자산 12종 200 · L03 변경 자산 4종 sha 일치 · L04 슬림(이전 shots 제거 · `_work` 비공개) · L05 라이브 부팅 v5.6.25 · L06 빈 15평 배경 + 내 동료 누끼 4명(리더/출격/대기) · L07 갈림길 비차단 배너(경고어 0 · overlay 0.226) + 이동 모드 2버튼 · L08 그냥 달려가기 실제 주행 → `west_coast` 도착 · L09/L10 리시(어그로 → 9.2wu 유인 → 해제 · home 복귀) · L11 오류 0 · 404 0.
- `origin/main` 은 HTTP 413 로 푸시 불가 → 로컬 `main` 커밋만, 배포는 `gh-pages` 브랜치 (`0fbaa54` 로컬 main / `295d66f` gh-pages).
- 0 크레딧 (Tripo 0 · images 0 · videos 0 · audio_gen 0).
- 하네스 메모: 헤드리스 SwiftShader 에서 렌더러가 가끔 `Target crashed`(≈ /tmp 128MB tmpfs + 장시간 세션) → 검증은 페이즈별 프레시 브라우저, 라이브는 단계별 프레시 브라우저 + 재시도로 구성.
