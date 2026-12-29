#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.4.1 패치 A — 세이렌 그림자 분신 «연보라블랙» 리스타일 + 연보라 발광 눈매 2점 + 상시 분신 전투 AI."""
import io

IDX = '/workspace/work/jiu-3d-test-ghpages/index.html'
s = io.open(IDX, encoding='utf-8').read()


def rep(old, new, tag=''):
    global s
    n = s.count(old)
    assert n == 1, 'COUNT %d: %s' % (n, tag or old[:70])
    s = s.replace(old, new)
    print('ok', tag or old[:50])


# ── 1. styleShadowMats + 눈매 텍스처 + makeSeirenShadow ─────────
rep("""const shadowState = { perm: null, temp: [] };
function styleShadowMats(mats) {
  mats.forEach(m => {
    if (!m) return;
    if (m.color) m.color.setRGB(0.62, 0.52, 0.98);
    if (m.emissive) { m.emissive.setHex(0x2a1a6a); m.emissiveIntensity = 0.55; }
    if ('metalness' in m) m.metalness = 0.3;
    if ('roughness' in m) m.roughness = 0.6;
    m.transparent = true; m.opacity = 0.52; m.depthWrite = false;
    try { addVariantRim(m, { top: 0xc9a8ff, bottom: 0x2fbfae, strength: 0.9, power: 1.8 }); } catch (e) {}
    m.needsUpdate = true;
  });
}
function makeSeirenShadow(kindKey) {
  if (!RIG_TEMPLATES.seiren) return null;
  const G = new THREE.Group();
  const inner = new THREE.Group();
  G.add(inner);
  const rig = makeRigInstance('seiren');
  if (!rig) return null;
  inner.add(rig.root);
  const base = MODELS.seiren.base * UNIT_VIS_SCALE * 0.98;
  inner.scale.setScalar(base);
  styleShadowMats(rig.mats || []);
  const ao = new THREE.Mesh(aoGeo, aoMat); ao.rotation.x = -Math.PI / 2; ao.position.y = 0.006; ao.renderOrder = 2;
  G.add(ao);
  scene.add(G);
  return {
    root: G, inner, rig, kind: 'seiren', base, ao,
    x: 0, z: 0, yaw: 0, targetYaw: 0, moving: false, walkSpeed: 0, curSpd: 0, phase: rand(0, 6.28),
    alive: true, fadeT: 1, isShadow: true, temp: false, homeX: 0, homeZ: 0,
    lifeT: 0, dashT: 0, dashDur: 0.36, dx: 0, dz: 0, target: null,
    comp: null, isEnemy: false, attackT: -1,
  };
}""",
    """const shadowState = { perm: null, temp: [] };
/* v5.4.1 (#52998·#53040): 세이렌 분신 «연보라블랙» — 딥 옵시디언 블랙 몸통 + 딥 인디고 바이올렛 발광 + 연보라~사파이어 이중 림 + 연보라 발광 눈매 2점 */
const SHADOW_LOOK = { body: [0.05, 0.04, 0.09], emissive: 0x140b2e, emInt: 0.45, rimTop: 0xb084ff, rimBottom: 0x3b82f6, rimStrength: 1.25, rimPower: 2.0, opacity: 0.78, ring: 0x8b5cf6, eye: 0xd0b0ff };
function styleShadowMats(mats) {
  mats.forEach(m => {
    if (!m) return;
    if (m.color) m.color.setRGB(SHADOW_LOOK.body[0], SHADOW_LOOK.body[1], SHADOW_LOOK.body[2]);
    if (m.emissive) { m.emissive.setHex(SHADOW_LOOK.emissive); m.emissiveIntensity = SHADOW_LOOK.emInt; }
    if ('metalness' in m) m.metalness = 0.25;
    if ('roughness' in m) m.roughness = 0.55;
    m.transparent = true; m.opacity = SHADOW_LOOK.opacity; m.depthWrite = false;
    try { addVariantRim(m, { top: SHADOW_LOOK.rimTop, bottom: SHADOW_LOOK.rimBottom, strength: SHADOW_LOOK.rimStrength, power: SHADOW_LOOK.rimPower }); } catch (e) {}
    m.needsUpdate = true;
  });
}
let _shadowEyeTex = null, _shadowEyeGeo = null;
function makeShadowEyeTex() {
  if (_shadowEyeTex) return _shadowEyeTex;
  const W = 128, H = 64, c = document.createElement('canvas'); c.width = W; c.height = H;
  const g = c.getContext('2d');
  // 날렵한 가로 슬릿 — 가운데가 가장 밝고 양 끝이 뾰족하게 사라지는 렌즈형 눈매
  const gr = g.createRadialGradient(W / 2, H / 2, 1, W / 2, H / 2, W * 0.46);
  gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.34, 'rgba(255,255,255,0.95)'); gr.addColorStop(0.72, 'rgba(255,255,255,0.42)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
  g.save(); g.translate(W / 2, H / 2); g.scale(1, 0.20); g.translate(-W / 2, -H / 2);
  g.fillStyle = gr; g.beginPath(); g.arc(W / 2, H / 2, W * 0.46, 0, Math.PI * 2); g.fill();
  g.restore();
  _shadowEyeTex = new THREE.CanvasTexture(c); _shadowEyeTex.needsUpdate = true;
  return _shadowEyeTex;
}
function attachShadowEyes(sh) {
  try {
    if (!sh || !sh.rig || !sh.rig.info || !sh.rig.info.bones) return;
    const b = sh.rig.info.bones.Head; if (!b) return;
    sh.root.updateMatrixWorld(true);
    const hq = new THREE.Quaternion(); b.getWorldQuaternion(hq);
    const inv = hq.clone().invert();
    if (!_shadowEyeGeo) _shadowEyeGeo = new THREE.PlaneGeometry(0.040, 0.017);
    if (!_shadowEyeTex) makeShadowEyeTex();
    const grp = new THREE.Group(); grp.name = 'shadow_eyes';
    const mats = [];
    [-1, 1].forEach(sx => {
      // 발광 슬릿 (유니코드·이모지 0 — 0 크레딧 순수 지오메트리)
      const mat = new THREE.MeshBasicMaterial({ map: _shadowEyeTex, color: SHADOW_LOOK.eye, transparent: true, opacity: 0.96, depthWrite: false, depthTest: true, blending: THREE.AdditiveBlending, side: THREE.DoubleSide });
      const m = new THREE.Mesh(_shadowEyeGeo, mat); m.name = 'shadow_eye';
      m.position.set(sx * 0.023, 0.036, 0.035).applyQuaternion(inv);
      m.quaternion.copy(inv); m.rotateZ(sx * -0.24);   // 바깥 끝을 올려 날카로운 눈매
      m.renderOrder = 9; grp.add(m); mats.push(mat);
      // 뒤쪽 소프트 글로우 점
      const gm = new THREE.SpriteMaterial({ map: makeSoftDotTex(), color: 0xb084ff, transparent: true, opacity: 0.55, depthWrite: false, depthTest: true, blending: THREE.AdditiveBlending });
      const sp = new THREE.Sprite(gm); sp.position.set(sx * 0.023, 0.036, 0.033).applyQuaternion(inv); sp.scale.set(0.050, 0.030, 1); sp.renderOrder = 8;
      grp.add(sp); mats.push(gm);
    });
    b.add(grp);
    sh.eyes = { grp, mats };
  } catch (e) {}
}
function makeSeirenShadow(kindKey) {
  if (!RIG_TEMPLATES.seiren) return null;
  const G = new THREE.Group();
  const inner = new THREE.Group();
  G.add(inner);
  const rig = makeRigInstance('seiren');
  if (!rig) return null;
  inner.add(rig.root);
  const base = MODELS.seiren.base * UNIT_VIS_SCALE * 0.98;
  inner.scale.setScalar(base);
  styleShadowMats(rig.mats || []);
  const ao = new THREE.Mesh(aoGeo, aoMat); ao.rotation.x = -Math.PI / 2; ao.position.y = 0.006; ao.renderOrder = 2;
  G.add(ao);
  scene.add(G);
  const sh = {
    root: G, inner, rig, kind: 'seiren', base, ao,
    x: 0, z: 0, yaw: 0, targetYaw: 0, moving: false, walkSpeed: 0, curSpd: 0, phase: rand(0, 6.28),
    alive: true, fadeT: 1, isShadow: true, temp: false, homeX: 0, homeZ: 0,
    lifeT: 0, dashT: 0, dashDur: 0.36, dx: 0, dz: 0, target: null,
    comp: null, isEnemy: false, attackT: -1, attackDur: 0.40, atkT: rand(0.15, 0.45), hitDone: true,
    comboStep: 0, comboT: 0, swingDir: 1, eyes: null,
  };
  attachShadowEyes(sh);
  return sh;
}""", tag='styleShadowMats + eyes + makeSeirenShadow')

# ── 2. removeSeirenShadow: 눈매 재질 정리 ─────────────────────
rep("""function removeSeirenShadow(sh) {
  if (!sh) return;
  try { scene.remove(sh.root); } catch (e) {}""",
    """function removeSeirenShadow(sh) {
  if (!sh) return;
  try { scene.remove(sh.root); } catch (e) {}
  try { if (sh.eyes) sh.eyes.mats.forEach(m => { if (m) m.dispose(); }); } catch (e) {}""", tag='removeSeirenShadow eyes')

# ── 3. ensureSeirenShadow / rush — 다크 바이올렛 링 통일 ─────────
rep("""  shadowState.perm = sh;
  spawnRing(sh.x, sh.z, 0x9b6cff, 0.15, 1.05, 0.55, 0.03, 0.75);
}""",
    """  shadowState.perm = sh;
  spawnRing(sh.x, sh.z, SHADOW_LOOK.ring, 0.15, 1.05, 0.55, 0.03, 0.75);
  spawnBurst(sh.x, 0.4, sh.z, SHADOW_LOOK.ring, 6, 0.7, 0.07, 0.4, 0.5);
}""", tag='ensureSeirenShadow ring')

rep("""    sh.dashT = 0; sh.lifeT = 0.55 + i * 0.1;
    sh.dx = e.x + rand(-0.18, 0.18); sh.dz = e.z + rand(-0.16, 0.16);
    sh.yaw = Math.atan2(sh.dx - sh.x, sh.dz - sh.z);
    shadowState.temp.push(sh);
    spawnRing(sh.x, sh.z, 0x7dffe0, 0.12, 0.75, 0.36, 0.03, 0.7);
    spawnBurst(sh.x, 0.4, sh.z, 0x9b6cff, 5, 0.8, 0.08, 0.35, 0.5);""",
    """    sh.dashT = 0; sh.lifeT = 0.55 + i * 0.1;
    sh.dx = e.x + rand(-0.18, 0.18); sh.dz = e.z + rand(-0.16, 0.16);
    sh.yaw = Math.atan2(sh.dx - sh.x, sh.dz - sh.z);
    shadowState.temp.push(sh);
    spawnRing(sh.x, sh.z, SHADOW_LOOK.ring, 0.12, 0.75, 0.36, 0.03, 0.7);
    spawnBurst(sh.x, 0.4, sh.z, SHADOW_LOOK.ring, 5, 0.8, 0.08, 0.35, 0.5);""", tag='rush ring color')

# ── 4. updateSeirenShadow 전체 교체 — 전투 AI + 공격 + 대미지 ─────
i0 = s.index("function updateSeirenShadow(dt, t) {")
i1 = s.index("/* ───────────── v4.7: ① 태초의 섬 3타일 구역", i0)
old_block = s[i0:i1]
new_block = """const SEIREN_SHADOW_AI = { atkMin: 0.45, atkMax: 0.55, delayMin: 0.85, delayMax: 1.05, range: 0.70, chaseMul: 1.22, followMul: 1.35, attackDur: 0.40 };
function seirenShadowAtk() {
  const c = seirenLeaderComp();
  return Math.max(3, Math.round((c ? c.atk : 20) * rand(SEIREN_SHADOW_AI.atkMin, SEIREN_SHADOW_AI.atkMax)));
}
function seirenShadowStrike(sh) {
  const e = sh.target;
  if (!e || e.dying || e.hp <= 0) return 0;
  const d = Math.hypot(e.x - sh.x, e.z - sh.z);
  if (d > SEIREN_SHADOW_AI.range + 0.6) return 0;
  const isC3 = sh.comboStep === 2;
  const dmg = Math.max(1, Math.round(seirenShadowAtk() * (isC3 ? 1.25 : 1)));
  e.hp -= dmg; e.flashT = 0.06; e.punchT = 0.12;
  if (!e.provoked) {
    e.provoked = true;
    if (e.enemyDef && e.enemyDef.passive) for (const o of enemies) { if (o !== e && !o.dying && o.enemyDef && o.enemyDef.passive && !o.provoked && Math.hypot(o.x - e.x, o.z - e.z) < 1.6) o.provoked = true; }
  }
  const eh = MODELS[e.kind] ? MODELS[e.kind].nativeH * uBase(e) : 0.6;
  const hitY = eh * 0.58;
  // 얇은 보라/블랙 베기 VFX (분신 미니 아크 + 딥 바이올렛 불티)
  spawnSlashArc(e.x, hitY, e.z, 0x8b5cf6, isC3 ? 1.35 : 0.98, -0.9 + (sh.swingDir || 1) * (0.5 + sh.comboStep * 0.45), 0.26, sh.swingDir || 1);
  spawnSlashArc(e.x, hitY + 0.04, e.z, 0x1b1030, isC3 ? 1.05 : 0.80, 1.4 - (sh.swingDir || 1) * 0.4, 0.22, -(sh.swingDir || 1));
  spawnSpark(e.x, hitY, e.z, 0xb084ff, 0.22, 0.16);
  spawnBurst(e.x, hitY, e.z, 0x7c3aed, isC3 ? 6 : 4, 0.8, 0.06, 0.30, 0.5);
  spawnFloater(e.x + rand(-0.05, 0.05), eh * 0.64, e.z, String(dmg), 'skill', '#c4b5fd', e.id);
  const kbdx = e.x - sh.x, kbdz = e.z - sh.z, kbd = Math.hypot(kbdx, kbdz) || 1;
  const isBoss = !!(e.enemyDef && e.enemyDef.boss);
  e.kbvx = kbdx / kbd * (isBoss ? 0.4 : 1.4); e.kbvz = kbdz / kbd * (isBoss ? 0.4 : 1.4); e.kbT = Math.max(e.kbT || 0, isBoss ? 0.04 : 0.08);
  if (isC3 && !isBoss) { state.shakeT = Math.max(state.shakeT || 0, 0.07); state.shakeAmp = Math.min(0.035, (state.shakeAmp || 0.012) + 0.008); }
  state.shadowStrikes = (state.shadowStrikes || 0) + 1; state.shadowDmgTotal = (state.shadowDmgTotal || 0) + dmg;
  if (e.hp <= 0) killEnemy(e, karinaUnit);
  return dmg;
}
function updateSeirenShadow(dt, t) {
  ensureSeirenShadow();
  const upd = (sh) => {
    const spdK = clamp((sh.curSpd || 0.9) / 0.95, 0.55, 2.0);
    sh.phase += dt * 8.0 * spdK;
    let w = 0, k = 0;
    if (sh.temp) {
      sh.lifeT -= dt;
      if (sh.dashT < sh.dashDur) {
        sh.dashT += dt;
        const kk = smooth01(sh.dashT / sh.dashDur);
        const tx = lerp(sh.x, sh.dx, kk * 0.5), tz = lerp(sh.z, sh.dz, kk * 0.5);
        sh.x = tx; sh.z = tz; sh.moving = true; sh.curSpd = 3.2;
        if (shadowState.temp.length < 6 && Math.random() < 0.35) spawnSpark(sh.x, 0.5, sh.z, 0xb084ff, 0.18, 0.2);
      } else { sh.moving = false; sh.curSpd = 0; }
      const op = clamp(sh.lifeT / 0.55, 0, 1);
      (sh.rig.mats || []).forEach(m => { if (m) m.opacity = SHADOW_LOOK.opacity * op; });
      if (sh.eyes) sh.eyes.mats.forEach(m => { if (m) m.opacity = (m.isSpriteMaterial ? 0.55 : 0.96) * op; });
      sh.inner.scale.setScalar(sh.base * (0.92 + 0.08 * op));
      if (sh.lifeT <= 0) { removeSeirenShadow(sh); return false; }
    } else {
      /* 상시 분신 — v5.4.1 전투 AI: 리더 타겟/주변 몹 추격(리더 이속 ×1.22) → 사거리 진입 시 공격(attackT) + 실제 대미지 */
      const L = karinaUnit, lc = seirenLeaderComp();
      sh.atkT -= dt;
      if (sh.comboT > 0) sh.comboT -= dt;
      if (save.auto !== false) {
        let tgt = null;
        const cur = sh.target;
        if (cur && !cur.dying && cur.hp > 0 && Math.hypot(cur.x - L.x, cur.z - L.z) < 7.5) tgt = cur;
        if (!tgt || (sh.attackT < 0 && Math.random() < 0.25)) {
          // 리더가 찍은 타겟 우선
          const lead = (L.target && !L.target.dying && L.target.hp > 0 && Math.hypot(L.target.x - L.x, L.target.z - L.z) < 7.5) ? L.target : null;
          if (lead) tgt = lead;
          else if (!tgt) {
            let bd = 6.5 * 6.5;
            for (const e of enemies) {
              if (e.dying || e.hp <= 0) continue;
              if (Math.hypot(e.x - L.x, e.z - L.z) > 6.5) continue;
              const d2 = (e.x - sh.x) * (e.x - sh.x) + (e.z - sh.z) * (e.z - sh.z);
              if (d2 < bd) { bd = d2; tgt = e; }
            }
          }
        }
        if (sh.attackT < 0) sh.target = tgt;
      } else if (sh.attackT < 0) sh.target = null;
      const e = sh.target && !sh.target.dying && sh.target.hp > 0 ? sh.target : null;
      if (e) {
        const d = Math.hypot(e.x - sh.x, e.z - sh.z), rng = SEIREN_SHADOW_AI.range;
        if (sh.attackT >= 0) {
          sh.moving = false; sh.curSpd = 0;
          faceTarget(sh, e.x, e.z, dt, 16);
        } else if (d > rng) {
          const sp = MOVE_SPD.leaderAuto * SEIREN_SHADOW_AI.chaseMul * ((lc && lc.moveSpdMul) || 1) * greenMul();
          const step = Math.min(sp * dt, d - rng + 0.02);
          const dx = e.x - sh.x, dz = e.z - sh.z;
          const mdir = navMoveTo(sh, e.x, e.z, step, dt, UNIT_COL_R);
          sh.targetYaw = Math.atan2(mdir ? mdir.x : dx, mdir ? mdir.z : dz);
          sh.yaw += shortest(sh.targetYaw - sh.yaw) * Math.min(1, dt * 12);
          sh.moving = true; sh.curSpd = sp; sh.walkSpeed = 1.0;
        } else {
          sh.moving = false; sh.curSpd = 0;
          faceTarget(sh, e.x, e.z, dt, 16);
          if (sh.atkT <= 0 && sh.attackT < 0) {
            sh.comboStep = sh.comboT > 0 ? ((sh.comboStep + 1) % 3) : 0;
            sh.comboT = 2.4;
            sh.attackT = 0; sh.attackDur = SEIREN_SHADOW_AI.attackDur * (sh.comboStep === 2 ? 1.2 : 1.0);
            sh.swingDir = sh.comboStep === 1 ? -1 : 1;
            sh.hitDone = false;
            sh.atkT = rand(SEIREN_SHADOW_AI.delayMin, SEIREN_SHADOW_AI.delayMax) / greenMul();
            state.shadowSwings = (state.shadowSwings || 0) + 1;
          }
        }
      } else {
        /* 타겟 없음 — 리더 뒤를 시원한 속도로 따라오며 대기 (mask 통행 클램프) */
        const CAND = [[-0.66, -0.34], [-0.78, 0.20], [0.70, 0.24], [0.40, -0.72], [-0.30, 0.78], [0.0, -0.85], [-0.90, -0.05]];
        let tx = L.x, tz = L.z, found = false;
        for (const off of CAND) {
          const ox = Math.cos(L.yaw) * off[0] - Math.sin(L.yaw) * off[1];
          const oz = Math.sin(L.yaw) * off[0] + Math.cos(L.yaw) * off[1];
          const cp2 = clampPosAt(L.x + ox, L.z + oz);
          if (!islandMaskBlocked(cp2.x, cp2.z, UNIT_COL_R) && !collidesAt(cp2.x, cp2.z, UNIT_COL_R)) { tx = cp2.x; tz = cp2.z; found = true; break; }
        }
        if (!found) { tx = L.x - 0.55; tz = L.z + 0.15; }
        const dx = tx - sh.x, dz = tz - sh.z, d = Math.hypot(dx, dz);
        if (d > 0.12) {
          const sp = Math.min(MOVE_SPD.leaderAuto * SEIREN_SHADOW_AI.followMul * ((lc && lc.moveSpdMul) || 1) * greenMul(), d * 3.6);
          const mdir = navMoveTo(sh, tx, tz, sp * dt, dt, UNIT_COL_R);
          sh.targetYaw = Math.atan2(mdir ? mdir.x : dx, mdir ? mdir.z : dz);
          sh.yaw += shortest(sh.targetYaw - sh.yaw) * Math.min(1, dt * 11);
          sh.moving = true; sh.curSpd = sp; sh.walkSpeed = 0.95;
        } else { sh.moving = false; sh.curSpd = 0; sh.targetYaw = L.yaw; sh.yaw += shortest(sh.targetYaw - sh.yaw) * Math.min(1, dt * 9); }
      }
      if (sh.attackT >= 0) {
        sh.attackT += dt;
        const p = sh.attackT / sh.attackDur;
        if (p >= 1) { sh.attackT = -1; }
        else {
          w = envWind(p); k = envStrike(p);
          if (!sh.hitDone && p >= 0.42) { sh.hitDone = true; seirenShadowStrike(sh); }
        }
      }
      /* 연보라 눈매 은은한 맥동 */
      if (sh.eyes) {
        const puls = 0.86 + 0.14 * Math.sin(t * 6.5 + sh.phase);
        sh.eyes.mats.forEach(m => { if (m) m.opacity = (m.isSpriteMaterial ? 0.55 : 0.96) * puls; });
      }
    }
    sh.root.position.set(sh.x, 0, sh.z);
    sh.root.rotation.y = sh.yaw;
    sh.ao.scale.set(sh.base * 1.0, sh.base * 0.84, 1);
    if (sh.rig && sh.rig.info) poseKarina(sh.rig.info, t, sh.moving, sh.phase, sh.moving ? 0.95 : 0, w, k, 'seiren', sh.swingDir || 1, 0, sh.temp ? 1 : 0, sh.comboStep || 0);
    return true;
  };
  if (shadowState.perm && !upd(shadowState.perm)) shadowState.perm = null;
  for (let i = shadowState.temp.length - 1; i >= 0; i--) { const sh = shadowState.temp[i]; if (!upd(sh)) shadowState.temp.splice(i, 1); }
}
"""
s = s[:i0] + new_block + s[i1:]
print('ok updateSeirenShadow whole block (%d -> %d chars)' % (len(old_block), len(new_block)))

io.open(IDX, 'w', encoding='utf-8').write(s)
print('WROTE patch_a')
