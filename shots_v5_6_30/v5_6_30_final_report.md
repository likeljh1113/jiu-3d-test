# 《JIU ONLINE》 3D · v5.6.30 최종 보고

- **빌드** : `v5.6.30` = `v5.6.29` (`main 2e90eeb` / `origin/gh-pages b9a30a3`) 위에 통합 빌드
- **크레딧** : **0 크레딧** (images 0 · Tripo 0 · videos 0 · 모두 로컬 절차/크롭/복사)
- **검증** : 로컬 Playwright 실측 1280×720 전 항목 PASS · 콘솔 오류 0 · 404 0
- **보드** : `shots_v5_6_30/v5_6_30_board.png` (1900×6464) · 실측 원본 `shots_v5_6_30/raw/` · `metrics_v5630.json`

---

## 1. 필수 반영 항목 (전부 완료)

### ① 전설 4인 고유 액티브 스킬 4종 (4×4 플립북 + 데칼 실전 투입)
전설 규칙(모르가스와 동일): **고유 액티브 1개 + 잠금 스킬북 3칸(패시브 없음)** — `HERO_SKILL_ORDER` / `HERO_ACTIVE_SKILLS` 등록, 스킬 슬롯 4칸 실측 `[ready, locked×3]`.

| 영웅 | 스킬 | 반경 (1:1) | 피해 | CC / 특징 | 시트·데칼 |
|---|---|---|---|---|---|
| **엘린** | 「월광 화살비 v2」 | **1.4wu** (지름 2.8) | **10발 × 28% = 280%** · 0.05s 시차 · 마지막 착탄 **0.45s** | **0.55wu 넉백** (타겟당 시전당 1회 · 보스 면역) · **경직 0** | `elin_arrow_rain_v2_sheet_4x4.webp` (2.8wu · 앵커 0.88) + `elin_moon_impact_topdown.webp` (내용 2.8wu · scale 3.0501) + 베지어 유도 미사일 10발 |
| **벨라** | 「홍염의 운석 낙하」 | **2.0wu** (지름 4.0) | 주 대상 100% + 범위 내 **90%** | — | `bella_meteor_sheet_4x4.webp` 16f@24fps · 프레임별 앵커 0.46→0.80 + `bella_meteor_topdown.webp` (내용 4.0wu · scale 4.3431) |
| **카이엔** | 「뇌룡 투창」 **2박자** | 1타 단일 **0.85wu** | 1타 100% + 2타(+0.35s) **85%** | 도약 **+0.7wu** · 2타 **2.0초 풀 스턴 (일반·정예·보스 감쇄 0%)** | 1타 `kaien_flash_sheet_4x4.webp` **사선 회전(-0.62rad) 재사용** + 열상 데칼 `kaien_flash_topdown.webp` (내용 0.85wu) · 2타 `kaien_thunder_dragon_sheet_4x4.webp`(2.6wu) |
| **아린** | 「차원 균열 v1.1」 | **1.9wu** (지름 3.8) | 주 대상 100% + 범위 내 **90%** | **흡인 CC** 2.6wu/s × 0.32s (보스 50%) | `arin_rift_v1_1_sheet_4x4.webp` (단일 앵커 0.505 전 프레임) + `arin_rift_topdown.webp` (내용 3.8wu · scale 4.1575) |

**실측 요약**
- 엘린 : skillPow 11 → 패킷 10발 전탄 적용(주 대상 1 + 미사일 9) · 실측 총딜 30 (이론 0.28×10×11=30.8) · 반경 내 2마리 → 패킷 5/5 분산 · 반경 밖 1.75wu 적 무피해(50/50) · 넉백 실이동 0.65wu(dx +0.649, dt 스텝 여유) · 적 stunT 0 · 보스(morgas_boss) kbCount 0 · kbT 0
- 벨라 : 적중 2명 — 주 대상 50→34(−16), 1.45wu 주변 50→36(−14 = 0.9×16), 2.45wu 밖 50→50 · 앵커 실측 f0/1 0.46 → f2 0.52 → f3 0.70 → f4 0.79 → f5+ 0.80
- 카이엔 : 1타 hitCount 1 (비대상 적 hp 50/50 유지 = 단일) · jumpProbe 최대 **0.70wu** (t=0.20s) · 2타 대기열 +0.35s 발동 → dmg 14 · 대상 stunT 2.0 · 비대상 0 · **보스룸 실보스 morgas_boss Lv39 (hp 52,383) : 2타 hit dmg 17 · boss true · fullStun true · stunApplied 2.0s (감쇄 0%)** · 자연 발동 경로(triggerAllyAttack→1.35~1.50s 1타→2타 dmg 16 stun 2.0) 확인
- 아린 : 적중 2명 — 주 대상 50→40(−10), 1.0wu 주변 50→40(−10≈0.9×11), 2.3wu 밖 무피해 · 흡인 대상 kbv [0,−2.6] kbT 0.32 → 실이동 **0.78wu** (중심 거리 1.00→0.23wu) · 앵커 0.505 전 프레임 실측
- 자연 발동(triggerAllyAttack → onAllyStrike → dealAllyHit) 경로 4인 모두 확인 (`metrics_v5630.json` `auto_cast`)

### ② 신규 전설 · 대마법사 「아린」 + 쌍둥이 NPC 「아린 · 이린」
- 에셋 편입 : `assets/arin_h35_opt.glb` (1,004,376B · 65본 · 19,342 tris) · `assets/irin_h35_opt.glb` (1,002,484B) · `assets/portraits/{arin,irin}.webp` · `assets/fullbody_2d/fb_{arin,irin}_cutout.webp` · `fb_elin_cutout.webp` 교체(반망토 포함 전신 누끼) · `FUSION_2D_KEYS` 최상단 `arin` + META(cx 0.4884 · bot 0.0243 · ch 0.9418 · cw 0.6516)
- 아린 : `MODELS.arin` cm 168 · base 1.050 · nativeH 0.9808 · `NAMED_DEFS.legend` (전설급 쌍둥이 대마법사 · 대마법사) · BASE_DELAY 1.66 · ATTACK_RANGE 2.00 · MOTION_CLASS mage · JOB_WEAPON staff(기존 GLB 재사용) · 리더 전환(`setLeaderKey('arin')`) 실측 — HUD 「현자 아린」 · 슬롯 `[arin_rift ready, book1~3 locked]`
- 이린 : **NPC 전용** — `NAMED_DEFS` 미등록(소환·편성 제외), MODELS/rigged 등록, 티아라 제거 초상·전신컷, 갤러리 카드 「이린 · 168cm · 1.050×」
- **3D 망토(0 크레딧)** : `v5630AttachCape` — **아린만** 보라·금빛 벨벳 롱 케이프(0.74×0.80wu · 247정점 · 금빛 칼라·테두리·초승달/별/다이아 자수 · Spine2 부착 · maxDz 0.095wu 펄럭임 실측) · **엘린** 남색/청록 사선 반망토(0.54×0.44wu · 195정점 · 은빛 초승달 자수·초승달 브로치 · skew 0.17) · **이린·벨라·카이엔 망토 없음** (`capeOf` 실측: elin true, arin true, irin false, bella false, kaien false)
- **몰입감 규칙 (#73324)** : 아린이 출격 파티에 있으면 ③ 백은의 성채 주문서 상인 자리 → **동생 「이린」 대타**(modelKey irin · 중복 아린 0 · 망토 없음 · 이름표 「주문서 상인 이린」 · 문구 「언니 아린은 모험 중! 지인 할인 10% 자동 적용!」 · 대표 대사 **"아, 저희 언니를 아시나요? 지인 할인 10% 드릴게요!"**). 아린 해제 시 → 성채 NPC 아린 원복. 섬 이린 NPC도 실 3D GLB(irin) 교체 + 대표 대사.
- **[지인 할인 10%] (#73343 · #73354)** : `v5629ScrollDiscount` 0.8 → **0.9** · 상점 문구 `[지인 할인 10%]` · 6종 실구매 실측 **귀환 36 · 순간이동 90 · 젤 27,000 · 세공석 27,000 · 장신구 36,000 · 데이 45,000** (합계 135,126 루멘 · 300,000→164,874 정확) · 단독 시 정가(40/100/30,000/30,000/40,000/50,000)

### ③ 몬스터 스폰 균등 분산 (#73695)
- 원인 : `buildZoneSpawnPlan` 의 대륙 6맵 캠프가 `continent_spawns_v1.json` 정본 «고정 좌표(구역 앵커)» · 리스폰도 `slot.x, slot.z` 고정
- 해결 : `v5630ContZonePlan` — 맵 전역 nav(보행) 셀을 `contZoneAtUV==zone` · `navCampCellOk` · 안전구역/포탈/부두/충돌 제외로 수집해 **최원점(farthest-point) 샘플링**으로 캠프 균등 배치 (끝없는 대교는 좁은 덱 3×3 여유) · `v5630RespawnPoint` — 리스폰 시 **해당 구역 내 ±1.8~3.2wu 랜덤**(walk 마스크 255=1 · blocked 0 · 안전구역/충돌/포탈/리더 근처 제외 · 실패 시 슬롯 원좌표 폴백)
- 실측(전 6맵 폴백 0 · 슬롯 총량 유지 85/63/74/18/42/25) : 캠프 최근접 NN mean **5.8→12.4wu(섬) · 6.3→14.8(관문길) · 6.3→11.4(성채) · …** (약 2배 확산) · 리스폰 랜덤 성공률 **127/144 (88%)** — 거리 1.78~2.99wu · mask 1 · blocked false · 구역 유지 실측 샘플 다수

### ④ 전 몬스터 루멘 ×2 (#73715)
- `killEnemy` lumenGain × **2** (`V5630.LUMEN_MULT=2`) — 실측: 슬라임 Lv7 base 11 → **+22** · 정예/보스(고블린 대족장 Lv18, elite·boss) base 190 → **+380** (정확히 ×2.00)
- 원정 루멘 : `assets/jiu3d_pickmeup_core.js` baseAden ×2 **2곳** + 보물 목표 adenBonus ×2 **1곳** (정적 검증) · **오프라인 정산은 이번 범위 밖**(변경 없음)

### ⑤ 스토리 도감 「영웅 서사」 카운트 정합 (#74675 → #74689 취소 반영)
- 제목·문구 **「영웅 서사」 유지**(#74689) · 하단 하드코딩 `고유 영웅 15인 · 히든 3 · 전설 5 · 영웅 7` → **실데이터 동적**(`HU.counts()`) · 헤더 키커 `고유 영웅 {total}인 · 이야기 도감`
- 실측 : 탭 「영웅 서사 **16**」 · 칩 전체 **16** / 히든 3 / 전설 5 / 영웅 **8** · 카드 **16**장 (필터 클릭 16/3/5/8) · 하단 「고유 영웅 **16**인 · 히든 3 · 전설 5 · 영웅 **8**」 = 상·하단 완전 일치
- `assets/jiu3d_hero_stories_ui.js?v=5615 → ?v=5630` 캐시버스트

### ⑥ ②-보스룸 「피의 모르가스」 광역 강타 1:1 통일 (#74761)
- `v5626Telegraph` — caster `morgas_boss` 이면 구형 민무늬 분홍 원판(Circle/Ring) **0** → 플레이어블 모르가스와 같은 **잉크 외곽 핏빛 예고 링**(v5629WarnRingFx · 3.332wu · predict dur 정렬)
- 폭발 시 `v5629MorgasSlamFx` 재사용 : **「핏빛 대지 강타」 4×4 손그림 플립북 16f@24fps · size 3.4wu** + **핏빛 균열 데칼 내용 3.4wu (scale 3.7778 · 0.208s 등장)** · 판정 반경 **1.7wu (지름 3.4 1:1)**
- 실측 : `lastTelegraph.visual 'morgas_blood_slam'` · radius 1.7 · legacyRedDiscMeshes 0 · afterBurst morgas_slam(sizeWu 3.4, frames 16) + morgas_crack(contentWu 3.4, delay 0.208) · 테스트 피해 44 · 자연 발동 경로도 동일 `lastTelegraph` 기록

### ⑦ 긴급 P0 3종 (#74792 · #74799 · #74810 · #74815 · #74817)
- **P0-1** 상인 코앞 강제 `placePartyAt(pw.x + 0.52, pw.z + 0.50)` **삭제** → 마을 기본 광장 스폰(walk=255)에서 실제 A* 도보 (`town_spawn_plaza` 실측 x 0 · z 143.82 · walk 1 · collides false · `navProbe` plaza→potSpot pathLen 6)
- **P0-2** 물약 0개 + HP 35% 이하 = **최우선 자동 귀환 허용** — 보스룸(boss_island/boss_catacomb)·자동이동·쿨다운·auto OFF 여도 통과. 실측: boss_catacomb · pot 0 · HP 30% → `reason hp_low` · `p0Emergency true` · `phase travel` (fromMap boss_catacomb)
- **P0-3** `potSpot/scrollSpot` **walk=255 오픈 바닥 + 건물 여유 ≥ 0.55wu** 스냅 (`v5629WalkSpotNear` 1순위 0.55 → 좁은 통로만 유닛 반경 폴백). 실측 섬: potSpot (9.834,129.07 / off 1.8 / clear 0.55) · scrollSpot (8.996,141.61 / off 1.0 / clear 0.55). 스폿은 **마을 맵 전환 후** 올바른 마스크로 계산(전환 전 오좌표 버그 수정) · 도보 여유 40s→75s
- **끼임 탈출** : travel/walkScroll 에서 3.0s 이동 < 0.08wu → 경로 폐기 + 열린 바닥 재스냅 + `unstuck_repath` 이벤트(실발동 확인)

### ⑧ 상점 판매 규칙 최종 (#74852 · #74891)
- **① 태초의 섬 물약 상인** : 4대 물약 + **귀환(40) · 순간이동(100)** 주문서만 판매 (`[data-ns=scroll]` = return·tele 2종 실측 · 젤·데이·장신구·세공석 0 · 아린 동행에도 정가 40/100)
- **③ 백은의 성채 주문서 상점** : **6종 풀세트** + **[지인 할인 10%]** (기존 유지 · 실측 return·tele·armor·stone·jewel·weapon)
- **자동 귀환 1마을** : 물약 상인 1곳에서 물약 + 귀환/순간이동 전부 보충 (`restock_potions → scroll_at_potion → arrive_scroll → restock_scrolls` 실측 · tele 3 · ret 3 · pots 10/5/2/2)

### ⑨ 말풍선 세로 스태킹 · 분신 안전 스냅 (#2818)
- **말풍선** : `updateBubbles` 2패스(배치 → 겹침 해소) — 리더·파티원이 붙어 서면 겹치는 말풍선을 위로 **+30px** 스태킹. 실측: 2개 표시 · 겹침 **0** · y 174 vs 204 (+30) · `data-stack=1`
- **세이렌 분신** : `ensureSeirenShadow` 소환 위치를 walk=255 오픈 바닥으로 스냅(`v5630OpenSpotNear` 0.18/여유 0.55 → 0.16/0.95 → nearestWalkableWorld). 실측 물약 상인 옆: 순진한 오프셋 2점 모두 col/mask true → 스냅 후 walk 1 · blocked false · collides false · shade 0 (`_snapped true`)

---

## 2. 스티어링 반영 (#74188 ~ #74891)
| # | 내용 | 반영 |
|---|---|---|
| #74188 | 엘린 v1 시트 사용 보류 | v1 시트 미투입 · v2 시트 + 유도 미사일 + 성진 데칼로 완성 |
| #74215·#74221 | 유도형 달빛 매직미사일 | 베지어 추적 미사일(이후 1.4wu 내 착탄) · 다수 분산/단일 집중 |
| #74235 | 10발(좌5+우5) · 0.05s 간격 · 0.5s 내 전탄 | 좌5+우5 대칭 부채꼴 · impactAt 0.00~0.45s 실측 |
| #74249 | 발당 28% 총 280% | 10×0.28 · 실측 총딜 30(skillPow 11) |
| #74275·#74278 | 0.55wu 넉백 + 0.3s 경직 | 넉백 0.55wu(2.75wu/s×0.20s) 적용 · 경직은 #74291로 제거 |
| #74291 | 경직 전부 제거 → 순수 0.55wu 넉백만 | stun 0 · 타겟당 시전당 1회 · 보스 면역 |
| #74364 | 반경 1.8→**1.4wu** (그래픽·데칼 1:1 축소) | 반경 1.4 / 지름 2.8 · v2 시트 2.8wu · 데칼 내용 2.8wu(scale 3.0501) · 링 2.76wu |
| v2 시트 완료 | 10발 유도 + v2 시트 FX 조합 반영 | v2 4×4 시트(앵커 0.88 · bleed 0)를 2.8wu 커튼으로 미사일 위에 합성 |
| #74675→#74689 | 제목 네임드 변경 → 취소(영웅 서사 유지), 카운트만 실제 카드 수 | 라벨 원복 · 카운트 동적(16/3/5/8) |
| #74761 | ②-보스룸 피의 모르가스 강타 = 「핏빛 대지 강타」 1:1 | 예고 링 + 4×4 플립북 3.4wu + 균열 데칼 3.4wu · 반경 1.7wu · 구형 분홍 원판 0 |
| #74792·#74799·#74810·#74815·#74817 | P0 3종 | ① placePartyAt 삭제·광장 스폰 도보 ② pot 0+HP 35% 이하 최우선 귀환(보스룸 포함) ③ 0.55wu 스폿 스냅 + 3.0s 끼임 리패스 |
| #2818 | 말풍선 스태킹 + 분신 walk=255 스냅 | +30px 스태킹(겹침 0) · 분신 소환 스냅 실측 |
| #74852·#74891 | 1마을 물약 상인 = 물약+귀환/순간이동 / 2마을 주문서 상점 6종+DC | 반영·실측 (섬 물약 상점 2주문서 · 섬 자동 귀환 원스톱 · 성채 6종+10% DC) |

---

## 3. 수정 파일
- `index.html` — v5.6.30 통합 모듈(`v5630_module.js`) 삽입 + 최소 훅 패치 + P0/보스강타/상점/말풍선/분신 패치
- `assets/town_npcs_data.js` — 이린/아린 NPC 실 3D GLB·대사
- `assets/jiu3d_pickmeup_core.js` — 원정 루멘 ×2
- `assets/jiu3d_hero_stories_ui.js` — 헤더 키커 동적 카운트
- 신규 assets 20종 (GLB 2 · 초상 2 · 전신컷 3(elin 교체 포함) · VFX 10 · 아이콘 4) — `metrics_v5630.json.assets_sha16`
- `shots_v5_6_30/*` (보드·metrics·스크립트·raw)

## 4. 알려진 한계 / 비고
- 아린 보스 흡인 50% 감쇄는 보스가 AoE 중심일 때 끌 방향이 없어(d=0) 실이동 0으로 측정 — 코드 경로(0.5배)만 정적 확인.
- 리스폰 랜덤 실패 12%(17/144, 좁은 통로·경계 구역)는 슬롯 원좌표로 폴백(안전).
- 오프라인 정산 루멘 ×2는 범위 밖(변경 없음).
- 갤러리 감상 HD 텍스처는 아린·이린 미보유(1K GLB 내장 재질 사용 — 404 0 처리).
- 헤드리스(SwiftShader)에서 마을 광장→물약 상인 도보는 매우 느리게 진행되어(게임 시간 기준 ~50s 소요 관측) 자동 귀환 도착 판정은 타임아웃(75s)으로 종료되는 경우가 있음 — 경로(A* pathLen 6) 자체는 정상. 실기기 60fps 기준 정상 속도 기대.
- main 브랜치 push는 하지 않음(이전 회차 관례) — 로컬 커밋만, gh-pages만 push.

---

## 5. 배포 · 라이브 검증 (GitHub Pages)
- **main(로컬)** : `6e87ba9` (통합 빌드) → `eb9782f` (추가 반영: 보스 강타 통일·P0 3종·상점 규칙·폴리싱) → 본 라이브 리포트 커밋
- **origin/gh-pages** : `64c0c6d` 슬림 배포 (index.html · assets/ · names_800.json · .nojekyll · shots_v5_6_30/; shots_v5_6_29 제거 · `_work`/`backup` 비공개) → 라이브 리포트 커밋
- **라이브 URL** : https://likeljh1113.github.io/jiu-3d-test/
- **LIVEPASS True — 16 / 16** (`shots_v5_6_30/live_v5630_report.json` · `live_v5630.py` · `live_v5630.png`)
  - L01 index sha 일치 (`7e164922d42da271…` · 2,654,501B) · L02 라이브 자산 29종 200 (arin GLB 1,004,376B · 보드 4,721,891B) · L03 변경 자산 10종 sha 일치 · L04 슬림(v5_6_29·_work·backup 비공개)
  - L05 부팅 정보 v5.6.30 · 4인 + 아린/이린 · lumenMult 2 · discount 0.9 · 텍스처 13종 loaded
  - L06 엘린(반경 1.4/2.8 · 패킷 10 · 280% · 마지막 착탄 0.45s · 넉백 2 · 경직 0 · 밖 1.75wu 무피해) · L07 벨라(2.0/4.0 · 적중 2 · 90% · 데칼 4.0wu) · L08 카이엔(단일 0.85wu · 도약 0.70 · 사선 -0.62 · 2타 +0.35s stun 2.0s · 비대상 무피해) · L09 아린(1.9/3.8 · 적중 2 · 흡인 1명 kbv[0,-2.6] · 앵커 0.505)
  - L10 아린 리더(현자 아린 · 대마법사 · 168cm) + 지인 할인 0.9 (귀환 36 · 순간이동 90 · 젤 27,000 · 세공석 27,000 · 장신구 36,000 · 데이 45,000) · L11 루멘 ×2 (슬라임 22 · 대족장 380 · mult 2) · L12 말풍선 스태킹 (2개 · 겹침 0 · +30px) · L13 영웅 서사 16 / 카드 16 / 하단 16·3·5·8
  - L14 ②-보스룸 피의 모르가스 강타 통일 (구형 원판 0 · 예고 링 · 반경 1.7/지름 3.4 · 플립북 16f size 3.4wu · 균열 데칼 내용 3.4wu · 0.208s)
  - L15 콘솔 오류 0 · L16 HTTP 404 0
