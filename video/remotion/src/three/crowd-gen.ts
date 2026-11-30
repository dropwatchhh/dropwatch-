// Pure crowd logic: deterministic residents + behaviour state machine (no React / no three).
import { rngOf } from './town-core';
export type NpcKind = 'walk' | 'talk' | 'stand' | 'kid' | 'sit' | 'late';
export type Npc = {
  id: number; kind: NpcKind; x: number; z: number; to: [number, number]; speed: number; phase: number; scale: number;
  skin: string; hair: string; style: 0 | 1 | 2; shirt: string; pants: string; boots: string; hat: string | null; pack: boolean;
  partner: number; door: [number, number]; reactDelay: number; face: 'neutral' | 'worry';
};
export type CrowdCfg = { n: number; seed: string; event?: number; area: { xs: [number, number]; zs: [number, number] }; theme?: 'beach' | 'neon' | 'bayou' | 'harbor'; panic?: boolean; mix?: Partial<Record<NpcKind, number>> };
const SKIN = ['#f1c9a5', '#e6ac88', '#d29a72', '#b9825c', '#9a6a48', '#7a4e34', '#f4d8bc'];
const HAIR = ['#14100e', '#2a1c14', '#4a2a1c', '#6a3a1c', '#a8782a', '#c8a050', '#8a2a1a', '#3a3a44'];
const SHIRT = ['#c0392b', '#2f6a8a', '#d8a82a', '#4a8a5a', '#8a4aa0', '#d8d0c0', '#e07a30', '#2a2a30', '#5a7ab8', '#a83a6a', '#6a8a30', '#e8e8e8'];
const PANTS = ['#2a3446', '#3a3a3e', '#4a3a2a', '#2a4a4a', '#5a5a64', '#1e1e24', '#4a2a2a'];
const TH: Record<string, { shirt: string[]; pants: string[]; hat: number }> = {
  beach: { shirt: ['#ff6a8a', '#18b8c8', '#ffd23a', '#7ae05a', '#ff8a2a', '#f4f0e0', '#c05af0'], pants: ['#f4f0e0', '#2a9ab8', '#e8dcc0', '#ff9a6a'], hat: 0.5 },
  neon: { shirt: ['#ff2ad0', '#18e8ff', '#7a5aff', '#2a2a30', '#ffe83a', '#ff5a2a', '#101018'], pants: ['#1e1e30', '#2a2a46', '#101018', '#4a2a5a'], hat: 0.3 },
  bayou: { shirt: ['#e8d878', '#6a7a3a', '#a8782a', '#d8d0c0', '#4a6a5a', '#8a3a2a'], pants: ['#4a4a30', '#3a3a2e', '#5a4a30', '#2a3a3a'], hat: 0.55 },
  harbor: { shirt: ['#e8884a', '#3a6a8a', '#f4f0e0', '#d84a3a', '#2f4a6a', '#e8c34a'], pants: ['#e8dcc0', '#2a3446', '#5a5a64', '#c8b898'], hat: 0.4 },
};
export function makeCrowd(cfg: CrowdCfg, doors: [number, number][]): Npc[] {
  const r = rngOf('crowd' + cfg.seed); const out: Npc[] = []; const mix = { walk: 0.34, talk: 0.28, stand: 0.14, kid: 0.14, sit: 0.04, late: 0.06, ...(cfg.mix ?? {}) } as Record<NpcKind, number>;
  const pick = <T,>(a: T[]) => a[Math.floor(r() * a.length)]; const th = cfg.theme ? TH[cfg.theme] : null;
  const kinds: NpcKind[] = []; for (const k of Object.keys(mix) as NpcKind[]) for (let i = 0; i < Math.round(mix[k] * cfg.n); i++) kinds.push(k); while (kinds.length < cfg.n) kinds.push('walk'); kinds.length = cfg.n;
  const [x0, x1] = cfg.area.xs, [z0, z1] = cfg.area.zs;
  for (let i = 0; i < cfg.n; i++) {
    const kind = kinds[i]; const side = r() < 0.5 ? -1 : 1; const x = side * (11 + r() * 5) * (r() < 0.12 ? 0.3 : 1); const z = z0 + r() * (z1 - z0);
    const style = Math.floor(r() * 3) as 0 | 1 | 2; const sc = kind === 'kid' ? 0.62 + r() * 0.15 : 0.92 + r() * 0.16;
    // nearest door for hiding
    let best: [number, number] = doors[0] ?? [x, z], bd = 1e9; for (const d of doors) { const dd = Math.hypot(d[0] - (cfg.area.xs[0] * 0 + x), d[1] - z); if (dd < bd) { bd = dd; best = d; } }
    const len = 14 + r() * 40; const dir = r() < 0.5 ? -1 : 1;
    out.push({ id: i, kind, x, z, to: [x + (kind === 'walk' || kind === 'kid' || kind === 'late' ? 0 : 0), z + dir * len], speed: kind === 'kid' ? 5 + r() * 3 : kind === 'late' ? 7 : 2.4 + r() * 1.6, phase: r() * 20, scale: sc,
      skin: pick(SKIN), hair: pick(HAIR), style, shirt: pick(th ? th.shirt : SHIRT), pants: pick(th ? th.pants : PANTS), boots: pick(['#3a2a22', '#1e1a1a', '#5a3a28', '#e8e0d0']), hat: r() < (th ? th.hat : 0.22) ? pick(th ? th.shirt : SHIRT) : null, pack: r() < 0.28,
      partner: -1, door: best, reactDelay: r() * 1.0, face: 'neutral' });
  }
  // pair up talkers
  const talkers = out.filter((n) => n.kind === 'talk'); for (let i = 0; i + 1 < talkers.length; i += 2) { const a = talkers[i], b = talkers[i + 1]; b.x = a.x + (a.x < 0 ? 2.4 : -2.4) * 0 + 2.6; b.z = a.z; b.partner = a.id; a.partner = b.id; }
  return out;
}
export type Pose = { x: number; z: number; rot: number; anim: 'idle' | 'walk' | 'run' | 'cower' | 'talk' | 'wave'; visible: boolean; expr: 'neutral' | 'fear' | 'talk' };
const norm = (v: number, m: number) => { const t = v % (2 * m); return t < m ? t : 2 * m - t; };
export function poseOf(n: Npc, t: number, cfg: CrowdCfg, all: Npc[]): Pose {
  const ev = cfg.event ?? 1e9; const dt = t - ev - n.reactDelay;
  if (cfg.panic && dt >= 0) {
    const react = 0.9;                                   // frozen, hands up, scared
    if (dt < react) return { x: n.x, z: n.z, rot: Math.atan2(0, 1) + Math.PI, anim: 'cower', visible: true, expr: 'fear' };
    const sx = n.x, sz = n.z, dx = n.door[0] - sx, dz = n.door[1] - sz, dist = Math.hypot(dx, dz) || 1; const sp = n.kind === 'kid' ? 8.5 : 10.5; const trav = (dt - react) * sp;
    if (trav >= dist) return { x: n.door[0], z: n.door[1], rot: Math.atan2(dx, dz), anim: 'run', visible: false, expr: 'fear' };   // inside = hidden
    return { x: sx + (dx / dist) * trav, z: sz + (dz / dist) * trav, rot: Math.atan2(dx, dz), anim: 'run', visible: true, expr: 'fear' };
  }
  if (n.kind === 'walk' || n.kind === 'kid' || n.kind === 'late') {
    const dz = n.to[1] - n.z, len = Math.abs(dz) || 1; const m = norm((t + n.phase) * n.speed, len); const dir = Math.sign(dz) || 1;
    const fwd = Math.floor(((t + n.phase) * n.speed) / len) % 2 === 0; const z = n.z + (fwd ? m : len - m) * 0 + (fwd ? dir * m : dir * (len - m));
    return { x: n.x, z, rot: fwd ? (dir > 0 ? Math.PI : 0) : dir > 0 ? 0 : Math.PI, anim: n.kind === 'kid' ? 'run' : 'walk', visible: true, expr: 'neutral' };
  }
  if (n.kind === 'talk') { const p = all[n.partner]; const rot = p ? Math.atan2(p.x - n.x, p.z - n.z) : 0; return { x: n.x, z: n.z, rot, anim: Math.sin(t * 2 + n.phase) > 0.2 ? 'wave' : 'talk', visible: true, expr: Math.floor((t * 6 + n.phase) % 3) === 0 ? 'talk' : 'neutral' }; }
  return { x: n.x, z: n.z, rot: n.x < 0 ? Math.PI / 2 : -Math.PI / 2, anim: 'idle', visible: true, expr: 'neutral' };
}
