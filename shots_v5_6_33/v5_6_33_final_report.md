# 《JIU ONLINE》 3D v5.6.33 — 최종 보고 (격자가방 · 아지트편성/보호잠금 · 장비·강화석 던전 1~5층 · 루멘 4~5층 정품 4종 3D · island_v2 클램프)

- **기준 배포본**: `v5.6.32` (`origin/gh-pages b1994f4`)
- **로컬 검증**: **61/61 PASS** (`metrics_v5633.json`, 콘솔 오류 0 · 404 0)
- **0 크레딧 · images 0 · Tripo 0** — 이번 빌드에서 외부 생성 호출 0 (Tripo GLB 4종은 이미 만들어 둔 원본 무손실 복사만)
- 보드: `shots_v5_6_33/v5_6_33_board.png` (1680×4424 · `read_file` 직접 눈검수 완료)
- **라이브 검증**: **16/16 PASS · `LIVEPASS True`** (`live_v5633_report.json`, index sha1 `c3507640…` 일치 · 콘솔 오류 0 · 404 0)
- **배포**: `origin/gh-pages` → `ea077c8` (슬림 배포: `shots_v5_6_32` 제거 · `shots_v5_6_33` 보드/지표/스크립트만 공개) → 최종 보고 커밋 · `main` 로컬 커밋 `f35cb8e`(origin/main 은 v5.6.20 이하 이력 2.7GB 라 푸시하지 않음 — 이전 버전들과 동일)

---

## 1. 필수 반영 4대 세트 + steering 1건

| # | 항목 | 결과 | 실측 근거 |
|---|---|---|---|
| 1 | **🎒 리니지W식 격자 가방** (시제품 `ui_20270101_grid_bag_prototype/` 48/48 PASS 이식) | ✅ | `renderBagSheet` 전면 교체(v5.6.33 통합 모듈 C) — 탭 6개 `[가방·장비·물약·강화·세공·스킬북]` · **7×7 정사각 64px 등급 테두리 격자**(7열 · 겹침 0 · 7의 배수 패딩: 가방 49→70칸) · 좌상단 `+N`(강화 배지) · 우하단 `×N`(스택) · **`×0` 항목 전부 숨김** · 우측 상세 카드(`v5633-detail`: 기본 능력치 · 세공 옵션 칩 · **장착 비교 표(ATK/DEF/HP/치명/치명피해/스킬/공속 델타 ▲▼)** · **강화 pips 9칸 + 성공률 + 안전/현재/최대 라벨 + 비용 보유/부족** · **세공 티어 확률 바(1/2/3티어)** · 원탭 버튼 `[장착·해제] [강화 +N] [세공] [판매] [사용] [배우기]`). 히든 견본 1칸(태초의 성약) 제외 확인. ×0 숨김으로 가방 필터 칩 `전체 66 / 장비 4 / 주문서·재료 3 / 물약 3 / 스킬북 56`. B01~B19 PASS |
| 1b | 격자 가방 원탭 동작 (기존 공식 그대로 호출) | ✅ | 실측: **장착**(`equipItem`) 빈 방어구 슬롯 → armor 착용 완료(filled 4→3) · **강화 +1**(`enhanceItem`) 100% 안전 성공 → +1 배지 · 루멘 80 + 주문서 1 소모 · **세공**(`reforgeItem`) 세공석 1 + 루멘 1,876 소모 · 옵션 3줄 재추첨 · **물약 사용**(`usePotion`) HP 30% 리더 → 보유 수 감소 · **판매** 루멘 +722 · **스킬북 배우기**(`v5631Learn`) · **망각의 주문서 섹션**(`details`) 스킬북 탭에 보존 |
| 2 | **🏠 [아지트 편성] + 🔒 영웅+ / 인연 / 서사 보호 잠금** (시제품 `ui_20270101_agit_lock_prototype/` 52/52 PASS 이식) | ✅ | 로스터 목록을 `v5633RenderRosterSheet` 로 교체(상세 `openRosterCid` 는 기존 경로 그대로!). 필터 `전체|출격|원정|아지트|잠금` + 탭바 `아지트 N/4` · 정렬 5칩(등급·전투력·최신·레벨·이름) · 등급 아코디언 **매직·일반 기본 접힘**(`기본 접힘 · 탭해서 펼치기`, 탭 → 열림) · 카드 `🔒 금빛 ↔ 🔓 회색` 원탭 토글(단색 SVG · 이모지 0) · 보호 규칙 `영웅+(rank≥3) ∪ 인연(리더·메인 편성과 관계) ∪ 서사(고유 영웅 서사 키)` 자동 잠금 · 리더 고정 · override 는 `save.locked`(기존) / `save.lockOff`(신규 필드)만 저장 → **새 localStorage 키 0** · 아지트 편성 `save.agitTeam`(최대 4 · 기존 `save.agit` 부동산 상태와 별개) · 4명 초과 `full` 거부 · 카드 탭 배치/해제 · 슬롯 탭 해제. C01~C15 PASS |
| 2b | **합성 보호 경고 모달** | ✅ | `synth-do-av` · `synth-batch-av` 진입 훅에서 잠금 재료(override 우선 → 보호 규칙) 검사 → `#v5633ProtectWarn` 모달(`보호 잠금 경고` · 칩 이름+사유+SVG 아이콘 · 보호 규칙 3종 · `[잠금 해제하고 진행]` `[돌아가기]`). 실측: 영웅+ 4장 → 모달 · **돌아가기** = 잠금·보호 수 유지 · **해제하고 진행** = 해당 id `lockOff` 기록 후 합성 실행(대기함 선택 4→0). C16~C18 PASS |
| 3 | **🗿 루멘 던전 4~5층 정품 Tripo H3.5 맨손 4종 3D 실배치** | ✅ | `assets/{minotaur,abyssal_ogre_king,lich,golden_baphomet}_h35_opt.glb` 무손실 복사(sha16 `ffe31ae67624c6d1`·`a66b66c21a0ff149`·`56cbe2c87acc3571`·`d8d7d0fe74f498d1` · 전부 **65본 Mixamo · anims 0 · 1024² WebP 3장 · 1.09~1.30MB**). MODELS·MODEL_KEYS·RIGGED_KEYS·MOTION_CLASS·MONSTER_DROPS·ENEMY_DEFS 등록 후 **구 대체 몹 전면 교체**: 4층 `minotaur 380 / lich 300 / abyssal_ogre_king 30(elite)` · 5층 `minotaur 220 / lich 280 / abyssal_ogre_king 60(elite)` + `CONT.maps.lumen_f5.bosses=[{kind:'golden_baphomet', role:'dungeon_boss', u:0.17113, v:0.83333}]`. 실측: 4층 스폰 = 신규 3종만(22마리 · **구 cursed_knight·tomb_warden·crystal_sprite·briar_golem·ogre·lycan·werewolf 0**) · 5층 스폰 = 신규 3종 + **황금 바포메트 보스 Lv.65 · HP 48,315** · 강제 렌더 `screenH 111.9 / 106.8 / 178.4` · 보스바 `Lv.65 황금 바포메트 · 루멘 던전 5 · 칠흑·황금 심연 금고`. D08~D12 PASS |
| 4 | **📜 장비·강화석(주문서) 던전 1~5층 — [던전] 시트 2번째 던전 개방** | ✅ | 원화 `map_gear_dungeon_1to5_art_20270101/_work/native_1344x756/floor_1..5_native_1344x756.png` + 청사진 `gear_maze_spec.py` → `shots_v5_6_33/gen_gear_dungeon.py` 로 0 크레딧 생성: `assets/maps/gear_f1..f5/`(타일 36장 webp 896×504 · `walkable_mask.png`/`shade_occl_mask.png` 5376×3024 · `minimap.jpg` · `mask_meta.json`) + `assets/jiu3d_gear_dungeon_v5633.js`(`window.JIU_GEAR` · 캠프 34/34/34/33/33 · 슬롯 72/72/72/69/69 · 포탈 F1→F2→F3→F4→F5→`silver_citadel`). **[던전] 시트 상단에 ① 루멘 던전 · ② 장비·강화석(주문서) 던전 두 탭 나란히**(각 `1~5층 · 일일 1시간` + 남은 시간 `60:00` 동시 표시) → 5층 카드(층명·테마·몹·드랍·포탈·Lv 조건 `[입장]`). **독립 일일 타이머** `save.gearDungeon={date, leftSec, lastFloor}`(루멘 `save.dungeon` 과 별개 · 00:00 KST 충전 · 새 localStorage 키 0). 실측: DOM [입장] 클릭 → `gear_f1` · 스폰 = 풀 몹만(드워프 도굴꾼·임프 대장장이·은줄 거미 Lv.28~31) · 타이머 3594→3591 감소 중 **루멘 타이머 3600 유지** · 5층 `gear_f5` 풀(Lv.50) · `leave` → ③ 백은 귀환. D01~D07 PASS |
| 4b | 장비·강화석 5층 테마 · 레벨대 | ✅ | 1층 무기고 석실 Lv.30+(28~36) · 2층 청금 대장간 35+(34~42) · 3층 핏빛 연단실 40+(40~48) · 4층 흑요석 모루 전당 45+(46~54) · 5층 성광 신기 금고 50+(50~99→보스 Lv.65 고정). S03·S09 PASS |
| 5 | **[Steering 04:05] `island_v2` 마스크 불변식 위반(P0-1) 클램프** | ✅ | `assets/maps/island_v2/shade_occl_mask.png` 에 `shade_occl[walkable==0]=0` 1회 후처리(변경 27px · 원본 `shots_v5_6_33/backup/island_v2_shade_occl_mask_before_v5633.png` 보존 · walkable_mask.png 무변경 sha16 `3650ac747f8f76a8` · shade sha16 `3eb18d5bbd3f98c1`→`603de8d2d49adab6` · `MASK_SRC.island.ver 5631→5633` 캐시버스터). 재검증: **대륙 6맵 전부 `walk=0 ∩ shade>8 == 0px` · `walk=0 ∩ shade>0 == 0px`** · 루멘 5맵 0px · 장비·강화석 신규 5맵 0px. S05~S07 PASS. **P1 물가 누수·스페클 정리는 v5.6.34 후보로 미손대** |

## 2. 마스크 · 자산 실측 요약

| 대상 | 결과 |
|---|---|
| 대륙 6맵 (island_v2·bridge_v1·gateway_v4·silver_v4·cherry_v3·fairy_v2) | `walk=0 ∩ shade>8 = 0px` · `walk=0 ∩ shade>0 = 0px` — **전 6맵 100%** |
| 루멘 던전 1~5층 | `walk=0 ∩ shade>8 = 0px` · `walk=0 ∩ shade>0 = 0px` — 전 5층 |
| 장비·강화석 던전 1~5층 (신규) | walk 74.0 / 71.1 / 68.5 / 75.4 / 68.8% · 연결 컴포넌트 **1개 100%**(16px 미세 조각 제거) · 겹침 **0px** · 캠프 34/34/34/33/33 · 입구 스폰·층 포탈 모두 walk=255 실측 |
| Tripo H3.5 맨손 4종 | 65본 · Mixamo · anims 0 · 이미지 3장(1024² WebP base/normal + 512² MR) · 1,303,864 / 1,090,024 / 1,209,016 / 1,193,568 B — 원본 sha16 일치 |

## 3. 정직한 한계 · 판단 기록

- **abyssal_ogre_king(심연 오우거 약탈왕)은 플레이어블 영웅으로 등록하지 않음** — 이번 세트 지시는 "5층 정예 네임드 · 영웅 플레이어블 등록 포함 여부 확인"이었고, 게임의 플레이어블 출시 철칙(전설·히든 고유 스킬 완성 + 영웅 CC기·초상화/전신 자산 확보)이 아직 미비해 **적(elite·midBoss) 전용**으로만 배치했습니다. 필요 시 v5.6.34 에서 고유 스킬·초상화와 함께 등록.
- **루멘 4~5층 배치 근거** — 원본 문서 4종 모두 "5층" 지정(미노타우로스 5층 몹 · 약탈왕 5층 정예 네임드 · 리치 5층 몹 · 황금 바포메트 5층 최종 보스). 5층을 중심으로 배치하고, 4층은 "5층으로 가는 관문"으로서 같은 4종 중 3종(약탈왕 elite 낮은 가중 30)을 미리 배치해 대체 몹을 100% 교체했습니다.
- **황금 바포메트 레벨 고정** — 루멘 5층 존 `lvMax=99` 라서 상향 공식이 Lv.104·HP 2.78M 로 폭주하던 것을 `V5629_BOSS_LEVEL.golden_baphomet=[60,5]`(Lv.65 고정 · HP 48,315 · ATK 112)로 못박았습니다(최종 보스 밸런스 · 사망 시 ③ 백은 마을 귀환 유지).
- **장비·강화석 던전 몹 풀** — 신규 GLB 없이 기존 3D 재사용(0 크레딧). 1층 드워프·임프·은줄 거미 / 2층 리자드맨·안개 요정·임프·수정 정령 / 3층 심연 트롤·가시 골렘·수정 정령(+저주받은 기사 40) / 4층 트롤·골렘·정령·리자드맨·기사 / 5층 트롤·골렘·정령·안개 요정·기사. 던전 정체성(장비·주문서 드랍)은 `drops` 문구로 안내.
- **아지트 편성 효과** — 이번 세트는 편성 UI·저장(최대 4명)까지이며, 아지트 상주 효과(경험치·회복 등) 수치는 범위 밖이라 기존 아지트 모듈을 건드리지 않았습니다(`save.agit` 별개).
- **인연 잠금** — 리더·메인 편성과의 관계(`relationsAll`)가 실제로 형성된 동료만 "인연" 사유로 잠깁니다. 신규 세이브에서는 아직 관계가 없어 사유가 붙지 않으며, 관계 형성 후 자동으로 적용됩니다(캐시 1.2초).
- **장비·강화석 던전 원화** — native 1344×756 5장을 LANCZOS ×4 업스케일 후 6×6(896×504)로 절단해 webp q88 저장. 업스케일 특성상 원화 이상의 디테일은 없습니다.
- **격자 가방 스킬북 표시** — v5631 공용 스킬북 32종은 전용 아이콘(webp), 합성 재료 스킬북(v90)은 아이콘 자산이 없어 2글자 명패로 표시합니다.

## 4. 라이브 검증 (GitHub Pages)

`https://likeljh1113.github.io/jiu-3d-test/` — `live_v5633_report.json`

| 체크 | 결과 | 실측 |
|---|---|---|
| L01 index v5.6.33 sha 일치 | ✅ | local = served sha1 `c3507640cb88…` · 2,947,927 B |
| L02 라이브 자산 200 | ✅ | 43개 전부 200 (gear js · GLB 4종 · gear_f1~5 타일/마스크/미니맵/메타 · island shade v5633 · 보드/지표/보고서) |
| L03 변경 자산 sha 일치 | ✅ | index · gear js · GLB 4종 · island shade · gear_f1~5 walk/shade 10종 전부 일치 |
| L04 슬림 확인 | ✅ | `shots_v5_6_32/*` 200 아님 · `shots_v5_6_33/{_work,backup,raw}/*` 비공개 |
| L05 라이브 부팅 v5.6.33 | ✅ | title/badge `v5.6.33` · gearKeys 5 · lumenKeys 5 |
| L06~L08 격자 가방 | ✅ | 탭 6 · 7열 64px · 겹침 0 · ×0 숨김 · 원탭 [장착] 성공 · 강화 pips 9 · 성공률 100% |
| L09~L10 아지트·보호 잠금 | ✅ | 필터 5 · 아코디언(일반 접힘) · 영웅+ 자동 잠금 · overrideOff 토글 · 아지트 독 4슬롯 · 배치 OK |
| L11~L12 [던전] 2탭 + 장비·강화석 1층 입장 | ✅ | ① 루멘/② 장비·강화석 나란히 · 5층 카드 · `gear_f1` 스폰 16마리 풀 몹만 · 타이머 3595.8→3592.3 |
| L13 루멘 4층 | ✅ | 신규 3종만(21마리) · 미노타우로스 screenH 111.9 |
| L14 루멘 5층 최종 보스 | ✅ | 황금 바포메트 Lv.65 · HP 48,315 · 풀 4종 |
| L15~L16 저장 호환·오류 | ✅ | localStorage 키 3종 그대로(새 키 0) · 콘솔 오류 0 · 404 0 |

## 5. 산출물 · 재현

```
shots_v5_6_33/
  v5_6_33_board.png            검수 보드 (1680×4424 · read_file 눈검수 완료)
  v5_6_33_final_report.md      이 문서
  metrics_v5633.json           로컬 61/61 PASS 지표 + 파일 sha16
  live_v5633_report.json       라이브 검증 리포트
  verify_v5633.py              로컬 검증 (S 정적 · B 가방 · C 편성/잠금/합성 · D 던전/3D)
  live_v5633.py                라이브 검증
  make_board_v5633.py          보드 합성
  gen_gear_dungeon.py          장비·강화석 던전 1~5층 자산·데이터 생성
  patch_5633_a.py ~ d.py       index.html 패치 (rep() exact-match assert)
  _work/{smoke,probe_*}.py     개발 중 실측 스크립트
  backup/                      index_before_v5633.html · index_after_A_B.html · index_after_A_B_C.html · island_v2 shade before
  raw/                         실캡처 v5633_*.png (비공개)
```
- 로컬 검증: `python3 shots_v5_6_33/verify_v5633.py S` → `B` → `C` → `D` (각각 새 브라우저 · 누적 지표)
- 보드: `python3 shots_v5_6_33/make_board_v5633.py`
- 라이브: `python3 shots_v5_6_33/live_v5633.py`
- 자산 재생성: `python3 shots_v5_6_33/gen_gear_dungeon.py`
- 변경 파일 sha16: index.html `985cbfcae868efc7` · jiu3d_gear_dungeon_v5633.js `c336ead113dfe378` · island_v2 shade `603de8d2d49adab6` · minotaur `ffe31ae67624c6d1` · abyssal_ogre_king `a66b66c21a0ff149` · lich `56cbe2c87acc3571` · golden_baphomet `d8d7d0fe74f498d1`
