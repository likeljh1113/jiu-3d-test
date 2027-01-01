# 《JIU ONLINE》 3D · v5.6.36 최종 보고 (2027-01-01)

**한 줄 요약**: 카리나 지팡이 전환(#78925) · 심연 오우거 약탈왕(영웅) 정식 편입 + 고유 「심연의 분쇄격」 · 루멘 몹 28변형 0크레딧 무기 소켓 · 망토 바람 GLSL 셰이더(#79054) · 엘린 에메랄드 그린 망토(#79294) · 던전 라벨 실시간→MM:SS(#79215) · 새로고침 던전/마지막 맵 복귀(#79226·#79490) · AUTO ↑ = AUTO 정지(수동)(#79419·#79433) · 충돌 마스크 대형 PNG 다운스케일 로드(#79577·#79602) — **전부 0 크레딧** (Tripo 0 · images 0 · videos 0).

- 로컬 검증: **LOCALPASS 42/42** (`verify_v5636.py --part=1` 37체크 + `--part=2` 5체크, `shots_v5_6_36/verify_v5636_report.json`)
- 라이브 검증: **LIVEPASS 42/42** (`shots_v5_6_36/live_v5636_report.json`, 2027-01-01 13:01 · https://likeljh1113.github.io/jiu-3d-test/ · index sha1 `77a5bc91950de3ca782d8a888b0b3a0781917751` · gh-pages `fc53868`) — 콘솔 오류 0 · 404 0 · 셰이더 오류 0
- 보드: `shots_v5_6_36/v5_6_36_board.png` (2400×5012, read_file 눈검수 완료)
- 버전: `ASSET_VER = 5636`, `3D · v5.6.36`, `《JIU ONLINE》 3D · v5.6.36 · 〈맵〉`

## 1) 이번 판 반영 내역

### ① 카리나 무기 'sword' → 'staff' (#78925)
- `JOB_WEAPON.karina = 'staff'` — 기존 `assets/weapons/staff_opt.glb`(청록 오브 지팡이 · 카리나 색감과 일치) 0크레딧 재사용. 기본·갤러리·D안·인게임 모두 `jobWeaponOf('karina')` 공통 경로라 한 줄 전환으로 전부 반영.
- 검증: B02 기본 / B03 인게임 / B04 갤러리 클로즈업 / B05 D안 — 모두 `kind: staff, asset: staff, source: glb, ready/filled: true, bone: RightHand`.

### ② 심연 오우거 약탈왕 — ❤ 영웅(Epic) 플레이어블 영웅 정식 편입
- 키 `abyssal_ogre_king` (몹 키와 동일 · kartoon 선례). `MODELS.abyssal_ogre_king.grade 'monster'→'epic'`, `NAMED_MODEL_KEYS` · `HD_SKIP_KEYS` · `FUSION_2D_KEYS`+`FUSION_2D_META` · 갤러리 칩 `약탈왕`(45종) · `NAMED_DEFS.epic` `{이름: 심연 오우거 약탈왕, 성별 m, 260cm, 종족 오거, 칭호 심연의 약탈왕, 직업 약탈왕}`.
- 3D GLB: 기존 `assets/abyssal_ogre_king_h35_opt.glb` 재사용 (tripo_20270101_lumen_f45_unarmed_4/opt 와 sha1 `8a297c48…` 일치 확인).
- 2D 자산(0 크레딧 로컬 산출물 복사): `assets/portraits/abyssal_ogre_king.webp`(512², 64,752B) · `assets/fullbody_2d/fb_abyssal_ogre_king_cutout.webp`(864×1152 RGBA, 533,806B · meta `{cx:0.4942, bot:0.0599, ch:0.8472, cw:0.8623}`) · `assets/vfx/ogre_king_crush_sheet_4x4.webp`(1024², 530,184B) · `assets/vfx/ogre_king_crush_decal.webp`(1024², 838,174B) · `assets/icons/ogre_crush.webp`(256², 66,762B · 시트 f4에서 파생).
- 고유 스킬 「심연의 분쇄격」: `HERO_ACTIVE_SKILLS.ogre_crush` `{slot:0, unique:true, name:'심연의 분쇄격', mp:30, cdMs:20000, color:'#2dd4bf', kind:'crush', mult:0.82, splash:1.35}` · `HERO_SKILL_ORDER` · `heroSkillSlots` = 고유 1 + 스킬북 잠금 3 · `V5631_UNIQUES` 편입 · `_v5628FlipSkill`의 `kind==='crush'` 경로 · `dealAllyHit` 캐스팅 체인에 `v5636OgreCrush`.
- **판정 (실게임 dealAllyHit 경로 실측 · B18)**: 반경 1.35wu(지름 2.7wu) · 주 대상 100% + 범위 내 적 82%(±8% 난수, 실측 48→38~41) · 넉백 4.6wu/s×0.20s · 경직 0.5s · 히트스톱 0.09s · 범위 밖 적 제외(3마리) 확인.
- **VFX (B19)**: 4×4 손그림 플립북 16f·24fps·0.667s·지면 앵커 y 0.62 (t=0 f0 rect(0,0.75) / 0.125s f3 / 0.167s f4 / 0.333s f7) · 1:1 심연 균열 데칼(내용 bbox 93.0% → 지름 2.7wu = 판정 반경 1.35wu · scale 2.9032) 0.167s 등장·~1.45s 잔류 · 심연 청록 `#2dd4bf` 예고 링(sizeWu 2.646 · 순흑 잉크 외곽 · 24눈금) · 1.70s 후 전부 dispose(FX 0).
- D안: 영웅 등급 · 「심연의 분쇄격」 아이콘 슬롯(assets/icons/ogre_crush.webp) + 잠금 3 (B09·B10).

### ③ 루멘 던전 몹 8종 → 28종 0크레딧 무기 소켓
- 스펙 `work/aden-idle-rpg/spec_20270101_lumen_mob_weapons` 그대로 `assets/lumen_mob_weapon_sockets.js`(28변형 · `window.LUMEN_MOB_WEAPONS`) 탑재.
- 사용 자산: 기존 무기 GLB **5종**(greatsword·spear·dagger(쌍)·bow·staff) + 절차 소품 **8종**(axe·greataxe·hammer·club·pickaxe·shield·firebomb·musket) — 스펙 풀은 GLB 6·소품 9(odachi·torch 미사용). 절차 소품은 스펙 `buildProp`을 인게임 조명에 맞게 색만 보정해 이식.
- 층별 가중치(1~5층 실스폰 티어):
  - 1층: 드워프 도굴꾼/도끼/검병/대장장이/방패 경비병/총병 + 임프 대장장이/단검 약탈자/투창병/화염병
  - 2층: 리자드맨 창/검/도끼/궁/방패/주술사 + 임프 4종
  - 3층: 심연 트롤 창/방패+곤봉/곤봉/투척
  - 4층: 미노타우로스 대도끼/창/대검 + 리치(지팡이)·오우거 약탈왕 3(양손 대검·거대 도끼·거대 창)
  - 5층: 위 + 황금 바포메트(심연의 집행검)
- 구현: `spawnEnemy`에서 `v5636PickLumenVariant(kind, opts)` → `v5636AttachLumenWeapons(rig, lmv)` (기존 `v561BoneSocket` 소켓 · GLB 템플릿 clone 또는 절차 소품). `e.kind/defKey`는 기본 몹 유지 → 도감(`v56OnKill`)·드롭·모션 불변, `e.enemyDef.name`만 변형명(이름표).
- 검증: B20 전 28변형 스폰·소켓 ready/filled **28/28** · B22 루멘 1층 자연 스폰 6마리 전원 f1 변형 + 무기 장착.

### ④ 망토 바람 GLSL 휘날림 (#79054) · 엘린 에메랄드 그린 망토 (#79294)
- `assets/jiu_cape_wind_v1.js`(jiu-cape-wind-v1) 탑재 · `v5635CapeLoad` mats 루프에 `JIU_CAPE_WIND.apply(m)` · `animateUnit`에 `u._capeWindSp` lerp(dt*6, 이동=max(0.35,walkSpeed) / 정지=0) + `JIU_CAPE_WIND.tick(inst, t, sp)`.
- 검증: B12 elin(그린 망토) `attached:true · mats:1 · compiledN:1 · hasKey:true` + `cape_open_elin_green_opt.glb` 200 요청 확인 · B13 이동 시 uSpeed 0.30→0.99 (>0) · B14 정지 후 moving=false · sp/uSpeed 0.055→0.038 (<0.05, 0 수렴) · 셰이더 컴파일 오류 0.
- 엘린: `assets/cape_open_elin_green_opt.glb`(원본과 sha1 `77346b4f…` 일치) 복사 · `V5635_CAPE_V2.elin = { url:'assets/cape_open_elin_green_opt.glb', sx:0.8500, sy:0.7700, sz:0.8500, tx:0.0249, ty:0.0400, tz:0.0410, tilt:0.0 }`.

### ⑤ 던전 내부 라벨 「실시간」 → 남은 시간 MM:SS (#79215)
- `.mm-label`에 `<i id="mmLabelLive">실시간</i>` + `<span id="mmDungeonLeft" class="mm-dl" hidden>` 추가. `v5636DungeonLabel()`이 `v5632InDungeon()`(= v5.6.33에서 루멘+장비 던전 포함)일 때 실시간 숨김·타이머 표시, 필드에서는 실시간 복원.
- 훅: `updateZoneUi()` · `v5632DungeonTick`(v5633 오버라이드) · `v5633` 오버라이드된 tick.
- 검증: B15 필드 「대교 초원 실시간」 · B17 던전 「황금 회랑 59:59 → 59:52」 (liveDisplay none, timerDisplay block, /^\d\d:\d\d$/) · B26 나가기 후 실시간 복원.

### ⑥ 새로고침 시 던전 자동 유지 (#79226) · ⑦ 전 맵 공통 마지막 맵 복귀 (#79490)
- 영속 필드: `save.activeDungeonMap`(applyMap이 던전 진입/이탈 시 자동 기록/해제) · `save.dungeonReturn`(나가기 귀환 지점) · `save.lastMapId` + `save.lastPosById[map]`(전 맵 공통 마지막 맵·좌표) · `saveLastPos()`를 전 비-결투·비-던전 맵으로 확장.
- 부팅: `beginPlay → restoreLastPosition()`(이제 `save.lastMapId` 우선 + 맵별 좌표) 뒤 `v5636BootRestore()` → 맵 전환 종료 대기 → 던전이면(잔여 시간 > 0) `v5632DungeonEnter(floor, kind)`(= switchMap + `ccMarkManualMap('dungeon')`) → 아니면 `v5636RestoreLastMapId()`(= switchMap(+restoreX/Z) + `ccMarkManualMap` + 도착 후 `state.ccAutoHold = {map, lv}`로 자동 이동 납치 방지). 잔여 시간 0이면 기록 삭제.
- 검증(part2): B24 저장 확인 → B25 `reload → lumen_f1 복귀 · lastRestore.ok · 남은 시간 유지 · ccAutoHold` → B26 나가기 → `activeDungeonMap` 해제 · 라벨 실시간 복원 → B29 `요정의 안개숲 → reload → fairy_forest 복귀 + ccAutoHold` → B30 한 번 더 새로고침에도 안개숲 유지(자동 이동으로 묘지 납치 없음).

### ⑧ AUTO ↑ = 전체 정지 ❌ → AUTO 정지(수동 모드)만 (#79419 · #79433)
- `#v5635Pause` 오버레이: `display:none!important` · backdrop blur/딤 제거(0%) · `state.paused` 항상 false → 게임 시간·렌더·애니·물리·UI 정상 진행.
- `v5635PauseToggle(force)` 재정의: AUTO ↑ 스와이프(무인자)=AUTO off↔재개 토글, `force`=off/재개 지정. `v5626SetAutoMode('off'|이전모드)`로 AUTO 버튼만 OFF(회색) 톤 — 자동 사냥·자동 이동·자동 스킬만 정지(수동 조작 가능). AUTO OFF 상태에서 AUTO 탭 = 즉시 재개(기존 3엠블럼 팝업은 AUTO ON 상태에서만).
- 검증: B15b 실제 pointer 스와이프로 off 전환 → `autoMode off · save.auto false · aria-pressed false · state.paused false · #v5635Pause display none · backdrop none · 풀스크린 blur 0개 · gameT/frames 증가` · B15c AUTO 탭 → `leader` 재개.

### ⑨ 충돌 마스크 대형 PNG 모바일 로드 수리 (#79577 · #79602)
- 원인: v5.6.33~35에서 마스크가 `island_v2 4224×2376` · `fairy_v2/lumen 5376×3024` 로 커지면서 `loadIslandMask()`가 원본 해상도 캔버스로 `getImageData`(10~16M px · 40~65MB) → 모바일 Chrome에서 실패 → `islandMaskState='error'` → `ISLAND_MASK_ROWS/ISLAND_SHADE_ROWS = null` → `islandMaskBlocked()`가 항상 false(물·건물 통과) + shade 없음(X-ray 미표시). (에셋 자체는 정상: island_v2 73.9% · gateway_v4 92.4% · silver_v4 88.7% · fairy_v2 70.5%. `ghostPass`는 카리나 영혼 소환수 전용으로 의도된 경로.)
- 수리: `loadIslandMask` 재작성 — `max(w,h) > 2560`이면 **다운스케일 캔버스(≤2560, imageSmoothing off)** 로 읽어 원본 해상도 rows로 최근접 샘플 복원, 빈 읽기 감지 시 `2560 → 1536 → 1024` 자동 재시도, walk 비율 이상치(0.5% 미만/99.5% 초과) 시 재시도. 진단 `state.maskLoadInfo`.
- 검증: B01b island_v2 `readW 2560×1440 (scale 0.6061) · walkFrac 0.7385 · loaded/shadeLoaded · walk0∩shade>8 = 0px` (PIL 원본 400점 대조 불일치 6/400=경계 픽셀) · B17b lumen_f1 `5376×3024 → 2560×1440 · walkFrac 0.748` · fairy_v2 별도 실측 불일치 0/400 · 던전 스크린샷에서 X-ray 실루엣 정상 표시 확인.

### 부수 수정
- `removeAllyUnit`의 `u.fx.m2`(null) dispose 가드 추가 — 등장 FX(0.85s) 중 재편성 시 TypeError 방지(영웅 편성 시 재현).
- `makeHero` API에 레벨 인자 · `v5636` 검증 API(`window.__JIU3D__.v5636`) 추가.

## 2) 검증 요약 (`verify_v5636.py`)
- 실행: `python3 shots_v5_6_36/verify_v5636.py --part=1` (정적 8 + 브라우저 29 = 37) / `--part=2` (새로고침 5) / `--live` 로 동일.
- 결과(로컬): **42/42 PASS** — 콘솔 오류 0 · 404 0 · 셰이더 컴파일 오류 0 · `window.__errors` 0 · 히든 v2 등록 3/3 · 루멘 1층 8초 체류 PASS.
- 참고(솔직 보고): 소프트웨어 GL(SwiftShader) 테스트 리그에서 간헐적으로(수 회 중 1~2회) 기존 스킨드 `MeshBasicMaterial`(외곽선 계열, 신규 셰이더 아님) 프로그램 링크 실패 로그 1건이 관찰된 적이 있음 — 같은 조건 재실행 시 0건이고, 망토 바람 GLSL(MeshStandardMaterial 패치)은 매 실행 `compiledN≥1`·오류 0. 덤프는 `shots_v5_6_36/raw/shader_err_1.txt`에 보존.
- QA 중 해소: B14 정지 수렴은 저프레임 리그에서 ~12초 소요(0.055→0.038<0.05) · B20 전 28변형은 8종 GLB 모두 선로드 후 28/28.

## 3) 산출물
- `index.html` · `assets/cathedral_2d_v5614.js(ASSET_VER 5636)` · 신규 `assets/{jiu_cape_wind_v1.js, lumen_mob_weapon_sockets.js, cape_open_elin_green_opt.glb, portraits/abyssal_ogre_king.webp, fullbody_2d/fb_abyssal_ogre_king_cutout.webp, vfx/ogre_king_crush_sheet_4x4.webp, vfx/ogre_king_crush_decal.webp, icons/ogre_crush.webp}`
- `shots_v5_6_36/verify_v5636.py` · `verify_v5636_report.json` · `live_v5636_report.json` · `v5_6_36_board.png` · `v5_6_36_final_report.md`
- 브랜치: `main` 커밋(`0d84646`) + `gh-pages` 슬림 트리(.nojekyll · index.html · assets/ · names_800.json · shots_v5_6_36/) 푸시(`fc53868`) — 재배포 시원격 gh-pages 가 `b080883`(v5.6.35 라이브 리포트 커밋)으로 앞서 있어 rebase 후 푸시, stale `.git/*.lock`(gh-pages.lock 등) 정리함
- 라이브 재검증 중 발견·수정: 부팅 직후 `ccAutoHold` 설정 전에 자동 이동(묘지)이 끼어드는 레이스 → `beginPlay`에서 `ccMarkManualMap('boot-lastmap')` 조기 예약으로 applyMap 도착 즉시 hold (B30 라이브 PASS)
