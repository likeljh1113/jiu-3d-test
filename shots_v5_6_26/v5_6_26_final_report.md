# 《JIU ONLINE》 3D · v5.6.26 최종 보고

- 작업 파일: `work/jiu-3d-test-ghpages/index.html` (+ `assets/*`) — **0 크레딧**(외부 이미지/Tripo/음악 호출 0)
- 로컬 검증: **90 / 90 PASS** · 콘솔·페이지 오류 **0** · HTTP 404+ **0** (`v5626_verify_report.json`, 1280×720 Chromium SwiftShader)
- 라이브 검증: **LIVEPASS True · 13 / 13** (`live_v5626_report.json`, `https://likeljh1113.github.io/jiu-3d-test/`, live index sha1 = 로컬과 일치)
- 보드: `shots_v5_6_26/v5_6_26_board.png` (1900×4516) — 세이렌 「그림자 처형」 BIG CUT 포함
- 배포: `gh-pages` 슬림(`index.html · assets · names_800.json · .nojekyll · shots_v5_6_26/`, 이전 `shots_v5_6_25` 제거) · `main` 로컬 커밋만(origin/main 푸시 안 함)

## 1. 브리프 P0 2종

| 항목 | 결과 | 증거 |
|---|---|---|
| **P0 #1** 세이렌 리더 결투 패배 → 필드 복귀 | `exitDuel()` 재작성: `leaderCompOf()` 기준 리더 유닛 원복 · `partyUnits=[leaderU]` · 미니 상태창 강제 표시(`hidden=false`, 2×2 스킬·패시브 유지) · `lastDuelExit.leaderKey/miniShown` 기록 | B1~B12 PASS · `raw/v5626_11_after_duel_seiren.png` (복귀 직후 세이렌 미니 상태창 72/72 · 스킬 4칸 + 패시브 3) · 실결투 패배(winner=검성 c2, loser=karina) 실측 |
| **P0 #2** 전 6맵 A* 활성 | `isContMap`→`navMapOn()` 게이트 전부 교체 · `buildNavGrid` **비등방 거리장**(가로 half-res H: 4/4/4/4/6/8 · 세로 V: 1/1/1/1/2/2) · `NAV_MAIN_CID` + `navNearestComp`(≤64셀) 폴백 · 이동 마스크 보강(끊긴 핀치 확장 + 고립 통행권 연결, shade 8) | E1~E6 PASS · 6맵 `navInfo.ready True` · A* 캠프 **167/167** · 보스 **7/7** · walk 감사 재검: 캠프 167/167 · 보스 7/7 · 존 46/46 · 포탈 10/10 · 고립섬(≥500px) 0 · invariant 0 (`walk_audit_report_v5626_recheck.json`) |

## 2. 전 몹 AI 풀세트 (리니지W 매운맛)

- **Evade**: 복귀 중(`_returning`) 받는 피해 0 + `EVADE` 플로터 · 도착 시 HP 100% · 어그로/디버프/_phase/_atkCount/_teleCd 초기화 (D3·D4)
- **Social Aggro**: 피격 시 반경 3.2wu 같은 race 동료 함께 `provoked`(동시 상한 5) (D2)
- **Threat**: `e._threat = {allyId: score}` — 딜·힐 기여 누적, 최고 위협 아군 타겟 전환(리더 강제 어그로 우선) · 물약 힐도 기여 (D1)
- **페이즈**: HP 70% 「격노」 / 30% 「광폭화」 · 추격속도 ×1.15/×1.30 (D5·D6)
- **Telegraph**: 보스·정예·중간보스·대륙보스 강타 전 붉은 원형 장판(반경 1.5~2.0wu · 1.0~1.4초) → 폭발 AoE (D7·D8 · `raw/v5626_31_telegraph.png`)
- **오버레벨 감쇠**: +5~7=70% · +8~10=40% · +11+=15% EXP·드롭 (D9)
- **드롭**: 일반 몹 장비 ×0.45(상한 1.0%) · 주문서 ×0.33(≤0.33%) · 강화석 ×0.33(≤0.27%) · 확정 드롭 유지 (D10·D11)
- **도감 정수**: 일반 1.5 · 변종 1.0 · 정예 2.5 · 준보스 10 · 보스 40 (원정 0.8/0.5/1.2/5/20) (D12)
- **리젠**: 일반 12~20초 · 정예 240~360초 · 황금 30~60초 · 캠프 전멸 가속 6~10초 · 최소 스폰 거리 2.0wu · 핫플/던전 8~14초 · 등장 페이드 0.5초 (A12·A13)
- **16초 틱 MP**: 전투 2.5 · 비전투 4.5 + mpRegen(×옵션 배율) (D13)
- **소환 확률표**: 일반 73.889/25.0/1.0/0.1/0.01/0.001 · 고급 0/89.77/8.0/2.0/0.22/0.01 · 희귀 0/0/86.96/11.6/1.4/0.04 (A11)
- **세공 3종**: 물약 회복 +3~8%(3T) · 리덕 무시 1~2(2T) · 회피 2~5%(2T) → 전투력·실전 반영 (A14·A15)
- **자동사냥 타게팅**: 5.5wu 내 검색, 맞고 있는 적 우선, 현재 타겟이 2.5wu 밖이면 1.5wu 내 적으로 즉시 전환 (D14)
- **기본 리더**: 신규 시작 = 검성(sword_saint_v4) · `EAGER_KEYS` 맨 앞 (A3·A4)

## 3. 콘텐츠 · UI

- **셀레네**(16번째 영웅 · 창병 · 「은발의 잔월」 · cm 178): `MODELS.selene`(dark_elf_h35_opt) · JOB_WEAPON spear · BASE_DELAY 1.46 · ATTACK_RANGE 1.02 · SKILL_NAME 「잔월 창격」 · MOTION_CLASS lancer · 초상화/전신 누끼 · 서사 16인 (A16 · C1~C3)
- **세이렌 「그림자 처형」**: MP 15 · 쿨 12초 · kind execution · 본체 180% + 분신당 +55% · 본체·분신 적 주위 0.78wu 링 순간이동 + X자 4연 슬래시 + 보라/잉크 궤적 · 결투장 동일 발동 · 분신당 공+1 제거 (A17·A18 · B10 · **보드 BIG CUT**)
- **하단 도크 3아이콘**: AUTO(3단 슬라이더) · 물약 · 아지트 / 스피커·절전·설정은 상단 quick bar (`#hudQuick`) / 장비 버튼 제거(미니카드·3D 아군 탭 → 장비창) (A5~A7)
- **물약 퀵슬롯**: 세로 4줄(초록·맑은·주홍·빨강) 아이콘+수량+↕ · 짧은 탭 복용 · 좌우 스와이프 AUTO 토글(황금 테두리 + 회전 민트 링 + 도트) · ↕ 클릭 토글 · 바깥 탭 닫힘 (A20~A26)
- **AUTO 3단 스위치**: 리더 | OFF | 각자 — 3등분 탭 · 드래그 스냅 · 키보드 ←→ · `aria-valuenow` (A27~A32)
- **토스트**: 하단 중앙(safe + 94px) · 줄바꿈 · 미니 상태창 비겹침 (A19)
- **미니 상태창 z-index 24** > 이름표 레이어 5 (A9)
- **아지트**: 무대 = 대기(휴식) 동료만 최대 4명(리더·출격 제외) · cm 비례 스케일(0.92~1.16) · z = 바닥 발 Y · `hrBreath` 키프레임(이미지 하단 center, 캐릭터별 시차) · 상단 배지 「대기 N · 출격 M」 · 하단 편성 바 「출격 중」 유지 · 아지트 중 상단 «잡으면서 가기» HUD 숨김 (C4~C13)
- **중앙 맵 선택 바 제거**(#70398): `#mapSwitch` display none, 맵 이동은 우상단 [지도] 세계지도 그대로 (A8 · F4 · L06)
- **이름표·HP바 머리 위 고정**(#70386): `hudRects` 를 `#tr`(중앙 맵 바 포함) → 실제 우상단 패널만 · HUD 회피는 위로만 · 최종 y 를 머리 위 앵커로 클램프 → 모든 아군·일반 몹·타겟 몹 이름표가 머리 바로 위 (belowHeadPx −6px 실측, F1·F2 · `raw/v5626_40_plates.png`)
- **발밑 원형 링 제거**(#70386): 분신 바닥 링/안개(`shadow_ring`·`shadow_fog`) · 분신 소환/공격 `spawnRing` 4곳 · 등장 링(`attachSpawnFx`) 숨김 → 일반 상태 장면 링 메시 0 (F3 · L10)
- **궁수 5종 정석 활쏘기**(elin·yurian·magic03_m·magic04_f·dark_elf_archer): `V5626A` 3포즈(스탠스·당김·릴리스) 블렌드 + 2연사 창 분리 + 활 손목 3축(lHx·lHy·lHz) 역산 보정 → 활 장축 수직 0.0° · 왼팔 수평(lAx −1.24 · lFx ≈ −0.04~−0.10) · 오른손 턱/귀 옆(rAy 1.021) · 닭날개 0% (F5 · `bow/lp_draw_5626.json` · `bow/*.jpg` — AFTER 캡처가 미리보기 검증본과 픽셀 diff 1.6~1.9, BEFORE 와는 4.2~4.4)

## 4. 검증 단계별 요약

| 단계 | 내용 | 결과 |
|---|---|---|
| A (34) | UI — 버전 4곳 v5.6.26 · 도크 3 · hudQuick · 물약 팝업/스와이프/AUTO · AUTO 3단 · 토스트 · z-index | 34/34 |
| B (14) | [P0#1] 세이렌 결투 패배 → 복귀 · 미니 상태창 · 걷기/공격/그림자 처형 | 14/14 |
| C (13) | 셀레네 + 아지트(대기 4·겹침 0·스케일·호흡·배지·편성 바) | 13/13 |
| D (16) | AI 풀세트 · 오버레벨 · 드롭 · 도감 · MP 틱 · 타게팅 | 16/16 |
| E (6) | 6맵 A* 활성 · 비등방 · 캠프 167/167 · 보스 7/7 | 6/6 |
| F (7) | 이름표 머리 위 · 링 0 · 맵 바 0 · 궁수 5종 lp | 7/7 |
| **합계** | | **90/90 PASS · 오류 0 · 404 0** |
| Live (13) | index sha 일치 · 자산 200/sha · 슬림(이전 shots 제거) · 부팅 정보 · 도크/맵바 · 셀레네/처형 · 물약 4줄 · AUTO 3단 · 이름표/링 · nav ready · 오류 0 · 404 0 | **13/13 LIVEPASS True** |

## 5. 산출물

- `shots_v5_6_26/v5_6_26_board.png` — 최종 보드(1900×4516, 세이렌 그림자 처형 BIG CUT 포함)
- `shots_v5_6_26/v5626_verify_report.json` · `live_v5626_report.json`
- `shots_v5_6_26/raw/*.png` (16장, 1280×720) · `bow/*.jpg` (45장) · `bow/lp_draw_5626.json`
- `shots_v5_6_26/verify_v5626.py` · `live_v5626.py` · `make_board_v5626.py` · `fix_masks_5626.py` + `fix_masks_5626_log.json`
- `shots_v5_6_26/patch_5626_{hideout,a_core,b_ai,c_content,codex,d_ui,e_dock,f_potion,g_auto,h_plates,i_bow}.py`
- `shots_v5_6_26/walk_audit_report_v5626_recheck.json` (감사 재검)
- 백업: `shots_v5_6_26/backup/` (v5.6.25 원본 index·hideout js·마스크 6쌍) — 로컬 전용, gh-pages 미포함

## 6. 커밋 · 배포

- `main` (로컬): `257f9fc` v5.6.26 (origin/main 푸시 없음)
- `gh-pages`: `cd6a124` 슬림 배포 → 라이브 산출물 갱신 커밋(아래 최종 커밋)
- 라이브 URL: https://likeljh1113.github.io/jiu-3d-test/
