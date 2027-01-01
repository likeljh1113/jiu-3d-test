# 《JIU ONLINE》 3D · v5.6.37 최종 보고

- **버전**: `ASSET_VER=5637` · 배지 `3D · v5.6.37` · 타이틀 `《JIU ONLINE》 3D · v5.6.37 · 태초의 섬`
- **배포**: `origin/gh-pages` `007d1d4` → `https://likeljh1113.github.io/jiu-3d-test/`
- **검증**: LOCALPASS 18/18 · **LIVEPASS 18/18** (콘솔 오류 0 · 404 0 · 셰이더 오류 0)
- **크레딧**: Tripo 0 · images 0 · videos 0 (전부 로컬 결정적)

## 반영 내역 (확정 5건 + P0)
1. **12맵 4K 타일 + 난간 마스크 (ver 5637)**
   - `lumen_f2~5 · gear_f1~5 · cherry_v3 · fairy_v2` 4K sharp 416타일 중 `lumen_f1` 36장은 **진짜 2×2 HQ 신규 생성본**(`map_lumen_f1_hq_2x2_20270101/tiles`, 896×504 × 36 · 1.40MB)으로 교체(스티어링 #80009).
   - `lumen_f1` `walkable_mask.png` + `shade_occl_mask.png` = 2874 짝 수리본, `MASK_SRC.lumen_f1.ver '5632'→'5637'`. 실게임 walkFrac 0.7448 · `walk0∩shade>8 = 0px`.
2. **오크 숲(`2880`) 하단 수평 seam 수리 (`#79616`)**
   - 원인: 각 타일을 마스터에서 개별 LANCZOS 업스케일 → 경계 1px 클램프(≈6px 칼선). 경계 = `tile r4_c8↓ ↔ r5_c8↑` (y≈665).
   - 수리: 마스터 P=12 패딩 컨텍스트 재슬라이스로 `island_v2` 121타일 재생성. 네이티브 경계 diff H 6.10→2.18 · 최대 13.64→3.71 · r4/r5 c8 7.02→2.42.
   - BEFORE/AFTER: `seam_r4r5_c8_wide.png` / `seam_r4r5_c8_wide_after.png` (+ 인게임 `raw/v5637_orc_forest_after.png`).
3. **세이렌 «그림자 처형 v2» 진짜 세이렌 10기 실루엣 (`#79512`)**
   - `makeRigInstance('seiren')` 3D 리그 클론 10기 + 흑자주 반투명 실루엣 셰이더(fresnel 자주 rim) + `poseKarina` 돌진 참격 포즈 + 쌍검 잔상 additive 2줄. 폴백 = `fb_seiren_cutout.webp` 2D 빌보드 → 최후에만 기존 빌보드.
   - 36° 등각 링(1.8wu) → 0.20s 뜸 → 1→10기 가속 돌진 → X자 대참격 + 3.5s 잔흔 유지. 실측 `cloneSrc='rig3d'`, `cloneCount=10`.
4. **도감 보상 다이어트 (`#79357~#79407`)**
   - 개별 ATK/STR/AC 전면 제거. 등급별 [1·5·10·50개]: common `HP+1 → HP회복+0.04 → MP회복+0.04 → 추가피해+1` / variant `HP+1 → 물약회복+0.2% → MP+1 → +1` / elite `HP+1 → HP회복+0.04 → 물약회복+0.1% → +1` / midboss `HP+1 → MP+1 → MP회복+0.1 → +1` / boss(legend 포함) `HP+2 → MP+1 → 물약회복+0.2% → +1`.
   - 누적 시뮬레이션: 50종 `HP+52 MP+17 HP회복+1.32 MP회복+1.30 물약+3.6% 추가피해+50` / 100종 `HP+106 MP+27 +2.92 +2.90 +5.8% +100` / 153종 전 종 `HP+171 MP+48 HP회복+4.20 MP회복+4.28 물약+10.0% 추가피해+153` (그중 50개 마일스톤 합 = +153).
   - `recalcComp`에 REGEN/MPREGEN/POTION/ADDDMG 반영 · `dealAllyHit`·`duelDamage`에 고정 `+addDmg` · `codex_ui_core.js` 라벨/소수 표시 · `essences_all_monsters.json` `bonus_stat` 갱신 · 구 세이브 1회 재계산(`v5637ResyncCodexBonus`, `codexBonusVer=2`).
5. **P0 AUTO 재개 = 현재 맵 유지 (`#79768`)**
   - AUTO ON 전환 3곳 + `v5635PauseToggle` 재개에서 `ccAutoTravelTick(true,'auto_on')` 폐지 → `v5637AutoResumeLock()` (현재 맵·현재 레벨 `ccAutoHold` 고정).
   - `ccAutoTravelTick()`은 사용자 명시 이동 요청(`ccUserTravelReqAt` 8초 내 — 월드맵·배너 이동·지휘 적용)일 때만 허용.
   - 검증: 요정 숲 → AUTO OFF(스와이프) → AUTO ON(탭) → 5초 뒤에도 `fairy_forest` · `lastAuto=null` · hold map `fairy_forest` (B03 PASS).

## 산출물 (`shots_v5_6_37/`)
- `verify_v5637.py` · `verify_v5637_report.json` · `live_v5637_report.json` · `v5_6_37_board.png` · `raw/` · `raw_live/`
