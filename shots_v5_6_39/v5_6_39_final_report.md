# 《JIU ONLINE》 3D · v5.6.39 — 최종 보고

**한 줄 요약**: 🌉 끝없는 대교 11×11(121타일) 전면 교체 + 🕸 거미굴 B1·B2 6×6 던전 통합 + `[던전]` 3번째 탭 + P0 #82379 3대 휠(물약·소문·아지트) 실기기 수리 → **gh-pages 배포 완료 (`560f39c`)**. `Tripo 0 · images 0 · 0 크레딧`.

- 라이브: https://likeljh1113.github.io/jiu-3d-test/index.html (v5.6.39 확인)
- 보드: `shots_v5_6_39/v5_6_39_board.png` (2400×2876)
- 커밋: `560f39c` (코드+에셋) + 문서 커밋

## 1. 필수 반영 항목

### ① 🌉 끝없는 대교(bridge_v1) 11×11 전면 교체
- `assets/maps/bridge_v1/`: 기존 11장(11×1) → **121장(11×11, r0_c0…r10_c10)** + `walkable_mask.png`(4224×2376) + `shade_occl_mask.png` + `mask_meta.json` + `minimap.jpg`(924×517). 합계 4.9MB.
- `MASK_SRC.bridge`: `ver '5639'`, `w 4224, h 2376` (마스크 walk 19.827% · shade>8 2.637% · invariant_overlap 0 · 화로 23기).
- `TILE_MAPS.bridge`: cols 11 / rows 11 · `MAP_DIMS.bridge`: W 27104, H 15246, SPAN 66, tiles 121 · `NAV_DS_BY_MAP.bridge = 12` · `MAP_Z_MAX/MIN bridge 40.0 / -1.50` · `MAP_V_BOUNDS.bridge 0.012–0.985`.
- `assets/jiu3d_continent_v5621.js` 맵 `bridge`: `W 27104, H 15246, cols 11, rows 11, maskW 4224, maskH 2376, navDS 12, spawn [0.03, 0.86239]`.
  - 존 5개: `br_west / br_midwest / br_plaza / br_mideast / br_east` (Lv 10~12, 풀 5종, 캠프 3·3·4·3·3 = 16캠프 · 슬롯 4·5·9·4·4 = 26).
  - 보스 `lighthouse_keeper(등대지기, mid_boss)` `(0.5, 0.565)` → 실전 스폰 Lv.15 확인.
  - 포탈 `to_island (0.0, 0.86239) → island (0.97034, 0.86239)` / `to_gateway (1.0, 0.8424) → highway (0.02583, 0.8371)`.
  - 이웃 arrive 2건: `island.to_highway.arrive = bridge (0.0, 0.86239)`, `highway.to_island.arrive = bridge (0.97034, 0.8424)` (둘 다 실이동 검증).
- `updateOcclusion()` on 조건에 `bridge` 포함(기존 유지) · 등대 X-ray 실측 shade 0.889 → occlK 0.87.
- `env_alive`: `bridge_env_v1.png` 2048×1152 (바다 수면 29,556셀 + 화로 600열) · `bridge` world `[27104,15246]` · 파티클 spray 220 + ember 120 = 340 (전투 방해 0%).

### ② 🕸 거미굴 B1(준보스) · B2(심연의 어미거미) 6×6 신규 던전
- `assets/maps/spider_b1/` · `spider_b2/`: 각 36타일(6×6) + walkable_mask 5376×3024 + shade_occl_mask + mask_meta + minimap 512×288. 2.2MB / 2.5MB.
- 신규 데이터 `assets/jiu3d_spider_dungeon_v5639.js` (`window.JIU_SPIDER`, v5639) → 런타임에 `CONT.maps`로 병합(정본 대륙 JS는 대교 외 무수정).
  - `W 14784, H 8316, SPAN 36, cols 6, rows 6, maskW 5376, maskH 3024, navDS 12, navClear 10, dungeon:true`.
  - B1: spawn `(0.13988, 0.76984)` Lv.26~30 · 몹 독거미 새끼/은거미줄 방직꾼/고치 추적자 · **준보스 고치 추적자**(제단 `0.65476, 0.45767`, 캠프 6) · 포탈→B2 `(0.89658, 0.19577) r420 → arrive (0.23214, 0.80159)`.
  - B2: spawn `(0.23214, 0.80159)` Lv.30~35 · 몹 3종 · **보스 심연의 어미거미 Lv.35**(아레나 `0.50, 0.48677`, `V5629_BOSS_LEVEL['abyssal_broodmother_boss'] = [30, 5]`, role dungeon_boss, 보스 바 표시) · 캠프 5.
  - 기존 Tripo 3D 거미 4종 그대로 사용(신규 GLB 0).
- **`[던전]` 3번째 탭**: `renderDungeonSheet` 재정의 — ① 루멘 | ② 장비·강화석 | ③ **거미굴 (B1 준보스 · B2 심연의 어미거미)** · 카드 2장 · 실제 클릭 입장 · 기존 루멘/장비 5층 카드 유지 · 실서비스 클릭 검증.
- 강제 체류: `v5633InSpiderDungeon()` 추가 → `v5632InDungeon()` / `v5632DungeonEnter` / `v5632DungeonLeave` / `v5636DungeonLabel`(거미굴은 「실시간」 유지, 타이머 없음) / `v5613NearestTownReturn` / `applyMap _isDg` / `switchMap` 토스트 전부 연결.
- `updateOcclusion()` on 조건에 spider_b1/b2 포함 · `env_alive`: 빛먼지+포자/반딧불 (`spider_b1` dust64+firefly16, `spider_b2` dust72+firefly22 · 1024×576 마스크).
- 미니맵/타일 스트림/폴백 CSS/`mapAssetState`/`MM_IMGS` 등록 완료.

### ③ 버전·검증·배포
- `ASSET_VER 5639` · 표기 `3D · v5.6.39` (title/badge/kicker/문서 타이틀/API).
- 기존 기능 회귀: 3대 휠 · 3D 아지트 · 로딩 지연 로드(eager 5) · 최소 마스크(기존 5638/5637/5633 유지) · Stuck-Recovery(0.4s/16방향) 유지 · `assets/npc_2d/` 무수정.

## 2. 🚨 P0 #82379 — «물약휠·소문 작동안함» 원인 5건 · 수리 완료

| # | 실기기 증상 | 원인 | 수리 |
|---|---|---|---|
| ① | **[소문] 버튼 완전 먹통** | 정적 HTML에 `#btnRumor`가 이미 있어 `ensureDockButton()`이 조기 return → 클릭 핸들러 미바인딩 | `bindRumorButton()`로 기존 버튼에도 바인딩(+중복 방지 플래그) |
| ② | 물약 짧은 탭에 옛 팝업 열림 | 레거시 `click→togglePotionPop()`이 같은 요소에서 먼저 등록돼 target-phase에서 v5.6.38 capture click보다 먼저 실행 | 레거시 핸들러에 `if (_btnPot.__v5638bound) return;` 가드 |
| ③ | **롱프레스로 물약 휠이 열리자마자 닫힘** | 휠이 열린 뒤 손을 떼며 생기는 합성 click이 그 좌표의 배경 `.jw-shade`(닫기)에 낙하 | `suppressNextClick` 문서 캡처 가드(다음 click 1회 삼킴·2.6s 자동 해제) + `openedAt 650ms` 닫기 가드 |
| ④ | 휠의 작은 노드(점) 탭 선택 무반응 | `setPointerCapture`가 click 타깃을 wrap으로 재타깃 → `.jw-node` closest 실패 | pointerdown에서 누른 노드 인덱스 기억 → pointerup(end)에서 선택 (소문·물약 공통) |
| ⑤ | [아지트] 2D 방+3D 오버레이 동시 오픈 | 레거시 `_btnAgit` click이 먼저 실행 | `if (_btnAgit.__v5638bound) return;` 가드 |
| ⑥ | 느린 기기/긴 탭 오분류 | pointerup `dt`를 Date.now()로 측정 | `e.timeStamp` 기준으로 계산 |

추가: 소문/물약 휠 `data-rw`/`data-pw` 클릭 판정 `closest()` 보강, 물약 롱프레스 임계 기본 260ms 유지(검증용 `v5638.setPotLongMs()`만 노출).

## 3. 검증 결과 (전부 실제 입력 기반)

| 구분 | 결과 |
|---|---|
| **코어 LOCAL (Playwright)** | **52 / 52 ALL True** — S01–06 정적 · V01–16 버전/대교 설정·마스크·타일·X-ray·스폰·보스·env · V17–20 포탈 4방향 실이동 · V21–31 던전 3탭·B1 입장·준보스·X-ray · V32–44 B1→B2·Lv.35 보스·체류·나가기·루멘 회귀·기존 맵 마스크·v5638 기능 |
| **최종 빌드 스팟체크** | **12 / 12** (휠 수리 반영 최종 index.html: 버전·대교·던전탭·B1·준보스·B2 포탈·Lv.35·체류·나가기·콘솔 0·404 0) |
| **휠 데스크톱 E2E (실제 마우스)** | **27 / 27** — 소문: 클릭 열림 30노드·드래그·마우스휠·노드클릭·게임 계속 흐름·같은맵 fight/rush 이동·다른맵 rush 자동경유·순간이동(500루멘→대교 br_west 도착)·보스 소문 직접확인 2단계·닫기(버튼/배경) / 물약: 짧은탭 즉시복용(hi)·롱프레스 휠·복용1개·AUTO·HP65%·MP60%·드래그·노드클릭·닫기 / 아지트: 3D만 열림·닫기 |
| **휠 모바일 터치 E2E** | **14 / 14** — 841×673 landscape · has_touch · CDP 실제 touch (탭·스와이프·롱프레스): 소문 탭 열림·스와이프 회전·노드 탭·그냥 이동 실제 주행 / 물약 탭 즉시복용·롱프레스 휠 유지·1개복용·65%·스와이프·노드 탭·닫기 / 아지트 3D만 |
| **LIVE (실서비스 gh-pages)** | **28 / 28** — A 14/14 (휠 실클릭 + 대교 로드·X-ray·보스) · B 14/14 (거미굴 탭·B1 클릭 입장·준보스·B1→B2 포탈·Lv.35 보스·체류·나가기·루멘 회귀) |
| 콘솔 오류 / HTTP 404 | **0 / 0** (로컬·최종·라이브 전부) |

리포트: `verify_v5639_report.json`(52/52) · `final_check_v5639.json`(12/12) · `verify_v5639_wheels.json`(27/27) · `verify_v5639_wheels_touch.json`(14/14) · `live_v5639_a_report.json` + `live_v5639_b_report.json`(28/28).

## 4. 참고·메모
- 테스트 환경(헤드리스 swiftshader)에서 긴 세션 중 드물게 렌더러 크래시가 나서 검증을 A/A2/B1/B2/C + 휠 2종 + 라이브 A/B로 분할 실행·재시도했다. 크래시는 코드 오류가 아닌 환경 이슈(콘솔 0·404 0 유지).
- [던전] `거미굴`은 이용 시간 제한 없음(상시) — 미니맵 라벨 「실시간」 유지.
- 대교 boss 존 id `br_lighthouse`는 갈림길 옵션 호환을 위해 그대로 두고 좌표·존 풀만 새 11×11 기준으로 갱신.
