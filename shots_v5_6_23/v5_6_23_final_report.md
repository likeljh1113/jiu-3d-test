# 《JIU ONLINE》 3D v5.6.23 — 최종 검수 보고 (0 크레딧)

- 라이브: https://likeljh1113.github.io/jiu-3d-test/ · **v5.6.23** · **LIVEPASS True 11/11** (index sha1 `3eb34bc5d033…` 로컬=라이브 일치)
- gh-pages 슬림 **258.0MB** (`index.html` · `assets/` · `names_800.json` · `.nojekyll` · **`shots_v5_6_23/` 1폴더** · `shots_v5_6_22` 제거 · `_work`·`_syntax.html` 제외) · 1차 `b9edf90` → 최종 `55694c9`
- 로컬 Playwright 전수: **26/26 PASS** (75~84s · 페이지 오류 0 · 404 0)
- 최종 보드: `shots_v5_6_23/v5_6_23_board.png` (1900×3271, 3,871,918B)
- `0 크레딧` — Tripo 0 · images 0 · videos 0 (전부 로컬 결정적 처리)

---

## 1. 세이렌 — 맨손 신규 GLB + 독립 쌍단검 2자루 역수(reverse-grip)

### 1-1. 모델 교체 (`assets/seiren_h35_opt.glb`)
- 자산: `work/aden-idle-rpg/tripo_20261231_batch_8/opt/seiren_barehand_h35_opt.glb` (1,103,384B · 19,080 tris · 65본 · 1.10MB)
- 구 자산 백업: `shots_v5_6_23/backup/seiren_assets/seiren_h35_opt_v5622.glb` (내장 쌍단검 1,059,320B · 18,552 tris)
- MODELS 실측: `nativeH 0.981` · **`halfW 0.359 → 0.258`** (bbox 실측 0.253/0.254) · `base 1.069` · `cm 171`
- HD 근접 텍스처: raw `seiren_barehand_h35_20k_rigged.glb` 4096 baseColor → 2048 WebP q84 (`assets/hd/seiren_basecolor_hd.webp` 217,210B) + `assets/hd/manifest.json` seiren entry/version v5.6.23 갱신 (구 파일은 backup 보존)

### 1-2. 역수(reverse-grip) 독립 쌍단검 — `SEIREN_REVERSE_GRIP` (v5.6.23 신규)
기존 `assets/weapons/dagger_opt.glb` 2자루를 `mixamorig:RightHand` / `LeftHand` 본 소켓(`v561BoneSocket` 방식 · `attachJobWeapon`)에 부착. `JOB_WEAPON.seiren = 'dual'` 추가 · 메쉬 정점 회전은 하지 않음(v5.6.18 P0 #66724·2651 정신 유지).

| 손 | dir (칼끝 방향 · root 공간) | flat 힌트 (칼날 면) | off (손바닥 중심) | quat |
|---|---|---|---|---|
| RightHand | `[-0.34, -0.78, -0.52]` | `[-0.55, 0.20, 0.81]` | `[-0.012, -0.034, 0.008]` | `[-0.370, -0.1833, …]` |
| LeftHand | `[+0.34, -0.78, -0.52]` | `[+0.55, 0.20, 0.81]` | `[+0.010, -0.034, 0.008]` | 대칭 |

- scale 0.32 · 길이 0.32 · 손 본–칼자루 거리 **0.0369 / 0.0363** (손바닥 중심) · `grip:'reverse'`
- 검증 API `A.v5623().seiren.weapons` (2자루 · bone RightHand/LeftHand · ready ✓ · bladeDirRoot · tipRoot/pommelRoot) · `RIG_TEMPLATES.seiren.info.seirenReverseGrip`
- 회전 클램프 경고: gallery 기본 자세는 세이렌 고유 전투 스탠스(양팔 측면으로) → 칼끝이 아래·바깥·앞으로 읽히며, 손(fist)이 자루 중앙을 잡고 칼끝이 새끼손가락 쪽으로 나온다.

### 1-3. 신규 맨손 모델 전용 웨이트 보정 — `fixSeirenClothWeights` (교체 · 0 크레딧)
신규 Tripo 자동 리깅 실측 문제:
1. 왼쪽 스커트·옆 코트 패널(y 0.15~0.50 · |x| 0.10~0.25) ~611정점이 `LeftHandRing3`·`LeftHandPinky3` 에 0.6+ 로 물림
2. 허리·스커트 일부가 `LeftArm/RightArm` 0.40~0.93 · 사이드 코트 패널 아래는 `RightUpLeg 0.7 + Arm 0.3` 블렌드
3. **등 뒤 망토는 어깨에서 등 전체를 덮는 «숄더 케이프»**(y 0.19~0.84 · z<0)인데 `Arm 0.55 + Shoulder 0.41` 로 물려 팔을 들면 날개처럼 들림
4. 모델이 좁아져(실측 halfW 0.258 · 구 0.359) 기존 v5.0 상자(|x|≤0.275 · y≤0.80)를 그대로 쓰면 진짜 팔·어깨를 덮어씀

| 규칙 | 판정 | 정점 수 |
|---|---|---|
| ① 진짜 손 강체 | `handW ≥ 0.5` · `y ≥ 0.44` · 손 뼈 축(손목→중지뼈 연장) 거리 **≤ 0.06** → Hand 본 100% | **407** (L 191 · R 216) |
| ② 숄더 케이프 | `y 0.14~0.88` · `z < 0.021`(또는 z<0.03 & 팔 축 0.09 밖) · `|x| ≤ 0.24` · 팔/어깨 웨이트 ≥0.04 → 높이 그라디언트 Spine2(y≥0.76)↔Spine1(0.60)↔Spine(0.42)↔Hips+UpLeg(y≤0.28) | **5,029** |
| ③ 허리·스커트 천 | `y 0.14~0.60` · `|x| ≤ 0.28` · armW 0.40~0.93 → Hips/UpLeg/Spine · armW 0.04~0.40 & 다리 본 0.10 밖 → 천 재배정 | **815 + 312** |
| ③b 다리 팔 블리드 | 다리 본 0.10 안(UpLeg 0.45~0.68 + Arm 0.19~0.31) → 팔 본 웨이트만 제거·재정규화 | **154** |
| 불변 | 손·장갑(armW≥0.93) · 상체/팔(z≥0.021 & 팔 축 0.09 안) · 머리카락(팔 웨이트 0) · y>0.60 팔 | 그대로 |

- 결과: 회전·공격(3타) 자세에서도 망토·스커트가 팔을 따라 들리지 않음 · **소매/망토 찢어짐 0%** · `A.v5623().seiren.{clothReassigned, clothFarFixed, armBleedFixed, capeFixed, daggerRigid}` 로 실측 고정.

### 1-4. 인게임 캡처 (세이렌 — 갤러리 근접 · `shots_v5_6_23/raw/`)
- BEFORE: `shots_v5_6_18/raw/_big_after_front.png` · `_big_after_side.png` (v5.6.22 내장 쌍단검 · 전진 그립 · 거대 곡도)
- AFTER 풀샷 4방향: `seiren_after_full_{front,sideR,back,sideL}.png` (galZoom 1.25)
- 확대 4방향(최대 확대 galZoom 0.60 · 2× DPR · HD 2048): `seiren_after_zoom_{front,sideR,back,sideL}.png`
- **양손 초근접 크롭**: `seiren_after_hand{R,L}_{front,sideR,back,sideL}.png` (520×520 · 손 뼈 gripRoot 기준 크롭)
- 포즈 프리즈: `seiren_after_{move_front, move_sideR, atk0_front, atk1_front, atk2_front, atk2_sideR}.png` (`A.debugMotionFreeze`)
- 정직 기록: 3타 프리즈에서 보이는 검은 삼각형은 **공격 슬래시 트레일 이펙트**이며 망토 찢어짐이 아님(망토는 정상 낙하). 앞모습에서 양옆에 보이는 청록색 면은 신규 모델 숄더 케이프의 안쪽 라이닝(DoubleSide)임.

---

## 2. 신규 전용 3D GLB 7종 — 재활용 해제 · 인게임 전면 교체

| ENEMY_DEFS 키 | 이름 | MODELS 키 | cm · base(×) | halfW | tris / bytes | 본 | MOTION | 맵 | lv · hp · atk |
|---|---|---|---|---|---|---|---|---|---|
| lighthouse_keeper | 등대지기 | lighthouse_keeper | 248 · **1.550** | 0.308 | 19,654 / 1,137,172 | 66 | soldier | 1.4 끝없는 대교 (`bridge`) | 13 · 2,900 · 16 |
| bugbear_warlord | 버그베어 우두머리 | bugbear_warlord | 280 · **1.750** | 0.418 | 19,200 / 1,221,532 | 65 | boss | 1.5 관문길 (`highway`) | 22 · 2,400 · 19 |
| skeleton_lancer | 해골 창병 | skeleton_lancer | 190 · **1.188** | 0.279 | 19,514 / 1,106,920 | 65 | lancer | 1.5 관문길 · ② 성채(비밀석실) · ③ 백은 · 3.5 벚꽃길 | 22 · 691 · 13 |
| mist_fae | 안개 요정 | mist_fae | 135 · **0.844** | 0.418 | 19,678 / 1,092,072 | 65 | seiren | ④ 요정의 안개숲 (`fairy_forest`) | 36 · 1,180 · 15 |
| crystal_sprite | 수정 정령 | crystal_sprite | 110 · **0.688** | 0.393 | 19,904 / 1,014,236 | 65 | boss | ④ 요정의 안개숲 | 38 · 1,450 · 16 |
| briar_golem | 가시 덩굴 골렘 | briar_golem | 215 · **1.344** | 0.459 | 18,372 / 1,248,072 | 65 | boss | ④ 요정의 안개숲 | 41 · 2,450 · 20 |
| grove_warden_boss | 숲의 수호자 (BOSS) | grove_warden | 285 · **1.781** | 0.264 | 19,898 / 1,201,108 | 65 | boss | ④ 요정의 안개숲 | 46 · 26,000 · 48 |

- 아이템 `ENEMY_DEFS`: `model` = 자기 전용 키(재활용 해제: cursed_knight → lighthouse_keeper · bugbear → bugbear_warlord / briar_golem · skeleton_soldier → skeleton_lancer · dark_elf → mist_fae · slime → crystal_sprite · treasure_warden → grove_warden) · **`scale: 1.0`** (배율은 MODELS.base = 실측 cm/160) · **`grade` 제거**(원본 Tripo 텍스처 보존 · 변종 컬러 그레이딩 제거) · tint 는 미세 중립값 · 하이라이트/rim/aura/emissive/metal/roughness/드롭표는 유지.
- `MOTION_CLASS`: lighthouse_keeper 'soldier' · bugbear_warlord 'boss' · skeleton_lancer 'lancer' · mist_fae 'seiren' · crystal_sprite 'boss' · briar_golem 'boss' · grove_warden 'boss' (기존 재활용 모델 계열 승계).
- **skeleton_lancer 장창**: `JOB_WEAPON.skeleton_lancer = 'spear'` → `assets/weapons/spear_opt.glb` 를 RightHand 에 표준 부착(ready ✓ · `A.v5623().spawnedWeapons` 실측).
- 맵 사전 로드 갱신: bridge `['lighthouse_keeper']` · highway `+= skeleton_lancer, bugbear_warlord` · catacomb/silver_citadel/cherry_path `+= skeleton_lancer` · fairy_forest `= ['mist_fae','crystal_sprite','briar_golem','grove_warden']`.
- MODELS/MODEL_KEYS/RIGGED_KEYS 7키 추가 · 자산 `assets/{key}_h35_opt.glb` 7종.
- 실게임 출현 캡처(저장 데이터 시드 · 실제 전투 화면 1280×720 · 560×560 크롭): `enemy_{lighthouse_keeper,bugbear_warlord,skeleton_lancer,mist_fae,crystal_sprite,briar_golem,grove_warden}.png` + `_full.png` · `A.debugSpawnVariant` 실측 base·scale·rig(65/66본)·screenH.

---

## 3. `1.5 서단 대교` (gateway_v4 · #68977 · 2688) — X-ray 확장

- 요청: "앞쪽 난간 띠(`rows 2019–2056`)는 노란색 X-ray(`walk=255 + shade_occl=170`)지만, 그 위로 솟아 있는 화로 기둥 윗부분(왼쪽 빨간 원)과 사각 기둥 윗부분(오른쪽 빨간 원)이 아직 빨간색(`walk=0`)으로 막혀 있다." → "화로 기둥 윗부분 + 사각 기둥 윗부분까지 노란색 X-ray(`walk=255 + shade_occl=170`)로 확장하고, 난간 아래 앞벽·아치·물속 기둥·해자 물만 `walk=0 + shade_occl=0`으로 유지한다."
- 처리 스크립트: `shots_v5_6_23/build_gateway_xray_v5623.py` (구 백업 → 결과 · 불변식 assert · 정본 사본 저장)

| 항목 | 값 |
|---|---|
| 화로 기둥 상단 (박스 rows 1990–2018 × cols 95–140) | **895 px** · bbox cols 95–137 · rows 1994–2018 · walk255 895 / shade170 895 |
| 사각 기둥 상단 (박스 rows 1990–2018 × cols 285–327) | **432 px** · bbox cols 288–323 · rows 2007–2018 · walk255 432 / shade170 432 |
| 변경 픽셀 합계 | **1,327 px** (그 외 변경 0) |
| 난간 띠 (rows 2019–2056 × cols 0–359) | 13,680 px 유지 (불변) |
| 그 밑 앞벽·아치·물속 기둥 (`under_railing_walk0_px`) | 113,097 px 중 **변경 0** |
| rows 1993 위 변경 | **0 px** · 상판 row 2000 전 구간 walk 255 ✓ |
| 노란 픽셀 총합 | 258,075 → **259,402** (+1,327) |
| 불변식 `walk=0 ∩ shade_occl>8` | gateway_v4 **0 px** · 8개 맵(bridge_v1·cherry_v3·fairy_v2·gateway_v4·highway_v2·island_v2·silver_citadel·silver_v4) 전부 **0** |
| 마스크 sha16 (walk / shade) | before `443bba12328de794` / `d8c41cd30343dfb5` → after `facf68ae7c427a15` / `1e9fda3fdce1848c` |
| 라이브 파일 | `assets/maps/gateway_v4/{walkable_mask.png, shade_occl_mask.png}` · `MASK_SRC.ver 5622 → 5623` (6맵: island·highway·bridge·silver_citadel·cherry_path·fairy_forest) |
| 정본 사본 | `work/aden-idle-rpg/map_15_gateway_v4_v5623_west_bridge_xray/{walkable_mask_v5623.png, shade_occl_mask_v5623.png, changed_px_mask.png, build_report_v5623.json, west_bridge_xray_{before,after}.png}` |
| 백업 | `shots_v5_6_23/backup/gateway_v4_masks/{walkable_mask.png, shade_occl_mask.png}` (v5.6.22) |
| 보고서 | `shots_v5_6_23/gateway_xray_v5623_report.json` · 보드용 오버레이 `raw/gw_west_bridge_xray_{before,after}.png` (3016×995 · AFTER 초록 박스) |

게임 내 실측 (`v5621MaskProbe`, highway 기준 · 로컬=라이브 동일):
- 화로 기둥 상단 (0.02746, 0.84428) → **walk 1 · shade 0.667 (170/255)** · 사각 기둥 상단 (0.07221) → **walk 1 · 0.667** · 난간 띠 (0.04735, 0.85648) → 1 · 0.667 · 상판 row 2000 → 1 · 0
- 난간 아래 앞벽 (116, 2065) → **0 · 0** · 아치 밑 (200, 2085) → **0 · 0** · 해자 물 아래 (200, 2100) → **0 · 0**
- 실게임 화면: `raw/gw_v5623_west_bridge_game_full.png` (로컬) · `shots_v5_6_23/live_v5623_gateway.png` (라이브)

---

## 4. 검증

### 4-1. 로컬 Playwright — `shots_v5_6_23/verify_v5623.py` · **26/26 PASS** (`v5623_verify_report.json`)
- B01 버전/배지/타이틀 v5.6.23 · B02 MASK_SRC 6맵 5623 · B03 부팅 errors 0
- S01 세이렌 MODELS 실측(1103384B·19080·0.981·0.258) · S02 웨이트 카운트(815/312/154/5029 · rigid 407=L191+R216) · S03 reverseGrip(소켓·dir·scale) · S04 2자루(dual · reverse · ready · len 0.32 · handDist 0.037 · bladeDir 좌우 대칭)
- E01 MODELS 7종 표 · E02 ENEMY_DEFS 7종 전용·scale 1·grade null · E03 MOTION_CLASS · E04 맵 사전 로드
- M01 bridge/catacomb/highway/fairy_forest 로드(65/66본) · E10 7종 실출현(debugSpawnVariant · base/scale/grade/rig/screenH) · E11 창병 spear RightHand ready
- G01 gateway 마스크 프로브 8점(위 실측표) · B04 errors 0 · 404 0

### 4-2. 라이브 (GitHub Pages) — `shots_v5_6_23/live_v5623.py` · **LIVEPASS True 11/11** (`live_v5623_report.json`, 25.2s)
- L01 index sha1 `3eb34bc5d03399f1db54ec5b3f2e176f8741c020` 로컬=라이브 (대기 17s) · L02 자산 22종 200 · L03 변경 자산 11종 sha 일치(세이렌+신규 7종 GLB·HD webp·gateway 마스크 2) · L04 `shots_v5_6_22`·`shots_v5_6_21` 404(슬림 확인)
- L05 라이브 부팅 v5.6.23(타이틀·배지·kicker·maskVer 5623·errors 0) · L06 세이렌 역수 실측(웨이트 5종 수치·dual 2자루 reverse·handDist 0.037) · L07 신규 7종 defs · L08 ENEMY_DEFS 전용·grade null·맵 로드 · L09 서단 대교 마스크 프로브 7점(화로·사각 상단 1/0.667 · under 0/0) · L10 errors 0 · L11 404 0

---

## 5. 변경 파일 · API · 배포

- `index.html` (2,128,706B · v5.6.22 백업 `backup/index_v5622_before.html`): 버전 4곳 · MASK_SRC ver 6곳 · MODELS.seiren 교체 + 신규 7종 · MODEL_KEYS/RIGGED_KEYS · ENEMY_DEFS 7종 · MOTION_CLASS · MAP_DEFS.models 6곳 · `JOB_WEAPON.seiren` / `skeleton_lancer` · `SEIREN_REVERSE_GRIP` + `v5623GripQuat` + `attachJobWeapon` 역수 분기 · `fixSeirenClothWeights` 교체 · `A.v5623` 신규 검증 API
- 자산: `assets/seiren_h35_opt.glb` 교체 · `assets/{lighthouse_keeper,bugbear_warlord,skeleton_lancer,mist_fae,crystal_sprite,briar_golem,grove_warden}_h35_opt.glb` 신규 · `assets/hd/seiren_basecolor_hd.webp`·`manifest.json` · `assets/maps/gateway_v4/{walkable_mask.png, shade_occl_mask.png}`
- `A.v5623()` 반환: `version·title·badge·kicker·map·errors·mapMaskVer·seiren{model, clothReassigned, clothFarFixed, armBleedFixed, capeFixed, daggerRigid, reverseGrip, weaponKind, weapons[], jobWeapon}·spawnedWeapons[]{kind, weapons[{asset,bone,ready,grip}]}·newModels[7]·enemyDefs[7]·mapModels`
- gh-pages 슬림 커밋: `b9edf90` (v5.6.23 1차 · 258.0MB) → **`55694c9`** (최종 · 본 보고서·최종 보드 3,871,918B·live 산출물 추가)
- 로컬 `main` 커밋: `43ab7e4` (로컬만 — `origin/main` 은 이전 2.06GB 이력으로 HTTP 413 상태라 푸시 미시도)
- 2D v90 미니앱 `mini-apps/aden-idle-rpg/index.html` 무수정 · 새 localStorage 키 0

## 6. 정직 기록 · 남은 것
- `patch_5623.py` 는 최초 1회 패치 스크립트(세이렌 MODELS·7종·버전·마스크 ver·A.v5623 골격)이며, 이후 `fixSeirenClothWeights` 를 숄더 케이프 척추 그라디언트·팔 블리드 제거로 보완한 최종본은 `index.html` 에 직접 반영되어 있다(스크립트 재실행용으로는 최신 함수 본문 반영 필요).
- `crystal_sprite` MOTION_CLASS 는 'boss' 로 선택(기존 slime 은 리깅이 없어 계열 계승이 없었음 — 원본이 수정 크리스털 골렘 형태라 boss 모션 채택).
- `grade` 를 제거했으므로 이 7종에는 기존 변종 컬러 그레이딩(어둡게·색조)이 적용되지 않는다(원본 Tripo 텍스처 그대로).
- `lighthouse_keeper` 는 1.4 끝없는 대교(`bridge`) 맵 전용이며 1.5 관문길에는 배치되지 않는다(원래 cursed_knight 재활용도 bridge 로드 목록에만 있었음).
- 세이렌 갤러리 기본 자세(전투 스탠스)에서 정면으로 보면 숄더 케이프 안쪽 라이닝이 양옆에 청록색으로 보인다 — 모델 원본의 숄더 케이프 구조이며 찢어짐이 아니다.
