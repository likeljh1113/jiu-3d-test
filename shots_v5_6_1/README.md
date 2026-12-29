# 《JIU ONLINE》 3D · v5.6.1 검증 산출물 — 영웅 «가렌트» + 신규 Tripo H3.5 3D 8종 실장 (0 크레딧)

- **라이브**: `https://likeljh1113.github.io/jiu-3d-test/` · **배지** `3D · v5.6.1` · **가로 전용** · **error 0** · **이모지 0**
- **검수 보드**: `v5_6_1_board.png` (1268×2057 · 21타일 + 요약)
- **검증 결과**: `v5_6_1_verify.json` (**62 / 62 PASS** — A 47 + B 15) · `v5_6_1_verify_a.json` · `v5_6_1_verify_b.json` · 라이브 `v561_live_report.json`
- **원본 해상도 스크린샷**: `raw/` (와이드 1280×720)

## 1. 신규 영웅 «가렌트» (`assets/garent_h35_opt.glb`, 1K WebP 최적화 977 KB · 19,350 tris · 65본)
- 영웅(epic) · 최장신 **188cm (1.175×)** · 기사 지휘관 · 스킬 «붉은 맹세» · 근접(melee) 전신 풀스윙.
- **대검 절차적 메쉬**(10파츠: blade·edge·fuller×2·guard·guardcap×2·collar·grip·pommel) → `RightHand` 본 소켓(`mixamorigRightHand`) 부착, 스윙 시 검 월드 이동 1.53u 실측.
- **초상화** `assets/portraits/garent.webp` 400×400 (18 KB, `garent_v2_apose_735.png` 얼굴 크롭 + 배경 비네트) → 미니 상태창 `#mscFace`·편성·도감 반영.
- **HD 베이스컬러** `assets/hd/garent_basecolor_hd.webp` 2048² (170 KB) → 3D 감상 클로즈업 HD 적용(`closeupHDInfo().applied` = garent).
- 소환 풀: `NAMED_DEFS.epic` 5인(유리나·베아·유리안·제이드·**가렌트**) · `debugSummonCine('epic', null, 'garent')` 시네마틱 key=garent.
- 검증 헬퍼 `debugUnlockGarent()` · `A.v561()` · `debugSetReviveCd(ms)` · `reviveCdInfo()`.

## 2. 신규 Tripo H3.5 리깅 GLB 7종 + 오크 65본 (② 잿빛 지하묘지)
| 키 | 이름 | cm | base | tris | joints | GLB |
|---|---|---:|---:|---:|---:|---:|
| `venom_ghoul` | 맹독 구울 | 165 | 1.031× | 19,840 | 65 | 1,068 KB |
| `tomb_warden` | 무덤 수호자 | 215 | 1.344× | 19,008 | 65 | 1,310 KB |
| `plague_zombie` | 역병 좀비 | 170 | 1.063× | 19,184 | 66 | 1,134 KB |
| `cursed_knight` | 저주받은 기사 | 200 | 1.250× | 19,436 | 65 | 1,144 KB |
| `treasure_warden` | 보물지기 | 220 | 1.375× | 19,134 | 65 | 1,059 KB |
| `death_knight` | 데스나이트 (전설/보스) | 250 | 1.563× | 19,824 | 65 | 1,058 KB |
| `balrog` | 발록 (전설/보스) | 330 | 2.063× | 19,872 | 65 | 931 KB |
| `orc_base_rigged_h35_opt` | 오크(리깅 교체 · 카르툰 모델) | — | — | 19,336 | 65 | 1,034 KB |

- 원본 4K GLB → `tools/optimize_h35_webp.py` 로 **1K WebP 텍스처 + 20k tris** 최적화(`downloads/` 원본 무수정). 옵티마이즈 통계 `opt_stats/*.json`.
- **② 몹 스폰 교체**: `MAP_DEFS.catacomb.models` = 신규 5종 + 기존 5종, `CATACOMB_ZONES` 풀에 신규 5종 배분(②-1 역병 좀비 · ②-2 맹독 구울·저주받은 기사 · ②-3 무덤 수호자·보물지기), `ENEMY_DEFS` 에서 `model` 오버라이드 제거·`scale 1.0` → 실제 새 3D GLB 사용.
- **보물지기 황금 깃발**: `attachTreasureFlag(rig)` — `Spine2` 소켓에 장대·가로대·천(`PlaneGeometry(0.42×0.30, 14×10)` = 165정점) + 황금 라티스/진홍 문양 캔버스 텍스처. `updateTreasureFlag` 가 정점 사인파로 펄럭임(실측 `edgeDz`·`sumAbs` 변화).
- **데스나이트 · 발록**: `ENEMY_DEFS` 보스/전설 등록(HP 42만/52만 · Lv60/62 · 드롭표) + 3D 감상 갤러리 칩 2종 추가(칩 31종) + 도감 153장 카드 존재 + `debugSpawnAtOffset`/`loadKey` 로 ② 맵 실전 3D 스폰 확인.
- **오크 리깅**: `MODELS.orc` → 65본 리깅 GLB · 카르툰(orc) 키트(투구·견갑×2·망토·대도끼·붉은 눈)를 `attachOrcParts(inner, key, {rig})` 가 `Head`/`Spine2`/`LeftHand` 본 소켓에 부착.

## 3. 추가 확정 반영 (스티어링 3건)
- **부활 주문서 12시간 쿨타임 (#56475·#56500·#56519)**: 가격 `1,000,000 루멘` 하드코어 유지 · `REVIVE_CD_MS = 43,200,000` · `save.reviveScrollCdUntil` 저장 · 구매/사용 시 12h 시작 · 상점·전몰 명단에 `HH:MM:SS` 라이브 카운트다운(1초) + 버튼 disabled + 서버측 가드(`reason:'cooldown'`).
  - ※ `성녀 부활`·`검성 불멸의 서약` 은 3D v5.6.1 코드에 아직 존재하지 않음(2D v90 전용 / BIBLE `v5.6.2 예정`) — 공용 상수 `REVIVE_CD_MS` 를 두어 다음 버전에서 12h 통일 이식 예정.
- **원정 60분 EXP 재보정 (#56475)**: `EXPED_EXP_V53_SCALE 0.0392 → 0.55 (×14.03)` · 1회 캡 `max(5000, min(60000, expNeed×1.25))` (저레벨 60분 ≈2,806 이 캡 260 에 잘리지 않게 하한 상향, 고지역 z11 1h ≈163,000 → 60,000 캡).
- **Lv.29~36+ 절벽 완화 (#56475)**: `②-3` `lvMax 28 → 34` (몹 레벨·스탯 변화 0 · UI `Lv.24~34`) + `XP_DELTA_MUL [1,.55,.30,.16,.08,.04,.02,.01,0] → [1,.80,.60,.45,.32,.22,.15,.10,.05]` (하드스톱 제거 · 최소 5% 유지). `LOOT_DELTA_MUL` 은 불변.
- **오프닝 풀블리드 (#56539)**: `#opening` 100vw×100dvh · `.open-stage` absolute inset 0 · `#openVideo object-fit:cover` · 상단 《JIU ONLINE》·SKIP / 하단 프리로드 % 만 투명 오버레이 (1280×720 실측 video 0,0,1280,720 · letterbox 0).

## 4. 검증 (Playwright Chromium headless + SwiftShader · 1280×720)
- `verify_v561_a.py` — 47 PASS: 오프닝 풀블리드 · 배지/타이틀/가로 전용 · 가렌트 해금/중복/초상화 400/HD 2048/소환 풀/시네마틱 · 편성 65본/대검 RightHand 10파츠/미니 초상화 · hitstop 45/70ms·파편 · 갤러리 칩 31·가렌트 HD·전신 대검 풀스윙(43샘플: 백스윙 spY -0.218·spX -0.249·Hips -0.053·뒤로 0.13u → 타격 spY +0.354·spX +0.441·k 1.10·앞으로 0.528u → 팔로우스루 · 검 이동 1.53u) · 신규 7종 로드/리깅65/황금 깃발 펄럭임 · 도감 153장 새 7종 카드 · 부활 주문서 12h(구매→차단→전몰 명단 HH:MM:SS→쿨타임 해제→사용→재시작) · 밸런스 값 · v5.6형 세이브(신규 필드 삭제) 재로드 호환(미지 필드 보존 · 새 localStorage 키 0).
- `verify_v561_b.py` — 15 PASS: ② 맵 전환/모델 프리로드 · ②-3 lvMax 34 풀 · ENEMY_DEFS 7종 · 가렌트 편성 · 신규 7종 실전 스폰(전부 20관절 리깅 · 보물지기 hasFlag) · 깃발 펄럭임 · 오크 리깅 카르툰 키트(Head/Spine2/LeftHand 소켓 · 핏) · 가렌트 실전 자동 전투 96샘플(k 1.096 · hitstop 0.045/0.070 7회) · ② 몬스터 처치→도감 기록.
- `live_v561.py` — 라이브(GitHub Pages) 검증 **LIVEPASS True** (`v561_live_report.json`): HTTP 200 · 배지 3D · v5.6.1 · 신규 자산 14종 200 · 오프닝 풀블리드 · 가렌트 RightHand 대검 10파츠 · HD 적용 · 보물지기 깃발 펄럭임 · 데스나이트/발록 로드 · 부활 12:00:00 쿨타임 · ② 신규 7종 리깅 스폰 · error 0 · emoji 0 · 세로 432×900 회전 안내 → 가로 900×432 자동 해제. 라이브 스크린샷 `live_v561_*.png`.
- 재실행: `python3 shots_v5_6_1/verify_v561_a.py && python3 shots_v5_6_1/verify_v561_b.py && python3 shots_v5_6_1/make_board_v561.py` (A 가 `/workspace/.tmp/v561/partA.json` 저장 → B 가 이어서 사용).
