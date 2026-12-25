/**
 * kit/grade.js — Zero-dependency DOM/CSS Atmospheric Overlay & Motion Smear for stylemotion_ai.
 *
 * Works in EVERY skill (2D GSAP, SVG, Canvas, or low-res pixelated 3D) without requiring Three.js:
 *   import { applyGradeOverlay } from './vendor/grade.js';
 *   const grade = applyGradeOverlay(document.getElementById('root'), { vignette: 0.24, grade: 'warm' });
 *   grade.setSmear(6); // subtle blur pulse during whip-pan / impact
 */
export function applyGradeOverlay(rootEl, {
  vignette = 0.22,
  grade = 'none',
  bloomGlow = 0,
} = {}) {
  if (!rootEl) return { setSmear() {} };
  const prev = rootEl.querySelector('#stylemotion-grade');
  if (prev) prev.remove();
  const el = document.createElement('div');
  el.id = 'stylemotion-grade';
  const tints = {
    none: 'transparent',
    warm: 'rgba(255,196,120,0.07)',
    sunset: 'rgba(255,132,76,0.10)',
    cool: 'rgba(110,175,255,0.08)',
    night: 'rgba(32,58,130,0.12)',
    retro: 'rgba(240,210,150,0.07)',
  };
  el.style.cssText = [
    'position:absolute;inset:0;pointer-events:none;z-index:18;',
    `background:radial-gradient(ellipse at 50% 48%, ${tints[grade] || 'transparent'} 46%, rgba(12,10,18,${vignette}) 100%);`,
    bloomGlow > 0 ? `mix-blend-mode:screen;opacity:${Math.min(1, bloomGlow)};` : '',
  ].join('');
  rootEl.appendChild(el);

  const canvas = rootEl.querySelector('canvas');
  return {
    el,
    setSmear(px = 0) {
      if (!canvas) return;
      canvas.style.filter = px > 0.2 ? `blur(${px.toFixed(1)}px)` : '';
    },
  };
}
