# 《JIU ONLINE》 3D v5.6.32 — 최종 보고 (루멘 던전 1~5층 · 예배당 P0 · 명중/MISS · 보스밸런스 · 링 제거)

- **기준 라이브**: `v5.6.31` (`origin/gh-pages b5a8330`)
- **배포**: `origin/gh-pages` → `1125738` (슬림 배포) → `42a0027` (raw 비공개 보정) → 최종 보고 커밋
- **로컬 검증**: **39/39 PASS** (`metrics_v5632.json`, 오류 0 · 404 0)
- **라이브 검증**: **13/13 PASS · `LIVEPASS True`** (`live_v5632_report.json`, index sha1 `709b5add…` 일치, 콘솔 오류 0 · 404 0)
- **0 크레딧 · images 0 · Tripo 0** — 이번 빌드에서 외부 생성 호출 0 (Tripo GLB 4종은 이미 만들어 둔 자산 복사만)
- 보드: `shots_v5_6_32/v5_6_32_board.png` (1680×4010 · `read_file` 직접 눈검수 완료)

---

## 1. 필수 항목 1~7 반영 결과

| # | 항목 | 결과 | 실측 근거 |
|---|---|---|---|
| 1 | **P0 `#76712` ②-1 예배당 `walk=0` 재커팅** | ✅ | `assets/catacomb_v2_3x3/walkable_mask.png` 타일 r0c0 재커팅: 북쪽 석벽·중앙 기둥(960,620)·우측 기둥(2265,745)·좌측 돌 받침대/제단 대 → `walk=0`. 타일 통행률 **92.4% → 41.3%**, 전체 맵 **95.17% → 89.5%**, 연결 컴포넌트 **1개 100%**. E01 좌표 실측: 벽 3점·기둥·제단·받침대 = 0, 바닥 3점 = 1. `MASK_SRC.catacomb ver 552c→5632`. 빨강 오버레이 전/후: `raw/v5632_12_cathedral_mask_{before,after}.png` (보드 ①) |
| 1b | **좌상단 이름표 겹침 정리** | ✅ | `.plate.ally z-index:3 > .plate.enemy z-index:1` · 실제 offsetHeight 기반 겹침 판정 + 앵커 클램프 뒤 겹치면 좌우 회피 배치. E02 PASS |
| 2 | **P0 `#76641` ⚙ 설정 버튼 무반응** | ✅ | 원인: `.hud{pointer-events:none}` 상속 → `.hud-quick`·버튼에 `pointer-events:auto` 누락(설정·소리·절전 3버튼 모두 클릭 불가). `.hud-quick{pointer-events:auto}` + `.hud-quick .btn.icon.hq{pointer-events:auto;cursor:pointer}` → 실제 마우스 클릭 → `state.sheet='settings'` (A02 · L06 PASS, 데스크톱 1280×720·모바일 가로 915×412 동일) |
| 3 | **[상점]→[던전] 교체 + 루멘 던전 1~5층 개방** | ✅ | 우측 퀵메뉴 `#btnShop` 자리 그대로 `#btnDungeon`(라벨 `던전`·단축키 B 유지·뱃지에 남은 시간 MM:SS). `openSheet('dungeon')` → 5층 카드(층명·레벨·테마·몹·층 포탈) → [입장]. **일일 1시간 / 00:00 KST 충전** (`save.dungeon={date,leftSec:3600}` · 던전 안에 있을 때만 실경과 시각 차감 · 0이 되면 자동 귀환). 실측: B01~B09·L10·L11 PASS (실클릭 입장 → `lumen_f1`, `dwarf_raider`·`imp_blacksmith` 스폰, 타이머 4.5초→4.1초 차감, 포탈 F1→F2→F3→F4→F5→나가기 복귀) |
| 3b | **루멘 던전 5맵 (6×6 미궁)** | ✅ | `lumen_maze_spec.py` 도면 그대로 0 크레딧 절차 렌더: `assets/maps/lumen_f1..f5/` (타일 36장 webp · `walkable_mask.png`/`shade_occl_mask.png` 5376×3024 · `minimap.jpg` · `mask_meta.json`) + `assets/jiu3d_lumen_dungeon_v5632.js` (층별 1존·캠프 34·72슬롯·포탈). 런타임에 `CONT` 로 병합(정본 파일 무수정). 층별: 1층 찬란한 황금 회랑(Lv.28~36, Lv.30+) · 2층 호박빛 보물 광산(34~42, 35+) · 3층 자수정 대금고(40~48, 40+) · 4층 진홍의 용광로(46~54, 45+) · 5층 칠흑·황금 심연 금고(50~99, 50+) |
| 3c | **Tripo H3.5 맨손 4종 3D 등록·배치** | ✅ | `assets/{dwarf_raider,imp_blacksmith,lizardman_spearman,abyssal_troll}_h35_opt.glb` 복사(무손실, sha16 원본 일치: `7b8fb096…`·`c43f8bac…`·`da3f7384…`·`4311c0d4…`) · MODELS/MODEL_KEYS/RIGGED_KEYS/MOTION_CLASS/MONSTER_DROPS/ENEMY_DEFS 등록(65본 · 스케일 드워프 140cm 0.875× · 임프 110cm 0.6875× · 리자드맨 190cm 1.1875× · 트롤 230cm 1.4375×). 배치: `dwarf_raider` 1층 · `imp_blacksmith` 1~2층 · `lizardman_spearman` 2층 · `abyssal_troll` 3층 (B04·B06·B07·L11 스폰 실측) |
| 4 | **전역 바닥 평면 원형 링 전면 제거** | ✅ | `spawnRing()` 무동작화 + `makeGradeAura`/`makeSwordSaintAura` RingGeometry 메시 · `_ringUnitGeo`/`_ringThinGeo`/`_fxRingGeo` 생성 · `attachSpawnFx`/`_shadowGroundGeo` 링 제거. **접지 그림자·4×4 플립북·지면 균열 데칼·보스 예고 장판·돔 림은 유지.** A09: `ringAudit=[]` · `fxRingCount=0` |
| 5a | **🎯 명중(HIT) 아이콘·수치** `#76522·#76531·#76542` | ✅ | `assets/icons/stat_hit_512.webp` 복사 → **좌상단 미니 상태창**(방어력 뒤 `st-hit`, 12px 아이콘 + 수치) · **D안 장비 휠**(`ATK · DEF · 🎯 HIT · HP`). A03·A04 (wheelSumText `ATK 9 · DEF 4HIT 0 · HP 84`)·L07 PASS |
| 5b | **리니지W식 레벨 차 + HIT MISS 공식** `#76557·#76566` | ✅ | `v5632HitChance` — gap≤0 100% · +1 98% · +2 95% · +3~5 95→75% · +6~10 75→45% · +11~15 45→30% · 하한 10% · `hitAdd × 2.5%p` 상쇄(최대 100%). 빗나가면 `MISS` 플로터(청회색 `miss` 스타일) + `state.missN`/`lastMiss`. A05 표 실측 `[100,98,95,75,45,30, hit20→80, up→100]` · A10 실전: Lv.1 리더 vs Lv.33 모르가스 → `missN>0 · chancePct 10` |
| 5c | **일반 몹 레벨 차 피격 증폭** `#76672` | ✅ | `damageAlly(u, raw, atkLv)` — `gap>0` 이면 피해 `×(1 + min(1.2, gap×0.06))` (상한 +120%). 평타·광역 예고 타격 모두 적용. A11 실전: Lv.1 ← Lv.33 `amp 2.2 (raw 65 → dmg 139)`, `lvAmp(1,17)=1.96`, `lvAmp(17,17)=1` |
| 5d | **보스 밸런스** `#76578·#76586·#76600·#76754` | ✅ | `morgas_boss` **Lv.33 고정**(`V5629_BOSS_LEVEL 34+5→28+5`) · **ATK 30→62** · **speed 0.46→0.66** / `goblin_chieftain 19→36` · `kartoon 21→40` · `king_bugbear 45→88` · `death_knight 52→115` · `balrog 76→155` · `grove_warden_boss 48→94` · `abyssal_broodmother_boss 36→70` · `amber_queen_ant_boss 30→60` · `lighthouse_keeper 14→27` · `bugbear_warlord 19→36` · `morgana_boss 18→35` · `goblin_warchief 15→29`. A06·C01(실제 스폰 `kind=morgas_boss lv=33 atk=62 hpMax=29569`)·L08 PASS |
| 5e | **미적용 성향 스탯 2종 수리** `#76615` | ✅ | `recalcComp`: `c.evade = clamp(eq.evade + m.evadeAdd, 0, 30)` · `c.delay /= (1 + m.aspdPts×0.01)`. A07 `restless`(회피+1·공속+1) 실측 `evade 0→1 · delay 1.018→1.008` |
| 5f | **직업별 무기 착용 제한** `#76498·#76510` | ✅ | `v5632WeaponGroupOf/Allowed`: 궁수=활/석궁 · 마법사=지팡이 · 기사·전사·군주(검성·창병 포함)=검/대검/창/도끼(+철퇴·망치·낫) · 암살자/도적(세이렌·제이드)=단검/한손검/쌍검. `equipItem`(수동) · `autoEquipBest`([자동 장착]) · `autoEquipAll`([전원 자동 장착]) 전 경로 검증. A08: 카리나 기준 철검·대검 허용 / 활·지팡이·단검 차단, `equipTest` 활 → `{ok:false, reason:'job_weapon'}` |
| 6 | **localStorage 영구 보스 쿨타임** `respawnAtMs` `#76280` | ✅ | `save.bossRespawnAtMs` 신설(마이그레이션: 기존 `bossCdUntil` 이월) · 보스 격파 시 `bossCdUntil`+`respawnAtMs` 동시 기록 · `applyMap` 은 둘 중 큰 절대시각으로 `roomBossT` 복원 · `placePartyAt`(구 L12768 초기화) 폐기 → 남은 시간 복원. C01→C02(킬 → `respawnAtMs` 기록, `roomBossT 599.7`)→C03(맵 이동 복귀 후 592.0 유지)→**C04(새로고침 후 586.9 유지 · 모르가스 미출현)** PASS. 던전/원정 시트에 남은 `MM:SS` 표시(`v5632BossCdLineHtml`) |
| 7 | **📜 망각의 주문서** `#76093·#76097·#76100` | ✅ | `assets/icons/scroll_oblivion_512.webp` 복사 · `assets/town_npcs_data.js` `SCROLL_ITEMS`에 `oblivion` 30,000 루멘 추가(③ 백은 성채 주문서 상인 아린 · 6종→7종 · 지인 할인 10% 동일 적용) · `save.oblivionScrolls` · 스킬북 탭 상단 「📜 망각의 주문서 — 습득한 공용 스킬」 섹션 + 두 번 누르기 확인(`data-v5632-forget`) · `v5632ForgetShared`(전설/히든 고유 스킬은 맵에 없어 원천 제외 · 주문서 0장이면 차단) · 슬롯 쿨다운 정리 + recalcComp + saveNow. A12(상점 7종)·A13(아린: `fireball` 습득→망각 ok · 목록에서 제거 · 주문서 2→1장) PASS |

## 2. steering 추가 반영

| 항목 | 결과 | 근거 |
|---|---|---|
| **2844 P0 — 감상 「카리나」 탭 버그** | ✅ | `makeGalleryUnit/getGalleryUnit` 의 `if (kind==='karina') return karinaUnit` 제거 → 감상 전용 **65본 스킨드 클론** (`cloneSkinnedScene(RIG_TEMPLATES.karina.root)` + 재질 클론 + 무기 소켓·`rig.weapons` 클론, 리더 공유 rigRoot 불간섭). `unitBodyMats/_hdMatsOf/weaponProbe/jobWeaponInfo` 도 감상 클론 우선. D01: 리더=세이렌일 때 「카리나」 탭 → `curKind=karina · cloned:true · sameAsLeaderRig:false · bones≥20`, 「세이렌」 탭 → `curKind=seiren` · L09 라이브 PASS · 보드 ④ 눈검수(카리나=뿔관·낫 사신 / 세이렌=백발 쌍단검) |
| **2844 — 카리나·세이렌 천 끈 재웨이트 GLB** | ✅ | `fix_20270101_karina_cloth/karina_h35_fixed_opt.glb`(2,514,676 B)·`seiren_h35_fixed_opt.glb`(1,103,384 B) → `assets/karina_h35_opt.glb`·`assets/seiren_h35_opt.glb` 교체 (원본은 `shots_v5_6_32/backup/*_before_v5632.glb` 보존 · `?v=5632` 캐시버스터) |

## 3. v5.6.33 이월 (명시)

남은 시간 안에 무리하게 넣기보다 깨끗한 이월로 정리했습니다 — 시제품은 완료 상태 그대로 보존돼 있습니다.

1. **🎒 리니지W식 격자 [가방·강화·세공·주문서·스킬북]** — 시제품 48/48 PASS: `work/aden-idle-rpg/ui_20270101_grid_bag_prototype/` (`README.md` 이식 가이드 · `shots/{bag,enhance,reforge}.png` · 히든 견본 1칸은 실게임 제외). 실게임 `renderBagSheet`/`gearRowHtml`·`.inv-row` → 7×7 64px 격자 + 우측 436px 상세 카드 + `×0` 숨김 + `+N`/`×N` 배지 이식 필요(표시 레이어만, 저장 스키마 변경 0).
2. **🏠 [아지트 편성] + 🔒 보호 잠금** — 시제품 52/52 PASS: `work/aden-idle-rpg/ui_20270101_agit_lock_prototype/` (`README.md` 5단계 이식 가이드).

## 4. 정직한 한계 (미완/대체)

- **4~5층 신규 몹 3D 미제작** — Tripo 루멘 4~5층 4종(미노타우로스·심연 오우거 약탈왕·리치·황금 바포메트)은 아직 자산이 없어 4층 `cursed_knight/tomb_warden/crystal_sprite/briar_golem`, 5층 `ogre/lycan/werewolf/tomb_warden`(기존 3D)로 대체 배치했습니다.
- **루멘 던전 타일 아트** — 2D 원화/Painter 작업 없이 `lumen_maze_spec.py` 도면에서 **절차 도면(0 크레딧)**으로 생성(방·복도·소품·글로우·바닥 타일). 구조·통행·발광은 청사진 그대로지만 손그림 일러스트 톤은 아닙니다.
- **던전 보스 없음** — 1~5층 필드형 미궁(층 포탈 연결), 층 보스는 미배치.
- **보스 쿨 MM:SS** — 던전 시트(`renderDungeonSheet`)에 남은 시간 줄로 표시(별도 [원정] 탭 상시 배지 아님).

## 5. 산출물 · 재현

```
shots_v5_6_32/
  v5_6_32_board.png            검수 보드 (read_file 눈검수 완료)
  v5_6_32_final_report.md      이 문서
  metrics_v5632.json           로컬 39/39 PASS 지표 + 파일 sha16
  live_v5632_report.json       라이브 13/13 · LIVEPASS True
  verify_v5632.py + _work/verify_{a2,b1,b2,c1,c2,c3,d,e}.py   로컬 검증 (분할 실행)
  live_v5632.py                라이브 검증
  make_board_v5632.py          보드 합성
  patch_5632_a.py / patch_5632_b.py   index.html 패치 (rep() 전건 exact-match assert)
  _work/gen_lumen.py           루멘 던전 1~5층 자산 생성 (도면 → 타일·마스크·데이터)
  backup/                      index_before_v5632.html · town_npcs_data_before · catacomb mask before · karina/seiren glb before
  raw/                         실캡처·전후 오버레이 (비공개)
```
- `python3 shots_v5_6_32/_work/gen_lumen.py` → 루멘 5층 타일·마스크·`jiu3d_lumen_dungeon_v5632.js` 재생성
- 로컬: `python3 shots_v5_6_32/verify_v5632.py A` 후 `_work/verify_{a2,b1,b2,c1(KEEP),c2,c3,d,e}.py`
- 라이브: `python3 shots_v5_6_32/live_v5632.py`
- 변경 파일 sha16: index `7c4d88b86012c482` · catacomb mask `31c0ca4bcd35ca13` · karina `d50b88b6d992fe20` · seiren `d1a8b2e660ca6ad8` · lumen js `5fe58b90667e4207` · town_npcs `817de94654802a5a`
