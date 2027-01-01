# 《JIU ONLINE》 3D · v5.6.38 — 최종 보고 (2027-01-01)

- 라이브: https://likeljh1113.github.io/jiu-3d-test/ (`gh-pages 8d6b447 → 56c103f`)
- 검증: **LOCALPASS 40/40** · **LIVEPASS 21/21** · 라이브 콘솔 오류 0 · HTTP 404 0
- 비용: **0 크레딧** (Tripo 0 · images 0) · `ASSET_VER = 5638` · 표기 `3D · v5.6.38`
- 보드: `shots_v5_6_38/v5_6_38_board.png` (2400×2426)

## 통합 항목 결과
1. **① 태초의 섬 최소 마스크 + X-ray + NPC 재배치 + 맨손**
   - `assets/maps/island_v2/{walkable_mask,shade_occl_mask}.png`·`mask_meta.json` 교체, `MASK_SRC.island.ver='5638'` · maskInfo walkFrac 0.7415
   - X-ray: 수관 아래 occlK 0.104 (마을 0) — 게이트 조건 유지, X-ray 40.47%
   - NPC: 미나 768,618 · 도현 591,616 · 이린 815,650 · 철수 534,733 · returnAnchor {768,618} · 4인 전부 `walk=255 · shade=0` · **전원 맨손**(무기 0)
   - 2D 대화 일러스트: 미나(v2 `npc_mina_dialog_2d_v2_cutout.webp`) · 도현(v2) · 철수 — `#npcShopBox` 좌측 풀하이트 앵커(`.ns-npc-img` 864×1152)
2. **② 잿빛 지하묘지 최소 마스크 + X-ray 1줄 수리**
   - `assets/catacomb_v2_3x3/` 교체 · `MASK_SRC.catacomb.ver='5638'` · walkFrac 0.8657
   - `updateOcclusion()` on 조건에 `|| state.map === 'catacomb'` 추가 → 묘지 X-ray 켜짐(실측 occlK 0.875~0.969)
   - ②-3 6시 계단실 스폰: `catacomb3` zone · walk=255 · shade=0 (V19/L09 PASS)
3. **④ 요정의 안개숲 11×11 클린판 + fog 0.0**
   - `assets/maps/fairy_v2/` 121타일(4224×2376) + 마스크 ver 5638 · MAP_DIMS/TILE_MAPS/NAV_* 11×11 개정
   - `assets/env_alive_module_v1.js` `fairy_forest.fog: 0.32 → 0.0`
4. **3.5 벚꽃길 B안 11×11 한 붓 연결판**
   - `assets/maps/cherry_v3/` 121타일 + 마스크 ver 5638 · 런타임 CONT 오버레이로 cherry zones 3개(`cherry_south/mid/north`)·portals 재작성 (전 스폰 walk=255·shade=0)
   - `to_fairy_forest` (0.4262,0.19992)→fairy(0.4262,0.97) / `to_citadel` (0.5004,0.9966)→silver arrival
   - 대륙 포탈 전환 `fadeMs 300`(0.3s 암전) · 도착 토스트/링 표시 제거(무표시 자연 전환) — 실측 fade inMs/outMs 300
5. **⚔️ 검성** — 망토 수리 GLB(`sword_saint_v4_opt.glb`) · v4 «십검 일제 파열» 이식(boomAt 1.045 · 마크 FX 28 · hitstop 0.08 · flipbook 0) · 1×4 슬롯 = 액티브 4칸(성광 베기·강철 소용돌이·심판의 낙하·운명 절단) / 패시브 「불멸의 서약」은 체력바 아래 패시브 줄 전용 · 황금 검기 파동 = 실제 타격 대상 중심 좌표 · 오다치 그립 = 오른손바닥 중심 Δ(-0.0187,-0.0284,+0.0103) + 손가락 컬링 14본
6. **🏛 3D 아지트** — `hideout3d/index.html?embed=1` iframe 모듈 분리 로드(스크립트 대기 없음) · OBB 13 + 원 2 · 레이캐스트 X-ray occluder 14 · 실패/14초 타임아웃 시 기존 2D 무대 폴백 · 동료 수다 30줄(`companion_chatter_30.json`) 5.2초 순환 말풍선
7. **몹 ATK 재밸런싱** — 거미 20/22/25 · 안개 요정 32 · 수정 정령 35 · 덩굴 골렘 39 · 오거 27 · 임프 29 (드워프 24 위계) · 보스 94 유지
8. **Stuck-Recovery Engine** — 0.4s 막힘 → 16방향 슬라이딩 · 1.8s → 같은 구역 «뚫지 않은» 안전 칸 슬라이드 탈출(rayClear 10샘플 통과분만) · 3.0s → 목표 스킵(이동·타겟 전환) · 벽 관통 0%
9. **3대 휠 + 스토리 팩 60줄** — xrBanner 자동 팝업 전면 폐지(`v5625OpenBanner` 래핑 0회 호출) · 도크 `[물약][AUTO][소문][아지트]` · 소문 회전 휠(30줄, 권장 Lv 표시, 보스 소문 = [직접 확인] 필수, 배경 blur, 게임 시간 계속) · 물약 회전 휠(짧게 탭 즉시 복용 / 길게 눌러 휠, 자동 먹기 % 설정) · 동료 수다 30줄
10. **로딩 최적화** — 부팅 선로드 = 편성 리더 + 현재 맵 몹 4종 GLB만 · 무기/플립북/검성 v4 텍스처 = 첫 프레임 뒤 지연(7단계) · 배경 모델 +2.6s 지연
   - 실측(로컬 콜드캐시 3회 평균): DCL **2520→1767ms(-30%)** · 첫 프레임 **5360→2980ms(-44%, -2.38초)** · 초기 요청 153→83건 · 초기 전송 59.9→21.0MB(-65%)

## 산출물
- 보드: `shots_v5_6_38/v5_6_38_board.png`
- 리포트: `shots_v5_6_38/verify_v5638_report.json` · `shots_v5_6_38/live_v5638_report.json` · `_work/load_before.json` · `_work/load_after.json`
- 캡처: `shots_v5_6_38/raw/*.png`(로컬 12장) · `raw_live/*.png`(라이브 8장)
- 스크립트: `_work/verify_v5638.py` · `_work/verify_v5638_live.py` · `_work/build_board.py` · `_work/measure_load.py` · `_work/v5638_module.js`
