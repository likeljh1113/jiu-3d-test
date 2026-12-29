# 《JIU ONLINE》 3D · v5.6.3 검증 산출물 (0 크레딧)

대통합 패치: **지휘 복원 · 관계망 200종 완전판 · 잔월의 심판관 모르가나 + ③ 성채 핵심 5종 · 합성 제단 v2 + 고딕 대도서관 v2 + MP4 5종 · 합성 모달 UI 폴리시**

## 검증 결과
| 구분 | 파일 | 결과 |
|---|---|---|
| A (1280×720) | `verify_v563_a.py` → `v5_6_3_verify_a.json` | **55 / 55 PASS** |
| B (900×432 초슬림 가로) | `verify_v563_b.py` → `v5_6_3_verify_b.json` | **9 / 9 PASS** |
| 유닛 (quickjs) | `test_rel200_adapter.py` → `test_rel200_adapter.json` | **32 / 32 PASS** |
| 병합 | `v5_6_3_verify.json` | **96 / 96 PASS · error 0 · emoji 0** |
| 검수 보드 | `v5_6_3_board.png` (1268×2653, 27타일) | 눈검수 완료 |

- error_count 0 (page/console 0 · `window.__errors` 0 · 404 0) · 유니코드 이모지 0 · 새 localStorage 키 0(`jiu3d_v5_save` · `jiu3d_v5_command` · `jiu3d_v5_codex_synth` 유지, 관계 도감은 `save.relCodex` 서브 객체)
- `downloads/` · `work/aden-idle-rpg/` 원본 무수정 · 유료 호출 0

## 1) 지휘 모달 v90 복원 (`#57953~#57970 · #58904~#58928`)
- **ob-apply auto 수정**: `r.zone === 'auto'`면 `CMD.basisInfo(...)` 추천 사냥터로 실제 `switchMap` + 구역 도착.
  - Lv.1 리더 → 태초의 섬 `pier`(부두 초원, 권장 1~3) 자동 출발 · `state.ccLastAuto.arrived === 'pier'`
  - Lv.20 리더 → 추천 `잿빛 지하묘지(권장 14~28)` → 호스트 구역 `catacomb1`(②-1 상층 예배당 회랑) 실제 `switchMap`·도착
- **[성향대로] 위임 버튼 + 성향 반응 대사**: `CMD.delegateTrait` → `zoneLvMargin='auto' · zoneMinPotions='auto'`, 리더 말풍선(`_bubble`) + 토스트 + `bubbleLog(key:'directive')` + `state.lastDirectiveReaction` + 스토리 기록. 지시 변경 시에도 성향별 반응 대사(예: guardian 「확인했어. 명령 접수! 권장 레벨 딱 맞춰 사냥터를 고르겠습니다.」).

## 2) 관계망 200종 완전판
- 모듈: `assets/jiu3d_rel_grades_102.js`(110종, `attachExtension` 추가 어댑터 패치) + `assets/jiu3d_rel_200_extension.js`(+90종 히든)
  - 일반 100 · 매직 60 · 희귀 24 · 영웅 10 · 전설 6 = **200종** · 히든 98종(기존 8 + 신규 90)
  - 신규 90종 보너스: 일반 45 = 0 / 매직 27 = HP+5·MP+3 / 희귀 11 = 방+1·명중+1 / 영웅 4 = 공+1 / 전설 3 = 공+2·공+1방+1·공+1마저+1
- **5개 누적 `HP +5` (상한 `HP +200`, 40단계)**: `리더` = 개별 0 + 도감만 / `동료` = 개별 + 도감 전부
  - 실측 1280: 1개(죽마고우 HP+5) → 동료 180→185, 리더 1887 불변 · 5개 → 리더 1892(+5), 동료 190(+10) · 201개 → 리더 +200(2087), 동료 +205(390), `capped true`
- **미발견 관계 = 이름·등급·조건 전부 `???` 히든 도감 마스킹** (`publicEntry`, `condText === '???'`, 달성 시 공개)
- **결투 승격**: 1~2회 `견제 대상`(일반) → 3회+ `호적수`(희귀 · 명중 +1, `firstPromotion`) — 인게임 결투 3회 실측
- 스토리 탭: `관계망 200종` · 진행 바 `.pm-relprog` · 200칸 그리드(미발견 98칸 `???`) · 푸터 `관계망 200종`

## 3) 잔월의 심판관 · 모르가나 + ③ 성채 핵심 5종 (`downloads/tripo_h35_batch4_silver_citadel_5/`)
- 웹 최적화 GLB 6종 `assets/*_h35_opt.glb` (base 1024 webp · 1.0~1.4MB · tris 18.5~19.8k): 라이칸 66본(neutral_bone 포함) · 버그베어 66본 · 오우거 65본 · 다크엘프 65본 · 킹 버그베어 65본 · 모르가나 65본
- **모르가나 이중 등록**: 소환 풀 `영웅` 네임드 플레이어블(`172cm`, 1.075×, 기사 · 장검 RightHand · 초상화 400×400 + 2048 HD 0크레딧 파생) + `5-1` 중간보스 `morgana_boss`(Lv.25 · HP 56,000 · ×1.28 · 보라 오라)
- **거울 너머의 나** (희귀 · 명중 +1): 영웅 모르가나 보유 시 `morgana_boss` 스폰 → 관계 등록 + 말풍선 「…과거의 내 그림자인가.」 ↔ 「배신한 나 자신이라니!」 + 토스트 + 스토리
- 다크엘프 4파생(`0 크레딧` 무기 파생): 전사 sword:RightHand · 궁수 bow:LeftHand · 마법사 staff:RightHand · 수호자 spear:RightHand(elite 1.18×)
- 3D 감상 갤러리 칩 6종 추가 · 렌더·본 애니메이션 실측(전 모델 totalBones 65/66, skinned, delta>0)

## 4) 합성 제단 v2 + 등급별 컬러 룬 + 3D 영웅 걸어 나옴 + MP4 5종
- 자산: `assets/fusion_altar_bg.png` · `assets/fusion_alchemy_circle_alpha.webp` · `assets/fusion_alchemy_circle_mask_white.webp` · `assets/book_library_bg.png` · `assets/videos/{jiu_fusion_4s,jiu_fusion_fail_3s,jiu_book_fusion_3s,jiu_book_fail_3s,jiu_death_3s}.mp4` (ffmpeg `-c copy -movflags +faststart`)
- **인트로 MP4**: 아바타 성공 `jiu_fusion_4s.mp4` / 실패 `jiu_fusion_fail_3s.mp4` · 스킬북 성공 `jiu_book_fusion_3s.mp4` / 실패 `jiu_book_fail_3s.mp4` (오류·ended 시 자동으로 스테이지 전환, [건너뛰기]·Esc)
- **아바타 (합성 제단 v2 · THREE 3D 스테이지)**: 단상 `cx=677 cy=549 rx=298 ry=52` on 1344×756 · `mask_white` 틴트 룬 셰이더가 중심에서 바깥으로 등급 컬러로 채워지고 재료 4개 글로우가 녹아듦 → 고화질 3D 영웅이 어둠(z=-2.65, fog) 속에서 제단 위(≈0.02)로 직접 걸어 나옴 → 2.75s 후 등급 오라
  - 성공 = 상위 등급 컬러(#5fe08a 매직 등) · 실패 = 같은 등급 컬러(#cfd6e2) · 둥실 0 · 떨어지는 고서 0 · 과한 빛기둥 0
- **스킬북 (고딕 대도서관 v2 · 2D 캔버스)**: 오른쪽 창문(1020,255) → 가운데 책(690,508) → 반대쪽 위 `45°` 대각선 고정
  - 성공: 찢어진 페이지 11장이 45°로 날아가며 룬이 윗등급 색으로 번쩍(`flash` 0.36) · 실패: 바람이 세게 불다 잔잔해지며(`windK` 1→0.07) 기존 등급 색 룬 발광
- **전몰 사망 3초 시네마틱**: `v56FallCompanion` 훅에서 `jiu_death_3s.mp4` 자동 재생(`#deathCine`, [닫기]·Esc)
- **합성 모달 UI 폴리시 (#2509)**: 상단 탭 딥 옵시디언 + 1px 골드(선택 탭 골드 그라디언트) · 아바타 탭 `fusion_altar_bg` / 스킬북 탭 `book_library_bg` 실사 배경 · 버튼·칩·카드 슬림 반투명 글래스 HUD(`rgba(6,10,14,.36)`+blur+골드 테두리)

## 파일
- `verify_v563_a.py` · `verify_v563_b.py` · `test_rel200_adapter.py` · `make_board_v563.py` · `live_v563.py`
- `raw/` 37장 · `v5_6_3_board.png` · `opt_*.json` · `v5_6_3_verify*.json`
