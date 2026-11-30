import * as THREE from 'three';

// All textures are generated in code (no image files, no external assets).
const mulberry = (a: number) => () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const cache = new Map<string, THREE.CanvasTexture>();

export function canvasTex(key: string, w: number, h: number, draw: (c: CanvasRenderingContext2D, rnd: () => number) => void, repeat?: [number, number], srgb = true): THREE.CanvasTexture {
  const k = `${key}|${repeat?.join(',')}`;
  const hit = cache.get(k); if (hit) return hit;
  const cv = document.createElement('canvas'); cv.width = w; cv.height = h;
  const ctx = cv.getContext('2d')!; draw(ctx, mulberry(key.length * 7919 + w));
  const t = new THREE.CanvasTexture(cv);
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8;
  if (repeat) t.repeat.set(repeat[0], repeat[1]);
  cache.set(k, t); return t;
}
const noise = (c: CanvasRenderingContext2D, w: number, h: number, rnd: () => number, amt: number) => {
  for (let i = 0; i < w * h * 0.02; i++) { const v = rnd() > 0.5 ? 255 : 0; c.fillStyle = `rgba(${v},${v},${v},${amt * rnd()})`; c.fillRect(rnd() * w, rnd() * h, 2, 2); }
};

export const sidingTex = (base: string, rep: [number, number]) => canvasTex(`siding${base}`, 256, 256, (c, r) => {
  c.fillStyle = base; c.fillRect(0, 0, 256, 256);
  for (let y = 0; y < 256; y += 16) { c.fillStyle = 'rgba(0,0,0,0.28)'; c.fillRect(0, y, 256, 2); c.fillStyle = 'rgba(255,255,255,0.10)'; c.fillRect(0, y + 2, 256, 2); }
  noise(c, 256, 256, r, 0.18);
}, rep);
export const brickTex = (base: string, rep: [number, number]) => canvasTex(`brick${base}`, 256, 256, (c, r) => {
  c.fillStyle = '#3a2220'; c.fillRect(0, 0, 256, 256);
  for (let y = 0; y < 256; y += 16) for (let x = -32; x < 256; x += 32) {
    const off = (y / 16) % 2 ? 16 : 0; const v = 0.85 + r() * 0.3;
    c.fillStyle = base; c.globalAlpha = 1; c.fillRect(x + off + 1, y + 1, 30, 14);
    c.fillStyle = `rgba(${v > 1 ? 255 : 0},${v > 1 ? 255 : 0},${v > 1 ? 255 : 0},${Math.abs(v - 1) * 0.5})`; c.fillRect(x + off + 1, y + 1, 30, 14);
  }
  noise(c, 256, 256, r, 0.15);
}, rep);
export const paverTex = (rep: [number, number]) => canvasTex('paver', 256, 256, (c, r) => {
  c.fillStyle = '#8f7270'; c.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 4; i++) { c.fillStyle = `rgba(${r() > 0.5 ? '255,255,255' : '0,0,0'},${0.05 + r() * 0.06})`; c.fillRect((i % 2) * 128, Math.floor(i / 2) * 128, 128, 128); }
  c.strokeStyle = 'rgba(70,40,40,0.55)'; c.lineWidth = 3; c.strokeRect(0, 0, 256, 256); c.beginPath(); c.moveTo(128, 0); c.lineTo(128, 256); c.moveTo(0, 128); c.lineTo(256, 128); c.stroke();
  noise(c, 256, 256, r, 0.2);
}, rep);
export const asphaltTex = (rep: [number, number]) => canvasTex('asphalt', 256, 256, (c, r) => { c.fillStyle = '#3c3034'; c.fillRect(0, 0, 256, 256); noise(c, 256, 256, r, 0.10); }, rep);
export const stripesTex = (a: string, b: string) => canvasTex(`stripes${a}${b}`, 128, 16, (c) => { for (let i = 0; i < 8; i++) { c.fillStyle = i % 2 ? a : b; c.fillRect(i * 16, 0, 16, 16); } }, [6, 1]);
export const tileTex = (rep: [number, number]) => canvasTex('tile', 256, 256, (c, r) => {
  c.fillStyle = '#a89a94'; c.fillRect(0, 0, 256, 256);
  c.fillStyle = 'rgba(255,255,255,0.08)'; c.fillRect(0, 0, 256, 256);
  c.strokeStyle = 'rgba(30,20,20,0.75)'; c.lineWidth = 4; c.strokeRect(0, 0, 256, 256); noise(c, 256, 256, r, 0.1);
}, rep);
export const woodTex = (rep: [number, number]) => canvasTex('wood', 256, 256, (c, r) => {
  c.fillStyle = '#8a5a3a'; c.fillRect(0, 0, 256, 256);
  for (let y = 0; y < 256; y += 32) { c.fillStyle = 'rgba(0,0,0,0.3)'; c.fillRect(0, y, 256, 3); for (let i = 0; i < 10; i++) { c.fillStyle = `rgba(60,30,10,${0.15 * r()})`; c.fillRect(r() * 256, y + 4 + r() * 24, 60 + r() * 120, 2); } }
}, rep);
export const wallTex = (base: string, rep: [number, number]) => canvasTex(`wall${base}`, 256, 256, (c, r) => { c.fillStyle = base; c.fillRect(0, 0, 256, 256); noise(c, 256, 256, r, 0.14); }, rep);
export const signTex = (text: string, bg: string, fg: string) => canvasTex(`sign${text}${bg}`, 256, 64, (c) => {
  c.fillStyle = bg; c.fillRect(0, 0, 256, 64); c.fillStyle = fg; c.font = 'bold 34px Arial'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(text, 128, 34);
  c.strokeStyle = fg; c.lineWidth = 4; c.strokeRect(4, 4, 248, 56);
});

// ---- avatar face decal (matches the 2D design, drawn on 0..100 coordinates) ----
export type Expr = 'neutral' | 'worry' | 'fear' | 'talkA' | 'talkB' | 'creepy';
export const faceTex = (e: Expr) => canvasTex(`face${e}`, 512, 512, (c) => {
  const S = 5.12; c.scale(S, S); c.lineCap = 'round'; c.lineJoin = 'round';
  const brow = (x1: number, y1: number, x2: number, y2: number) => { c.strokeStyle = '#16100e'; c.lineWidth = 5.5; c.beginPath(); c.moveTo(x1, y1); c.lineTo(x2, y2); c.stroke(); };
  const eye = (cx: number, cy: number, rx = 8, ry = 11.5, clipTop = 0) => {
    c.save(); if (clipTop) { c.beginPath(); c.rect(cx - 14, cy - ry + clipTop, 28, ry * 2); c.clip(); }
    c.fillStyle = '#0d0a0a'; c.beginPath(); c.ellipse(cx, cy, rx, ry, 0, 0, 7); c.fill(); c.restore();
    c.fillStyle = '#fff'; c.beginPath(); c.arc(cx + rx * 0.3, cy - ry * 0.35 + clipTop * 0.4, rx * 0.32, 0, 7); c.fill();
  };
  const mouthOpen = (cx: number, cy: number, rx: number, ry: number, tongue = true) => {
    c.fillStyle = '#4a0d0f'; c.strokeStyle = '#16100e'; c.lineWidth = 2.4; c.beginPath(); c.ellipse(cx, cy, rx, ry, 0, 0, 7); c.fill(); c.stroke();
    if (tongue) { c.fillStyle = '#a8484a'; c.beginPath(); c.ellipse(cx, cy + ry * 0.45, rx * 0.62, ry * 0.4, 0, 0, 7); c.fill(); }
  };
  if (e === 'fear') {
    brow(14, 38, 38, 29); brow(86, 38, 62, 29);
    [27, 73].forEach((x) => { c.fillStyle = '#fff'; c.strokeStyle = '#0d0a0a'; c.lineWidth = 2.6; c.beginPath(); c.arc(x, 48, 13, 0, 7); c.fill(); c.stroke(); c.fillStyle = '#0d0a0a'; c.beginPath(); c.arc(x + (x < 50 ? 1.5 : -1.5), 49, 5.2, 0, 7); c.fill(); c.fillStyle = '#fff'; c.beginPath(); c.arc(x + (x < 50 ? 3 : 0), 46.5, 1.8, 0, 7); c.fill(); });
    mouthOpen(50, 79, 8, 11);
  } else if (e === 'creepy') {
    brow(14, 32, 38, 39); brow(86, 32, 62, 39); eye(27, 52, 9.5, 13, 6); eye(73, 52, 9.5, 13, 6);
    c.fillStyle = '#f4efe6'; c.strokeStyle = '#16100e'; c.lineWidth = 2.8; c.beginPath(); c.moveTo(12, 66); c.quadraticCurveTo(50, 104, 88, 66); c.quadraticCurveTo(50, 84, 12, 66); c.closePath(); c.fill(); c.stroke();
    c.lineWidth = 1.4; [24, 34, 44, 56, 66, 76].forEach((x) => { c.beginPath(); c.moveTo(x, 73 + (x < 50 ? (x - 24) * 0.25 : (76 - x) * 0.25)); c.lineTo(x, 80 + Math.sin(((x - 12) / 76) * Math.PI) * 6); c.stroke(); });
  } else if (e === 'worry') {
    brow(15, 40, 38, 31); brow(85, 40, 62, 31); eye(27, 52); eye(73, 52);
    c.strokeStyle = '#16100e'; c.lineWidth = 3.2; c.beginPath(); c.moveTo(38, 80); c.quadraticCurveTo(50, 72, 62, 80); c.stroke();
  } else {
    brow(15, 36, 37, 34); brow(85, 36, 63, 34); eye(27, 50); eye(73, 50);
    if (e === 'talkA') mouthOpen(50, 78, 11, 9); else if (e === 'talkB') mouthOpen(50, 77, 9, 4.2, false);
    else { c.strokeStyle = '#16100e'; c.lineWidth = 3.2; c.beginPath(); c.moveTo(40, 77); c.quadraticCurveTo(50, 73, 60, 77); c.stroke(); }
  }
}, undefined);

export const torsoTex = (hood = '#8a8a84', patch = '#c0372d') => canvasTex(`torso${hood}${patch}`, 256, 256, (c) => {
  c.scale(2.56, 2.56);
  c.fillStyle = hood; c.filter = 'brightness(0.92)'; c.fillRect(34, 44, 32, 56); c.filter = 'none';
  c.fillStyle = hood; c.beginPath(); c.moveTo(36, 0); c.lineTo(64, 0); c.lineTo(54, 46); c.lineTo(50, 50); c.lineTo(46, 46); c.closePath(); c.fill();
  c.fillStyle = 'rgba(0,0,0,0.18)'; c.beginPath(); c.moveTo(36, 0); c.lineTo(50, 12); c.lineTo(64, 0); c.closePath(); c.fill();
  c.strokeStyle = '#e8e8e2'; c.lineWidth = 1.6; [46, 54].forEach((x) => { c.beginPath(); c.moveTo(x, 10); c.lineTo(x, 38); c.stroke(); });
  c.fillStyle = '#3f4a2a'; c.strokeStyle = '#2a331c'; c.lineWidth = 1.2; [[6, 40], [72, 40]].forEach(([x, y]) => { c.fillRect(x, y, 22, 26); c.strokeRect(x, y, 22, 26); });
  c.fillStyle = patch; c.fillRect(9, 46, 9, 5); c.strokeStyle = '#222'; c.lineWidth = 1.4; c.beginPath(); c.moveTo(50, 50); c.lineTo(50, 100); c.stroke();
}, undefined);
export const pocketTex = () => canvasTex('pocket', 128, 128, (c) => { c.clearRect(0, 0, 128, 128); c.fillStyle = '#3a383d'; c.fillRect(18, 38, 92, 32); c.fillStyle = '#2a282c'; c.fillRect(18, 38, 92, 7); }, undefined);
