// Pure geometry (no React): one persistent, merged town per story. All shapes are procedural.
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';

export const NO_ROOTS_TOWN = true; // user rule: no black roots / hanging cables
export type V3 = [number, number, number];
export type TownCfg = {
  id: string; layout: 'mainStreet' | 'crossroads' | 'ring' | 'culdesac'; landmark: 'radioTower' | 'clockTower' | 'waterTower' | 'church';
  walls: string[]; trim: string; roof: string; roofStyle: 'flat' | 'gable'; glow: string; shopGlass: string; asphalt: string; pave: string; yard: string;
  sky: [string, string, string]; fog: [string, number]; weather: 'ash' | 'snow' | 'rain' | 'fireflies' | 'dust'; ambience: 'wind' | 'rain' | 'snow' | 'ash' | 'night' | 'hum';
  palms?: number; drained?: boolean; water?: 'bay' | 'swamp'; neon?: boolean; trunk?: string;
  key: string; keyI: number; hemi: [string, string, number]; mirrored?: boolean; lampsOn: boolean; shops: number; treeRing: boolean;
  /** local frames: spec coordinates are relative to these anchors */
  anchors: { street: [number, number, number]; landmark: [number, number, number]; woods: [number, number, number] };
};
const mul32 = (a: number) => () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
export const rngOf = (s: string) => { let h = 2166136261; for (const ch of s) h = Math.imul(h ^ ch.charCodeAt(0), 16777619); return mul32(h >>> 0); };

type Kind = 'wall' | 'solid' | 'glass';
type Prim = { p: V3; s: V3; c: string; ry?: number; rx?: number; k: Kind; tile?: number };
export class Builder {
  prims: Prim[] = []; extra: { geo: THREE.BufferGeometry; c: string; k: Kind }[] = []; doors: [number, number][] = []; houses: { x: number; z: number; yaw: number; kind: string; w: number }[] = [];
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
    return { wall: m(out.wall), solid: m(out.solid), glass: m(out.glass), doors: this.doors, houses: this.houses };
  }
}

type Fr = { x: number; z: number; yaw: number; y?: number };

const PASTEL = ['#d9a89a', '#c9b08a', '#a8b08a', '#b0a0c0', '#9ab0b8', '#c8a0a8'];
function plant(B: Builder, fr: Fr, p: V3, s: number, c = '#2f4a2a') { B.addF(fr, p, [s, s * 0.8, s], c); B.addF(fr, [p[0], p[1] + s * 0.5, p[2]], [s * 0.7, s * 0.6, s * 0.7], '#3a5a30'); }
function sash(B: Builder, fr: Fr, x: number, y: number, o: { lit: boolean; cfg: TownCfg; shutters: boolean; box: boolean; w?: number; h?: number }) {
  const T = o.cfg.trim, w = o.w ?? 3.4, h = o.h ?? 4.6;
  B.addF(fr, [x, y + h / 2 + 0.3, -0.1], [w + 1.0, 0.5, 0.7], T); B.addF(fr, [x, y - h / 2 - 0.25, 0.15], [w + 1.5, 0.4, 1.1], T);
  B.addF(fr, [x - w / 2 - 0.2, y, -0.1], [0.45, h + 0.4, 0.7], T); B.addF(fr, [x + w / 2 + 0.2, y, -0.1], [0.45, h + 0.4, 0.7], T);
  B.addF(fr, [x, y, -0.36], [w, h, 0.1], o.lit ? o.cfg.glow : '#2a1618', 'glass');
  if (o.lit) B.addF(fr, [x, y - h * 0.18, -0.3], [w * 0.8, h * 0.45, 0.05], '#ffd9a0', 'glass');       // curtain glow
  B.addF(fr, [x, y, -0.2], [0.2, h, 0.32], T); B.addF(fr, [x, y + h * 0.18, -0.2], [w, 0.2, 0.32], T); B.addF(fr, [x, y - h * 0.18, -0.2], [w, 0.2, 0.32], T);
  B.addF(fr, [x - w * 0.25, y, -0.2], [0.12, h, 0.3], T); B.addF(fr, [x + w * 0.25, y, -0.2], [0.12, h, 0.3], T);
  if (o.shutters) for (const sg of [-1, 1]) B.addF(fr, [x + sg * (w / 2 + 1.35), y, -0.1], [1.2, h + 0.4, 0.3], '#3a4a5a');
  if (o.box) { B.addF(fr, [x, y - h / 2 - 0.9, 0.5], [w + 0.4, 0.8, 0.9], '#5a3a2a'); plant(B, fr, [x - 0.8, y - h / 2 - 0.3, 0.5], 0.9); plant(B, fr, [x + 0.9, y - h / 2 - 0.3, 0.5], 0.8, '#4a2a3a'); }
}

function palm(B: Builder, x: number, z: number, h: number, rnd: () => number) {
  const lean = (rnd() - 0.5) * 2.4; const segs = 6;
  for (let i = 0; i < segs; i++) { const t = i / segs; B.add([x + lean * t * t * 2, (h / segs) * (i + 0.5), z], [1.3 - t * 0.5, h / segs + 0.15, 1.3 - t * 0.5], i % 2 ? '#9a7a56' : '#8a6a48', 'solid'); }
  const tx = x + lean * 2, ty = h;
  for (let i = 0; i < 8; i++) { const ry = (i / 8) * Math.PI * 2 + rnd() * 0.3; const L = 7.5 + rnd() * 2; B.add([tx + Math.sin(ry) * L * 0.42, ty - L * 0.2 + 0.4, z + Math.cos(ry) * L * 0.42], [1.8, 0.22, L], i % 2 ? '#2f8c3c' : '#3da048', 'solid', ry, 0.5); }
  B.add([tx, ty - 0.4, z], [1.1, 1.1, 1.1], '#5a3a22');
}
function neonSign(B: Builder, fr: Fr, w: number, h: number, rnd: () => number) {
  const cols = ['#ff2ad0', '#18e8ff', '#ffe83a', '#ff5a2a', '#7a5aff']; const c = cols[Math.floor(rnd() * cols.length)], c2 = cols[Math.floor(rnd() * cols.length)];
  B.addF(fr, [0, h - 3.2, 0.7], [w * 0.8, 0.6, 0.4], c, 'glass');                                   // fascia tube
  B.addF(fr, [-w / 2 + 0.2, 8, 1.4], [0.5, 5.5, 2.4], c2, 'glass'); B.addF(fr, [-w / 2 + 0.2, 8, 1.4], [0.7, 5.9, 0.4], '#1a1620', 'solid');   // blade sign
  B.addF(fr, [0, 2.4, 0.5], [w * 0.5, 0.3, 0.3], c2, 'glass');                                        // window tube
}
function house(B: Builder, fr: Fr, o: { w: number; h: number; d: number; kind: 'porch' | 'flat' | 'shop'; wall: string; cfg: TownCfg; rnd: () => number; lit: number; fence: boolean }) {
  const { w, h, d, kind, wall, cfg, rnd } = o; const T = cfg.trim;
  B.addF(fr, [0, h / 2, -0.4 - d / 2], [w, h, d], wall, 'wall', 0, 0, 8);
  B.addF(fr, [0, 0.9, -0.1], [w + 0.3, 1.8, 1], '#5a3a34');
  if (cfg.neon && kind !== 'porch') neonSign(B, fr, w, h, rnd);                                                            // plinth
  // brick base course on the ground floor of some houses
  if (rnd() < 0.5) B.addF(fr, [0, 4.2, -0.05], [w + 0.1, 8.4, 0.6], '#8a5446');
  B.addF(fr, [0, h + 0.2, -0.2], [w + 1.2, 0.9, 1.6], T); B.addF(fr, [0, h - 1.2, 0.1], [w + 1.2, 0.5, 0.5], T);
  B.addF(fr, [0, h - 0.5, 0.55], [w + 0.6, 0.3, 0.4], '#2a2220');                                                       // gutter
  for (const sg of [-1, 1]) B.addF(fr, [sg * (w / 2 - 0.3), h / 2, 0.35], [0.35, h, 0.35], '#2a2220');                   // downspouts
  const roofType = cfg.roofStyle === 'gable' || rnd() < 0.25 ? 'gable' : 'flat';
  if (roofType === 'gable') {
    const ang = 0.5, run = d / 2 + 1.2;
    for (const sgn of [-1, 1]) B.addF(fr, [0, h + 1.6 + run * Math.sin(ang) * 0.5, -d / 2 - 0.4 + sgn * run * Math.cos(ang) * 0.5], [w + 1.6, 0.5, run + 0.5], cfg.roof, 'solid', 0, sgn * ang);
    if (rnd() < 0.6) { const dx = (rnd() < 0.5 ? -1 : 1) * w / 4; B.addF(fr, [dx, h + 3.4, -3], [4.2, 4, 3.4], wall, 'wall'); B.addF(fr, [dx, h + 5.7, -3], [4.8, 0.5, 4.0], cfg.roof, 'solid', 0, 0); B.addF(fr, [dx, h + 3.4, -1.2], [2.6, 2.8, 0.15], T); B.addF(fr, [dx, h + 3.4, -1.1], [2.0, 2.2, 0.1], rnd() < o.lit ? cfg.glow : '#2a1618', 'glass'); }
  } else { B.addF(fr, [0, h + 1.4, -d + 0.1], [w, 2.2, 0.5], wall); B.addF(fr, [0, h + 0.7, -d / 2 - 0.3], [w + 0.4, 0.4, d - 0.2], cfg.roof); if (rnd() < 0.5) B.addF(fr, [w * 0.2, h + 2.6, -d / 2], [3, 2.2, 3], '#4a4a52'); }
  B.addF(fr, [w / 3, h + 3, -d / 2], [1.8, 4.4, 1.8], '#7a4a40'); B.addF(fr, [w / 3, h + 5.4, -d / 2], [2.4, 0.6, 2.4], '#2e2220');
  if (rnd() < 0.4) { B.addF(fr, [-w / 3, h + 2.6, -d / 2 - 2], [1.6, 3.4, 1.6], '#7a4a40'); B.addF(fr, [-w / 3, h + 4.5, -d / 2 - 2], [2.2, 0.5, 2.2], '#2e2220'); }
  const floors = Math.floor((h - 2) / 9.5); const shut = rnd() < 0.4, wbox = rnd() < 0.35;
  for (let f = 0; f < floors; f++) for (let c = 0; c < 2; c++) {
    if (kind === 'shop' && f === 0) continue; if (kind === 'porch' && f === 0 && c === 0) continue;
    sash(B, fr, (c ? 1 : -1) * (w / 4), 5.2 + f * 9.5, { lit: rnd() < o.lit, cfg, shutters: shut, box: wbox && f === 0 });
  }
  if (rnd() < 0.4 && kind !== 'shop') { B.addF(fr, [-w / 2 + 2, 4, 0.2], [2.6, 1.8, 1.6], '#9a9aa0'); B.addF(fr, [-w / 2 + 2, 4, 0.9], [2.0, 1.2, 0.1], '#5a5a60'); }   // AC unit
  if (kind === 'porch') {
    const px = w / 8, pw = w * 0.62;
    B.addF(fr, [w / 4, 3.9, -0.1], [3.8, 7.8, 0.6], T); B.addF(fr, [w / 4, 3.6, -0.34], [3.1, 7.1, 0.3], '#2a1512');
    for (const dy of [2.0, 5.2]) B.addF(fr, [w / 4, dy, -0.12], [2.2, 2.2, 0.12], '#3a201a');                          // door panels
    B.addF(fr, [w / 4 + 1.0, 3.4, -0.1], [0.3, 0.3, 0.3], '#c9a24a'); B.addF(fr, [w / 4, 6.2, -0.1], [1.6, 0.8, 0.1], '#e8e0d0');   // knob, number plate
    B.addF(fr, [w / 4 - 2.7, 6.0, 0.3], [0.7, 0.9, 0.7], '#ffe0a0', 'glass');                                           // porch lamp
    B.addF(fr, [px, 0.35, 3.2], [pw, 0.7, 6.4], '#9a7a70');
    for (let i = 0; i < 3; i++) B.addF(fr, [px, 0.17 + i * 0.2, 7.6 - i * 0.7], [pw * 0.5 - i * 1.2, 0.35, 1.2], '#8a6a60');   // steps
    B.addF(fr, [px, 9.4, 3.3], [pw, 0.6, 7], '#4a3030'); B.addF(fr, [px, 10.0, 3.3], [pw * 0.8, 0.5, 6], cfg.roof, 'solid', 0, 0);
    for (const sg of [-1, 0, 1]) B.addF(fr, [px + sg * pw * 0.46, 4.8, 6.4], [0.6, 9, 0.6], T);                          // columns
    B.addF(fr, [px, 8.7, 6.4], [pw, 0.35, 0.4], T);
    if (rnd() < 0.55) { const cx = px + pw * 0.46, cy2 = Math.cos(fr.yaw), sy2 = Math.sin(fr.yaw); const Wp = (lx: number, ly: number, lz: number): V3 => [fr.x + lx * cy2 + lz * sy2, ly, fr.z - lx * sy2 + lz * cy2];
      root(B, [Wp(cx + 1.6, 0, 8.4), Wp(cx + 0.9, 3, 6.9), Wp(cx - 0.5, 6, 6.0), Wp(cx + 0.8, 9, 6.6), Wp(cx + 3.0, 11.5, 5.0), Wp(cx + 6, 12.5, 3)], 1.5 + rnd() * 0.7, 0.35, 36); }
    for (let i = 0; i < 9; i++) B.addF(fr, [px - pw * 0.46 + i * (pw * 0.92 / 8), 1.8, 6.4], [0.25, 2.2, 0.25], T);       // balusters
    B.addF(fr, [px, 2.9, 6.4], [pw * 0.95, 0.3, 0.4], T);
    if (rnd() < 0.5) { B.addF(fr, [px + pw * 0.3, 1.4, 4.4], [2.6, 1.6, 1.4], '#6a4a38'); B.addF(fr, [px + pw * 0.3, 2.6, 4.4], [2.2, 0.8, 1.2], '#d8c8b0'); }   // porch bench
  }
  if (kind === 'shop') {
    B.addF(fr, [0, 3.8, -0.1], [w - 2, 6, 0.4], '#2a1a30'); B.addF(fr, [0, 3.6, 0.12], [w - 3.2, 5, 0.1], cfg.shopGlass, 'glass');
    for (let i = 0; i < 8; i++) B.addF(fr, [-w / 2 + (i + 0.5) * (w / 8), 7.9, 1.9], [w / 8, 0.25, 4], i % 2 ? '#f0e2d6' : '#d4553a', 'solid', 0, 0.45);
    B.addF(fr, [0, 9.4, 0.15], [w * 0.5, 1.8, 0.2], '#2a1a1a'); B.addF(fr, [w / 2 - 3, 3, 0.5], [3, 5.6, 0.5], '#2a1512');
    for (const sx of [-w / 4, w / 4]) { B.addF(fr, [sx, 1.2, 1.4], [3, 2.4, 2.4], '#6a4a30'); plant(B, fr, [sx, 2.8, 1.4], 1.5); }
  }
  B.houses.push({ x: fr.x, z: fr.z, yaw: fr.yaw, kind, w });
  const dp = fr.yaw; const cdx = Math.cos(dp), sdx = Math.sin(dp); const dx0 = w / 4, dz0 = 9.4; B.doors.push([fr.x + dx0 * cdx + dz0 * sdx, fr.z - dx0 * sdx + dz0 * cdx]);
  if (o.fence && kind !== 'shop') {
    const fk = rnd(); if (fk < 0.7) {
      const n = Math.floor(w); for (let i = 0; i < n; i++) { if (i === Math.floor(n * 0.62)) continue; B.addF(fr, [-w / 2 + 0.5 + i * (w / n), 1.3, 9.2], [0.42, 2.6, 0.22], '#e8cfc6'); }
      B.addF(fr, [0, 0.9, 9.0], [w, 0.3, 0.2], '#e8cfc6'); B.addF(fr, [0, 2.0, 9.0], [w, 0.3, 0.2], '#e8cfc6');
      for (const px2 of [-w / 2, w / 2, w * 0.1, w * 0.17]) B.addF(fr, [px2, 1.6, 9.1], [0.6, 3.2, 0.6], '#d8bcb2');
    } else { for (let i = 0; i < Math.floor(w / 2.2); i++) plant(B, fr, [-w / 2 + 1.2 + i * 2.2, 1.4, 9.2], 2.2 + rnd(), '#2c4428'); }
    plant(B, fr, [-w / 2 + 1.5, 0.9, 6.5], 1.8); if (rnd() < 0.5) plant(B, fr, [w / 2 - 1.8, 0.9, 7.2], 2.2);
    B.addF(fr, [w / 2 + 0.6, 2.0, 10.2], [0.5, 4, 0.5], '#3a2a2a'); B.addF(fr, [w / 2 + 0.6, 4.3, 10.2], [1.4, 1.1, 2.2], '#3a5a8a');   // mailbox
  }
}
function lamp(B: Builder, fr: Fr, side: number, cfg: TownCfg) {
  B.addF(fr, [0, 7.5, 0], [0.5, 15, 0.5], '#1d1718'); B.addF(fr, [-side * 2, 15, 0], [4, 0.3, 0.3], '#1d1718');
  B.addF(fr, [-side * 3.8, 14.8, 0], [3.4, 0.35, 1.5], cfg.lampsOn ? '#ffe0b0' : '#9a8a86', 'glass');
}

function cylG(B: Builder, x: number, y: number, z: number, r: number, h: number, c: string, rotZ = 0, rotX = 0, k: Kind = 'solid', seg = 12) { const g = new THREE.CylinderGeometry(r, r, h, seg); g.rotateZ(rotZ); g.rotateX(rotX); g.translate(x, y, z); B.extra.push({ geo: g, c, k }); }
const CARC = ['#8a2a2a', '#2a4a7a', '#c8b060', '#4a4a50', '#d8d0c8', '#2a6a52', '#7a4a8a'];
function car(B: Builder, fr: Fr, p: V3, yawOff: number, c: string, wreck = false) {
  const cy = Math.cos(fr.yaw + yawOff), sy = Math.sin(fr.yaw + yawOff); const T = (lx: number, lz: number): [number, number] => [p[0] + lx * cy + lz * sy, p[2] - lx * sy + lz * cy];
  const add = (lx: number, ly: number, lz: number, sx: number, sy2: number, sz: number, col: string, k: Kind = 'solid') => { const q = T(lx, lz); B.add([q[0], ly, q[1]], [sx, sy2, sz], col, k, fr.yaw + yawOff); };
  add(0, 1.6, 0, 4.2, 1.7, 9.4, c); add(0, 3.1, -0.4, 3.6, 1.5, 5, c); add(0, 3.15, -0.4, 3.7, 1.0, 4.6, '#1a2028', 'glass');
  add(0, 2.2, 4.75, 3.8, 0.7, 0.4, '#2a2a2e'); add(-1.4, 2.0, 4.8, 0.8, 0.5, 0.2, '#fff0c0', 'glass'); add(1.4, 2.0, 4.8, 0.8, 0.5, 0.2, '#fff0c0', 'glass');
  add(-1.4, 2.0, -4.8, 0.8, 0.5, 0.2, '#c02020', 'glass'); add(1.4, 2.0, -4.8, 0.8, 0.5, 0.2, '#c02020', 'glass');
  for (const [wx, wz] of [[-2.1, 3], [2.1, 3], [-2.1, -3], [2.1, -3]]) { const q = T(wx, wz); cylG(B, q[0], 0.95, q[1], 0.95, 0.7, '#101012', Math.PI / 2, 0, 'solid', 12); }
  if (wreck) add(1.0, 2.7, 2.2, 1.6, 0.2, 2.4, '#1a1a1a');
}
function siren(B: Builder, fr: Fr, p: V3) { B.addF(fr, [p[0], 9, p[2]], [0.5, 18, 0.5], '#2a2220'); B.addF(fr, [p[0], 18.4, p[2]], [3.6, 0.7, 1.6], '#b82a20', 'solid', 0, 0, 8); B.addF(fr, [p[0] + 1.4, 18.6, p[2]], [1.6, 1.4, 1.2], '#d8402a'); B.addF(fr, [p[0], 19.2, p[2]], [0.7, 0.7, 0.7], '#ff3a2a', 'glass'); }
function pole(B: Builder, fr: Fr, p: V3) { B.addF(fr, [p[0], 11, p[2]], [0.9, 22, 0.9], '#4a3426'); B.addF(fr, [p[0], 20, p[2]], [7, 0.5, 0.5], '#4a3426'); B.addF(fr, [p[0], 17.5, p[2]], [5, 0.4, 0.4], '#4a3426'); for (const sx of [-3, 0, 3]) B.addF(fr, [p[0] + sx, 20.5, p[2]], [0.5, 0.5, 0.5], '#8a8a90'); }
function signpost(B: Builder, fr: Fr, p: V3, kind: number, rnd: () => number) {
  B.addF(fr, [p[0], 4.5, p[2]], [0.3, 9, 0.3], '#3a3032');
  if (kind === 0) { B.addF(fr, [p[0], 9.6, p[2] + 0.2], [3.2, 3.2, 0.25], '#b82a22', 'solid', 0.785); B.addF(fr, [p[0], 9.6, p[2] + 0.35], [2.2, 0.5, 0.1], '#f2f2ea'); }   // stop sign
  else { B.addF(fr, [p[0], 9.4, p[2] + 0.2], [4.8, 1.1, 0.25], '#245a3a'); B.addF(fr, [p[0], 9.4, p[2] + 0.35], [4.0, 0.5, 0.1], '#e8ede0'); B.addF(fr, [p[0], 7.9, p[2] + 0.2], [3.4, 0.9, 0.25], '#245a3a'); }
}
function bench(B: Builder, fr: Fr, p: V3) { B.addF(fr, [p[0], 1.6, p[2]], [5, 0.4, 1.8], '#6a4a32'); B.addF(fr, [p[0] + 0.0, 2.9, p[2] - 0.8], [5, 1.6, 0.35], '#6a4a32'); for (const sx of [-2.2, 2.2]) B.addF(fr, [p[0] + sx, 0.8, p[2]], [0.4, 1.6, 1.6], '#2a2a2e'); }
function trash(B: Builder, fr: Fr, p: V3, rnd: () => number) { B.addF(fr, [p[0], 1.6, p[2]], [2.1, 3.2, 2.1], rnd() < 0.5 ? '#4a5a52' : '#3a4a5a'); B.addF(fr, [p[0], 3.3, p[2]], [2.4, 0.4, 2.4], '#2a3a34'); if (rnd() < 0.5) B.addF(fr, [p[0] + 1.6, 0.4, p[2] + 0.8], [1.2, 0.2, 1.0], '#d8d0b8', 'solid', rnd() * 3); }
function bush(B: Builder, fr: Fr, p: V3, s: number) { const g = new THREE.SphereGeometry(s, 9, 7); g.scale(1, 0.8, 1); const cy = Math.cos(fr.yaw), sy = Math.sin(fr.yaw); g.translate(fr.x + p[0] * cy + p[2] * sy, s * 0.8, fr.z - p[0] * sy + p[2] * cy); B.extra.push({ geo: g, c: '#2c4a2a', k: 'solid' }); }
function debris(B: Builder, fr: Fr, rnd: () => number, z: number) {
  const x = (rnd() - 0.5) * 16; const k = Math.floor(rnd() * 5);
  if (k === 0) B.addF(fr, [x, 0.3, z], [1.6, 0.6, 1.6], '#7a5a3a', 'solid', rnd() * 3);           // crate
  else if (k === 1) B.addF(fr, [x, 0.12, z], [2.2, 0.06, 1.6], '#e0d8c0', 'solid', rnd() * 3);    // paper
  else if (k === 2) { B.addF(fr, [x, 0.8, z], [0.9, 1.6, 0.9], '#e07a20'); B.addF(fr, [x, 0.2, z], [1.6, 0.3, 1.6], '#e07a20'); }   // cone
  else if (k === 3) cylG(B, fr.x + x, 0.7, fr.z + z, 0.8, 1.5, '#4a4a58', 0, 0, 'solid', 10);   // barrel
  else B.addF(fr, [x, 0.4, z], [2.6, 0.5, 1.4], '#3a3a3e', 'solid', rnd() * 3);                   // tyre/box
}
function tubeGeo(pts: V3[], r0: number, r1: number, seg = 40, radial = 8) {
  const curve = new THREE.CatmullRomCurve3(pts.map((p) => new THREE.Vector3(...p))); const g = new THREE.TubeGeometry(curve, seg, 1, radial, false);
  const pos = g.attributes.position, cnt = radial + 1;
  for (let i = 0; i <= seg; i++) { const u = i / seg, c = curve.getPointAt(Math.min(1, u)), r = r0 + (r1 - r0) * u + Math.sin(u * 19) * (r0 * 0.12);
    for (let j = 0; j < cnt; j++) { const id = i * cnt + j; pos.setXYZ(id, c.x + (pos.getX(id) - c.x) * r, c.y + (pos.getY(id) - c.y) * r, c.z + (pos.getZ(id) - c.z) * r); } }
  g.computeVertexNormals(); return g;
}
function root(B: Builder, pts: V3[], r0: number, r1: number, seg = 44) { if (NO_ROOTS_TOWN) return; B.extra.push({ geo: tubeGeo(pts, r0, r1, seg), c: '#0a0507', k: 'solid' }); }
/** street dressing + roots along one arm (local frame: z runs along the arm, houses at |x| ~ 25) */
function dress(B: Builder, W: (lx: number, lz: number) => [number, number], yaw: number, len: number, start: number, cfg: TownCfg, rnd: () => number, kinds: { cars: number; roots: number; siren: boolean; poles: boolean }) {
  const F = (lx: number, lz: number): Fr => { const p = W(lx, lz); return { x: p[0], z: p[1], yaw }; };
  let i = 0;
  for (let z = start - 6; z > -len + 12; z -= 11, i++) {
    for (const s of [-1, 1]) {
      const r = rnd();
      if (r < kinds.cars) { const q = W(s * 6.4, z); car(B, { x: q[0], z: q[1], yaw }, [q[0], 0, q[1]], rnd() < 0.5 ? 0 : Math.PI, CARC[Math.floor(rnd() * CARC.length)], rnd() < 0.15); }
      else if (r < kinds.cars + 0.16) bench(B, F(s * 14.2, z), [0, 0, 0]);
      else if (r < kinds.cars + 0.3) trash(B, F(s * 10.6, z), [0, 0, 0], rnd);
      else if (r < kinds.cars + 0.4) signpost(B, F(s * 9.8, z), [0, 0, 0], Math.floor(rnd() * 2), rnd);
      else if (cfg.palms && r < kinds.cars + 0.52 && rnd() < cfg.palms) { const q = W(s * 16.8, z); palm(B, q[0], q[1], 17 + rnd() * 9, rnd); }
      else if (r < kinds.cars + 0.52) bush(B, F(s * 16.4, z), [0, 0, 0], 1.6 + rnd() * 1.2);
      if (rnd() < 0.5) debris(B, F(0, z - 4), rnd, 0);
    }
  }
  if (cfg.palms) for (let z = start - 14; z > -len + 16; z -= 22) for (const sd of [-1, 1]) { if (rnd() < cfg.palms) { const q = W(sd * 16.6, z); palm(B, q[0], q[1], 17 + rnd() * 9, rnd); } }
  if (kinds.siren) for (let z = start - 30; z > -len + 20; z -= 80) { siren(B, F(-10.4, z), [0, 0, 0]); }
  if (kinds.poles) for (let z = start - 14; z > -len + 20; z -= 56) pole(B, F(17.6, z), [0, 0, 0]);
  // roots: thick ones climbing the facades, thin cables arching over the road, low ones creeping on the pavement
  const nR = kinds.roots;
  for (let k = 0; k < nR; k++) {
    const z0 = start - 14 - k * (len - 30) / Math.max(1, nR), s = k % 2 ? 1 : -1; const r0 = 2.4 + rnd() * 1.4;
    const P: V3[] = []; for (let j = 0; j <= 5; j++) { const q = W(s * (23.2 - j * 0.1 + Math.sin(j * 1.7) * 1.2), z0 + Math.sin(j * 1.3 + k) * 3 - j * 1.0); P.push([q[0], j * 4.6 + Math.sin(j) * 0.6, q[1]]); }
    root(B, P, r0, 0.5);
    if (rnd() < 0.9) { const q1 = W(s * 22.8, z0 - 4), q2 = W(s * 22.4, z0 - 7), q3 = W(s * 22.6, z0 - 10); root(B, [[q1[0], 0, q1[1]], [q2[0], 7, q2[1]], [q3[0], 14, q3[1]], [q3[0], 17, q3[1] - 2]] as V3[], r0 * 0.6, 0.25, 24); }
  }
  for (let z = start - 26; z > -len + 24; z -= 38) {
    const a = W(-23.6, z), b = W(23.6, z + (rnd() - 0.5) * 6), m = W(0, z + 2); const y0 = 10 + rnd() * 6;
    root(B, [[a[0], y0, a[1]], [(a[0] + m[0]) / 2, y0 + 4 + rnd() * 3, (a[1] + m[1]) / 2], [m[0], y0 + 9 + rnd() * 5, m[1]], [(b[0] + m[0]) / 2, y0 + 3 + rnd() * 3, (b[1] + m[1]) / 2], [b[0], y0 - 1, b[1]]] as V3[], 0.4 + rnd() * 0.5, 0.35, 36);
  }
  for (let z = start - 10; z > -len + 18; z -= 52) { const s = rnd() < 0.5 ? -1 : 1; const P: V3[] = []; for (let j = 0; j <= 6; j++) { const q = W(s * (10.8 + Math.sin(j) * 0.8), z - j * 5); P.push([q[0], 0.5 + Math.sin(j * 1.2) * 0.4, q[1]]); } root(B, P, 0.9, 0.5, 30); }
}
/** One street arm: local z runs along the arm (front at +z). */
function arm(B: Builder, pos: [number, number], yaw: number, len: number, cfg: TownCfg, rnd: () => number, o: { start?: number; spread?: number; shopRate?: number; roots?: number }) {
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
  let i = 0; for (let z = 4; z > -len + 10; z -= 28, i++) { for (const s of [-1, 1]) { const p = W(s * 8.4, z - (s < 0 ? 0 : 12)); lamp(B, { x: p[0], z: p[1], yaw }, s, cfg); } }
  dress(B, W, yaw, len, start, cfg, rnd, { cars: cfg.shops > 0.2 ? 0.2 : 0.12, roots: o.roots ?? 7, siren: true, poles: cfg.weather !== 'snow' });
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
  const leaf = cfg.walls.length ? (cfg.yard === '#2a4a2a' ? '#2c5a34' : '#3a6a3a') : '#3a6a3a';
  const tree = (x: number, z: number) => { if (blocked(x, z)) return; if (cfg.palms && r() < cfg.palms) { palm(B, x, z, 17 + r() * 11, r); return; } const h = 22 + r() * 16, w = 0.9 + r() * 0.8; cyl(B, x, 0, z, w * 1.25, w * 0.8, h, cfg.trunk ?? '#5a3a28', 9); cyl(B, x, h * 0.7, z, 7 + r() * 3, 2, h * 0.5, leaf, 8); cyl(B, x, h * 0.5, z, 9 + r() * 3, 5, h * 0.3, leaf, 8); };
  for (let i = 0; i < 150; i++) { const a = r() * Math.PI * 2, rad = 14 + Math.pow(r(), 0.7) * 110; tree(W[0] + Math.cos(a) * rad, W[2] - 20 + Math.sin(a) * rad); }
  if (cfg.landmark === 'radioTower') for (let i = 0; i < 110; i++) { const a = r() * Math.PI * 2, rad = 26 + Math.pow(r(), 0.6) * 90; tree(L[0] + Math.cos(a) * rad, L[2] - 60 + Math.sin(a) * rad); }
  if (cfg.treeRing) for (let i = 0; i < 140; i++) { const a = (i / 140) * Math.PI * 2, rad = 330 + r() * 90; tree(Math.cos(a) * rad, -100 + Math.sin(a) * rad); }
}

function waters(B: Builder, cfg: TownCfg) {
  if (!cfg.water) return; const r = rngOf(cfg.id + 'water');
  if (cfg.water === 'bay') {
    if (cfg.layout === 'ring') {
      B.add([-300, 0.3, -120], [440, 0.5, 700], '#2a9ad8'); B.add([-300, 0.6, -120], [440, 0.1, 700], '#58c8f0', 'glass'); B.add([-73, 0.9, -60], [8, 1.2, 300], '#b89a78');
    } else {
      const zo = cfg.drained ? 230 : 0; if (cfg.drained) { B.add([0, 0.2, -352], [1100, 0.3, 360], '#b8a47c'); for (let i = 0; i < 40; i++) B.add([-200 + r() * 400, 0.45, -250 - r() * 150], [6 + r() * 12, 0.1, 3 + r() * 6], '#8a7a58'); }
      B.add([0, 0.3, -430 - zo], [1100, 0.5, 380], '#2a9ad8'); B.add([0, 0.62, -430 - zo], [1100, 0.1, 380], '#58c8f0', 'glass');
      B.add([0, 0.2, -214], [1100, 0.3, 100], '#f0dca8'); for (let i = 0; i < 14; i++) { const x = -160 + i * 25 + r() * 8, z = -222 - r() * 14; B.add([x, 3, z], [0.3, 6, 0.3], '#f4f0e0'); B.add([x, 6.2, z], [6, 0.6, 6], ['#ff6a8a', '#18b8c8', '#ffd23a', '#ff8a2a'][i % 4]); B.add([x + 2.4, 0.5, z + 3], [2.4, 0.5, 5], '#f4f0e0'); }
      B.add([0, 0.9, -222], [60, 1.2, 8], '#b89a78'); B.add([0, 1.0, -262], [9, 0.7, 70], '#a8845e');
      for (let k = 0; k < 8; k++) B.add([k % 2 ? 5 : -5, -0.5, -232 - k * 8], [0.8, 4, 0.8], '#6a4a32');
      for (let i = 0; i < 9; i++) { const x = -150 + i * 38 + r() * 10, z = -270 - r() * 90; B.add([x, 1.2, z], [5, 1.6, 12], ['#f4f4f0', '#ffe8c8', '#c8e8ff'][i % 3]); B.add([x, 3.2, z - 1], [3.4, 2.4, 5], '#e8e8e4'); B.add([x, 6.5, z + 1], [0.4, 8, 0.4], '#8a8a90'); }
    }
  } else {
    for (let i = 0; i < 26; i++) { const sx = r() < 0.5 ? -1 : 1; const x = sx * (42 + r() * 120), z = 40 - r() * 330; if (cfg.layout === 'culdesac' && Math.hypot(x, z + 190) < 70) continue; disc(B, x, z, 10 + r() * 22, '#2c5a42', 0.3, 0.4); if (r() < 0.6) disc(B, x + 2, z + 1, 6 + r() * 8, '#7ab85a', 0.62, 0.1); }
  }
}
export function buildTown(cfg: TownCfg) {
  const B = new Builder(); const rnd = rngOf(cfg.id); forest(B, cfg); waters(B, cfg);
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
    for (let k = 0; k < 3; k++) {                                                    // every street ends in a plaza with a fountain, gazebo and a ring of houses
      const a0 = Math.PI + (k * 2 * Math.PI) / 3, ex = Math.sin(a0) * 304, ez = Math.cos(a0) * 304;
      disc(B, ex, ez, 40, cfg.pave, 0.3, 0.6); disc(B, ex, ez, 9, '#7a6a5e', 0.9, 1.1); disc(B, ex, ez, 7.4, '#58b8e0', 1.2, 0.2); B.add([ex, 4, ez], [1.2, 8, 1.2], '#e8e0d0'); B.add([ex, 8.4, ez], [4, 1, 4], '#58b8e0', 'glass');
      for (const [gx, gz] of [[-14, -14], [14, -14], [-14, 14], [14, 14]]) B.add([ex + gx, 5, ez + gz], [0.9, 10, 0.9], cfg.trim); B.add([ex, 10.6, ez], [32, 0.8, 32], cfg.roof); B.add([ex, 11.8, ez], [22, 1.6, 22], cfg.roof);
      for (let i = 0; i < 14; i++) { const ang = (i / 14) * Math.PI * 2; let d = Math.abs(((ang - (a0 + Math.PI) + Math.PI * 3) % (Math.PI * 2)) - Math.PI); if (d < 0.32) continue; house(B, { x: ex + Math.sin(ang) * 58, z: ez + Math.cos(ang) * 58, yaw: ang + Math.PI }, { w: 16, h: 17 + (i % 3) * 4, d: 24, kind: i % 2 ? 'porch' : 'flat', wall: cfg.walls[(i + k) % cfg.walls.length], cfg, rnd, lit: 0.5, fence: true }); }
      if (cfg.palms) for (let i = 0; i < 8; i++) { const ang = (i / 8) * Math.PI * 2 + 0.2; palm(B, ex + Math.sin(ang) * 26, ez + Math.cos(ang) * 26, 18 + (i % 3) * 3, rnd); }
    }
    for (let k = 0; k < 3; k++) { const mid = Math.PI + (k * 2 * Math.PI) / 3 + Math.PI / 3; for (const rad of [78, 112, 150, 190, 232, 276]) for (let j = -1; j <= 1; j++) { const a = mid + j * (0.34 - rad * 0.0008); const x = Math.sin(a) * rad, z = Math.cos(a) * rad; house(B, { x, z, yaw: a + Math.PI }, { w: 16, h: 17 + ((k + j + rad) % 3) * 4, d: 24, kind: (j + k) % 2 ? 'porch' : 'flat', wall: cfg.walls[(k + j + 5) % cfg.walls.length], cfg, rnd, lit: 0.4, fence: true }); } }
  } else {
    arm(B, [0, 20], 0, 180, cfg, rnd, o);
    for (let k = 0; k < 9; k++) { const a = (k / 9) * Math.PI * 2; const p: [number, number] = [Math.sin(a) * 52, -190 + Math.cos(a) * 52]; house(B, { x: p[0], z: p[1], yaw: a + Math.PI }, { w: 16, h: 19, d: 26, kind: k % 2 ? 'porch' : 'flat', wall: cfg.walls[k % cfg.walls.length], cfg, rnd, lit: 0.4, fence: true }); }
    disc(B, 0, -190, 36, cfg.asphalt, 0.12, 0.3); disc(B, 0, -190, 12, cfg.water === 'swamp' ? '#2c6a58' : cfg.yard, 0.35, 0.8); if (cfg.water === 'swamp') { for (let i = 0; i < 7; i++) { const a = i * 0.9; disc(B, Math.sin(a) * 6.5, -190 + Math.cos(a) * 6.5, 1.6 + (i % 3) * 0.5, '#7ab85a', 0.8, 0.1); } B.add([0, 3, -190], [1.6, 6, 1.6], cfg.trunk ?? '#5a3a28'); }
    landmark(B, cfg, [60, 0, -330]);
  }
  return B.build();
}
export const toWorld = (cfg: TownCfg, set: string, v: V3): V3 => { const a = set === 'tower' ? cfg.anchors.landmark : set === 'woods' ? cfg.anchors.woods : cfg.anchors.street; return [a[0] + v[0], v[1], a[2] + v[2]]; };
