/* ============================================================================
 * 🔥 화룡(Fire Dragon) 마그마 자체 발광 셰이더 — 《JIU ONLINE》 이식용 스니펫
 * ----------------------------------------------------------------------------
 * · 버전 v1.0.0 (2027-01-01) · 0 크레딧 · GLB 재빌드 0 · emissiveMap 텍스처 0
 * · 대상: `fire_dragon_h35_opt.glb` 의 MeshStandardMaterial (Three.js r128 GLTFLoader)
 * · 원리: baseColor 텍스처 픽셀의 「붉은 열기(r - b) × 채도」로 마그마 균열 마스크를
 *         프래그먼트 셰이더에서 즉석 계산 → totalEmissiveRadiance 에 가산.
 *         (baseColor 에만 그려진 마그마를 조명과 무관한 자체 발광으로 되살린다)
 * · 적용 (게임):
 *     JIU_FIRE_DRAGON_EMISSIVE.applyToObject(gltf.scene, 'B');   // 'A' | 'B' | 'off'
 *     // 또는 재질 단위:
 *     JIU_FIRE_DRAGON_EMISSIVE.apply(mesh.material, 'B');
 *   끄기:
 *     JIU_FIRE_DRAGON_EMISSIVE.applyToObject(gltf.scene, 'off');
 * · 주의: 재질을 공유하는 다른 메시가 있으면 함께 발광한다(화룡은 단일 재질 1개).
 *         onBeforeCompile 를 덮어쓰므로 다른 셰이더 패치와 같이 쓸 때는
 *         기존 onBeforeCompile 을 chain 해서 호출해야 한다(§chain 참고).
 * ========================================================================== */
(function (root) {
  'use strict';

  var VERSION = '1.0.0';

  /* ── 프리셋 ───────────────────────────────────────────────────────────────
   * 마스크(0~1) = pow( smoothstep(heatLo, heatHi, r−b) , heatPow )
   *              × smoothstep(satLo, satHi, 채도)
   *   · heat  : 선형 baseColor 의 r − b  (마그마 = 붉고 파랑이 거의 0)
   *   · sat   : (max−min)/max  (회색 현무암 배제)
   * 색 램프(선형 3색) = crimson ──(rampLo~rampHi, heat)──▶ orange
   *                              ──(hotLo~hotHi, heat) × 노란기(g/r) × hotMix──▶ hot
   * 최종 emissive = 색램프 × 마스크 × intensity  (선형 가산, 조명과 무관)
   */
  var PRESETS = {
    A: {
      label: 'A · 절제된 붉은 숯 발광',
      heatLo: 0.10, heatHi: 0.50, heatPow: 1.4,   // 균열 픽셀만 (문턱 높음 · 부드럽게 감쇠)
      satLo: 0.42, satHi: 0.62,
      crimson: '#8E1305', orange: '#FF4A12', hot: '#FFD27A',
      rampLo: 0.12, rampHi: 0.85, hotLo: 0.80, hotHi: 0.98, hotMix: 0.0,
      yelLo: 0.38, yelHi: 0.62,                   // B 전용(노란기) — A 는 hotMix 0 이라 미사용
      intensity: 1.2
    },
    B: {
      label: 'B · 시네마틱 용암 코어 발광',
      heatLo: 0.035, heatHi: 0.50, heatPow: 1.0,  // 흐릿한 진홍 균열까지 포함
      satLo: 0.30, satHi: 0.55,
      crimson: '#C8110A', orange: '#FF6A10', hot: '#FFEFA6',
      rampLo: 0.08, rampHi: 0.62, hotLo: 0.62, hotHi: 0.96, hotMix: 0.92,
      yelLo: 0.30, yelHi: 0.62,
      intensity: 2.2
    }
  };

  var VERT_DECL = ''; // (정점 셰이더는 건드리지 않는다)

  var FRAG_DECL = [
    'uniform float uJiuHeatLo; uniform float uJiuHeatHi; uniform float uJiuHeatPow;',
    'uniform float uJiuSatLo; uniform float uJiuSatHi;',
    'uniform vec3 uJiuCrimson; uniform vec3 uJiuOrange; uniform vec3 uJiuHot;',
    'uniform float uJiuRampLo; uniform float uJiuRampHi; uniform float uJiuHotLo; uniform float uJiuHotHi; uniform float uJiuHotMix;',
    'uniform float uJiuYelLo; uniform float uJiuYelHi; uniform float uJiuIntensity;',
    ''
  ].join('\n');

  var FRAG_EMISSIVE = [
    '#include <emissivemap_fragment>',
    '{',
    '  vec3 jiuC = diffuseColor.rgb;',                                    // 선형 baseColor (map 디코드 포함)
    '  float jiuMax = max( jiuC.r, max( jiuC.g, jiuC.b ) );',
    '  float jiuMin = min( jiuC.r, min( jiuC.g, jiuC.b ) );',
    '  float jiuSat = ( jiuMax - jiuMin ) / max( jiuMax, 1e-4 );',
    '  float jiuWarm = jiuC.r - jiuC.b;',                                 // 붉은 열기
    '  float jiuRaw = smoothstep( uJiuHeatLo, uJiuHeatHi, jiuWarm ) * smoothstep( uJiuSatLo, uJiuSatHi, jiuSat );',
    '  float jiuHeat = pow( jiuRaw, uJiuHeatPow );',
    '  float jiuYel = smoothstep( uJiuYelLo, uJiuYelHi, jiuC.g / max( jiuC.r, 1e-4 ) );', // 백열 황(노란기)
    '  vec3 jiuCol = mix( uJiuCrimson, uJiuOrange, smoothstep( uJiuRampLo, uJiuRampHi, jiuHeat ) );',
    '  jiuCol = mix( jiuCol, uJiuHot, smoothstep( uJiuHotLo, uJiuHotHi, jiuHeat ) * jiuYel * uJiuHotMix );',
    '  totalEmissiveRadiance += jiuCol * ( jiuHeat * uJiuIntensity );',
    '}'
  ].join('\n');

  function hexLin(hex) { return new THREE.Color(hex).convertSRGBToLinear(); }

  function buildUniforms(p) {
    return {
      uJiuHeatLo:    { value: p.heatLo },
      uJiuHeatHi:    { value: p.heatHi },
      uJiuHeatPow:   { value: p.heatPow },
      uJiuSatLo:     { value: p.satLo },
      uJiuSatHi:     { value: p.satHi },
      uJiuCrimson:   { value: hexLin(p.crimson) },
      uJiuOrange:    { value: hexLin(p.orange) },
      uJiuHot:       { value: hexLin(p.hot) },
      uJiuRampLo:    { value: p.rampLo },
      uJiuRampHi:    { value: p.rampHi },
      uJiuHotLo:     { value: p.hotLo },
      uJiuHotHi:     { value: p.hotHi },
      uJiuHotMix:    { value: p.hotMix },
      uJiuYelLo:     { value: p.yelLo },
      uJiuYelHi:     { value: p.yelHi },
      uJiuIntensity: { value: p.intensity }
    };
  }

  function resolvePreset(preset) {
    if (typeof preset === 'string') {
      if (!PRESETS[preset]) throw new Error('[JIU_FIRE_DRAGON_EMISSIVE] unknown preset: ' + preset);
      return PRESETS[preset];
    }
    return preset;
  }

  /**
   * 재질에 마그마 자체 발광을 적용한다.
   * @param {THREE.Material} material  MeshStandardMaterial (GLTF 원본)
   * @param {'A'|'B'|'off'|object} preset  프리셋 키 · 직접 만든 파라미터 · 'off'
   * @param {object} [overrides]  프리셋 값 위에 덮어쓸 파라미터 (예: { intensity: 1.8 })
   * @returns {THREE.Material}
   */
  function apply(material, preset, overrides) {
    if (!material) return material;
    var state = material._jiuFireDragonEmissive;

    // 끄기 — 원래 onBeforeCompile · cacheKey 로 되돌린다 (상태 객체는 다음 재적용을 위해 보존)
    if (preset === 'off' || preset == null) {
      if (state && state.active) {
        material.onBeforeCompile = state.prevOnBeforeCompile || function () {};
        material.customProgramCacheKey = state.prevCacheKey || function () { return ''; };
        state.active = false;
        material.needsUpdate = true;
      }
      return material;
    }

    var p = resolvePreset(preset);
    if (overrides) p = Object.assign({}, p, overrides);
    var uniforms = buildUniforms(p);

    if (!state) {
      var prevOBC = material.onBeforeCompile, prevCK = material.customProgramCacheKey;
      var prevKeyVal = '';
      try { prevKeyVal = (typeof prevCK === 'function') ? String(prevCK.call(material)) : ''; } catch (e) { prevKeyVal = ''; }
      state = material._jiuFireDragonEmissive = {
        prevOnBeforeCompile: prevOBC, prevCacheKey: prevCK, prevKeyVal: prevKeyVal,
        uniforms: uniforms, presetKey: null, active: false
      };
    } else {
      // 이미 붙였던 재질이면 uniform 객체는 그대로 두고 값만 갈아끼운다
      // (컴파일 캐시가 물고 있는 uniform 객체 == state.uniforms 이므로 재컴파일 없이도 반영)
      Object.keys(uniforms).forEach(function (k) {
        var next = uniforms[k].value;
        var cur = state.uniforms[k];
        if (cur && cur.value && cur.value.isColor && next && next.isColor) cur.value.copy(next);
        else if (cur) cur.value = next;
        else state.uniforms[k] = uniforms[k];
      });
    }
    state.preset = (typeof preset === 'string') ? preset : 'custom';
    state.presetKey = state.preset;
    state.params = p;
    state.active = true;

    var prev = state.prevOnBeforeCompile;
    material.onBeforeCompile = function (shader, renderer) {
      if (typeof prev === 'function' && prev !== noop) prev.call(this, shader, renderer);
      Object.keys(state.uniforms).forEach(function (k) { shader.uniforms[k] = state.uniforms[k]; });
      if (shader.fragmentShader.indexOf('#include <emissivemap_fragment>') < 0) {
        console.warn('[JIU_FIRE_DRAGON_EMISSIVE] emissivemap_fragment chunk not found');
        return;
      }
      shader.fragmentShader = FRAG_DECL + shader.fragmentShader.replace('#include <emissivemap_fragment>', FRAG_EMISSIVE);
    };
    material.customProgramCacheKey = function () {
      return 'jiuFireDragonEmissive_v1_' + state.presetKey + '_' + state.prevKeyVal;
    };
    material.needsUpdate = true;
    return material;
  }

  /** 씬 전체(메시)에 적용. applyToObject(gltf.scene, 'B') */
  function applyToObject(object3d, preset, overrides) {
    if (!object3d) return 0;
    var n = 0, seen = [];
    object3d.traverse(function (o) {
      if (!o.isMesh || !o.material) return;
      var mats = Array.isArray(o.material) ? o.material : [o.material];
      mats.forEach(function (m) {
        if (seen.indexOf(m) >= 0) return;
        seen.push(m);
        apply(m, preset, overrides);
        n++;
      });
    });
    return n;
  }

  function noop() {}

  root.JIU_FIRE_DRAGON_EMISSIVE = {
    version: VERSION,
    PRESETS: PRESETS,
    FRAG_DECL: FRAG_DECL,
    FRAG_EMISSIVE: FRAG_EMISSIVE,
    apply: apply,
    applyToObject: applyToObject
  };
})(typeof window !== 'undefined' ? window : globalThis);
