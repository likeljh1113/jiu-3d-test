# 《JIU ONLINE》 3D · v5.6.2 대마감 통합 패치 — 검증 산출물 (0 크레딧)

- **작업 범위**: `work/jiu-3d-test-ghpages/` 단독 · 유료 API 0회 · `downloads/` · `work/aden-idle-rpg/` 원본 무수정(자산은 `assets/` 로 복사·파생만)
- **세이브**: `jiu3d_v5_save` 100% 호환 · 새 localStorage 키 0 (`save.*` 서브 필드 `teleportScrolls · bossCdUntil · eliteCdUntil · enhCdUntil · trailerSeen · duelRest · duelNextEventAt · knightSkills`)
- **검증 결과**: **64 / 64 PASS** (`v5_6_2_verify.json` · A 50 + B 8 + C 6) · `error_count 0` · 본문 유니코드 이모지 0 · 배지 `3D · v5.6.2`
- **보드**: `v5_6_2_board.png` (1268×2352, 24타일)

## 포함 항목 8대 묶음 — 실측

| # | 항목 | 실측 결과 |
|---|---|---|
| 1 | **HUD 3대 정리** (`#57211` · `#57390`) | 좌상단 구형 `.hud-plate` 철거 → 슬림 1줄 칩 `#hudChip`(높이 21.9px · `3D · v5.6.2` + 루멘·처치·편성) · 우측 4×3 메뉴에 `menu_icons_6_atlas.webp` 6종(원정·스토리·지휘·도감·합성·퀘스트) 교체 · 1280×720 52px·gap 3px / 900×432 40px·gap 2px · 미니 상태창 스탯줄 `jiu_icons` 4종(전투력 6 · 공 7 · 방 8 · 마방 10) |
| 1b | **"진짜 미니" 상태창** (`#57390`) | 1280×720: 214px(16.7vw) × 100px · 2인 하단 **33.1%** · 전장 가림 **4.74%** · 잘림 0px. 900×432: 2인 **좌우 나란히** 184px(20.4vw) × 74.4px · 세로 **24.2%** · 가림 7.12%. 840×360: 184px(21.9vw) · 세로 **29.0%** · 가림 9.15% · 하단 바 겹침 0 |
| 1c | 어필 배너 | 1280: `bottom +94px` · width 360 · 겹침 0 / 900×432·840×360: `bottom +54px` · width 336 · 토스트와도 겹침 0(토스트 `bottom +100px` 로 분리) |
| 2 | **이름표·결투장** (`2491·2493·2497·2499`) | `makePlate` 기존 DOM 선제거(uid + 같은 comp) · 프레임마다 고아 `.plate` 전수 제거 · 전몰 즉시 숨김 · 결투장 가시 이름표 **정확히 2명**(세이렌·가렌트) · **occlK 0.00**(X-ray 0) · 화이트 플래시 최대 **0.06s**(≤0.08) · 리더 "리더님…" 멘트 제외 + 말풍선 불투명도 .995 · 결투 이벤트 쿨타임 30~60분(실측 32분) · 패배자 숙소 30분 휴식(실측 1,799,484ms) · 휴식 중 결투 `reason:resting` · 리더 휴식 중 AUTO 차단 |
| 3 | **직업별 3D 무기 20종 + 사거리** | 갤러리 20종 전수: 장검(기사·검사·군주·베아·세레나·로웬·검성·가렌트=대검) · 제이드 쌍단검(양손) · 궁수 4종 장궁(왼손) · 마법사 4종 지팡이 · 카이엔 장창 · **세이렌은 원본 GLB 쌍단검 유지(중복 부착 0)** · 사거리: 궁수 2.10~2.15 > 마법사 1.95~2.00 > 창병 1.05 > 기사·검성 0.70~0.76·군주 0.70 > 쌍단검 0.56~0.58 |
| 4 | **기사·검사 4종 + 검성 «불멸의 서약»** | `assets/jiu3d_knight_skills_core.js` 배선 · 4종 cast ok(강철 소용돌이 1·성광 베기 2·심판의 낙하 pending→tick 폭발·운명 절단 1타+0.25초 교차 폭발) · 5타 황금 검기 · HP 0 → **3초 봉인**(sealed · invuln · forcedAggro · canUsePotion false · 전몰 false) → **HP 30% 부활 + 1초 무적**(자동 포션 허용 → 65%까지 회복 확인) → **12시간 쿨**(43,200,000ms) 동안 검기·부활 봉인 → 시계 +12h 후 재활성화 · 스킬 시트 KS 선형 SVG 9개 + `불멸의 서약 — 12시간 봉인` 상태 행 |
| 5 | **소환 신전 v2 + 10연차** | 회색 원통 기둥 5개 철거 → `summon_sanctuary_bg.png`(1344×756) 고딕 대성당 제단 + `summon_rune_circle_alpha.webp` 룬 마법진(제단 단상 uv 0.514·0.775 · 회전·확산·파문 링 3) · 10연차: 센터(640px)→오른팔(842)→왼팔(438)→4~9 계단식→10번 뒷줄 중앙 **머리 y 215px < 센터 머리 301px**(얼굴 안 가림) · 전원 3D 무기 장착 |
| 6 | **텔레포트 하이브리드 VFX + 자동 이동/주문서 + 쿨타임 영속** | 플립북 30프레임(5×6)·알파=휘도 아틀라스(`assets/vfx/teleport_vfx_sheet_screen.webp`, 2400×1800) Additive 빌보드 빛기둥 + 3D 바닥 룬 마법진(회전·확산) · 같은 지역 월드맵 클릭 → `manualDest` A* 자동 이동(실측 이동 확인) · 보스 클릭 → 포탈 좌표로 자동 이동 · 다른 지역: 주문서 0장 차단(`no_scroll`) / 1장 소모(3,500 루멘, 상점 `tele_scroll`) + 출발·도착 VFX → **② 지하묘지 입구(`catacomb1`)만 워프** · ① 복귀 워프 확인 · 보스룸 `roomBossT` switchMap 왕복 후에도 298.74 유지(`save.bossCdUntil`, 카르툰 300s / 모르가스 600s) · 정예 `eliteCdUntil` 3600s · 강화 `enhCdUntil` 1800s 필드(3D에 ◆ 강화 개체는 없어 필드·API만 배선) |
| 7 | **스토리 «전체» 제거 + 티저 다시보기 + 예고편 v4.1** | 스토리 탭 칩 `['talk','item','rel','exped']` · 기본 `talk` · 푸터 `[티저 다시보기]` → 예고편 오버레이 재생(seen 유지) · 예고편 v4.1(33.21s, `assets/videos/jiu_online_official_trailer_v4_1.mp4`, faststart) **최초 1회** 캐릭 생성 직후 자동 재생 → `[건너뛰기]` → `save.trailerSeen=true` · 재접속 시 생략(실측) |

## 검증 스크립트
- `verify_v562_a.py` — 1280×720 본검증 50항목 (`v5_6_2_verify_a.json`, raw 01~23)
- `verify_v562_b.py` — 무기 20종 갤러리 전수 · 재접속 예고편 생략 · v5.6.1 구세이브 호환 8항목 (`v5_6_2_verify_b.json`, raw wpn_*.png)
- `verify_v562_c.py` — 900×432 · 840×360 초슬림 미니 상태창/어필 6항목 (`v5_6_2_verify_c.json`, raw 24~25)
- `make_board_v562.py` — `v5_6_2_board.png` · `v5_6_2_verify.json` 병합 · `raw/wpn_montage20.png`
- `live_v562.py` — 라이브 HTTP 200 · 자산 200 · `error_count 0` (`v562_live_report.json`)

## 비고
- `assets/summon_rune_circle_mask_white.webp` · `assets/vfx/teleport_vfx_sheet.webp` 는 원본 복사본(파생 `_screen.webp` 가 실제 사용).
- `◆ 강화`(30분) 개체는 3D 빌드에 스포너가 없어 `save.enhCdUntil` + `enhCdMin 1800000` 필드·API 만 배선(정예 1시간은 실제 스폰 필터·리스폰에 적용).
- 부활 후 1초 무적 중 자동 포션이 허용되므로 HP 30% → 최대 65% 까지 회복될 수 있음(설계대로).
