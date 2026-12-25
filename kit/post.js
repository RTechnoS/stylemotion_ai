/**
 * kit/post.js — Shared Post-Processing & Atmospheric Polish Engine for stylemotion_ai.
 *
 * Linked into every render folder at `./vendor/post.js`.
 *
 * 1) Three.js WebGL Post-FX (selective bloom + film grain + vignette + color grade + motion smear):
 *      import { createPostFX } from './vendor/post.js';
 *      const post = createPostFX(renderer, scene, camera, { bloom: 0.42, threshold: 0.78, vignette: 0.28, grade: 'warm' });
 *      // inside renderAt(t):
 *      post.setSmear(whipAmount, 0);
 *      post.render(t);
 *
 * 2) Zero-overhead CSS/DOM Atmospheric Overlay (works on ANY 2D GSAP or pixelated 3D skill):
 *      import { applyGradeOverlay } from './vendor/post.js';
 *      const grade = applyGradeOverlay(document.getElementById('root'), { vignette: 0.24, grade: 'warm', grain: 0.06 });
 *      grade.setSmear(6, 0); // subtle directional motion blur pulse during whip-pan/impact
 */
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
export { applyGradeOverlay } from './grade.js';

const GRADE_TINTS = {
  none:   [1.00, 1.00, 1.00],
  warm:   [1.06, 1.01, 0.93],
  sunset: [1.10, 0.98, 0.86],
  cool:   [0.93, 1.00, 1.08],
  night:  [0.88, 0.94, 1.12],
  retro:  [1.04, 1.01, 0.91],
};

const AtmosphericShader = {
  uniforms: {
    tDiffuse:   { value: null },
    uTime:      { value: 0 },
    uVignette:  { value: 0.25 },
    uGrain:     { value: 0.035 },
    uTint:      { value: new THREE.Vector3(1, 1, 1) },
    uContrast:  { value: 1.04 },
    uSmear:     { value: 0.0 },
    uSmearDir:  { value: new THREE.Vector2(1, 0) },
  },
  vertexShader: /* glsl */`
    varying vec2 vUv;
    void main() {
      vUv = uv;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }`,
  fragmentShader: /* glsl */`
    uniform sampler2D tDiffuse;
    uniform float uTime, uVignette, uGrain, uContrast, uSmear;
    uniform vec3 uTint;
    uniform vec2 uSmearDir;
    varying vec2 vUv;

    float hash12(vec2 p) {
      vec3 p3 = fract(vec3(p.xyx) * 0.1031);
      p3 += dot(p3, p3.yzx + 33.33);
      return fract((p3.x + p3.y) * p3.z);
    }

    void main() {
      vec4 col = texture2D(tDiffuse, vUv);
      // Optional 5-tap directional motion blur / smear for whip-pans & fast impacts
      if (uSmear > 0.0005) {
        vec4 acc = col * 0.36;
        vec2 stepUv = uSmearDir * uSmear;
        acc += texture2D(tDiffuse, vUv + stepUv) * 0.20;
        acc += texture2D(tDiffuse, vUv - stepUv) * 0.20;
        acc += texture2D(tDiffuse, vUv + stepUv * 2.0) * 0.12;
        acc += texture2D(tDiffuse, vUv - stepUv * 2.0) * 0.12;
        col = acc;
      }
      // Unified color grade + gentle S-curve contrast
      vec3 c = col.rgb * uTint;
      c = clamp((c - 0.5) * uContrast + 0.5, 0.0, 1.0);
      // Soft radial cinematic vignette
      vec2 d = (vUv - 0.5) * vec2(1.0, 1.25);
      float vig = 1.0 - smoothstep(0.32, 0.92, length(d)) * uVignette;
      c *= vig;
      // Subtle animated film grain
      if (uGrain > 0.0) {
        float g = (hash12(vUv * 512.0 + fract(uTime * 17.3)) - 0.5) * uGrain;
        c = clamp(c + g, 0.0, 1.0);
      }
      gl_FragColor = vec4(c, col.a);
    }`,
};

export function createPostFX(renderer, scene, camera, {
  bloom = 0.35,
  threshold = 0.80,
  radius = 0.45,
  vignette = 0.24,
  grain = 0.03,
  grade = 'none',
  contrast = 1.03,
} = {}) {
  const size = new THREE.Vector2();
  renderer.getSize(size);
  const composer = new EffectComposer(renderer);
  composer.addPass(new RenderPass(scene, camera));

  let bloomPass = null;
  if (bloom > 0) {
    bloomPass = new UnrealBloomPass(size, bloom, radius, threshold);
    composer.addPass(bloomPass);
  }

  const atmoPass = new ShaderPass(AtmosphericShader);
  const tint = GRADE_TINTS[grade] || GRADE_TINTS.none;
  atmoPass.uniforms.uVignette.value = vignette;
  atmoPass.uniforms.uGrain.value = grain;
  atmoPass.uniforms.uContrast.value = contrast;
  atmoPass.uniforms.uTint.value.set(tint[0], tint[1], tint[2]);
  composer.addPass(atmoPass);
  composer.addPass(new OutputPass());

  return {
    composer,
    bloomPass,
    atmoPass,
    setBloom(strength) { if (bloomPass) bloomPass.strength = strength; },
    setSmear(amount = 0, angleRad = 0) {
      atmoPass.uniforms.uSmear.value = amount;
      atmoPass.uniforms.uSmearDir.value.set(Math.cos(angleRad), Math.sin(angleRad));
    },
    render(t = 0) {
      atmoPass.uniforms.uTime.value = t;
      composer.render();
    },
  };
}
