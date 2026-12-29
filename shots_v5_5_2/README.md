# v5.5.2 검증 산출물 — ①·② v3 마스크 교체 + ⚔ 결투장 1호 인게임 실장 + 미니 상태창 프레임리스(#55083)

- **0 크레딧** (Tripo 0 · images 0 · 결정적 빌드/검증)
- 대상: `work/jiu-3d-test-ghpages/` · 라이브: https://likeljh1113.github.io/jiu-3d-test/

## 결과 요약
| 검증 | 결과 |
|---|---|
| **모바일 432×900** (`verify_v552.py`, 3세션 재접속) | **55/55 PASS** · error 0(window/loop/page) · emoji 0 |
| **와이드 1280×720** (`V552_MODE=wide verify_v552.py`) | **33/33 PASS** · error 0 · emoji 0 |
| **라이브** (`live_v552.py`) | **LIVEPASS True** · HTTP 200 · 배지 `3D · v5.5.2` · 마스크 자산 200 · error 0 · emoji 0 |
| 검수 보드 | `v5_5_2_board.png` (모바일 14판 + 와이드 4판) |

## 바뀐 것
1. **① 태초의 섬 v3 마스크** — `assets/island_v3_4x4/{walkable_mask,shade_occl_mask}.png`
   - 출처: `work/aden-idle-rpg/collision_masks_island_v3_4x4_v3/` (9856×5544) → 엔진 규격 2464×1386
   - walkable = 4×4 블록 min-pool(얇은 밑동/난간 접지선 26~40px full 보존), shade = 면적평균 후 walkable==0 지점 0 강제
   - 황금 1줄: 브라우저 로드 마스크 전수 스캔 `walk==0 ∩ shade>0 = 0 px` · `walk==0 ∩ shade>0.7 = 0 px`
   - 대교 앞 난간/등불·세계수 광장 돌난간·고대 유적 석벽 = X-ray + 통행 255 / 접지선만 0 → in-game X-ray k 0.97~1.0 실사격
   - v5.3 다리·부두 클램프 폐기 (v3 원본이 교정 완료). meta: `assets/island_v3_4x4/mask_v3_meta.json` (`v552_downscale` 기록)
2. **② 잿빛 지하묘지 v3 마스크** — `assets/catacomb_v2_3x3/{walkable_mask,shade_occl_mask}.png`
   - 출처: `work/aden-idle-rpg/collision_masks_catacomb_v3_pertile/engine_2464/` 그대로 투입(2464×1386 · v2와 동일 좌표계)
   - X-ray≥0.75 샘플 중 96.3% 통행(밑동 접지선만 차단) · ②-1 예배당 스폰 / ②-2 / ②-3 / 포탈 패드(0.5030,0.1614) 통행 255 · BFS 100%
3. **⚔ 결투장 1호** (결투 전용 채널 · 0 크레딧)
   - 자산: `assets/duel_arena_01/{walkable_mask,shade_occl_mask}.png` (1344×756) + `duel_arena_01_meta.json` · 배경 = `assets/boss_room_01_talking_island.webp`
   - 스폰 A/B = meta `spawns_1v1` px 1:1: A(501.9,396.5)→동(+x, yaw +90°) / B(841.7,396.5)→서(-x, yaw −90°) · u 0.3734 / 0.6263 · v 0.5245
   - 전용 채널: `updateBattle` 조기 반환 · 스포너 0 슬롯 · 적 0 · 보스바 0 · daily auto-hunt 적립 제외 · 마스크 1344×756(nav clear 6)
   - 실전투: 실제 스탯(atk/def/crit/critDmg/skillPow/delay/range) 1:1 · 평타 3콤보(3타 ×1.25) · 스킬(3.8~5s 간격) · 치명·히트스톱·화면 흔들림 · X-ray(shade mask) · HP 30% 안전 중단 판정(사망·부상 0)
   - 진입 ①: 동료/편성 시트 푸터 **[결투]** → A/B 캐릭터 선택 모달(`#duelModal`) → [결투장 입장] (친선 1:1)
   - 진입 ②: 어필 바 3번째 **[결투로 결정]**(`#apDuel`) — 아이템 욕심 어필 → 승자가 해당 장비 장착 · 파티 자리 쟁탈(파티 가득 참: 현재 편성 동료 vs 도전자 → 승자가 `save.party` 획득) · 빈 자리 2명 이상 경쟁(파티 합류 어필에 [결투로 결정] → 승자가 자리 획득)
   - 진입 ③: 결과 오버레이 **[원래 자리로 복귀]**(`#drBack`) · 6.5s 자동 복귀 · **[포기]**(`#dhForfeit`) = 즉시 복귀(포기 = B 승 정산) · 복귀 위치는 `lastMap/lastX/lastZ` 그대로(아일랜드 dxy 0.0 · catacomb dC 0.0)
   - 관계망: `호적수` · `인정` 2종 추가(총 102종 · `assets/jiu_v54_data.js`) — 친선 인정+14/호적수+6 · 쟁탈 호적수+14/인정+8 · 스토리 '결투' 기록 · 승/패 성향 말풍선(`SPEECH_LINES.win/lose`)
   - UI: 유니코드 이모지 0 · 단색 골드/아이보리 선형 SVG · HUD `#duelHud`(양측 HP·포기) · 결과 카드 `#duelResult`
4. **미니 상태창 프레임리스 (#55083)** — `#miniStatus`·`#miniStatusComp` border 0px · 배경/그림자/블러 제거 · 이름·성향·스탯·HP숫자 text-shadow 가독성 (검수 보드 확인)
5. **배지** `3D · v5.5.2` (title · hud-title · sheet-kicker · 문서 제목)

## 파일
- `verify_v552.py` — 로컬 http 서버 + Playwright 모바일/와이드 검증 (세션마다 브라우저 프로세스 재시작 + storage_state 로 소프트웨어 GL 메모리 누적 방지)
- `live_v552.py` — 라이브(GitHub Pages) HTTP·플레이 검증 → `v552_live_report.json`
- `v552_verify_full.json` / `v552_verify_wide.json` — 체크별 PASS/FAIL + 실측값
- `raw/` · `raw_wide/` · `live_v552_*.png` — 스크린샷 원본
- `make_board_v552.py` → `v5_5_2_board.png`
- `probe_v552.py` / `probe2_v552.py` (개발 중 스모크 프로브 기록)

## 정직 기록
- 마스크 다운스케일(9856→2464 min-pool)로 섬 마스크의 고립 1px 슬리버 194px이 남았으나(전체 2.8M의 0.007%) BFS 도달률 99.993% · 스폰/구역 스폰 8곳 전부 통행. 구역 앵커 2곳(대교 [0.33,0.75] · 버섯 숲 [0.86,0.30])은 v3 원본에서 통행 외 지점이라 정적 좌표가 막히지만 앵커는 Voronoi 구역 판정에만 쓰이고 텔레포트/스폰은 `zone.spawn`(전부 통행)을 사용한다.
- 결투 6회 연속 + 맵 4회 전환을 한 브라우저 세션에서 돌리면 SwiftShader(소프트웨어 GL) WebGL 컨텍스트가 해제될 수 있어 검증은 세션(브라우저 프로세스)을 나눠 재접속(storage_state)으로 수행했다. 실기기 GPU에서는 해당 없음. 라이브 단일 세션(입장→전투→복귀)은 error 0.
- `⚔` 문자는 단독으로 화면 텍스트에 쓰지 않았다(유니코드 이모지 0 유지 · HUD/배지/모달은 '결투'·'결투장 1호' 텍스트 + 선형 SVG 검 아이콘).
