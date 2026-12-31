# 《JIU ONLINE》 3D · v5.6.24 최종 리포트 — 몬스터 10종 전용 3D + SFX 6종 + 'teal' 무음 버그 수정 (0 크레딧)

- 작성: 2026-12-31 (Asia/Seoul) · 작업 폴더 `work/jiu-3d-test-ghpages` · 라이브 `https://likeljh1113.github.io/jiu-3d-test/`
- **결과: 로컬 Playwright `37/37 PASS` · 라이브 `LIVEPASS True 12/12` · errors 0 · 404 0 · `0 크레딧` (Tripo 0 · images 0 · videos 0 · audio_gen 0)**
- `index.html` v5.6.24 · 2,153,624B · sha1 `6c97041184a7762c20b19ba7a0c1d74cef89978c`
- 커밋: 로컬 `main` `7f7e878` (v5.6.24 본 커밋, 푸시 안 함 — `origin/main` HTTP 413 주의) · `gh-pages` `f76dac6` (라이브 배포) → 최종 보드·리포트 갱신 커밋은 본 문서 하단 참조

## 1) 투입 자산 (모두 기존 `0 크레딧` 산출물 — 신규 생성 0)

### 1.1 `③ 백은의 성채` 잔여 2종 (리깅 65본 · `tripo_20261231_silver_2/opt/` → `assets/`)
| 키 | 파일 | 크기 | tris | 스케일 | nativeH | halfW | cm | Lv/HP/ATK | 적용 |
|---|---|---|---|---|---|---|---|---|---|
| `werewolf` | `assets/werewolf_h35_opt.glb` | 1,307,792B | 19,208 | `1.188×` | 0.981 | 0.331 | 190 | Lv.29 / 1010 / 17 | `MODELS` + `MODEL_KEYS` + `RIGGED_KEYS` + `MOTION_CLASS boss` + `ENEMY_DEFS`(model `werewolf`, scale 1, grade 없음) + `silver_citadel.models` + ③ `w_spider` 존 풀(werewolf 90) |
| `dark_elf_archer` | `assets/dark_elf_archer_h35_opt.glb` | 999,216B | 19,342 | `1.100×` | 0.980 | 0.286 | 176 | Lv.27 / 691 / 14 | `ENEMY_DEFS.dark_elf_archer` 의 임시 `model:'dark_elf'` 해제 → 전용 `model:'dark_elf_archer'` (scale 0.98→1.0 · tint 원본 [1,1,1] · emInt 0.05) + `MOTION_CLASS archer` + `JOB_WEAPON bow` → 기존 `assets/weapons/bow_opt.glb` **`LeftHand` 본 소켓 부착 ready 실측** · `silver_citadel` + `cherry_path` 사전 로드 |

- 사전 로드: `silver_citadel.models` 19종(신규 10 포함), `cherry_path.models` += `dark_elf_archer`.
- 존 풀: `w_spider`(녹주석 거미 회랑 입구, Lv26~35) += `venom_spiderling 220 · silverweb_spinner 180 · cocoon_stalker 140 · werewolf 90`. 자연 스폰 추첨 3,000회 실측: venom 659 · silverweb 491 · cocoon 443 · werewolf 290 (기존 다크엘프·버그베어와 공존, 추첨 오류 0).

### 1.2 에메랄드 거미굴 4 + 황금 회당 4 (정적 · `tripo_20261231_reuse_8_opt/opt/` → `assets/<key>_h35_opt.glb`)
| 키 | 이름 | 크기 | tris | cm | base | Lv/HP/ATK | 비고 |
|---|---|---|---|---|---|---|---|
| `venom_spiderling` | 독거미 새끼 | 820,908B | 19,844 | 65 | `0.406×` | 26 / 620 / 13 | ③ `w_spider` 220 |
| `silverweb_spinner` | 은거미줄 방직꾼 | 868,420B | 19,480 | 105 | `0.656×` | 28 / 780 / 15 | ③ `w_spider` 180 |
| `cocoon_stalker` | 고치 추적자 | 904,284B | 19,716 | 130 | `0.813×` | 30 / 980 / 17 | ③ `w_spider` 140 |
| `abyssal_broodmother_boss` | 심연의 어미거미 | 877,056B | 19,406 | 270 | `1.688×` | 35 / 17000 / 36 | **보스** — `ENEMY_DEFS` 등록 + 보스 헤일로, **던전(5-5) 미개방으로 라이브 풀/컨티넨트 보스에는 미편성** |
| `amber_worker_ant` | 호박 일개미 | 824,224B | 19,318 | 85 | `0.531×` | 17 / 320 / 9 | ③ `s_southroad` 90 |
| `soldier_ant` | 병정 개미 | 788,264B | 19,712 | 115 | `0.719×` | 19 / 430 / 11 | ③ `s_southroad` 70 |
| `glow_larva` | 발광 유충 | 759,500B | 19,510 | 65 | `0.406×` | 16 / 280 / 8 | **금색 틴트 보정 `tint [1.0, 0.80, 0.42]` (#ffcc6b) · emissive 0x4a2a06 · emInt 0.20 · aura 0xffce6a** · ③ `s_southroad` 80 |
| `amber_queen_ant_boss` | 호박 여왕개미 | 808,896B | 19,412 | 260 | `1.625×` | 26 / 12000 / 30 | **보스** — 등록 + 보스 헤일로, 라이브 풀 미편성 |

- **`TANGENT NaN` 처리**: 8종 모두 `setupStaticModel()` 경로로 로드 → 로더가 `tangent` 속성 삭제(`vertexTangents:false`) → `staticTemplate:true · tangent:false · rigTotalBones:0` 실측(L03). **흑색 실루엣 0**: 스폰 전/후 픽셀 diff 영역 평균 휘도 — venom 124.9(29,720px) · silverweb 117.1(21,441px) · cocoon 117.6(17,316px) · broodmother 140.0(47,428px) · amber_worker 120.0(28,732px) · soldier 113.7(20,137px) · glow_larva 119.1(18,690px) · amber_queen 128.3(45,397px) (S04 PASS, 8/8).
- **프로시저럴 워킹(0 크레딧 · 스킨 없음)**: `animateBeast()` 에 `sk24/isSpider/isAnt/isLarva/isCrawl` 프로파일 추가 — 바디 보빙 · 피치/롤 스웨이 · 공격 런지 · 피격 흔들림. 실측 10프레임 샘플: venom rotMax 0.427 / posMax 0.0295 · amber_worker 0.429 / 0.0258 · glow_larva 0.320 / 0.0566 (hasRig false, S03 PASS).
- `amber_queen_ant_boss` 는 실루엣·출현 검증을 위해 보스 생성 후 즉시 정리, `debugKillAll` 로 테스트 상태에서만 사용.

### 1.3 `12시 당직 SFX 6종` (`art_20261231_1200_sfx_pack/opt/*.ogg` → `assets/sfx/`, 총 444,168B ≈ 434KB · OGG Vorbis)
| 파일 | 크기 | 길이 | 훅 |
|---|---|---|---|
| `sfx_boss_horn_lighthouse.ogg` | 70,916B | 3.80s | `bridge` · `lighthouse_keeper` 등장(2s 가드) — `updateContBosses` 스폰 지점 |
| `sfx_boss_roar_bugbear.ogg` | 59,088B | 2.90s | `highway` · `bugbear_warlord` 등장(2s 가드) |
| `sfx_boss_chime_grove.ogg` | 92,006B | 3.90s | `fairy_forest` · `grove_warden_boss` 등장(2s 가드) |
| `sfx_bridge_waves_loop.ogg` | 102,601B | 4.000s | `bridge` 맵 진입 시 심리스 4초 파도 루프(gain 0.42) · 타 맵 이탈/음소거 시 페이드아웃 — `applyMap`/`beginPlay`/`unlockAudio`/`setSound` |
| `sfx_seiren_reverse_slash.ogg` | 30,857B | 1.30s | `seiren` 스킬 타격 시(140ms 가드) — `dealAllyHit` 스킬 타격 사운드 분기 |
| `sfx_boss_cooldown_clear.ogg` | 88,700B | 4.00s | 대륙 보스 격파 + 쿨타임 시작 — `killEnemy` 컨티넨트 보스 브랜치 |

- `SFX_PACK` 모듈: `assets/sfx/` base · 파일 6종 · gain(horn .80 / roar .85 / chime .85 / slash .55 / clear .85 / waves .42) · `load()` 1회 · `play(k, minGapMs)` · `setAmbient(mapKey)`. 기존 `sfx.ctx`/`sfx.master` 공유 · `state.soundOn` 음소거 연동 · 오디오 언락(`sfxUnlock`) 시 로드.
- 실측(packPlays): horn 1 · roar 1 · chime 1 · clear 1 · seiren_reverse_slash 1 · bridge loop (`loopKey bridge_waves_loop · loopActive true · loopSrcLoop true · gain 0.42`) → 음소거 시 `loopActive false`·`loopKey ''` → 해제 시 복귀 → 타 맵(`island`) 진입 시 정지. (F01–F09 PASS)

### 1.4 `sfxPlay('teal') ×3` 무음 호출 버그 수정
- 원인: `sfxPlay` switch 에 `'teal'` 케이스 없음 → `default` 없음 → 소리 0.
- 수정: `case 'teal'` + `case 'potion'` + `case 'teleport'` 추가, 호출부 3곳을 의미상 맞는 소리로 교체 — 초록 물약 회복 토스트 → `sfxPlay('potion')` · 순간이동 주문서/즉시 워프 2곳 → `sfxPlay('teleport')`. `index.html` 내 `sfxPlay('teal')` 호출 0 실측(T01).
- 실측: `debugSfx('teal')` · `('potion')` · `('teleport')` 각 1회 재생 등록(`played` 반영, T02 · 라이브 L11 PASS).

## 2) 검증
### 2.1 로컬 Playwright (`shots_v5_6_24/verify_v5624.py` · `v5624_verify_report.json` · 144.8s)
- **37/37 PASS · errors 0 · 404 0 · `all_pass=True`**
- 하네스: 헤드리스 SwiftShader 의 GPU 메모리 누적(세션 간)으로 인한 간헐적 `WebGL context lost` 를 피하기 위해 **3개의 새 Chromium 프로세스**로 분리 — Phase A1(부팅·등록·③ 성채 실출현 10종·활·크롤·존 풀) / Phase A2(정적 8종 흑색 실루엣 실측) / Phase B(SFX 6종·teal·오류/404). 세션별 `window.__errors` 0.
- 주요 체크: B01–B02(버전 v5.6.24 4곳 · 부팅 상태) · M01–M05(MODELS 10종 표·ENEMY_DEFS·glow_larva tint·맵 사전 로드·존 풀) · L01–L03(성채 로드·리깅 65본·TANGENT 삭제) · S01×10(실출현·base·scale 1·grade 없음·색·화면 좌표) · S02(활 LeftHand ready) · S03(프로시저럴 크롤) · S04(흑색 실루엣 0, 8종) · Z01(존 풀 3,000회 추첨) · F01–F09(SFX) · T01–T02(teal) · E01–E02(오류 0/404 0 · .ogg 6종 요청).

### 2.2 라이브 (`shots_v5_6_24/live_v5624.py` · `live_v5624_report.json` · 45.7s)
- **`LIVEPASS True 12/12`**
  - L01 라이브 index sha1 = 로컬 `6c9704…978c` 일치 · L02 자산 23종 200(보드 2,891,050B 포함) · L03 변경 자산 16종 sha 일치 · L04 슬림(이전 `shots_v5_6_23`·`v5_6_22` 404 확인)
  - L05 라이브 부팅 v5.6.24 · L06 모델/defs/틴트/풀 · L07 ③ 성채 로드(리깅 65본·정적 tangent 삭제) · L08 실출현(늑대인간 base 1.188 `#fffcf9` · 궁수 base 1.1 bow LeftHand · 거미 0.406 · 발광 유충 `#ffcc6b` · 여왕개미 boss) · L09 라이브 존 풀 추첨(w_spider: werewolf 248 포함 / s_southroad: glow_larva 194 · soldier_ant …) · L10 SFX(6/6 로드 · loop bridge 0.42 · horn 1 · clear 1 · 음소거/복귀) · L11 teal 수정(소스 + 스위치 3종 재생) · L12 오류 0 · 404 0
- 라이브 캡처: `live_v5624_werewolf.png` · `live_v5624_ants.png` · `live_v5624_bridge.png`

## 3) 배포 (`gh-pages` 슬림)
- gh-pages 트리: `index.html` · `assets/` 736개(기존 720 + 신규 GLB 10 + `assets/sfx/*.ogg` 6) · `names_800.json` · `.nojekyll` · `shots_v5_6_24/` 45개 파일만(`_work`·`_syntax.html` 제외, `shots_v5_6_23` 제거).
- 커밋: `gh-pages` `f76dac6` (부모 `138d971` = v5.6.23 라이브) → origin `gh-pages` 푸시 완료. `main` 은 로컬 커밋만(`7f7e878`), 푸시 안 함.
- 보드: `shots_v5_6_24/v5_6_24_board.png` 1900×3016 · 2,891,050B (① 늑대인간·다크엘프 궁수 실출현 클립+풀샷 ② 정적 8종 실출현 + 실루엣 실측치 ③ SFX 6종 + teal ④ 37개 체크 + 라이브).

## 4) 남긴 것 / 주의
- 던전 보스 2종(`abyssal_broodmother_boss`, `amber_queen_ant_boss`)은 등록·출현·모션까지 검증했지만 5-5 거미굴·황금 회당 입구가 아직 미개방이라 **라이브 자연 스폰 풀에는 넣지 않았다** (던전 개방 시 풀에 추가하면 즉시 등장).
- `werewolf` 는 lv29 대역에 맞춰 ③ `w_spider` 풀에 편성(실측 3,000회 중 248~290회). `dark_elf_archer` 는 기존 `w_spider` 풀에 그대로 존재.
- 검증 하네스에서 세션 간 SwiftShader GPU 메모리 누적으로 `WebGL context lost` 가 재현되어(게임 결함 아님 · 실기기 무관, 프로세스 분리 후 0건) 3-프로세스 분리 구성을 사용.
- `0 크레딧` 준수: Tripo 0 · images 0 · videos 0 · audio_gen 0. 새 localStorage 키 0. 2D 미니앱 무변경.
