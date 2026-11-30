import React from 'react';
import { AbsoluteFill, random } from 'remotion';

// ---------- tiny 3D-ish projection: camera at eye height, looking down +Z ----------
const F = 1000, VX = 540, VY = 900, GROUND = -1.6;
const P = (X: number, Y: number, Z: number): [number, number] => [VX + (X * F) / Z, VY - (Y * F) / Z];
const pts = (a: [number, number][]) => a.map((p) => p.join(',')).join(' ');
const mix = (c1: number[], c2: number[], t: number) => c1.map((v, i) => Math.round(v + (c2[i] - v) * t));
const rgb = (c: number[]) => `rgb(${c[0]},${c[1]},${c[2]})`;
const HAZE = [150, 24, 20];
const fog = (base: number[], z: number, k = 38) => rgb(mix(base, HAZE, 1 - Math.exp(-z / k)));

const Defs: React.FC = () => (
  <defs>
    <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stopColor="#1d0204" /><stop offset="0.5" stopColor="#7d0c0c" /><stop offset="0.85" stopColor="#c8381f" /><stop offset="1" stopColor="#e0602f" />
    </linearGradient>
    <radialGradient id="glow"><stop offset="0" stopColor="#ffd08a" stopOpacity="0.95" /><stop offset="0.35" stopColor="#ff8a3a" stopOpacity="0.45" /><stop offset="1" stopColor="#ff5a1a" stopOpacity="0" /></radialGradient>
    <radialGradient id="vig"><stop offset="0.5" stopColor="#000" stopOpacity="0" /><stop offset="1" stopColor="#000" stopOpacity="0.75" /></radialGradient>
    <linearGradient id="haze" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#d9532c" stopOpacity="0" /><stop offset="0.5" stopColor="#e2704a" stopOpacity="0.55" /><stop offset="1" stopColor="#d9532c" stopOpacity="0" /></linearGradient>
    <filter id="blur6"><feGaussianBlur stdDeviation="6" /></filter>
    <filter id="blur14"><feGaussianBlur stdDeviation="14" /></filter>
  </defs>
);

const Particles: React.FC<{ n?: number; seed?: string }> = ({ n = 70, seed = 'p' }) => (
  <g>
    {Array.from({ length: n }, (_, i) => {
      const x = random(`${seed}x${i}`) * 1080, y = random(`${seed}y${i}`) * 1920, r = 2 + random(`${seed}r${i}`) * 6;
      return <circle key={i} cx={x} cy={y} r={r} fill="#ffe2d4" opacity={0.25 + random(`${seed}o${i}`) * 0.5} filter={r > 5 ? 'url(#blur6)' : undefined} />;
    })}
  </g>
);

const Root: React.FC<{ d: string; w: number }> = ({ d, w }) => (
  <g>
    <path d={d} stroke="#030102" strokeWidth={w} fill="none" strokeLinecap="round" />
    <path d={d} stroke="#2a0a0c" strokeWidth={Math.max(1, w * 0.18)} fill="none" strokeLinecap="round" transform="translate(-1,-1)" opacity={0.7} />
  </g>
);

// ---------- STREET SCENE ----------
const house = (side: -1 | 1, z0: number, z1: number, H: number, hue: number, lit: number, k: number, alive: boolean) => {
  const X = side * 5.2, top = H + GROUND;
  const base = [90 + hue, 40 + hue / 3, 38];
  const wall = [P(X, GROUND, z0), P(X, top, z0), P(X, top, z1), P(X, GROUND, z1)];
  const out: React.ReactNode[] = [];
  out.push(<polygon key="w" points={pts(wall)} fill={fog(base, z0)} />);
  // roof lip
  out.push(<polygon key="r" points={pts([P(X, top, z0), P(X + side * 0.6, top + 0.4, z0), P(X + side * 0.6, top + 0.4, z1), P(X, top, z1)])} fill={fog([40, 14, 16], z0)} />);
  // windows: 2 rows x 3 cols
  for (let row = 0; row < 2; row++) for (let col = 0; col < 3; col++) {
    const u0 = z0 + (z1 - z0) * (0.12 + col * 0.3), u1 = u0 + (z1 - z0) * 0.18;
    const v0 = GROUND + 1.0 + row * 2.4, v1 = v0 + 1.3;
    if (v1 > top - 0.3) continue;
    const on = alive && random(`win${k}${row}${col}${side}`) < lit;
    out.push(<polygon key={`win${row}${col}`} points={pts([P(X, v0, u0), P(X, v1, u0), P(X, v1, u1), P(X, v0, u1)])} fill={on ? '#ffb15a' : fog([28, 10, 12], u0)} opacity={on ? 0.95 : 1} />);
    if (on) { const c = P(X, (v0 + v1) / 2, (u0 + u1) / 2); out.push(<circle key={`g${row}${col}`} cx={c[0]} cy={c[1]} r={(F / u0) * 0.9} fill="url(#glow)" opacity={0.5} />); }
  }
  // door
  const d0 = z0 + (z1 - z0) * 0.42, d1 = d0 + (z1 - z0) * 0.16;
  out.push(<polygon key="door" points={pts([P(X, GROUND, d0), P(X, GROUND + 2.2, d0), P(X, GROUND + 2.2, d1), P(X, GROUND, d1)])} fill={fog([30, 12, 14], d0)} />);
  return <g key={`h${side}${k}`}>{out}</g>;
};

export const StreetScene: React.FC<{ alive?: boolean; lampsOn?: boolean; rootsMore?: boolean }> = ({ alive = true, lampsOn = true, rootsMore = true }) => {
  const els: React.ReactNode[] = [];
  const lots = Array.from({ length: 9 }, (_, k) => k);
  // far to near so near houses overlap
  [...lots].reverse().forEach((k) => {
    const z0 = 3.2 + k * 6.4, z1 = z0 + 5.4, H = 6 + random(`hh${k}`) * 4, hue = random(`hu${k}`) * 40;
    els.push(house(-1, z0, z1, H, hue, 0.45, k, alive)); els.push(house(1, z0 + 1.2, z1 + 1.2, 5.5 + random(`hr${k}`) * 4.5, random(`hv${k}`) * 40, 0.45, k + 20, alive));
  });
  // ground, sidewalks, road
  const road = [P(-3.6, GROUND, 1.5), P(3.6, GROUND, 1.5), P(3.6, GROUND, 80), P(-3.6, GROUND, 80)];
  const swL = [P(-5.2, GROUND, 1.5), P(-3.6, GROUND, 1.5), P(-3.6, GROUND, 80), P(-5.2, GROUND, 80)];
  const swR = [P(5.2, GROUND, 1.5), P(3.6, GROUND, 1.5), P(3.6, GROUND, 80), P(5.2, GROUND, 80)];
  const dashes = Array.from({ length: 12 }, (_, i) => { const z = 2 + i * 4.5; return <polygon key={i} points={pts([P(-0.1, GROUND, z), P(0.1, GROUND, z), P(0.1, GROUND, z + 2), P(-0.1, GROUND, z + 2)])} fill={fog([120, 90, 70], z)} />; });
  const lamps = Array.from({ length: 6 }, (_, i) => i).flatMap((i) => [-1, 1].map((s) => {
    const z = 4 + i * 8.5 + (s > 0 ? 3 : 0), x = s * 3.9;
    const base = P(x, GROUND, z), top = P(x, 2.6, z), arm = P(x - s * 0.9, 2.6, z), head = P(x - s * 0.9, 2.4, z);
    return (
      <g key={`l${i}${s}`}>
        <line x1={base[0]} y1={base[1]} x2={top[0]} y2={top[1]} stroke="#080304" strokeWidth={Math.max(2, 70 / z)} />
        <line x1={top[0]} y1={top[1]} x2={arm[0]} y2={arm[1]} stroke="#080304" strokeWidth={Math.max(2, 50 / z)} />
        {lampsOn && <circle cx={head[0]} cy={head[1]} r={(F / z) * 1.3} fill="url(#glow)" />}
        <circle cx={head[0]} cy={head[1]} r={Math.max(3, 120 / z)} fill={lampsOn ? '#ffe3b0' : '#2b1a1a'} />
      </g>
    );
  }));
  const roots: React.ReactNode[] = [];
  // arches between the buildings and creepers up the facades
  [9, 15, 23, 33].forEach((z, i) => {
    const a = P(-5.2, 3 + i * 0.8, z), b = P(5.2, 3.6 + i * 0.7, z), m = P(0, 0.4 + i * 0.5, z - 1);
    roots.push(<Root key={`ar${i}`} d={`M${a[0]},${a[1]} Q${m[0]},${m[1] + 90 / (1 + i)} ${b[0]},${b[1]}`} w={Math.max(4, 150 / z)} />);
  });
  if (rootsMore) [-1, 1].forEach((s) => [4.5, 12, 20, 29].forEach((z, i) => {
    const a = P(s * 5.2, GROUND, z), b = P(s * 5.2, 4 + i * 0.6, z + 1.8), m = P(s * 5.0, 1, z + 0.4 + (i % 2) * 1.2);
    roots.push(<Root key={`cr${s}${i}`} d={`M${a[0]},${a[1]} C${m[0] + s * 30},${m[1]} ${m[0] - s * 50},${m[1] - 160} ${b[0]},${b[1]}`} w={Math.max(4, 190 / z)} />);
  }));
  return (
    <g>
      <rect width="1080" height="1920" fill="url(#sky)" />
      {Array.from({ length: 14 }, (_, i) => <rect key={i} x={i * 80 - 20} y={VY - 40 - random(`sk${i}`) * 90} width={70} height={140} fill="#2a0709" opacity={0.85} />)}
      <polygon points={pts([[0, VY], [1080, VY], [1080, 1920], [0, 1920]])} fill="#1b0809" />
      <polygon points={pts(swL)} fill={rgb([52, 28, 30])} /><polygon points={pts(swR)} fill={rgb([52, 28, 30])} />
      <polygon points={pts(road)} fill="#241012" />
      {dashes}
      {els}{lamps}{roots}
      <rect x="0" y={VY - 140} width="1080" height="280" fill="url(#haze)" />
    </g>
  );
};

export const StillStreet: React.FC = () => (
  <AbsoluteFill style={{ background: '#000' }}>
    <svg width="1080" height="1920" viewBox="0 0 1080 1920">
      <Defs /><StreetScene /><Particles /><rect width="1080" height="1920" fill="url(#vig)" />
    </svg>
  </AbsoluteFill>
);

// ---------- INTERIOR ----------
const box = (x0: number, x1: number, y0: number, y1: number, z0: number, z1: number, c: number[], key: string) => {
  const sh = (m: number) => rgb(c.map((v) => Math.min(255, Math.round(v * m))));
  const o: React.ReactNode[] = [];
  if (y1 < 0) o.push(<polygon key={key + 't'} points={pts([P(x0, y1, z0), P(x1, y1, z0), P(x1, y1, z1), P(x0, y1, z1)])} fill={sh(1.25)} />);
  if (x0 > 0) o.push(<polygon key={key + 'l'} points={pts([P(x0, y0, z0), P(x0, y1, z0), P(x0, y1, z1), P(x0, y0, z1)])} fill={sh(0.7)} />);
  if (x1 < 0) o.push(<polygon key={key + 'r'} points={pts([P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1), P(x1, y0, z1)])} fill={sh(0.7)} />);
  o.push(<polygon key={key + 'f'} points={pts([P(x0, y0, z0), P(x1, y0, z0), P(x1, y1, z0), P(x0, y1, z0)])} fill={sh(1)} />);
  return <g key={key}>{o}</g>;
};

export const StillInterior: React.FC = () => {
  const ZB = 9, ZN = 0.9, XL = -3.2, XR = 3.2, YT = 1.6, YB = -1.6;
  const floor = [P(XL, YB, ZN), P(XR, YB, ZN), P(XR, YB, ZB), P(XL, YB, ZB)];
  const ceil = [P(XL, YT, ZN), P(XR, YT, ZN), P(XR, YT, ZB), P(XL, YT, ZB)];
  const lw = [P(XL, YB, ZN), P(XL, YT, ZN), P(XL, YT, ZB), P(XL, YB, ZB)];
  const rw = [P(XR, YB, ZN), P(XR, YT, ZN), P(XR, YT, ZB), P(XR, YB, ZB)];
  const bw = [P(XL, YB, ZB), P(XR, YB, ZB), P(XR, YT, ZB), P(XL, YT, ZB)];
  const planks = Array.from({ length: 10 }, (_, i) => { const z = ZN + (i + 1) * 0.7; return <line key={i} x1={P(XL, YB, z)[0]} y1={P(XL, YB, z)[1]} x2={P(XR, YB, z)[0]} y2={P(XR, YB, z)[1]} stroke="#1a0c0a" strokeWidth={3} />; });
  const winL = [P(XL, -0.2, 4), P(XL, 1.0, 4), P(XL, 1.0, 6.6), P(XL, -0.2, 6.6)];
  return (
    <AbsoluteFill style={{ background: '#000' }}>
      <svg width="1080" height="1920" viewBox="0 0 1080 1920">
        <Defs />
        <polygon points={pts(bw)} fill="#6a3a30" /><polygon points={pts(ceil)} fill="#2e1412" /><polygon points={pts(floor)} fill="#4a2a1c" />
        <polygon points={pts(lw)} fill="#4e2a22" /><polygon points={pts(rw)} fill="#3a1e19" />{planks}
        {/* window with red sky, roots, outside */}
        <polygon points={pts(winL)} fill="url(#sky)" />
        <polygon points={pts([P(XL, -0.2, 4), P(XL, 0.1, 4), P(XL, 0.1, 6.6), P(XL, -0.2, 6.6)])} fill="#150607" />
        <path d={`M${winL[0][0]},${winL[0][1] - 20} q40,-90 20,-190`} stroke="#030102" strokeWidth={14} fill="none" strokeLinecap="round" />
        <polygon points={pts(winL)} fill="none" stroke="#1a0c0a" strokeWidth={14} />
        <line x1={P(XL, 0.4, 4)[0]} y1={P(XL, 0.4, 4)[1]} x2={P(XL, 0.4, 6.6)[0]} y2={P(XL, 0.4, 6.6)[1]} stroke="#1a0c0a" strokeWidth={8} />
        {/* back door with light under it */}
        <polygon points={pts([P(0.5, YB, ZB), P(0.5, 0.9, ZB), P(2.0, 0.9, ZB), P(2.0, YB, ZB)])} fill="#2a1612" stroke="#120807" strokeWidth={6} />
        <polygon points={pts([P(0.5, YB, ZB - 0.02), P(2.0, YB, ZB - 0.02), P(2.0, YB + 0.06, ZB - 0.02), P(0.5, YB + 0.06, ZB - 0.02)])} fill="#ff8a3a" />
        <circle cx={P(1.8, -0.4, ZB)[0]} cy={P(1.8, -0.4, ZB)[1]} r={9} fill="#c9a24a" />
        {/* furniture, far to near */}
        {box(-2.9, -1.0, YB, -0.9, 6.0, 8.2, [88, 56, 40], 'bed')}
        {box(-2.9, -2.3, YB, -0.35, 6.0, 6.3, [70, 44, 32], 'bedpost')}
        {box(-2.8, -2.0, -0.9, -0.75, 6.2, 6.9, [220, 215, 205], 'pillow')}
        {box(-2.8, -1.1, -0.9, -0.8, 6.9, 8.1, [140, 28, 30], 'blanket')}
        {box(-0.9, 0.0, 0.2, 1.1, 8.95, 9.0, [30, 22, 22], 'frame')}
        {box(1.25, 1.35, -0.9, -0.2, 6.0, 6.1, [60, 40, 30], 'lampstem')}
        {box(1.1, 1.5, -0.2, 0.15, 5.9, 6.2, [255, 200, 120], 'lampshade')}
        {box(-0.4, 0.4, YB, -0.55, 8.2, 8.8, [70, 46, 34], 'cabinet')}
        {box(1.0, 2.7, YB, -0.9, 5.4, 6.4, [96, 62, 42], 'table')}
        {box(1.6, 2.5, -0.9, -0.45, 5.5, 5.9, [190, 150, 80], 'radio')}
        <rect x={P(1.5, -0.7, 5.6)[0]} y={P(1.5, -0.7, 5.6)[1] - 4} width={36} height={14} fill="#ffb347" />
        {box(-0.5, 0.3, YB, -0.75, 4.2, 4.8, [78, 50, 36], 'chair')}
        <circle cx={P(1.4, 0, 6)[0]} cy={P(1.4, 0, 6)[1]} r={380} fill="url(#glow)" opacity={0.55} />
        <g opacity={0.85}><Root d="M0,1500 C120,1380 60,1250 190,1150" w={26} /><Root d="M1080,260 C980,360 1010,520 900,640" w={22} /></g>
        <rect width="1080" height="1920" fill="#080102" opacity={0.18} />
        <Particles n={40} seed="int" /><rect width="1080" height="1920" fill="url(#vig)" />
      </svg>
    </AbsoluteFill>
  );
};

// ---------- CHARACTER (blocky, our own design: Juno) ----------
export const Juno: React.FC<{ x: number; y: number; s: number; lantern?: boolean }> = ({ x, y, s, lantern = true }) => (
  <g transform={`translate(${x},${y}) scale(${s})`}>
    {/* legs */}
    <rect x={-62} y={250} width={56} height={170} rx={8} fill="#2a2d3a" /><rect x={6} y={250} width={56} height={170} rx={8} fill="#242734" />
    <rect x={-66} y={400} width={64} height={34} rx={10} fill="#1a1416" /><rect x={2} y={400} width={64} height={34} rx={10} fill="#16110f" />
    {/* torso: jacket */}
    <rect x={-92} y={100} width={184} height={168} rx={14} fill="#3c5230" /><rect x={-92} y={100} width={184} height={30} rx={14} fill="#4b6639" />
    <rect x={-34} y={104} width={68} height={160} fill="#b9b3a6" opacity={0.9} /><rect x={-3} y={110} width={6} height={150} fill="#222" />
    <rect x={-92} y={236} width={184} height={34} fill="#2d3e25" />
    {/* arms */}
    <rect x={-144} y={104} width={50} height={150} rx={12} fill="#3c5230" /><rect x={94} y={104} width={50} height={150} rx={12} fill="#34472a" />
    <rect x={-142} y={246} width={46} height={40} rx={10} fill="#e9b48f" /><rect x={96} y={246} width={46} height={40} rx={10} fill="#d9a07c" />
    {/* lantern in right hand */}
    {lantern && (<g><circle cx={150} cy={330} r={150} fill="url(#glow)" /><line x1={150} y1={286} x2={150} y2={300} stroke="#222" strokeWidth={5} />
      <rect x={128} y={300} width={44} height={58} rx={8} fill="#ffcf7a" stroke="#2a1a10" strokeWidth={6} /><rect x={124} y={294} width={52} height={10} fill="#2a1a10" /><rect x={124} y={356} width={52} height={10} fill="#2a1a10" /></g>)}
    {/* neck + head */}
    <rect x={-22} y={78} width={44} height={30} fill="#d9a07c" />
    <rect x={-84} y={-100} width={168} height={186} rx={46} fill="#eebc96" />
    <rect x={-84} y={20} width={168} height={66} rx={40} fill="#e3ad88" opacity={0.7} />
    {/* hair */}
    <path d="M-92,-30 Q-96,-132 0,-136 Q96,-132 92,-30 Q70,-84 0,-80 Q-70,-84 -92,-30Z" fill="#2a1a14" />
    <rect x={-96} y={-34} width={26} height={98} rx={12} fill="#2a1a14" /><rect x={70} y={-34} width={26} height={98} rx={12} fill="#2a1a14" />
    {/* scared face */}
    <ellipse cx={-34} cy={-6} rx={18} ry={24} fill="#fff" /><ellipse cx={34} cy={-6} rx={18} ry={24} fill="#fff" />
    <circle cx={-32} cy={-2} r={8} fill="#1a1010" /><circle cx={36} cy={-2} r={8} fill="#1a1010" /><circle cx={-29} cy={-6} r={3} fill="#fff" /><circle cx={39} cy={-6} r={3} fill="#fff" />
    <path d="M-62,-42 Q-34,-60 -10,-40" stroke="#2a1a14" strokeWidth={7} fill="none" strokeLinecap="round" /><path d="M10,-40 Q34,-60 62,-42" stroke="#2a1a14" strokeWidth={7} fill="none" strokeLinecap="round" />
    <ellipse cx={0} cy={50} rx={14} ry={19} fill="#6a2020" /><ellipse cx={0} cy={56} rx={8} ry={9} fill="#3a0f10" />
    <rect x={-84} y={-100} width={168} height={186} rx={46} fill="none" stroke="#3a1c10" strokeWidth={3} opacity={0.5} />
  </g>
);

export const StillCharacter: React.FC = () => (
  <AbsoluteFill style={{ background: '#000' }}>
    <svg width="1080" height="1920" viewBox="0 0 1080 1920">
      <Defs /><StreetScene alive={false} lampsOn rootsMore />
      <rect width="1080" height="1920" fill="#120203" opacity={0.35} />
      <ellipse cx={520} cy={1640} rx={230} ry={30} fill="#000" opacity={0.55} />
      <Juno x={520} y={815} s={1.9} /><Particles n={50} seed="ch" /><rect width="1080" height="1920" fill="url(#vig)" />
    </svg>
  </AbsoluteFill>
);

// ---------- MONSTER: the Dimmer (our own design) ----------
export const Dimmer: React.FC<{ x: number; y: number; s: number }> = ({ x, y, s }) => (
  <g transform={`translate(${x},${y}) scale(${s})`}>
    <ellipse cx={0} cy={0} rx={120} ry={16} fill="#000" opacity={0.6} />
    {/* long thin legs */}
    <path d="M-16,-10 L-22,-250 M16,-10 L22,-250" stroke="#050102" strokeWidth={13} strokeLinecap="round" />
    {/* torso */}
    <path d="M-34,-250 Q-26,-420 -20,-520 L20,-520 Q26,-420 34,-250Z" fill="#070203" />
    {/* arms to the knees, three claws each */}
    <path d="M-22,-500 Q-110,-380 -96,-170 L-92,-70" stroke="#050102" strokeWidth={11} fill="none" strokeLinecap="round" />
    <path d="M22,-500 Q110,-380 96,-170 L92,-70" stroke="#050102" strokeWidth={11} fill="none" strokeLinecap="round" />
    {[-1, 1].map((sg) => [-14, 0, 14].map((d, i) => <path key={`${sg}${i}`} d={`M${sg * 92},-70 L${sg * 92 + d},${-10 + Math.abs(d)}`} stroke="#050102" strokeWidth={5} strokeLinecap="round" />))}
    {/* neck and lampshade head */}
    <rect x={-8} y={-560} width={16} height={46} fill="#050102" />
    <path d="M-34,-560 Q-60,-640 -26,-720 L26,-720 Q60,-640 34,-560Z" fill="#0a0305" />
    <ellipse cx={0} cy={-722} rx={30} ry={8} fill="#1a0809" />
    {/* hollow white eyes (it drinks light) */}
    <ellipse cx={-14} cy={-634} rx={9} ry={15} fill="#fff6e6" /><ellipse cx={14} cy={-634} rx={9} ry={15} fill="#fff6e6" />
    <ellipse cx={-14} cy={-634} rx={20} ry={30} fill="url(#glow)" opacity={0.5} /><ellipse cx={14} cy={-634} rx={20} ry={30} fill="url(#glow)" opacity={0.5} />
    <path d="M-12,-586 Q0,-570 12,-586" stroke="#000" strokeWidth={3} fill="none" />
  </g>
);

export const StillMonster: React.FC = () => (
  <AbsoluteFill style={{ background: '#000' }}>
    <svg width="1080" height="1920" viewBox="0 0 1080 1920">
      <Defs /><StreetScene alive={false} lampsOn={false} rootsMore />
      <rect width="1080" height="1920" fill="#0a0102" opacity={0.3} />
      <Dimmer x={540} y={1100} s={1.3} />
      {/* its own faint glow on the road */}
      <ellipse cx={540} cy={1120} rx={280} ry={40} fill="#ffe0b0" opacity={0.08} filter="url(#blur14)" />
      <Particles n={60} seed="mo" /><rect width="1080" height="1920" fill="url(#vig)" />
    </svg>
  </AbsoluteFill>
);
