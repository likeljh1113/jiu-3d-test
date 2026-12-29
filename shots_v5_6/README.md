# v5.6 검증 산출물 — 가로 전용 대통합(도감·아지트·장비휠·사망규칙·분신·오토물약·소환 연출) + «온 힘을 다해 휘두르는» 타격감

- **0 크레딧** (Tripo 0 · images 0 · 결정적 빌드/검증 · `work/aden-idle-rpg/port_v90_*` 원본 폴더 무수정 — 복사만)
- 대상: `work/jiu-3d-test-ghpages/` · 라이브: https://likeljh1113.github.io/jiu-3d-test/
- 배지: `3D · v5.6` (title · hud-title · sheet-kicker · 문서 제목 `《JIU ONLINE》 3D · v5.6 · 태초의 섬`)

## 결과 요약
| 검증 | 결과 |
|---|---|
| **와이드 1280×720 1부** (`verify_v56_a.py`: 분신·처치훅·타격감·도감·합성·퀘스트) | **27/27 PASS** · error 0 |
| **와이드 1280×720 2부** (`verify_v56_b.py`: 아지트·원형 장비 휠·오토 물약·전몰/부활·소환 연출·재접속·세로 회전 안내) | **74/74 PASS(누적)** · error 0 · 이모지 0 |
| **라이브** (`live_v56.py`) | **LIVEPASS True** · HTTP 200 · 배지 `3D · v5.6` · 신규 자산 200 · error 0 · emoji 0 |
| 검수 보드 | `v5_6_board.png` (타격감 연속 프레임 5컷 + 기능 타일 17컷 + 요약) |

## 바뀐 것
1. **가로 전용 (Landscape-Only)** — `#rotateOverlay`: 세로(`innerHeight > innerWidth`) 감지 시 풀스크린 딥 옵시디언 회전 안내 카드 1장(회전 SVG + «가로로 돌려 주세요» · 탭 무시 없음 · 가로 회전 시 자동 해제 · `resize/orientationchange` + `html[data-orient]`).
2. **2D v90 사망·부활 규칙 동일 적용**
   - 동료: 필드/보스(보스룸 포함)에서 HP 0 → **전몰 24시간 유예** (`save.fallen[]` · `expireAt = now+24h` · 원인/장소/남은 시간 · 장비는 `save.equip[id]` 보존) → 24시간 경과 시 **영구 소멸** (장비 가방 회수 · `save.fallenLog` · 스토리 기록 · `save.pickmeup.members[id].fallenExpired`).
   - **부활 주문서**: 상점 `revive_scroll` — 성녀 제작 · **1,000,000 루멘** (`save.reviveScrolls`). 동료/편성 시트 «전몰 명단 · 24시간 유예» → `[부활 주문서 사용]` 로 복귀(+ 손실 경험치 복구).
   - 리더: **«마스터의 축복»** — 죽지 않음 · 현재 레벨 필요 경험치 10% 차감(`save.saintLostExp`, 부활 주문서로만 복구) · 3초 뒤 부활(HP 50%).
   - 결투장 1호(`duelState.active`)는 기존 **HP 30% 안전 중단** 유지(사망 0).
   - 원정·폭주 결투 전몰은 pickmeup `onFallenExpire` → `expireFallenById` 로 합류.
3. **세이렌 분신 뒤뚱거림 수정 (#55742~#55747)** — CAND 7곳 **히스테리시스**(현재 후보가 통행 가능 + 리더 2.4u 이내면 유지 → 후보 전환 0회/7초) + 감속(`d*3.6`) 구간 `walkSpeed = curSpd / stepFollow` **1:1 연동** (실측 maxDev 0.001 · 1.0→0.17).
4. **아지트 / 여관방 · 자율 수련** — `assets/jiu3d_agit_core.js`(v90 1.0.0) 연결: 부동산 6등급(지방 10평 ~ 서울 60평) · 방 10개 · 분양 6종 · 훈련장 자율 수련(12초 틱, `pickTick` → `agitTick`) · 스태미나 회복 · 미니 상태창 아지트 버프(`.ms-bf.ag-bf`) · 리더 지지 토글. `save.agit` 서브 객체만 사용(새 저장 키 0).
5. **몬스터 도감(정수 153종) · 합성 · 일일 퀘스트** — `assets/jiu3d_codex_synth_core.js` + `assets/codex_ui_core.js`(`.cdx-` UI 드롭인 `renderCodexSheet` + `CodexUI.apiFromV56`) + `assets/essences_all_monsters.json`(153종) + `assets/essence_icons_atlas.webp`.
   - 처치 훅: `killEnemy` → 처치 기록 · 보스 격파 · 정수 드롭(확률표) → `save.codexEssenceBag` → 도감 카드 `[정수 등록]` ×N → `[보상 받기]`(영구 STR·ATK·HP·-AC) → `recalcComp` 반영.
   - 전설 5종 마스터 보너스(HP+80·STR+3·ATK+3·AC-2)와 코어 보너스 차이를 claim 시 델타 보정(실측 HP 90 = 슬라임 10 + 데스나이트 80).
   - 합성: 아바타 4→1(대기함 80 · 천장 10회 · 일괄 최대 10회) · 스킬북 3→1 · 보유 동료 `[재료로 넣기]` · 성공 시 상위 등급 동료가 보유 명단 합류.
   - 일일 퀘스트: 후보 5장 · 하루 3회 하사 · 진행 지표(킬·정예·보스·보스 클리어 시간·루멘·무물약·노데스·솔로·강화 성공) · 완료 보상 상자 → 3D 재화/물약/주문서/소환권/스킬북/장비 지급. 별도 저장 키 `jiu3d_v5_codex_synth`.
6. **리니지W식 투명 원형 장비 휠** (`#gearWheel`, `background rgba(0,0,0,0)`) — 슬롯 10개 원형 배치 · 평소 **아이콘 + `+N` 만**(이름 0) · 호버/탭 시 우측 슬림 상세(이름+`+N`·등급·스탯·세공 옵션) · 좌측 7스탯 바 · 5액션(강화/세공/분해/도감/버리기 — 실제 동작) · **SET 1/2** 교체 · 열려 있는 동안 게임 크롬 숨김(`body.wheel-on`).
7. **소환 연출** — `doSummon` → `startSummonCine`: `assets/summon_relic_7s.mp4`(성물 7초 · 등급별 배속 전설 1.25× / 히든 1.75× / 영웅 1.25× · `[건너뛰기]`) → **3D 신전 바닥 룬 마법진 스테이지**(전용 `THREE.Scene` · 절차적 룬 CanvasTexture 마법진 · 빛기둥(BackSide) · 등급 글로우 · 실제 3D 영웅 등장) → 종료 시 `summonCelebrate`. 영상 디코드 불가 환경은 자동으로 스테이지로 폴백.
8. **오토 물약 4종** — 빨간(HP 35%) · 주홍(HP 55% · HP −20%p 비상) · 맑은(MP 50%, 구 `blue` 승계) · 초록(가속). 하단 `물약` 메달리온 팝업(`#potionPop`)에서 아이콘 탭 = 복용 · **AUTO ON/OFF** 4버튼 · 지휘 % 연동. 상점·가방 탭·미니 상태창 4종 반영.
9. **타격감 추가 디렉팅 (#56073 · #56076 · #56084)** — `envWind`(0→0.28 `1-(1-x)^3` 깊은 예비) / `envStrike`(0.28→0.46 `x^2.4` 급가속 1.06 · 0.46→0.56 오버슈트 1.10 · 0.56→0.70 팔로우스루 1.06→1.00 · 0.70→1.0 여운).
   - `poseKarina` 근접 4계열(기사·세이렌·검성·창병) 스윙 부스트: Spine 비틀림 ±35~45°(실측 백스윙 −28.5° → 풀스윙 +38.9°) · 상체 젖힘/실어 후려침 · 어깨 감기 · Hips dip(−0.051/−0.060) · 무릎 굽힘 웅크림(+발목 역보정) · 팔/전완 오버슈트.
   - `animateKarina`: `lunge` 확대(기사 0.48 / 세이렌 0.58 / 검성 0.56 / 창병 0.64, 예비 −0.13) — inner 로컬 오프셋만(발 미끄러짐 0 · 월드 넉백 0 유지).
   - `dealAllyHit`: **hitstop 일반 45ms · 크리 58ms · 콤보 3타/스킬 70ms**(유닛당 0.26s 쿨다운 · 상한 78ms) · 미세 **카메라 펀치**(타격 방향 0.050/0.070, 0.16s 탄성 복귀 + 시선 꽂힘) · 화면 흔들림 강화.
   - 임팩트 FX `spawnImpactHit`: 강한 **화이트 임팩트 플래시** + 백열/등급색 **확산 충격 링** + **3D 파편 스파크**(사면체 쐐기 8/13개 · 회전 · 중력 · 바운스) + 불티 버스트 · 기본 공격 **3D 슬래시 아크 트레일** 확대(이중 아크 + 백열 코어 아크) · 슬래시 메시 불투명도/크기 상향.

## 파일
- `verify_v56_a.py` / `verify_v56_b.py` — 로컬 http(127.0.0.1:8731 고정 · 같은 origin 로 저장 이어달리기) + Playwright. 스위프트셰이더 소프트웨어 GL 메모리 누적 방지를 위해 세션마다 브라우저 프로세스 재시작 · 와이드 UI 검증 중에는 `debugNoSpawn(true)` 로 3D 부하 축소 · `TMPDIR=/workspace/.tmp/pw`.
- `make_board_v56.py` — `v5_6_board.png` 합성 보드.
- `live_v56.py` — 라이브 HTTP/플레이 검증 → `v56_live_report.json`.
- `v5_6_verify.json` — 체크 74건 PASS/FAIL + 실측값(곡선·자세 각도·hitstop·파편 수·전몰 유예/소멸·특성 153종·보너스 합 등).
- `raw/` — 실측 스크린샷(타격감 프레임 `hf_*.png` · 크롭 `crop_hf_*.png` 포함).
- 신규 자산: `assets/jiu3d_agit_core.js` · `assets/jiu3d_codex_synth_core.js` · `assets/codex_ui_core.js` · `assets/codex_ui_style.css` · `assets/essences_all_monsters.json` · `assets/essence_icons_atlas.webp` · `assets/essence_icons_manifest.json` · `assets/summon_relic_7s.mp4`.
- 저장 키: `jiu3d_v5_save`(서브: `agit` · `fallen` · `fallenLog` · `reviveScrolls` · `saintLostExp` · `codexEssenceBag` · `codexClaimed` · `codexBonus` · `equip2` · `gearSetActive` · `potCfg` 4종 AUTO) · `jiu3d_v5_command` · `jiu3d_v5_codex_synth` — 그 외 키 0 (`jiu3d_v4_save` 무손상).
