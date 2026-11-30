// Pure geometry (no React): one persistent, merged town per story. All shapes are procedural.
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';

export type V3 = [number, number, number];
export type TownCfg = {
  id: string; layout: 'mainStreet' | 'crossroads' | 'ring' | 'culdesac'; landmark: 'radioTower' | 'clockTower' | 'waterTower' | 'church';
  walls: string[]; trim: string; roof: string; roofStyle: 'flat' | 'gable'; glow: string; shopGlass: string; asphalt: string; pave: string; yard: string;
  sky: [string, string, string]; fog: [string, number]; weather: 'ash' | 'snow' | 'rain' | 'fireflies' | 'dust'; ambience: 'wind' | 'rain' | 'snow' | 'ash' | 'night' | 'hum';
  key: string; keyI: number; hemi: [string, string, number]; mirrored?: boolean; lampsOn: boolean; shops: number; treeRing: boolean;
  /** local frames: spec coordinates are relative to these anchors */
  anchors: { street: [number, number, number]; landmark: [number, number, number]; woods: [number, number, number] };
};
const mul32 = (a: number) => () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
export const rngOf = (s: string) => { let h = 2166136261; for (const ch of s) h = Math.imul(h ^ ch.charCodeAt(0), 16777619); return mul32(h >>> 0); };

type Kind = 'wall' | 'solid' | 'glass';
type Prim = { p: V3; s: V3; c: string; ry?: number; rx?: number; k: Kind; tile?: number };
export class Builder {
  prims: Prim[] = []; extra: { geo: THREE.BufferGeometry; c: string; k: Kind }[] = [];
  add(p: V3, s: V3, c: string, k: Kind = 'solid', ry = 0, rx = 0, tile = 8) { this.prims.push({ p, s, c, k, ry, rx, tile }); }
  /** emit a prim after applying a frame (pos + yaw) so houses can be rotated into place */
  addF(fr: { x: number; z: number; yaw: number; y?: number }, p: V3, s: V3, c: string, k: Kind = 'solid', ry = 0, rx = 0, tile = 8) {
    const cy = Math.cos(fr.yaw), sy = Math.sin(fr.yaw);
    this.prims.push({ p: [fr.x + p[0] * cy + p[2] * sy, (fr.y ?? 0) + p[1], fr.z - p[0] * sy + p[2] * cy], s, c, k, ry: ry + fr.yaw, rx, tile });
  }
  build() {
    const out: Record<Kind, THREE.BufferGeometry[]> = { wall: [], solid: [], glass: [] };
    const col = new THREE.Color();
    for (const pr of this.prims) {
      const g = new THREE.BoxGeometry(1, 1, 1); const uv = g.attributes.uv as THREE.BufferAttribute; const [w, h, d] = pr.s; const t = pr.tile ?? 8;
      const scl: [number, number][] = [[d / t, h / t], [d / t, h / t], [w / t, d / t], [w / t, d / t], [w / t, h / t], [w / t, h / t]];
      for (let f = 0; f < 6; f++) for (let v = 0; v < 4; v++) { const i = f * 4 + v; uv.setXY(i, uv.getX(i) * scl[f][0], uv.getY(i) * scl[f][1]); }
      g.scale(w, h, d); g.rotateX(pr.rx ?? 0); g.rotateY(pr.ry ?? 0); g.translate(...pr.p);
      col.set(pr.c); const n = g.attributes.position.count; const arr = new Float32Array(n * 3); const v = 0.94 + ((pr.p[0] * 12.9898 + pr.p[2] * 78.233) % 1 + 1) % 1 * 0.12;
      for (let i = 0; i < n; i++) { arr[i * 3] = col.r * v; arr[i * 3 + 1] = col.g * v; arr[i * 3 + 2] = col.b * v; }
      g.setAttribute('color', new THREE.BufferAttribute(arr, 3)); out[pr.k].push(g);
    }
    for (const e of this.extra) { col.set(e.c); const g = e.geo.clone(); const n = g.attributes.position.count; const arr = new Float32Array(n * 3); for (let i = 0; i < n; i++) { arr[i * 3] = col.r; arr[i * 3 + 1] = col.g; arr[i * 3 + 2] = col.b; } g.setAttribute('color', new THREE.BufferAttribute(arr, 3)); if (!g.attributes.uv) g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(n * 2), 2)); out[e.k].push(g); }
    const m = (a: THREE.BufferGeometry[]) => (a.length ? mergeGeometries(a.map((g) => (g.index ? g.toNonIndexed() : g)), false)! : null);
    return { wall: m(out.wall), solid: m(out.solid), glass: m(out.glass) };
  }
}

type Fr = { x: number; z: number; yaw: number; y?: number };
function house(B: Builder, fr: Fr, o: { w: number; h: number; d: number; kind: 'porch' | 'flat' | 'shop'; wall: string; cfg: TownCfg; rnd: () => number; lit: number; fence: boolean }) {
  const { w, h, d, kind, wall, cfg, rnd } = o; const T = cfg.trim;
  B.addF(fr, [0, h / 2, -0.4 - d / 2], [w, h, d], wall, 'wall', 0, 0, 8);
  B.addF(fr, [0, 0.9, -0.1], [w + 0.3, 1.8, 1], '#4a2e2c');
  B.addF(fr, [0, h + 0.2, -0.2], [w + 1.2, 0.9, 1.6], T); B.addF(fr, [0, h - 1.2, 0.1], [w + 1.2, 0.5, 0.5], T);
  if (cfg.roofStyle === 'gable') { const ang = 0.5, run = d / 2 + 1.2; for (const sgn of [-1, 1]) B.addF(fr, [0, h + 1.6 + run * Math.sin(ang) * 0.5, -d / 2 - 0.4 + sgn * run * Math.cos(ang) * 0.5], [w + 1.6, 0.5, run + 0.5], cfg.roof, 'solid', 0, sgn * ang); }
  else { B.addF(fr, [0, h + 1.4, -d + 0.1], [w, 2.2, 0.5], wall); B.addF(fr, [0, h + 0.7, -d / 2 - 0.3], [w + 0.4, 0.4, d - 0.2], cfg.roof); }
  B.addF(fr, [w / 3, h + 3, -d / 2], [1.8, 4.4, 1.8], '#7a4a40'); B.addF(fr, [w / 3, h + 5.4, -d / 2], [2.2, 0.5, 2.2], '#2e2220');
  const floors = Math.floor((h - 2) / 9.5);
  for (let f = 0; f < floors; f++) for (let c = 0; c < 2; c++) {
    if (kind === 'shop' && f === 0) continue; if (kind === 'porch' && f === 0 && c === 0) continue;
    const x = (c ? 1 : -1) * (w / 4), y = 5.2 + f * 9.5, lit = rnd() < o.lit;
    B.addF(fr, [x, y + 2.55, -0.1], [4.2, 0.45, 0.6], T); B.addF(fr, [x, y - 2.5, 0.1], [4.6, 0.35, 1.0], T);
    B.addF(fr, [x - 1.9, y, -0.1], [0.4, 4.6, 0.6], T); B.addF(fr, [x + 1.9, y, -0.1], [0.4, 4.6, 0.6], T);
    B.addF(fr, [x, y, -0.34], [3.4, 4.6, 0.1], lit ? cfg.glow : '#2a1618', 'glass');
    B.addF(fr, [x, y, -0.2], [0.22, 4.6, 0.3], T); B.addF(fr, [x, y + 0.3, -0.2], [3.4, 0.22, 0.3], T);
  }
  if (kind === 'porch') {
    B.addF(fr, [w / 4, 3.9, -0.1], [3.6, 7.6, 0.5], T); B.addF(fr, [w / 4, 3.6, -0.34], [3, 7, 0.3], '#2a1512'); B.addF(fr, [w / 4 + 0.7, 4.6, -0.12], [1.1, 1.3, 0.1], '#f0b7c0', 'glass');
    B.addF(fr, [w / 8, 0.35, 3.2], [w * 0.62, 0.7, 6.4], '#9a7a70'); B.addF(fr, [w / 8, 0.17, 7.2], [w * 0.5, 0.35, 1.4], '#9a7a70'); B.addF(fr, [w / 8, 9.4, 3.3], [w * 0.62, 0.6, 7], '#4a3030');
    B.addF(fr, [w / 8 - w * 0.29, 4.8, 6.4], [0.55, 9, 0.55], T); B.addF(fr, [w / 8 + w * 0.29, 4.8, 6.4], [0.55, 9, 0.55], T);
  }
  if (kind === 'shop') {
    B.addF(fr, [0, 3.8, -0.1], [w - 2, 6, 0.4], '#2a1a30'); B.addF(fr, [0, 3.6, 0.12], [w - 3.2, 5, 0.1], cfg.shopGlass, 'glass');
    for (let i = 0; i < 8; i++) B.addF(fr, [-w / 2 + (i + 0.5) * (w / 8), 7.9, 1.9], [w / 8, 0.25, 4], i % 2 ? '#f0e2d6' : '#d4553a', 'solid', 0, 0.45);
    B.addF(fr, [0, 9.4, 0.15], [w * 0.5, 1.8, 0.2], '#2a1a1a');
  }
  if (o.fence && kind !== 'shop') {
    const n = Math.floor(w); for (let i = 0; i < n; i++) B.addF(fr, [-w / 2 + 0.5 + i * (w / n), 1.3, 9.2], [0.42, 2.6, 0.22], '#e8cfc6');
    B.addF(fr, [0, 0.9, 9.0], [w, 0.3, 0.2], '#e8cfc6'); B.addF(fr, [0, 2.0, 9.0], [w, 0.3, 0.2], '#e8cfc6');
  }
}
function lamp(B: Builder, fr: Fr, side: number, cfg: TownCfg) {
  B.addF(fr, [0, 7.5, 0], [0.5, 15, 0.5], '#1d1718'); B.addF(fr, [-side * 2, 15, 0], [4, 0.3, 0.3], '#1d1718');
  B.addF(fr, [-side * 3.8, 14.8, 0], [3.4, 0.35, 1.5], cfg.lampsOn ? '#ffe0b0' : '#9a8a86', 'glass');
}
function props(B: Builder, fr: Fr, i: number, rnd: () => number) {
  if (i % 3 === 0) { B.addF(fr, [-8.2, 1.4, -7], [1.2, 2.8, 1.2], '#b22a22'); B.addF(fr, [-8.2, 3, -7], [1.1, 0.6, 1.1], '#b22a22'); }
  if (i % 3 === 1) { B.addF(fr, [12.5, 2, -4], [0.5, 4, 0.5], '#3a2a2a'); B.addF(fr, [12.5, 4.3, -4], [1.4, 1.1, 2.2], '#3a5a8a'); }
  if (i % 4 === 2) B.addF(fr, [-12.8, 1.6, -6], [2.2, 3.2, 2.2], '#4a5a52');
  if (i % 5 === 0) { B.addF(fr, [9.6, 1.0, -10], [4, 0.4, 1.4], '#6a4a32'); B.addF(fr, [9.6, 1.9, -10.5], [4, 1.4, 0.3], '#6a4a32'); }
}
/** One street arm: local z runs along the arm (front at +z). */
function arm(B: Builder, pos: [number, number], yaw: number, len: number, cfg: TownCfg, rnd: () => number, o: { start?: number; spread?: number; shopRate?: number }) {
  const cy = Math.cos(yaw), sy = Math.sin(yaw); const W = (lx: number, lz: number): [number, number] => [pos[0] + lx * cy + lz * sy, pos[1] - lx * sy + lz * cy];
  const mid = W(0, -len / 2), fr: Fr = { x: mid[0], z: mid[1], yaw };
  B.addF(fr, [0, 0.05, 0], [18, 0.2, len], cfg.asphalt);
  for (const s of [-1, 1]) { B.addF(fr, [s * 12.5, 0.2, 0], [7, 0.4, len], cfg.pave); B.addF(fr, [s * 9.2, 0.25, 0], [0.7, 0.5, len], '#a89088'); }
  for (let z = -4; z > -len + 6; z -= 9) B.addF(fr, [0, 0.17, z], [0.7, 0.05, 4.5], '#e8ddd4');
  const start = o.start ?? 14;
  for (const s of [-1, 1]) {
    let z = start - (s < 0 ? 0 : 6), k = 0;
    while (z > -len + 20) {
      const w = 15 + Math.floor(rnd() * 4) * 1.5, hh = [19, 19, 28.5, 19][Math.floor(rnd() * 4)];
      const shop = rnd() < (o.shopRate ?? 0.14); const kind = shop ? 'shop' : rnd() < 0.55 ? 'porch' : 'flat';
      const p = W(s * 25.2, z - w / 2); const f2: Fr = { x: p[0], z: p[1], yaw: yaw + (s < 0 ? Math.PI / 2 : -Math.PI / 2) };
      house(B, f2, { w, h: hh, d: 26, kind: kind as any, wall: cfg.walls[Math.floor(rnd() * cfg.walls.length)], cfg, rnd, lit: 0.42, fence: true });
      // second row, further back, simpler
      const p2 = W(s * 62, z - w / 2); house(B, { x: p2[0], z: p2[1], yaw: f2.yaw }, { w: w + 2, h: hh + 3, d: 24, kind: 'flat', wall: cfg.walls[Math.floor(rnd() * cfg.walls.length)], cfg, rnd, lit: 0.3, fence: false });
      z -= w + (rnd() < 0.2 ? 5 : 0.4); k++;
    }
  }
  let i = 0; for (let z = 4; z > -len + 10; z -= 28, i++) { for (const s of [-1, 1]) { const p = W(s * 8.4, z - (s < 0 ? 0 : 12)); lamp(B, { x: p[0], z: p[1], yaw }, s, cfg); } const p = W(0, z); props(B, { x: p[0], z: p[1], yaw }, i, rnd); }
}
function disc(B: Builder, x: number, z: number, r: number, c: string, y = 0.12, hgt = 0.3) { const g = new THREE.CylinderGeometry(r, r, hgt, 48); g.translate(x, y, z); B.extra.push({ geo: g, c, k: 'solid' }); }
function cyl(B: Builder, x: number, y: number, z: number, r1: number, r2: number, h: number, c: string, seg = 14, k: Kind = 'solid') { const g = new THREE.CylinderGeometry(r2, r1, h, seg); g.translate(x, y + h / 2, z); B.extra.push({ geo: g, c, k }); }

function landmark(B: Builder, cfg: TownCfg, at: V3) {
  const [x, , z] = at; const dk = '#2a2020';
  if (cfg.landmark === 'radioTower') {
    for (const [lx, lz] of [[-3.3, -3.3], [3.3, -3.3], [-3.3, 3.3], [3.3, 3.3]]) B.add([x + lx, 38, z + lz], [0.8, 76, 0.8], dk);
    for (let i = 0; i < 9; i++) { const y = 4 + i * 8, w = 3.8 - i * 0.28; B.add([x, y, z + w], [w * 2, 0.5, 0.5], dk); B.add([x, y, z - w], [w * 2, 0.5, 0.5], dk); B.add([x + w, y, z], [0.5, 0.5, w * 2], dk); B.add([x - w, y, z], [0.5, 0.5, w * 2], dk); B.add([x + w * 0.5, y + 4, z + w], [0.4, 9.5, 0.4], dk, 'solid', 0, 0, 8); }
    B.add([x + 14, 3, z + 10], [9, 6, 7], '#4a3a38'); B.add([x + 14, 6.4, z + 10], [9.6, 0.6, 7.6], '#2a1a1a'); B.add([x + 14, 3, z + 13.6], [2, 3, 0.1], cfg.glow, 'glass');
  } else if (cfg.landmark === 'clockTower') {
    B.add([x, 22, z], [10, 44, 10], '#7a5a4c', 'wall'); B.add([x, 46, z], [12, 3, 12], cfg.trim); cyl(B, x, 47, z, 8, 0.6, 14, cfg.roof, 4);
    for (const [dx, dz, ry] of [[0, 5.2, 0], [0, -5.2, 0], [5.2, 0, Math.PI / 2], [-5.2, 0, Math.PI / 2]] as [number, number, number][]) B.add([x + dx, 38, z + dz], [6, 6, 0.3], cfg.glow, 'glass', ry);
  } else if (cfg.landmark === 'waterTower') {
    for (const [lx, lz] of [[-5, -5], [5, -5], [-5, 5], [5, 5]]) B.add([x + lx, 14, z + lz], [0.9, 28, 0.9], dk);
    cyl(B, x, 28, z, 9, 9, 14, '#6a4a3e', 20); cyl(B, x, 42, z, 9, 0.5, 5, cfg.roof, 20);
    for (const y of [8, 17]) { B.add([x, y, z + 5], [10, 0.4, 0.4], dk); B.add([x, y, z - 5], [10, 0.4, 0.4], dk); }
  } else {
    B.add([x, 8, z], [18, 16, 34], '#8a6a5c', 'wall'); B.add([x, 18, z + 12], [8, 40, 8], '#8a6a5c', 'wall'); cyl(B, x, 38, z + 12, 5.5, 0.4, 16, cfg.roof, 4);
    B.add([x, 8, z - 17.1], [6, 10, 0.3], cfg.glow, 'glass');
  }
}
function forest(B: Builder, cfg: TownCfg) {
  const r = rngOf(cfg.id + 'forest'); const W = cfg.anchors.woods, L = cfg.anchors.landmark;
  // keep trees off roads and out of the story anchors so cameras never end up inside a trunk
  const blocked = (x: number, z: number) => {
    const A = [cfg.anchors.street, [L[0], 0, L[2] - 30] as [number, number, number], [W[0], 0, W[2]] as [number, number, number]];
    if (A.some((a, i) => Math.hypot(x - a[0], z - a[2]) < (i === 0 ? 40 : 34))) return true;
    if (cfg.layout === 'mainStreet' && Math.abs(x) < 34 && z > -215 && z < 30) return true;
    if (cfg.layout === 'culdesac' && Math.abs(x) < 34 && z > -140) return true;
    return false;
  };
  const tree = (x: number, z: number) => { if (blocked(x, z)) return; const h = 26 + r() * 22, w = 0.9 + r() * 0.9; cyl(B, x, 0, z, w * 1.25, w * 0.8, h, '#241210', 9); if (cfg.weather !== 'snow' && r() < 0.5) cyl(B, x, h * 0.55, z, 0.3, 0.12, h * 0.5, '#241210', 5); };
  for (let i = 0; i < 150; i++) { const a = r() * Math.PI * 2, rad = 14 + Math.pow(r(), 0.7) * 110; tree(W[0] + Math.cos(a) * rad, W[2] - 20 + Math.sin(a) * rad); }
  if (cfg.landmark === 'radioTower') for (let i = 0; i < 110; i++) { const a = r() * Math.PI * 2, rad = 26 + Math.pow(r(), 0.6) * 90; tree(L[0] + Math.cos(a) * rad, L[2] - 60 + Math.sin(a) * rad); }
  if (cfg.treeRing) for (let i = 0; i < 140; i++) { const a = (i / 140) * Math.PI * 2, rad = 330 + r() * 90; tree(Math.cos(a) * rad, -100 + Math.sin(a) * rad); }
}
export function buildTown(cfg: TownCfg) {
  const B = new Builder(); const rnd = rngOf(cfg.id); forest(B, cfg);
  const o = { shopRate: cfg.shops };
  const L = cfg.layout;
  if (L === 'mainStreet') {
    arm(B, [0, 20], 0, 200, cfg, rnd, o);
    landmark(B, cfg, [cfg.anchors.landmark[0], 0, cfg.anchors.landmark[2] - 60]);
  } else if (L === 'crossroads') {
    for (let k = 0; k < 4; k++) arm(B, [Math.sin(k * Math.PI / 2) * 24, Math.cos(k * Math.PI / 2) * 24 + 0], k * Math.PI / 2 + Math.PI, 230, cfg, rnd, { start: 66, shopRate: cfg.shops });
    disc(B, 0, 0, 20, cfg.pave, 0.3, 0.6); disc(B, 0, 0, 5, '#4a4a52', 0.9, 1.4);
    landmark(B, cfg, [0, 0, 0]);
  } else if (L === 'ring') {
    for (let k = 0; k < 3; k++) { const a = Math.PI + (k * 2 * Math.PI) / 3; arm(B, [Math.sin(a) * 34, Math.cos(a) * 34], a + Math.PI, 260, cfg, rnd, { start: 66, shopRate: cfg.shops }); }
    disc(B, 0, 0, 34, cfg.pave, 0.3, 0.6); disc(B, 0, 0, 10, '#3a2a34', 0.9, 1.4); landmark(B, cfg, [0, 0, 0]);
  } else {
    arm(B, [0, 20], 0, 180, cfg, rnd, o);
    for (let k = 0; k < 9; k++) { const a = (k / 9) * Math.PI * 2; const p: [number, number] = [Math.sin(a) * 52, -190 + Math.cos(a) * 52]; house(B, { x: p[0], z: p[1], yaw: a + Math.PI }, { w: 16, h: 19, d: 26, kind: k % 2 ? 'porch' : 'flat', wall: cfg.walls[k % cfg.walls.length], cfg, rnd, lit: 0.4, fence: true }); }
    disc(B, 0, -190, 36, cfg.asphalt, 0.12, 0.3); disc(B, 0, -190, 12, cfg.yard, 0.35, 0.8);
    landmark(B, cfg, [60, 0, -330]);
  }
  return B.build();
}
export const toWorld = (cfg: TownCfg, set: string, v: V3): V3 => { const a = set === 'tower' ? cfg.anchors.landmark : set === 'woods' ? cfg.anchors.woods : cfg.anchors.street; return [a[0] + v[0], v[1], a[2] + v[2]]; };
