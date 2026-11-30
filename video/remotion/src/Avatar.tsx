import React from 'react';
import { AbsoluteFill } from 'remotion';
import { StreetScene } from './Stills';

// ============ Our own classic blocky avatar (R6-style proportions), tiny orthographic 3D renderer ============
type V3 = [number, number, number];
export type Expr = 'neutral' | 'fear' | 'talkA' | 'talkB' | 'creepy';
type Decal = { face: 'front' | 'back' | 'left' | 'right' | 'top'; draw: React.ReactNode };
type Part = { id: string; c: V3; s: V3; color: V3; bevel?: number; pivot?: V3; rx?: number; rz?: number; decals?: Decal[]; shine?: number };

const FACES: Record<string, { n: V3; v: number[][] }> = {
  front: { n: [0, 0, 1], v: [[-1, 1, 1], [1, 1, 1], [1, -1, 1], [-1, -1, 1]] },
  back: { n: [0, 0, -1], v: [[1, 1, -1], [-1, 1, -1], [-1, -1, -1], [1, -1, -1]] },
  right: { n: [1, 0, 0], v: [[1, 1, 1], [1, 1, -1], [1, -1, -1], [1, -1, 1]] },
  left: { n: [-1, 0, 0], v: [[-1, 1, -1], [-1, 1, 1], [-1, -1, 1], [-1, -1, -1]] },
  top: { n: [0, 1, 0], v: [[-1, 1, -1], [1, 1, -1], [1, 1, 1], [-1, 1, 1]] },
  bottom: { n: [0, -1, 0], v: [[-1, -1, 1], [1, -1, 1], [1, -1, -1], [-1, -1, -1]] },
};
const rotY = (p: V3, a: number): V3 => [p[0] * Math.cos(a) + p[2] * Math.sin(a), p[1], -p[0] * Math.sin(a) + p[2] * Math.cos(a)];
const rotX = (p: V3, a: number): V3 => [p[0], p[1] * Math.cos(a) - p[2] * Math.sin(a), p[1] * Math.sin(a) + p[2] * Math.cos(a)];
const rotZ = (p: V3, a: number): V3 => [p[0] * Math.cos(a) - p[1] * Math.sin(a), p[0] * Math.sin(a) + p[1] * Math.cos(a), p[2]];
const dot = (a: V3, b: V3) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const norm = (a: V3): V3 => { const l = Math.hypot(...a); return [a[0] / l, a[1] / l, a[2] / l]; };

const SKIN: V3 = [230, 172, 136], HAIR: V3 = [44, 38, 36], JACKET: V3 = [74, 82, 48], HOODIE: V3 = [138, 138, 132], PANTS: V3 = [48, 46, 50], BOOT: V3 = [92, 58, 40];

// ---- face decals (drawn in a 0..100 box on the front of the head) ----
const brow = (x1: number, y1: number, x2: number, y2: number) => <line x1={x1} y1={y1} x2={x2} y2={y2} stroke="#16100e" strokeWidth={5.5} strokeLinecap="round" />;
const eye = (cx: number, cy: number, rx = 8, ry = 11.5) => (<g><ellipse cx={cx} cy={cy} rx={rx} ry={ry} fill="#0d0a0a" /><circle cx={cx + rx * 0.3} cy={cy - ry * 0.35} r={rx * 0.32} fill="#fff" /></g>);
export const Face: React.FC<{ e: Expr }> = ({ e }) => {
  if (e === 'fear') return (
    <g>
      {brow(14, 38, 38, 29)}{brow(86, 38, 62, 29)}
      {[27, 73].map((x) => <g key={x}><circle cx={x} cy={48} r={13} fill="#fff" stroke="#0d0a0a" strokeWidth={2.6} /><circle cx={x + (x < 50 ? 1.5 : -1.5)} cy={49} r={5.2} fill="#0d0a0a" /><circle cx={x + (x < 50 ? 3 : 0)} cy={46.5} r={1.8} fill="#fff" /></g>)}
      <ellipse cx={50} cy={79} rx={8} ry={11} fill="#4a0d0f" stroke="#16100e" strokeWidth={2.4} /><ellipse cx={50} cy={84} rx={5} ry={4.5} fill="#a8484a" />
    </g>);
  if (e === 'creepy') return (
    <g>
      {brow(14, 32, 38, 39)}{brow(86, 32, 62, 39)}
      {[27, 73].map((x) => <g key={x}><clipPath id={`c${x}`}><rect x={x - 12} y={43} width={24} height={22} /></clipPath><ellipse cx={x} cy={52} rx={9.5} ry={13} fill="#0d0a0a" clipPath={`url(#c${x})`} /><circle cx={x + 2.5} cy={50} r={2.2} fill="#fff" /></g>)}
      <path d="M12,66 Q50,104 88,66 Q50,84 12,66Z" fill="#f4efe6" stroke="#16100e" strokeWidth={2.8} strokeLinejoin="round" />
      {[24, 34, 44, 56, 66, 76].map((x) => <line key={x} x1={x} y1={73 + (x < 50 ? (x - 24) * 0.25 : (76 - x) * 0.25) } x2={x} y2={80 + Math.sin(((x - 12) / 76) * Math.PI) * 6} stroke="#16100e" strokeWidth={1.4} />)}
    </g>);
  const mouth = e === 'talkA' ? <g><ellipse cx={50} cy={78} rx={11} ry={9} fill="#4a0d0f" stroke="#16100e" strokeWidth={2.4} /><ellipse cx={50} cy={83} rx={7} ry={4} fill="#a8484a" /></g>
    : e === 'talkB' ? <g><ellipse cx={50} cy={77} rx={9} ry={4.2} fill="#4a0d0f" stroke="#16100e" strokeWidth={2.4} /></g>
    : <path d="M40,77 Q50,73 60,77" stroke="#16100e" strokeWidth={3.2} fill="none" strokeLinecap="round" />;
  return <g>{brow(15, 36, 37, 34)}{brow(85, 36, 63, 34)}{eye(27, 50)}{eye(73, 50)}{mouth}</g>;
};

const parts = (e: Expr, pose: { armL?: number; armR?: number }): Part[] => {
  const aL = pose.armL ?? 0.06, aR = pose.armR ?? -0.06;
  return [
    { id: 'legL', c: [-0.5, 1, 0], s: [1, 2, 1], color: PANTS, bevel: 6, decals: [{ face: 'front', draw: <g><rect x={14} y={30} width={72} height={24} rx={3} fill="#3a383d" /><rect x={14} y={30} width={72} height={5} fill="#2a282c" /></g> }] },
    { id: 'legR', c: [0.5, 1, 0], s: [1, 2, 1], color: PANTS, bevel: 6, decals: [{ face: 'front', draw: <g><rect x={14} y={30} width={72} height={24} rx={3} fill="#3a383d" /><rect x={14} y={30} width={72} height={5} fill="#2a282c" /></g> }] },
    { id: 'bootL', c: [-0.5, 0.2, 0.06], s: [1.04, 0.42, 1.12], color: BOOT, bevel: 8 },
    { id: 'bootR', c: [0.5, 0.2, 0.06], s: [1.04, 0.42, 1.12], color: BOOT, bevel: 8 },
    { id: 'torso', c: [0, 3, 0], s: [2, 2, 1], color: JACKET, bevel: 9, decals: [{ face: 'front', draw: (
      <g>
        <polygon points="36,0 64,0 54,46 50,50 46,46" fill="#8a8a84" /><polygon points="36,0 50,12 64,0" fill="#6f6f6a" />
        <rect x={36} y={0} width={28} height={100} fill="#8a8a84" opacity={0.0} />
        <rect x={34} y={44} width={32} height={56} fill="#7d7d78" /><line x1={46} y1={10} x2={46} y2={38} stroke="#e8e8e2" strokeWidth={1.6} /><line x1={54} y1={10} x2={54} y2={38} stroke="#e8e8e2" strokeWidth={1.6} />
        <rect x={6} y={40} width={22} height={26} fill="#3f4a2a" stroke="#2a331c" strokeWidth={1.2} /><rect x={72} y={40} width={22} height={26} fill="#3f4a2a" stroke="#2a331c" strokeWidth={1.2} />
        <rect x={9} y={46} width={9} height={5} fill="#c0372d" /><line x1={50} y1={50} x2={50} y2={100} stroke="#222" strokeWidth={1.4} />
      </g>) }] },
    { id: 'armL', c: [-1.5, 3.25, 0], s: [1, 1.5, 1], color: JACKET, bevel: 8, pivot: [-1.5, 4, 0], rz: aL, decals: [{ face: 'left', draw: <g><rect x={15} y={8} width={70} height={30} fill="#9a8a58" /></g> }] },
    { id: 'handL', c: [-1.5, 2.25, 0], s: [0.96, 0.52, 0.96], color: SKIN, bevel: 8, pivot: [-1.5, 4, 0], rz: aL },
    { id: 'armR', c: [1.5, 3.25, 0], s: [1, 1.5, 1], color: JACKET, bevel: 8, pivot: [1.5, 4, 0], rz: aR },
    { id: 'handR', c: [1.5, 2.25, 0], s: [0.96, 0.52, 0.96], color: SKIN, bevel: 8, pivot: [1.5, 4, 0], rz: aR },
    { id: 'head', c: [0, 4.78, 0], s: [1.58, 1.54, 1.52], color: SKIN, bevel: 26, shine: 0.25, decals: [{ face: 'front', draw: <Face e={e} /> }] },
    // chunky swept hair
    { id: 'hairBase', c: [0, 5.46, -0.02], s: [1.7, 0.42, 1.62], color: HAIR, bevel: 30, shine: 0.55 },
    { id: 'hairBack', c: [0, 5.0, -0.62], s: [1.66, 0.9, 0.5], color: HAIR, bevel: 20, shine: 0.2 },
    { id: 'hairSideL', c: [-0.82, 5.12, 0.1], s: [0.24, 0.6, 1.1], color: HAIR, bevel: 14 },
    { id: 'hairSideR', c: [0.82, 5.12, 0.1], s: [0.24, 0.6, 1.1], color: HAIR, bevel: 14 },
    { id: 'fr1', c: [-0.55, 5.62, 0.62], s: [0.58, 0.4, 0.5], color: HAIR, bevel: 34, shine: 0.7 },
    { id: 'fr2', c: [0.02, 5.7, 0.66], s: [0.62, 0.42, 0.52], color: HAIR, bevel: 34, shine: 0.7 },
    { id: 'fr3', c: [0.6, 5.6, 0.6], s: [0.58, 0.38, 0.5], color: HAIR, bevel: 34, shine: 0.7 },
    { id: 'fr4', c: [-0.25, 5.74, 0.28], s: [0.8, 0.34, 0.8], color: HAIR, bevel: 30, shine: 0.7 },
  ];
};

export const Avatar: React.FC<{ x: number; y: number; scale: number; yaw?: number; pitch?: number; expr?: Expr; armL?: number; armR?: number; lantern?: boolean }> = ({ x, y, scale, yaw = 0, pitch = 0.05, expr = 'neutral', armL, armR }) => {
  const ps = parts(expr, { armL, armR });
  const KEY = norm([-0.55, 0.65, 0.55]), RIM = norm([0.7, 0.3, -0.6]);
  const out: { z: number; el: React.ReactNode }[] = [];
  const view = (p: V3): V3 => rotX(rotY(p, yaw), pitch);
  const nview = (n: V3): V3 => rotX(rotY(n, yaw), pitch);
  ps.forEach((p) => {
    const local = (u: number[], f?: V3): V3 => {
      let w: V3 = [p.c[0] + (u[0] * p.s[0]) / 2, p.c[1] + (u[1] * p.s[1]) / 2, p.c[2] + (u[2] * p.s[2]) / 2];
      if (p.pivot && (p.rz || p.rx)) { let r: V3 = [w[0] - p.pivot[0], w[1] - p.pivot[1], w[2] - p.pivot[2]]; if (p.rz) r = rotZ(r, p.rz); if (p.rx) r = rotX(r, p.rx); w = [r[0] + p.pivot[0], r[1] + p.pivot[1], r[2] + p.pivot[2]]; }
      return w;
    };
    (Object.keys(FACES) as (keyof typeof FACES)[]).forEach((fk) => {
      const F_ = FACES[fk]; let n: V3 = F_.n;
      if (p.pivot && p.rz) n = rotZ(n, p.rz); if (p.pivot && p.rx) n = rotX(n, p.rx);
      const nv = nview(n); if (nv[2] <= 0.02) return;
      const vs = F_.v.map((u) => view(local(u))); const sp = vs.map((v) => [x + v[0] * scale, y - v[1] * scale]);
      const zc = vs.reduce((a, v) => a + v[2], 0) / 4;
      const diff = Math.max(0, dot(nv, KEY)), rim = Math.pow(Math.max(0, dot(nv, RIM)), 2);
      const amb = [0.46, 0.34, 0.34], keyC = [1.0, 0.82, 0.66];
      const col = p.color.map((b, i) => Math.min(255, Math.round(b * (amb[i] + keyC[i] * diff * 0.78 + (i === 0 ? rim * 0.5 : rim * 0.12)) * (1 + (p.shine || 0) * diff * 0.5)))).join(',');
      const bv = (p.bevel ?? 6) * (scale / 150);
      const key = `${p.id}${fk}`;
      const el = (
        <g key={key}>
          <polygon points={sp.map((q) => q.join(',')).join(' ')} fill={`rgb(${col})`} stroke={`rgb(${col})`} strokeWidth={bv} strokeLinejoin="round" />
          {p.decals?.filter((d) => d.face === fk).map((d, i) => {
            const TL = sp[0], TR = sp[1], BL = sp[3];
            const m = `matrix(${(TR[0] - TL[0]) / 100},${(TR[1] - TL[1]) / 100},${(BL[0] - TL[0]) / 100},${(BL[1] - TL[1]) / 100},${TL[0]},${TL[1]})`;
            return <g key={i} transform={m} opacity={0.35 + 0.65 * Math.min(1, diff * 1.2 + 0.5)}>{d.draw}</g>;
          })}
          <polygon points={sp.map((q) => q.join(',')).join(' ')} fill="url(#faceShade)" opacity={0.28} />
          {fk === 'front' && p.id === 'head' && <polygon points={sp.map((q) => q.join(',')).join(' ')} fill="url(#headShade)" opacity={0.0} />}
        </g>
      );
      out.push({ z: zc + (fk === 'top' ? 0.0 : 0), el });
    });
  });
  out.sort((a, b) => a.z - b.z);
  return <g>{out.map((o) => o.el)}</g>;
};

const Shadow: React.FC<{ x: number; y: number; rx: number }> = ({ x, y, rx }) => <ellipse cx={x} cy={y} rx={rx} ry={rx * 0.16} fill="#000" opacity={0.55} filter="url(#blur14)" />;

const Bg: React.FC<{ kind: 'street' | 'room' | 'dark' }> = ({ kind }) => {
  if (kind === 'street') return <><StreetScene alive lampsOn rootsMore /><rect width="1080" height="1920" fill="#2a0508" opacity={0.25} /></>;
  if (kind === 'room') return (<><rect width="1080" height="1920" fill="#2a2a22" /><rect y={1200} width="1080" height="720" fill="#1c1a16" />
    <polygon points="0,0 1080,0 1080,300 0,640" fill="#3b3b30" /><circle cx={560} cy={190} r={420} fill="url(#glow)" opacity={0.8} /></>);
  return <rect width="1080" height="1920" fill="#150a0a" />;
};

const Wrap: React.FC<{ bg: 'street' | 'room' | 'dark'; children: React.ReactNode }> = ({ bg, children }) => (
  <AbsoluteFill style={{ background: '#000' }}>
    <svg width="1080" height="1920" viewBox="0 0 1080 1920">
      <defs>
        <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#1d0204" /><stop offset="0.5" stopColor="#7d0c0c" /><stop offset="0.85" stopColor="#c8381f" /><stop offset="1" stopColor="#e0602f" /></linearGradient>
        <radialGradient id="glow"><stop offset="0" stopColor="#ffd08a" stopOpacity="0.95" /><stop offset="0.35" stopColor="#ff8a3a" stopOpacity="0.45" /><stop offset="1" stopColor="#ff5a1a" stopOpacity="0" /></radialGradient>
        <radialGradient id="vig"><stop offset="0.55" stopColor="#000" stopOpacity="0" /><stop offset="1" stopColor="#000" stopOpacity="0.7" /></radialGradient>
        <linearGradient id="haze" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#d9532c" stopOpacity="0" /><stop offset="0.5" stopColor="#e2704a" stopOpacity="0.55" /><stop offset="1" stopColor="#d9532c" stopOpacity="0" /></linearGradient>
        <filter id="blur14"><feGaussianBlur stdDeviation="14" /></filter><filter id="blur6"><feGaussianBlur stdDeviation="6" /></filter>
        <linearGradient id="faceShade" x1="0" y1="0" x2="0.4" y2="1"><stop offset="0" stopColor="#fff" stopOpacity="0.55" /><stop offset="0.5" stopColor="#fff" stopOpacity="0" /><stop offset="1" stopColor="#000" stopOpacity="0.6" /></linearGradient>
        <linearGradient id="headShade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#fff" stopOpacity="0.2" /><stop offset="1" stopColor="#000" stopOpacity="0.3" /></linearGradient>
      </defs>
      <Bg kind={bg} />{children}<rect width="1080" height="1920" fill="url(#vig)" />
    </svg>
  </AbsoluteFill>
);

// full-body views (about 190 px per stud)
export const AvatarFront: React.FC = () => (<Wrap bg="street"><Shadow x={540} y={1560} rx={230} /><Avatar x={540} y={1550} scale={190} yaw={0} /></Wrap>);
export const AvatarThreeQ: React.FC = () => (<Wrap bg="room"><Shadow x={540} y={1560} rx={230} /><Avatar x={540} y={1550} scale={190} yaw={-0.62} armL={0.5} armR={-0.1} /></Wrap>);
export const AvatarSide: React.FC = () => (<Wrap bg="dark"><Shadow x={540} y={1560} rx={200} /><Avatar x={540} y={1550} scale={190} yaw={1.5708} /></Wrap>);
// close-ups: head and shoulders, ~560 px per stud
export const AvatarClose: React.FC<{ e: Expr }> = ({ e }) => (<Wrap bg="room"><Avatar x={540} y={3880} scale={640} yaw={0.12} pitch={0.0} expr={e} /></Wrap>);
