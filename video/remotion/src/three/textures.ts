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
export type Expr = 'neutral' | 'worry' | 'fear' | 'talkA' | 'talkB' | 'creepy' | 'smile' | 'smirk' | 'shock' | 'angry';
export type FaceOpt = { lash?: boolean; iris?: string; brow?: string; blink?: boolean; lip?: string };
export const faceTex = (e: Expr, o: FaceOpt = {}) => canvasTex(`face${e}${o.lash ? 'L' : ''}${o.iris ?? ''}${o.brow ?? ''}${o.blink ? 'B' : ''}${o.lip ?? ''}`, 512, 512, (c) => {
  const S = 5.12; c.scale(S, S); c.lineCap = 'round'; c.lineJoin = 'round';
  const bc = o.brow ?? '#16100e', ic = o.iris ?? '#3a2412';
  const brow = (x1: number, y1: number, x2: number, y2: number) => { c.strokeStyle = bc; c.lineWidth = o.lash ? 4.2 : 5.5; c.beginPath(); c.moveTo(x1, y1); c.lineTo(x2, y2); c.stroke(); };
  const eye = (cx: number, cy: number, rx = 8.5, ry = 11.5, clipTop = 0, look = 0) => {
    if (o.blink) { c.strokeStyle = '#16100e'; c.lineWidth = 3.4; c.beginPath(); c.moveTo(cx - rx, cy + 1); c.quadraticCurveTo(cx, cy + 5, cx + rx, cy + 1); c.stroke(); if (o.lash) { c.beginPath(); c.moveTo(cx + rx, cy + 1); c.lineTo(cx + rx + 3.5, cy - 2.5); c.stroke(); } return; }
    c.save(); if (clipTop) { c.beginPath(); c.rect(cx - 16, cy - ry + clipTop, 32, ry * 2); c.clip(); }
    c.fillStyle = '#fbf8f2'; c.beginPath(); c.ellipse(cx, cy, rx + 1.2, ry, 0, 0, 7); c.fill();                 // eye white
    c.strokeStyle = '#2a1a16'; c.lineWidth = 1.6; c.stroke();
    c.fillStyle = ic; c.beginPath(); c.ellipse(cx + look, cy + 0.5, rx * 0.72, ry * 0.8, 0, 0, 7); c.fill();     // iris
    c.fillStyle = '#0d0a0a'; c.beginPath(); c.ellipse(cx + look, cy + 0.5, rx * 0.38, ry * 0.42, 0, 0, 7); c.fill(); // pupil
    c.fillStyle = '#fff'; c.beginPath(); c.arc(cx + look + rx * 0.28, cy - ry * 0.32 + clipTop * 0.4, rx * 0.26, 0, 7); c.fill();   // catch light
    c.fillStyle = 'rgba(255,255,255,0.55)'; c.beginPath(); c.arc(cx + look - rx * 0.3, cy + ry * 0.35, rx * 0.12, 0, 7); c.fill();
    c.restore();
    c.strokeStyle = '#16100e'; c.lineWidth = o.lash ? 3.4 : 2.4; c.beginPath(); c.ellipse(cx, cy, rx + 1.2, ry, 0, Math.PI * 1.08, Math.PI * 1.92); c.stroke();   // upper lid line
    if (o.lash) { c.lineWidth = 2.4; const sd = cx < 50 ? -1 : 1; c.beginPath(); c.moveTo(cx + sd * (rx + 0.8), cy - 3); c.lineTo(cx + sd * (rx + 5), cy - 7); c.stroke(); c.beginPath(); c.moveTo(cx + sd * (rx - 1), cy - ry + 1); c.lineTo(cx + sd * (rx + 2.5), cy - ry - 3); c.stroke(); }
  };
  const mouthOpen = (cx: number, cy: number, rx: number, ry: number, tongue = true) => {
    c.fillStyle = '#4a0d0f'; c.strokeStyle = '#16100e'; c.lineWidth = 2.4; c.beginPath(); c.ellipse(cx, cy, rx, ry, 0, 0, 7); c.fill(); c.stroke();
    c.fillStyle = '#f4efe6'; c.beginPath(); c.ellipse(cx, cy - ry * 0.55, rx * 0.78, ry * 0.32, 0, 0, Math.PI); c.fill();               // upper teeth
    if (tongue) { c.fillStyle = '#b04e50'; c.beginPath(); c.ellipse(cx, cy + ry * 0.5, rx * 0.6, ry * 0.38, 0, 0, 7); c.fill(); }
    if (o.lip) { c.strokeStyle = o.lip; c.lineWidth = 2.2; c.beginPath(); c.ellipse(cx, cy, rx + 0.8, ry + 0.8, 0, 0, 7); c.stroke(); }
  };
  const smile = (w: number, up: number, thick = 3.4) => { c.strokeStyle = o.lip ?? '#16100e'; c.lineWidth = thick; c.beginPath(); c.moveTo(50 - w, 76); c.quadraticCurveTo(50, 76 + up, 50 + w, 76); c.stroke(); };
  const nose = () => { c.strokeStyle = 'rgba(60,30,20,0.35)'; c.lineWidth = 2.2; c.beginPath(); c.moveTo(48, 60); c.quadraticCurveTo(50, 66, 54, 64); c.stroke(); };
  nose();
  if (e === 'fear') {
    brow(14, 36, 38, 27); brow(86, 36, 62, 27); eye(27, 48, 9.5, 13.5); eye(73, 48, 9.5, 13.5); mouthOpen(50, 79, 8, 11);
  } else if (e === 'shock') {
    brow(14, 33, 38, 31); brow(86, 33, 62, 31); eye(27, 49, 10, 14); eye(73, 49, 10, 14); mouthOpen(50, 80, 6, 9, false);
  } else if (e === 'angry') {
    brow(14, 30, 39, 41); brow(86, 30, 61, 41); eye(27, 53, 8.5, 10, 3); eye(73, 53, 8.5, 10, 3); c.strokeStyle = '#16100e'; c.lineWidth = 3.4; c.beginPath(); c.moveTo(38, 82); c.quadraticCurveTo(50, 74, 62, 82); c.stroke();
  } else if (e === 'creepy') {
    brow(14, 32, 38, 39); brow(86, 32, 62, 39); eye(27, 52, 9.5, 13, 6); eye(73, 52, 9.5, 13, 6);
    c.fillStyle = '#f4efe6'; c.strokeStyle = '#16100e'; c.lineWidth = 2.8; c.beginPath(); c.moveTo(12, 66); c.quadraticCurveTo(50, 104, 88, 66); c.quadraticCurveTo(50, 84, 12, 66); c.closePath(); c.fill(); c.stroke();
    c.lineWidth = 1.4; [24, 34, 44, 56, 66, 76].forEach((x) => { c.beginPath(); c.moveTo(x, 73 + (x < 50 ? (x - 24) * 0.25 : (76 - x) * 0.25)); c.lineTo(x, 80 + Math.sin(((x - 12) / 76) * Math.PI) * 6); c.stroke(); });
  } else if (e === 'worry') {
    brow(15, 40, 38, 31); brow(85, 40, 62, 31); eye(27, 52); eye(73, 52); c.strokeStyle = '#16100e'; c.lineWidth = 3.2; c.beginPath(); c.moveTo(38, 80); c.quadraticCurveTo(50, 72, 62, 80); c.stroke();
  } else if (e === 'smile') {
    brow(15, 35, 37, 32); brow(85, 35, 63, 32); eye(27, 50, 8.5, 10.5); eye(73, 50, 8.5, 10.5); mouthOpen(50, 77, 12, 7.5, false);
    c.strokeStyle = 'rgba(60,30,20,0.3)'; c.lineWidth = 2; c.beginPath(); c.moveTo(34, 72); c.quadraticCurveTo(36, 78, 38, 82); c.moveTo(66, 72); c.quadraticCurveTo(64, 78, 62, 82); c.stroke();
  } else if (e === 'smirk') {
    brow(15, 36, 37, 34); brow(85, 31, 63, 35); eye(27, 51, 8.5, 10.5, 1.5, 1.5); eye(73, 50, 8.5, 11, 0, 1.5);
    c.strokeStyle = o.lip ?? '#16100e'; c.lineWidth = 3.4; c.beginPath(); c.moveTo(40, 79); c.quadraticCurveTo(54, 78, 64, 72); c.stroke();
  } else {
    brow(15, 36, 37, 34); brow(85, 36, 63, 34); eye(27, 50); eye(73, 50);
    if (e === 'talkA') mouthOpen(50, 78, 11, 9); else if (e === 'talkB') mouthOpen(50, 77, 9, 4.2, false); else smile(10, -4);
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
