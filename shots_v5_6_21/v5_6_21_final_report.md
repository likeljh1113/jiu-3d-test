# 《JIU ONLINE》 3D v5.6.21 — 최종 검수 보고 (0 크레딧)

- 라이브: https://likeljh1113.github.io/jiu-3d-test/ · **v5.6.21** · LIVEPASS **True 8/8**
- gh-pages: 슬림 1폴더(`shots_v5_6_21/`) · 209.2MB · 이전 `shots_v5_6_20` 제거 · 구 맵 자산 4종(island_v5_6_10 · island_v3_4x4 · maps/highway_v2 · maps/silver_citadel) 제외 · main 기록 보존
- 로컬 Playwright 전수: **44/44 PASS** (A 20 · B 20 · C 4) · 페이지 오류 0 · 404 0 · 새 localStorage 키 0
- 최종 보드: `shots_v5_6_21/v5_6_21_board.png` (1800×3295, 4,456,928B)

## 1. 대륙 6맵 통합 (canon `continent_spawns_v1.json` · `continent_portals_v1.json`)
| key | 맵 | 자산 | 타일 | 구역/캠프/슬롯 | 시야(px) |
|---|---|---|---|---|---|
| island | ① 태초의 섬 v2 | assets/maps/island_v2 | 121 (11×11) | 12 / 45 / 85 | 1,650 |
| bridge | 1.4 끝없는 대교 11×1 | assets/maps/bridge_v1 | 11 | 4 / 13 / 18 | 1,900 |
| highway | 1.5 관문길 v4 | assets/maps/gateway_v4 | 121 (11×11) | 9 / 36 / 56 | 1,650 |
| silver_citadel | ③ 백은의 성채 11×11 (도시 50 + 외곽 71) | assets/maps/silver_v4 | 121 | 12 / 45 / 73 | 1,500 |
| cherry_path | 3.5 벚꽃길 2×10 v3 (q90 1.66MB) | assets/maps/cherry_v3 | 20 | 3 / 9 / 13 | 1,250 |
| fairy_forest | ④ 요정의 안개숲 6×6 HQ v2 (q90 1.57MB) | assets/maps/fairy_v2 | 36 | 6 / 19 / 35 | 1,050 |
합계 46구역 · 167캠프 · 280슬롯. 상단 탭 7개(대륙 6 + ② 잿빛 지하묘지).
양방향 경계포탈 10/10 실보행 전환 PASS: ①↔대교↔관문길↔③↔벚꽃길↔④ 전 구간 + ①→② 잿빛 지하묘지 석조 성문(gate) PASS.
안전구역 4곳(태초 마을 14+부두 · 백은 5×10 · 안개숲 마을) 스폰 0 + 사망 시 가까운 마을 귀환(기존 행 유지).

## 2. 신규 몬스터·보스 6종 (기존 GLB 재사용 + 컬러 틴트/림 구분 — 정직 기록)
lighthouse_keeper(등대지기 Lv13 2,900HP ×1.18 cursed_knight) · bugbear_warlord(버그베어 우두머리 Lv22 2,400 ×1.35) · mist_fae(안개 요정 Lv36 1,180 ×0.80 dark_elf) · crystal_sprite(수정 정령 Lv38 1,450 ×2.0 slime · passive) · briar_golem(가시 덩굴 골렘 Lv41 2,450 ×0.95 bugbear) · grove_warden_boss(숲의 수호자 Lv46 26,000 ×1.30 treasure_warden).
필드 보스 스포너: 맵별 canon bosses[] (island goblin_warchief · bridge C6 lighthouse_keeper · highway bugbear_warlord · silver king_bugbear/morgana_boss · fairy grove_warden_boss). 실캡처에서 등대지기 Lv13 HP 2,900 확인.

## 3. 정식 아이콘 8종 (HERO_ICON_VER 5621 · assets/icons/*.webp 256px)
- 카리나 2×2: 영혼 수확 · 영혼 소환 (+스킬북 잠금 2칸) — 구 v5 세이브 리더(key karina) 재현 실캡처 PASS
- 검성 2×2: 섬광 검기 · 불멸의 서약 (+스킬북 잠금 2칸) — 실캡처 PASS
- 낡은 가죽 화살통: `gearIconName(subweapon, 화살통) → 'quiver_leather'` · `atlasIcon` 커스텀 매핑(equip_quiver_leather.webp) · 기존 세이브 아이콘 마이그레이션
- 패시브 줄 28px 4종: 태초의 · 성향(passive_trait_aura) · 패시브(passive_shield_def) · 전투 성향(passive_shield_magic)

## 4. 성향별 패시브 ◇ 4색 (#68406)
passive_trait_aura.webp 1종 + 성향 결에 따른 테두리/글로우/틴트 4클래스 자동:
수호=청금·파랑(#7fd4ff) · 공세=홍금·빨강(#ff6a5a) · 성장·재물=에메랄드·초록(#5fe08a) · 특수·희소=보라·금빛(#c07cff).
(traitAuraCfg: epic/legend/hidden=special, axis guard=guard, villain=assault, 그 외 growth). 실캡처 4장 PASS(DOM aura·bfc·filter 4종 차등).

## 5. 미니맵 원형 시야 (#68497)
리더 중심 visionRadiusWorldPx 원형 시야 안 몬스터·보스만 점 표시(리더 중심 시야 원 점선·dots=1+시야 안 몬스터 수).
실측: 부두 초원 vis 4 / hid 16 → dots 5 · 마을(시야 밖) vis 0 / dots 1. 맵별 반경 표 참조. 월드맵은 원래 몬스터 표기 없음(핀만).

## 6. 발밑 동그라미 제거 (#68561)
makeGradeAura 링·원형 글로우 제거(불티만) · makeSwordSaintAura 링 제거. `A.v5621Rings() = {visibleRingMeshes:0, visibleGlowMeshes:0, ...}` 실측(적 20~40마리 필드) · 접촉 그림자(ao)·타겟 붉은 외곽선 유지.

## 7. 전 교량 X-ray 규약 (#68616 · #68627)
- 1.5 서단 대교 앞쪽 발루스트레이드 난간 띠 master rows 2019–2056 × cols 0–359: walk=255 + shade_occl=170(X-ray) = 13,680px 전량 · 그 밑 앞벽/아치/기둥/물(rows 2057–2139): walk=0 · shade=0 ✓ (실보행 (0.045,0.858) walk=1 shade>0 · (0.045,0.880) walk=0)
- 끝없는 대교 11×1 난간 X-ray 17,567px 유지 · 불변식 walk=0 ∩ shade>8 == 0 px — 6맵 전부 0
- 미반영·미검증(정직 기록): ③ 남문 수직 석교 교정본(‘가능 시 반영’)은 마스크/타일 재슬라이스 필요로 **미반영** · 1.5 시내 목교 2곳 · ① 석조 대교 앞난간 띠 X-ray · ③ 남문 석교 앞난간 띠는 별도 마스크 검수 필요로 **미검증**.

## 8. 버전·기타
title/hud-badge/sheet-kicker/updateZoneUi = v5.6.21 · 구 alive 마스크 프리로드 제거(새 아트 · 404 0) · `A.v5621` 검증 API · 0 크레딧 · `shots_v5_6_21/` 스크립트·리포트·raw 전량 포함.
