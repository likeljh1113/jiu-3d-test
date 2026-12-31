# 《JIU ONLINE》 3D v5.6.29 최종 보고 (0 크레딧 · 로컬 실측 PASS)

- 기준: v5.6.28 (`main 866c9fa` / `gh-pages 1741531`) → v5.6.29
- 비용: **0 크레딧** (이미지 생성 0 · Tripo 0 · 영상 0 · 전부 런타임/기존 에셋 파생)
- 검수 보드: `shots_v5_6_29/v5_6_29_board.png` (1900×6326)
- 기계 판독용 실측: `shots_v5_6_29/metrics_v5629.json` · 원본 캡처 `shots_v5_6_29/raw/`

## 1. 반영 항목 (plan.md 8건 + steering 2건)

| # | 항목 | 결과 |
|---|---|---|
| D안 | 장비·스킬 통합 휠 (D안 단독, C안 0) | 적용. 1280×720·763×570 모두 `measure()` 겹침 총합 **0**, ringCenterOverlay 0, 중앙 원 내부 침범 0/0/0. 763×570용 D CSS 반응형 보강(아래 5) |
| ① | 좌상단 미니 상태창 스킬 4칸 `4×1 가로 → 1×4 세로 정사각` (steering #73420·#73425) | 두 해상도(1280×720 / 763×570) 리더·파티원 카드 모두 `rows=4 · cols=1 · 25×25 정사각 · 겹침 0 · 바와 겹침 0 · 바 오른쪽 배치` (보드 ①) |
| ② | 전설 영웅 모르가스 3D (205cm · 리더 · 망토 · 안광 · 고유 액티브 「핏빛 대지 강타」 · 2D 초상/전신컷/스킬 아이콘) | 적용·실측. 보드 ④ |
| ③ | 4대 물약 리니지W 로직 (빨간 25/115/420 · 주홍 110/510/1900 · 맑은 340/1600/6000 · 초록 180/820/2900) | 적용·실측. 보드 ⑤ |
| ④ | 주문서 상인 2인(이린·아린) + 주문서 6종(귀환 40·순간이동 100·젤 30,000·세공석 30,000·장신구 40,000·데이 50,000) | 적용·실측. 보드 ⑥ |
| ⑤ | 지휘 패널 개편: 첫 출발(온보딩) 세팅 제거 + 자동 보충 수량 6종(물약 4 + 주문서 2) UI | 적용·실측. 보드 ⑥ |
| ⑥ | 자동 귀환 v2: 물약 상인 → 주문서 상인 실제 A* 보행 · 각 0.8초 정지 · 자동 보충 · 사냥터 복귀 | 적용·실측(백은의 성채·태초의 섬). 보드 ⑦ |
| ⑦ | 대화 팩(리더·고유 영웅 237줄 + 파티 392줄) + 말풍선 CSS 줄바꿈 | 적용·실측. 보드 ⑧ |
| ⑧ | 보스 레벨 보정표 · P0(사회적 거리 1.8 / 어그로 상한 3 · 파티 5 / 분리 0.65 / 포탈 태그 z-index 4) · 특성 2종 + 지원 오라 | 적용·실측. 보드 ⑧ |
| 카리나 | `#73459` 카리나 3D 초록 천 삼각형 늘어짐 리깅 웨이트 수정 (BEFORE/AFTER) | 적용·실측. 14,707정점 교정, 잔여 0. 보드 ② |

## 2. 항목별 실측 근거

### ① 미니 상태창 (steering)
- CSS: `#v5629Css`의 `.mini-status .ms-sq4{position:absolute;right:8px;top:50%;transform:translateY(-50%);flex-direction:column!important;gap:3px!important}` + `.ms-q{25px×25px 정사각}`. v5.6.28 Css가 **body 끝에 주입**되어 head의 style을 이기던 문제를 확인 → `#v5629Css`도 body 끝에 붙이고 `updateV5629`에서 0.5초마다 최후순위 재부착.
- 측정: 1280×720·763×570 모두 리더(`#miniStatus`, 212×139)·파티원(`#miniStatusComp`) cards: rows 4 / cols 1 / 칸 25×25 / 정사각 True / 겹침 0 / 바와 겹침 False / 바 오른쪽 True.

### ② 카리나 리깅 (steering #73459)
- `fixKarinaClothWeights(info)`: ①팔 체인 거리 > 0.075인데 팔 가중인 천 → 척추/골반/다리 그라디언트(11,997정점) ②몸통·다리 주도인데 팔 블리드 → 제거(589) ③혼합 천의 원위 팔(Arm/ForeArm/Hand/손가락) 가중 → 비팔 가중치로 재정규화(2,121). 합 14,707정점(전체 35,489).
- `karinaWeights()`: residualFar 0 · residualMixed 0 · 순수 팔 피부/소매 3,513정점 보존.
- BEFORE(v5.6.28 백업 index)·AFTER(v5.6.29) 갤러리 3D 감상 확대 컷(보드 ②): BEFORE는 코트 천이 손목/팔을 따라 흰·초록 삼각형으로 거대하게 늘어남 → AFTER는 몸통·골반에 붙어 정상 흔들림.

### ③ 모르가스
- 3D: `assets/morgas_boss_h35_opt.glb` (기존) · 205cm base 1.28125 · legend · job 군주 · title '왕좌를 버린 해골 군주' · 무기 대검 · melee.
- 망토: Spine2 등 뒤(Spine2 + 0.051y, −0.14z) 소켓 · 12×16 세그먼트 221정점 · 0.64×0.62wu · ragged 밑단 · `part_morgas_cape_cloth` · 실측 maxDz 0.130. 안광 좌(청)·우(적) 스프라이트 2점.
- 고유 액티브 `morgas_slam` 「핏빛 대지 강타」: MP 16 · 쿨 10초 · 반경 1.7wu(지름 3.4) · 주 대상 skillPow · 주변 ×0.90 · 넉백 5.2wu/s×0.2s · 경직 0.6s(보스 0.3s) · 히트스톱 0.09s · 플립북 16f@24fps(3.4wu) · 크랙 데칼 0.208s 등장, 내용 지름 3.4wu.
- 실측(보드 ④): 적 3명 중 반경 내 2명 적중(d 0 / 1.17wu · 3.8wu 밖 미적중), 피해 47·44, 넉백 이동 확인, 경직 후 해제. FX 프레임: t0.125 flip f3 `[0.75,0.75]`, t0.42 flip f10 + decal opacity 1, t0.70 decal opacity 0.58.
- 자산: `assets/portraits/morgas.webp`, `assets/fullbody_2d/fb_morgas_cutout.webp`(864×1152), `assets/icons/morgas_blood_slam.webp`, `assets/vfx/morgas_slam_sheet.webp`, `assets/vfx/morgas_slam_crack.webp`, `assets/hd/morgas_basecolor_hd.webp`(갤러리 HD 404 방지).
- HERO_ICONS/HERO_ACTIVE_SKILLS/FUSION_2D_KEYS/META/NAMED_DEFS/모델 키 등록 · `EAGER_KEYS`에 morgas(보유 시).
- 리더 전환 `A.v5629.leaderMorgas()`: comp 교체 + **리더 유닛 비주얼 재생성**(구 유닛 제거 → makeAllyUnit → rebuildParty).

### ④ 4대 물약
- 빨간: 가장 낮은 아군 1명 15% (벨라 51→+8) · 주홍: 파티 전원 25% (검성 42→63, 벨라 26→39) · 맑은: 300초, 16초마다 MP +8+floor(지혜×0.25)(지혜21 → +13), 자동 드링크·리필 · 초록: 300초 이동/공격 +33%.
- AUTO: HP 40% · 빨간 5개 → potionTick 2회 연속 가장 낮은 아군 우선 자동 소모. 가격표는 `POTION_PACK` 갱신.

### ⑤ 주문서 상점
- 태초의 섬 이린(815,650, 모델 유리나) · 백은의 성채 아린(523,315, 모델 벨라). 상점 6종 실구매: return 40 · tele 100 · armor 30000 · stone 30000 · jewel 40000 · weapon 50000 → 잔여 루멘 49760. 상점 DOM 클릭 구매 동작(순간이동 ×1, 199900루멘).
- 쌍둥이 자매(이린·아린) 동반 20% 할인 로직 구현(파티에 arin/irin key 존재 시 0.8) — 아래 4. 미검증 참고.

### ⑥ 지휘 패널
- 온보딩(첫 출발 세팅) UI 제거: initCommand에서 `CMD.applyOnboard({rehunt:true,zone:'auto',risk:'balanced',autoOn:true})` 자동 적용.
- `#v5629Restock` 6행(12버튼) 실측: open true, onboard 텍스트 0, 버튼 클릭으로 빨간 50→55 저장 확인.

### ⑦ 자동 귀환 v2
- 백은의 성채: trigger(potion_empty) → travel 8.3s → potPause(arrive 0.67wu) → restock_potions(빨강20·주홍5·초록2·맑은2 = 1,970루멘) → walkScroll 5.8s → scrollPause(arrive 0.85wu) → restock_scrolls(순간이동2·귀환2 = 280루멘) → idle. 총 2,250루멘 · 잔여 물약 20/5/5/5 · tele 2 · ret 2.
- 태초의 섬: 광장(0,143.82) → travel 35.5s → potPause(arrive 0.65wu) → restock → walkScroll 12.8s → scrollPause(arrive 0.83wu) → restock → idle(returned) → `setAutoMoveDest` 자동 이동(manual True) 확인.
- A* 유효 지점 탐색 `v5629WalkSpotNear`: 상인 본체가 마스크 장애물 위(① 태초 마을 물약 상인)인 경우 주변 0.2wu 링에서 `navFindPath` 첫 웨이포인트가 유효한 열린 지점을 선택(섬 물약 상인 오프셋 2.6wu·스크롤 0.6wu).
- 지휘 «자동·권장» 맵 자동 이동(`ccAutoTravelTick`)은 `state.autoReturnActive` 동안 정지(가드 추가) — 귀환 도중 다른 맵으로 튕김 0.

### ⑧ 보스 레벨·대화·P0
- 보스 표(보드 ⑧): morgas_boss 39 · lighthouse_keeper 15 · bugbear_warlord 26 · morgana_boss 28 · king_bugbear 43 · grove_warden_boss 50 · goblin_chieftain 17(공식 적용) / kartoon·goblin_warchief·death_knight·balrog 은 기존 유지. 공식 `lv=max(기존, base+plus)`, 체력 ×1.10^dLv · 경험치 ×1.12^dLv · 루멘 ×1.11^dLv. 사람형 보스 공격력은 보정값 유지(morgas 30·모르가나 18·데스나이트 52·등대지기 14), 쿨다운 1.65/1.45/1.55/1.65.
- 보스룸 스폰 실측: `boss_island` → kartoon Lv.20 · ATK 21 · HP 4,968 (lastBossLevel applied=kept, formula=17).
- 공격력/쿨다운: 위 표.
- 대화 팩: 리더/고유영웅 237줄(seiren/karina/sword_saint_v4/elin/morgas 각 15 · 성향별 144 · 특성 18), 파티 392줄, `pickNoRepeat`. 말풍선 CSS white-space normal · max-width 280px · word-break keep-all. sayBubble 오버라이드: 리더 팩 → 파티 팩(morgas_fear 40%·참모/군사 전술) → 기존 SPEECH_LINES 폴백.
- P0: V5626_SOCIAL_R 1.8 · V5626_AGGRO_CAP 3 · 파티 어그로 5 · SEP 0.65 · `#portalTag` z-index 4.
- 특성 2종: `staff_advisor`(참모·scroll), `military_advisor`(군사·flag) + 지원 오라(파티원 보유 시 리더: 참모 ATK+1/치명+1%/쿨 2%, 군사 ATK+2/DEF+1/치명+2%/쿨 5%). 실측 합산 ATK+3 DEF+1 치명+3% 쿨-7%.
- 스킬 쿨다운 배율에 `(1−cdReduce)` 반영.

## 3. 함께 고친 버그
1. v5.6.28 Css가 body 끝 주입 → head의 신규 CSS를 덮어쓰던 캐스케이드 문제(미니 상태창 1×4).
2. D안 휠 763×570(폴드8)에서 슬롯 AABB 겹침 4·스킬칸과 슬롯 겹침 5 → D 패치 CSS에 `@media (max-width:900px) and (max-height:620px)` 반응형 보정(원 66vh·슬롯 57px) 추가 → 겹침 0·원 내부 침범 0. (D 패치 파일 `patch_gear_skill_wheel_d.js` 수정, 백업 `.bak_v5629`)
3. 모르가스 망토가 모델 좌표 절대값(0,0.44,−0.15)에 붙어 거대·발밑까지 늘어지던 문제 → Spine2 실측 좌표 기반 소켓 + 0.64×0.62wu.
4. 리더 교체 시 karinaUnit 비주얼이 갱신되지 않던 문제 → 유닛 재생성.
5. 지휘 자동 이동이 자동 귀환 보행 중 맵을 강제 전환하던 충돌 → 가드.

## 4. 미구현 / 미검증 / 참고
- **명중 스탯**: 엔진에 적 명중 스탯이 없어 미구현(보드 표기 없음).
- **쌍둥이 20% 할인**: 로직 구현(파티 comp key arin/irin → 0.8), 해당 키의 모델이 없어 E2E 미검증.
- **아린·이린 2D 초상/전신컷**: 미추가(3D NPC만).
- **텔레포트 주문서 소모형 전환 / 요정의 숲 주문서 NPC**: 미구현(기존 동작 유지).
- **태초의 섬 물약 상인**: 마스크 잡음 구역에 서 있어 도착 지점이 2.6wu 오프셋(상호작용 반경 인근).
- **지휘 자동 이동 vs 자동 귀환 종료 후**: 다른 맵(예: 백은의 성채 Lv.1)에서 귀환이 끝나면 기존 지휘 «자동·권장» 로직이 권장 맵(태초의 섬)으로 이동할 수 있음(기존 동작, 가드는 귀환 진행 중에만).
- 모르가스 「지휘/잡담」 일부 상황 키는 629 팩에 없어 기존 SPEECH_LINES 폴백.
- 루트의 미추적 파일(names_200.json 등)과 이번 작업 무관 — 커밋 제외.

## 5. 배포
- `main`: 로컬 커밋만(푸시 안 함).
- `gh-pages`: 슬림 배포 — `index.html · assets/ · names_800.json · .nojekyll · shots_v5_6_29/`(v5.6.28 shots 제거).
- 라이브 검증: `shots_v5_6_29/live_v5629_report.json` 참조(LIVEPASS).
