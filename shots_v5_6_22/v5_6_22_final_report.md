# 《JIU ONLINE》 3D v5.6.22 — 최종 검수 보고 (0 크레딧)

- 라이브: https://likeljh1113.github.io/jiu-3d-test/ · **v5.6.22** · LIVEPASS **True 8/8**
- gh-pages: 슬림 **235.4MB** (`index.html` · `assets/` · `names_800.json` · `.nojekyll` · **`shots_v5_6_22/` 1폴더**) · `shots_v5_6_21` 제거 · 구 자산 4종(island_v5_6_10 · island_v3_4x4 · maps/highway_v2 · maps/silver_citadel) 제외 · gh-pages 최종 `cd7af9e` (`5ce51e1` 배포 → `1415c4f` 라이브 산출물 → `cd7af9e` 최종)
- 로컬 Playwright 전수: **26/26 PASS** (정적 11 · 브라우저 15) · 페이지 오류 0 · 404 0 · 새 localStorage 키 0
- 최종 보드: `shots_v5_6_22/v5_6_22_board.png` (1900×3050, 2,951,301B)
- `0 크레딧` — Tripo 0 · images 0 · videos 0 (전부 로컬 결정적 처리)

---

## 1. ③ 백은의 성채 — 남문 수직 석교 교정본 반영

정본 `work/aden-idle-rpg/map_03_silver_south_bridge_fix/silver_south_bridge_fixed.png`(1,696×954 · 크롭 원점 마스터 +(1920,1422))를 `south_bridge_alpha_mask.png`로 **alpha-blend** 해 11×11 마스터에 얹었다.

| | 값 |
|---|---|
| 마스터 in → out | `silver_11x11_master_4224x2376.png` (sha16 `1a6afe1b98aa15f0`) → `map_03_silver_south_bridge_v5622/silver_11x11_master_v5622_4224x2376.png` (sha16 `5f2d5d49c40859d1`) |
| 변경 bbox (마스터 px) | **1920..2289 · 2142..2375** · 82,448 px (alpha 밖 변경 **0 px**) |
| 영향 타일 | **r10_c6**(도시 타일) · **r11_c6**(외곽 타일) → 라이브 `tile_r9_c5.webp` · `tile_r10_c5.webp` 재슬라이스 (2,464×1,386 WebP q90 m6 · 204,956B / 154,734B) |
| 마스크 재작성 | `walk_mask_4224x2376.png` · `shade_occl_mask_4224x2376.png` · `water_flow_4224x2376.png` · `alive_mask_4224x2376.png` (영역 R = x 1920..2290 · y 2142..2376 전수 재계산, 나머지는 기존 그대로) |
| 라이브 반영 | `assets/maps/silver_v4/{tile_r9_c5,tile_r10_c5,walkable_mask,shade_occl_mask,minimap,mask_meta}` |

### 마스크 규약 실측 (영역 R)
- **상판 + 문길** = walk **255** · shade **0** — 20,200 / 20,200 px (100%)
- **좌·우 발루스트레이드 난간 띠** (레일 + 위·아래 기둥 4쌍) = walk **255** + shade_occl **170** (반투명 X-ray) — 9,336 / 9,336 px (100%)
- **해자 물** = walk **0** · shade **0** · water_flow **255** — 7,876 / 7,876 px (100%, 난간 밑 336 px 는 난간이 우선)
- 상단 띠(crop y 720..737) = 기존 성벽 하단 walk=0 띠 연속 (문길 복도 x 157..245 만 255 · 1,584 px)
- **불변식 walk=0 ∩ shade>8 == 0 px** (6맵 전체 0) · **BFS 문길→남단 3/3 통과** (중앙·서단·동단)
- 게임 내 실측(`v5621MaskProbe`): 상판 (0.5007, 0.947) walk 1 shade 0 · 왼 난간 (0.4896) walk 1 shade 0.667 · 오른 난간 (0.5149) walk 1 shade 0.667 · 물 (0.4711, 0.9806) walk 0 shade 0 · occlK 0.50 → X-ray 발동 실측

### 정직 기록
- **2653 SAFE BLEND 띠는 미반영**: `safe_blended_result.png` 의 세로 밴드(마스터 x 3012..3146 · y 1422..2376)와 가로 밴드(y 2125..2194)는 남문 석교 교정본의 alpha 밖(alpha=0)이라 이번 반영에 포함되지 않았다(별도 정본 · 브리프에 없음). 필요하면 후속 버전에서 c8·c9 r7~r11 타일과 함께 반영 가능.
- `water_flow` 는 3D 대륙 맵 마스크 로더가 읽지 않는다(v5.6.21 부터 `walkable_mask.png` · `shade_occl_mask.png` 만 로드) — 정본 폴더(`map_03_silver_south_bridge_v5622/masks/`)와 타일별 파일에만 보관.

---

## 2. 전 교량 X-ray 난간 규약 (#68616 · #68627)

철칙: **앞쪽 난간 띠 = walk=255 + shade_occl=170 (반투명 X-ray)** · **그 밑 앞벽·아치·기둥·물 = walk=0 + shade_occl=0** · 불변식 `walk=0 ∩ shade>8 == 0 px`.

| 교량 | 처리 | 실측 |
|---|---|---|
| ③ 백은 남문 석교 (수직) | 좌·우 난간 띠(레일+기둥) X-ray · 해자 물 walk=0 · (위 1절) | 9,336 px X-ray · 7,876 px 물 |
| ① 태초의 섬 석조 대교 (수직) | 좌·우 난간 띠 10개(레일 2 + 기둥 8) → walk255+shade170 · 물속 교각 2기(버트리스) → walk0+shade0 · 물 shade 정리 | 난간 19,232 px · 교각 8,162 px · 물 20,585 px 정리 · BFS 북→남 통과 |
| 1.5 관문길 시내 목교 1 (대각 NW→SE) | 앞(남서) 난간 띠 = X-ray(walk255+shade170) · 뒤(북동) 난간 띠 = walk0+shade0 · 상자 안 물 walk0 | 앞 2,576 px · 뒤 2,331 px · 물 2,550 px · BFS 통과 |
| 1.5 관문길 시내 목교 2 (대각 NW→SE) | 〃 | 앞 2,537 px · 뒤 2,771 px · 물 2,993 px · BFS 통과 |
| 1.5 서단 대교 (수평 · v5.6.21 교정) | **유지** (rows 2019–2056 × cols 0–359) | 13,680 px · 그 밑 2057–2139 walk0/shade0 유지 |
| 🌉 끝없는 대교 11×1 (v5.6.21) | **유지** | rows 132–136 X-ray 17,567 px |

- **해석 기록(수직·대각 교량)**: ①③ 처럼 수직으로 놓인 다리는 좌·우 난간이 모두 작업대 가장자리와 겹치므로 **양쪽 난간 띠**를 X-ray 로, 대각 목교는 1.5 서단 대교와 같은 원칙으로 **앞(카메라 쪽 = 남서) 난간만 X-ray · 뒤 난간은 차단**으로 정리했다. 게임 내 프로브로 4곳 모두 확인(B06·B08).
- **대륙 6맵 그늘·가림·X-ray 활성**: `updateOcclusion` 의 `on` 조건에 `isContMap(state.map)` 추가 — v5.6.21 까지 끝없는 대교·벚꽃길·안개숲 맵에서 X-ray/가림이 꺼져 있던 것을 수정(끝없는 대교 난간에서 occlK 0.667 실측).

---

## 3. 보스 리스폰 쿨타임 — 2D v90 정본 `BOSS_ZONE_RESPAWN_SEC`

- **2D v90 미니앱**(`mini-apps/aden-idle-rpg/index.html`) **무수정** — `BOSS_ZONE_RESPAWN_SEC = { 1: 7200, 2: 14400, 3: 28800, 4: 57600, 5: 115200, 6: 230400, 7: 14400, 8: 57600 }` 정본 그대로임을 런타임(`__jiu.v90.res().sec`)·정적으로 확인.
- **3D 대륙 필드 보스 6종**에 적용 (`work/aden-idle-rpg/index_before_v31.html` 정본 표 그대로 · `1지역 2시간 → 6지역 64시간`, ×2배):

| 맵 | 보스 | role | 쿨타임 |
|---|---|---|---|
| ① 태초의 섬 | 고블린 대족장 | mini_boss | 2시간 (7,200초 · 1지역 tier) |
| 🌉 끝없는 대교 C6 | **등대지기** | mid_boss | 2시간 (7,200초) |
| 1.5 관문길 | 버그베어 우두머리 | mid_boss | 2시간 (7,200초) |
| ③ 백은의 성채 | 킹 버그베어 | region_boss | 8시간 (28,800초 · ③ 지역 tier) |
| ③ 백은의 성채 | 잔월의 심판관 모르가나 | mid_boss | 2시간 (7,200초) |
| ④ 요정의 안개숲 | 숲의 수호자 | region_boss | 16시간 (57,600초 · ④ 지역 tier) |

구현:
- `const BOSS_ZONE_RESPAWN_SEC` (2D 정본) · `CONT_BOSS_TIER = { island:1, catacomb:2, silver_citadel:3, fairy_forest:4 }` · `contBossRespawnSec / contBossCdRemainMs / fmtBossDur / contBossNextText`
- **처치 기록**: `killEnemy` 의 `e.contBoss` 분기 → `save.contBossCd[map:kind] = now + sec*1000` + `saveNow()` + 배너 `🏆 등대지기 격파! — 다음 출현 ⏳ 2시간 후`
- **localStorage 저장/복원**: 기존 `jiu3d_v5_save` 안 `contBossCd` 서브객체 1개 (새 키 0) · `loadSave` 에서 정리 · `initContBosses` 가 남은 쿨타임만큼 `respawnT` 로 시작 · 사망 외 제거(텔레포트 정리 등)는 쿨타임 없이 2초 뒤 재출현
- **월드맵/보스 안내**: 핀 라벨 `⏳ 등대지기 1시간 59분 후` / `💀 … 출현 중` · 구역 패널 `.wm-boss-cd` · 월드맵 하단 안내 · 처치 배너

실측 (B11–B14):
- 등대지기 격파 → `contBossCd["bridge:lighthouse_keeper"]` Δ **7200.0초** · `remainMs 7,198,216` · 슬롯 `respawnT 7199.88` · 배너 문구 확인
- 월드맵: 핀 `⏳ 등대지기 1시간 59분 후` · 패널 `⏳ 등대지기 · 다음 출현 1시간 59분 후` · 하단 `… · ⏳ 등대지기 1시간 59분 후`
- 새로고침 후: `respawnT 7,179.69` · `remainMs 7,176,584` · 보스 미출현 (영속 확인)
- 쿨타임을 1.2초 뒤로 재설정 → 만료 후 등대지기 재출현 확인

---

## 4. 버전 · 검증 · 배포

- 버전 `v5.6.21 → v5.6.22` (`title` · `hud-badge` · `sheet-kicker` · `updateZoneUi` · `A.v5622`) · `MASK_SRC` `ver: '5621' → '5622'` (6맵 마스크 캐시 버스팅)
- 검증 API: `A.v5622()` (version·maskVer·bossRespawnSec·contBosses·worldmapBossText·occlusionOn·errors) · `A.v5622KillContBoss(kind)` · `A.v5622ContBossSlots()` · `A.v5622SetBossCd(map, kind, untilMs)`
- 로컬 26/26 PASS: S01~S11(정적) · B01~B15(브라우저)
- 라이브 LIVEPASS True 8/8: index sha1 `048a2c55cbc0560b93981f4ed97f4fad5070fb59` 일치 · 자산 28/28 200 · 변경 마스크·타일 8/8 sha 일치 · 마스크 프로브 9/9 · 오류 0 · 404 0 · `shots_v5_6_21`·구 자산 4종 404
- **gh-pages**: `5ce51e1` (232.1MB · index+assets+names_800+shots_v5_6_22) — 이전 `shots_v5_6_21` 제거 · 구 자산 4종 제외
- **main 브랜치 기록**: 로컬 main 에 v5.6.22 커밋(18b9329) — GitHub 원격 main push 는 413(Payload Too Large, 로컬 히스토리 2.06GB)로 거부되어 **원격 origin/main 은 c840f37(v5.6.20) 그대로** (v5.6.21 커밋 4개도 원격 main 미반영 상태). 라이브 서비스는 gh-pages 로 정상.
- 산출물: `shots_v5_6_22/` (보드 · verify/live 리포트 · 스크립트 · raw 캡처 · backup · `_work` 검수 크롭) + 정본 `work/aden-idle-rpg/map_03_silver_south_bridge_v5622/` · `work/aden-idle-rpg/v5622_bridge_xray/`
