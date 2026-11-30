// Story-specific props for the four GTA-inspired episodes. All original, built from primitives. No particles, no thin black lines.
import React, { useMemo } from 'react';
import * as THREE from 'three';
import { canvasTex } from './textures';

type V3 = [number, number, number];
export type PropSpec = { k: string; x: number; z: number; y?: number; r?: number; s?: number; a?: Record<string, any> };

const M: React.FC<{ p?: V3; s: V3; c: string; rot?: V3; emissive?: string; ei?: number; rough?: number }> = ({ p = [0, 0, 0], s, c, rot = [0, 0, 0], emissive, ei = 1, rough = 0.8 }) => (
  <mesh position={p} rotation={rot} castShadow receiveShadow><boxGeometry args={s} /><meshStandardMaterial color={c} roughness={rough} emissive={emissive ?? '#000'} emissiveIntensity={emissive ? ei : 0} /></mesh>
);
const Cyl: React.FC<{ p?: V3; r1: number; r2?: number; h: number; c: string; rot?: V3; seg?: number }> = ({ p = [0, 0, 0], r1, r2, h, c, rot = [0, 0, 0], seg = 16 }) => (
  <mesh position={p} rotation={rot} castShadow receiveShadow><cylinderGeometry args={[r2 ?? r1, r1, h, seg]} /><meshStandardMaterial color={c} roughness={0.8} /></mesh>
);
const Ball: React.FC<{ p: V3; r: number; c: string; sc?: V3; emissive?: string }> = ({ p, r, c, sc = [1, 1, 1], emissive }) => (
  <mesh position={p} scale={sc} castShadow><sphereGeometry args={[r, 14, 10]} /><meshStandardMaterial color={c} roughness={0.7} emissive={emissive ?? '#000'} emissiveIntensity={emissive ? 1 : 0} /></mesh>
);
const Txt: React.FC<{ text: string; w: number; h: number; color: string; bg?: string | null; p?: V3; rot?: V3; glow?: boolean; font?: number }> = ({ text, w, h, color, bg = null, p = [0, 0, 0], rot = [0, 0, 0], glow = false, font = 90 }) => {
  const tex = useMemo(() => canvasTex(`story-txt-${text}-${color}-${bg}-${glow}-${font}`, 512, Math.round(512 * h / w), (c) => {
    const W = 512, H = Math.round(512 * h / w); if (bg) { c.fillStyle = bg; c.fillRect(0, 0, W, H); }
    c.font = `bold ${font}px sans-serif`; c.textAlign = 'center'; c.textBaseline = 'middle';
    if (glow) { c.shadowColor = color; c.shadowBlur = 24; }
    c.fillStyle = color; c.fillText(text, W / 2, H / 2 + 4); if (glow) c.fillText(text, W / 2, H / 2 + 4);
  }), [text, color, bg, glow, font, w, h]);
  return <mesh position={p} rotation={rot}><planeGeometry args={[w, h]} /><meshBasicMaterial map={tex} transparent toneMapped={false} /></mesh>;
};
const wingShape = () => { const s = new THREE.Shape(); s.moveTo(0, 0); s.quadraticCurveTo(0.6, 1.2, 2.2, 1.4); s.quadraticCurveTo(1.4, 0.9, 1.5, 0.3); s.quadraticCurveTo(0.9, 0.7, 0.5, 0.2); s.quadraticCurveTo(0.8, 0, 0, 0); return s; };

const Hatch: React.FC<{ n: number; open?: number; wing?: boolean }> = ({ n, open = 0, wing = false }) => (
  <group>
    <Cyl r1={4.2} h={0.9} c="#2e3236" p={[0, 0.2, 0]} />
    <group position={[-3.9, 0.7, 0]} rotation={[0, 0, open * 1.35]}><group position={[3.9, 0, 0]}>
      <Cyl r1={3.6} h={0.5} c="#6a7078" p={[0, 0.35, 0]} />
      <Cyl r1={2.6} h={0.12} c="#8a9098" p={[0, 0.66, 0]} seg={6} />
      <Txt text={String(n)} w={3} h={3} color="#f4f0e0" p={[0, 0.74, 0]} rot={[-Math.PI / 2, 0, 0]} font={200} />
      {wing && <mesh position={[-1.4, 0.76, 2.3]} rotation={[-Math.PI / 2, 0, 0.5]} scale={0.9}><shapeGeometry args={[wingShape()]} /><meshBasicMaterial color="#18b8b0" side={THREE.DoubleSide} /></mesh>}
    </group></group>
    {open > 0.2 && <M p={[0, -0.6, 0]} s={[6.4, 0.2, 6.4]} c="#0a1218" />}
  </group>
);
const Boat: React.FC<{ name?: string; c?: string }> = ({ name = '', c = '#e8604a' }) => (
  <group>
    <M p={[0, 1.4, 0]} s={[4.4, 2.8, 12]} c={c} />
    <M p={[0, 1.4, 6.8]} s={[3.4, 2.4, 3]} c={c} rot={[0, 0, 0]} />
    <M p={[0, 2.9, 0.4]} s={[4.7, 0.4, 12.4]} c="#f4f0e0" />
    <M p={[0, 4.6, -1.8]} s={[3, 3, 4.4]} c="#f4f0e0" />
    <M p={[0, 5.0, -1.8]} s={[3.1, 1, 3]} c="#7ac8e8" emissive="#3a6a88" ei={0.4} />
    <Cyl r1={0.18} h={6} c="#d8d0c0" p={[0, 6.5, 0.6]} />
    {name && <><Txt text={name} w={6} h={1.5} color="#ffffff" p={[2.25, 1.8, 2.2]} rot={[0, Math.PI / 2, 0]} font={110} /><Txt text={name} w={6} h={1.5} color="#ffffff" p={[-2.25, 1.8, 2.2]} rot={[0, -Math.PI / 2, 0]} font={110} /></>}
  </group>
);
const Picnic: React.FC<{ c?: string }> = ({ c = '#d84a4a' }) => (
  <group>
    <M p={[0, 0.2, 0]} s={[7, 0.3, 7]} c={c} /><M p={[0, 0.25, 0]} s={[3.5, 0.32, 7]} c="#f4f0e0" /><M p={[0, 0.25, 0]} s={[7, 0.32, 3.5]} c="#f4f0e0" />
    <Cyl r1={0.12} h={8} c="#d8d0c0" p={[2.4, 4, -2.4]} /><Cyl r1={5} r2={0.2} h={1.6} c="#ffd23a" p={[2.4, 7.9, -2.4]} seg={10} />
    <M p={[-1.8, 0.9, 1.2]} s={[2.2, 1.4, 1.4]} c="#2a9ab8" /><M p={[-1.8, 1.7, 1.2]} s={[2.3, 0.3, 1.5]} c="#f4f0e0" />
    <Cyl r1={0.5} h={0.9} c="#e8e0d0" p={[1, 0.7, 1.4]} /><Ball p={[1, 1.3, 1.4]} r={0.45} c="#ff8a2a" />
  </group>
);
const IceTruck: React.FC = () => (
  <group>
    <M p={[0, 3.4, 0]} s={[6.4, 5.6, 12]} c="#f4ead8" /><M p={[0, 5.6, 5.8]} s={[6, 3.2, 3]} c="#f4ead8" />
    <M p={[3.25, 3, -1]} s={[0.2, 2.6, 5]} c="#ff8ab8" /><M p={[-3.25, 3, -1]} s={[0.2, 2.6, 5]} c="#ff8ab8" />
    <M p={[0, 4.5, 7.35]} s={[5, 2, 0.2]} c="#7ac8e8" emissive="#3a6a88" ei={0.4} />
    <Cyl r1={1.1} r2={0.1} h={2.6} c="#e8b86a" p={[0, 8.6, 0]} rot={[Math.PI, 0, 0]} seg={8} /><Ball p={[0, 10.3, 0]} r={1.2} c="#ff8ab8" />
    {[[-2.4, 5], [2.4, 5], [-2.4, -4], [2.4, -4]].map(([x, z], i) => <Cyl key={i} r1={1.1} h={0.9} c="#222" p={[x, 1.1, z]} rot={[0, 0, Math.PI / 2]} />)}
  </group>
);
const Lighthouse: React.FC = () => (
  <group>{[0, 1, 2, 3, 4, 5].map((i) => <Cyl key={i} r1={7 - i * 0.5} r2={6.5 - i * 0.5} h={5} c={i % 2 ? '#f4f0e0' : '#d84a4a'} p={[0, 2.5 + i * 5, 0]} seg={20} />)}
    <Cyl r1={4.4} h={3} c="#ffe8a0" p={[0, 32, 0]} seg={14} /><Cyl r1={5.2} r2={0.4} h={3.4} c="#4a4a52" p={[0, 35, 0]} seg={14} /></group>
);
const GatePlate: React.FC<{ f: number }> = ({ f }) => (
  <group><M p={[0, 3, 0]} s={[6, 6, 1]} c="#6a7078" /><Cyl r1={2.2} h={0.3} c="#f4f0e0" p={[0, 3.4, 0.6]} rot={[Math.PI / 2, 0, 0]} />
    <M p={[0, 4.2, 0.8]} s={[0.25, 1.8, 0.2]} c="#222" rot={[0, 0, f * 0.05]} /><M p={[0.6, 3.4, 0.8]} s={[1.3, 0.25, 0.2]} c="#d84a4a" rot={[0, 0, f * 0.012]} />
    <M p={[0, 0.5, 0]} s={[7, 1, 2]} c="#4a4f55" /></group>
);
const NeonSign: React.FC<{ text: string; color: string; w?: number; on?: number }> = ({ text, color, w = 12, on = 1 }) => (
  <group scale={[1, 1, 1]}>
    <M s={[w + 1, 3.6, 0.6]} c="#1a1620" /><M p={[0, 0, 0.32]} s={[w + 0.4, 3.3, 0.1]} c="#14101c" />
    <Txt text={text} w={w} h={3} color={on > 0.5 ? '#ffffff' : '#443a50'} p={[0, 0, 0.4]} glow={on > 0.5} font={140} /><M p={[0, -1.55, 0.4]} s={[w, 0.15, 0.1]} c={on > 0.5 ? color : '#2a2430'} emissive={on > 0.5 ? color : undefined} ei={1} /><M p={[0, 1.55, 0.4]} s={[w, 0.15, 0.1]} c={on > 0.5 ? color : '#2a2430'} emissive={on > 0.5 ? color : undefined} ei={1} />
  </group>
);
const Scissors: React.FC<{ snap?: number }> = ({ snap = 0 }) => (
  <group>{[1, -1].map((s) => (<group key={s} rotation={[0, 0, s * (0.5 - snap * 0.42)]}>
    <M p={[0, 3.2, 0]} s={[0.55, 6.4, 0.3]} c="#d8dce0" /><M p={[0, 6.6, 0]} s={[0.4, 1.6, 0.25]} c="#e8e8ee" />
    <mesh position={[0.1, -0.5, 0]} rotation={[0, 0, 0]}><torusGeometry args={[0.9, 0.3, 8, 16]} /><meshStandardMaterial color="#ff8a2a" /></mesh></group>))}</group>
);
const Bills: React.FC = () => (
  <group>{[0, 1, 2, 3, 4].map((i) => <M key={i} p={[0, 0.2 + i * 0.28, 0]} s={[2.4, 0.22, 3.2]} c="#f4f0e0" rot={[0, i * 0.12, 0]} />)}
    <Txt text="PAID" w={1.6} h={0.8} color="#d84a4a" p={[0, 1.65, 0]} rot={[-Math.PI / 2, 0, 0.2]} font={150} /></group>
);
const Log: React.FC<{ blink?: number; water?: boolean }> = ({ blink = 0, water = true }) => (
  <group>
    {water && <M p={[0, 0.3, 0]} s={[40, 0.4, 40]} c="#28483a" />}
    <Cyl r1={1.5} r2={1.3} h={10} c="#5a6a3a" p={[0, 1, 0]} rot={[Math.PI / 2, 0, 0]} seg={12} />
    {[-3, -1, 1, 3].map((z) => <M key={z} p={[0, 2.5, z]} s={[0.9, 0.7, 0.9]} c="#4a5a30" rot={[0, 0.4, 0.4]} />)}
    <M p={[0, 1.4, 5.8]} s={[2.2, 1.2, 2.6]} c="#566a36" />
    <Ball p={[-0.75, 2.2, 6.4]} r={0.55} c="#f4f0d0" /><Ball p={[0.75, 2.2, 6.4]} r={0.55} c="#f4f0d0" />
    <Ball p={[-0.75, 2.2, 6.8]} r={0.28} c="#111" /><Ball p={[0.75, 2.2, 6.8]} r={0.28} c="#111" />
    <M p={[-0.75, 2.35 + (1 - blink) * 0.0, 6.5]} s={[1.2, 0.2 + blink * 0.9, 1.2]} c="#566a36" /><M p={[0.75, 2.35, 6.5]} s={[1.2, 0.2 + blink * 0.9, 1.2]} c="#566a36" />
    <M p={[0, 0.9, 7.4]} s={[1.8, 0.5, 1.4]} c="#6a7a44" />
  </group>
);
const Digits: React.FC<{ text: string; f: number }> = ({ text, f }) => (
  <group>{text.split(' ').map((d, i) => <Txt key={i} text={d} w={5} h={2.4} color="#d8ff4a" p={[(i - (text.split(' ').length - 1) / 2) * 6.4, Math.sin(f / 18 + i) * 0.4, 0]} glow font={150} />)}</group>
);
const Pigeon: React.FC<{ flap?: number }> = ({ flap = 0 }) => (
  <group>
    <Ball p={[0, 0.5, 0]} r={0.7} c="#8a8e96" sc={[1, 0.85, 1.4]} /><Ball p={[0, 1.2, 0.8]} r={0.38} c="#7a7e86" /><M p={[0, 1.15, 1.25]} s={[0.15, 0.15, 0.35]} c="#ff9a4a" />
    <Ball p={[0.2, 1.3, 1.0]} r={0.07} c="#111" /><Ball p={[-0.2, 1.3, 1.0]} r={0.07} c="#111" />
    <M p={[0.7, 0.8 + flap * 0.5, 0]} s={[0.15, 0.9, 1.4]} c="#6a6e76" rot={[0, 0, -0.5 - flap]} /><M p={[-0.7, 0.8 + flap * 0.5, 0]} s={[0.15, 0.9, 1.4]} c="#6a6e76" rot={[0, 0, 0.5 + flap]} />
    <M p={[0, 0.4, -1.3]} s={[0.6, 0.12, 0.8]} c="#6a6e76" />
  </group>
);
const Bridge: React.FC<{ tight?: number }> = ({ tight = 1 }) => {
  const cab = useMemo(() => [-1, 1].map((sd) => { const c = new THREE.CatmullRomCurve3([new THREE.Vector3(-42, 20, sd * 6), new THREE.Vector3(-20, 8, sd * 6), new THREE.Vector3(0, 4.2, sd * 6), new THREE.Vector3(20, 8, sd * 6), new THREE.Vector3(42, 20, sd * 6)]); return new THREE.TubeGeometry(c, 40, 0.5, 8, false); }), []);
  return (
    <group>
      <M p={[0, 0.2, 0]} s={[96, 1, 14]} c="#c8c0b4" /><M p={[0, 1.3, 7.2]} s={[96, 1.6, 0.6]} c="#e8e0d0" /><M p={[0, 1.3, -7.2]} s={[96, 1.6, 0.6]} c="#e8e0d0" />
      {[-1, 1].map((e) => <group key={e}><M p={[e * 42, 11, 6]} s={[2.2, 22, 2.2]} c="#d8d0c0" /><M p={[e * 42, 11, -6]} s={[2.2, 22, 2.2]} c="#d8d0c0" /><M p={[e * 42, 21, 0]} s={[2.6, 2, 15]} c="#d8d0c0" /></group>)}
      {cab.map((g, i) => <mesh key={i} geometry={g} castShadow><meshStandardMaterial color="#e8e4dc" roughness={0.6} /></mesh>)}
      {[-30, -20, -10, 0, 10, 20, 30].map((x) => [-1, 1].map((sd) => <M key={`${x}${sd}`} p={[x, 5 + Math.abs(x) * 0.28, sd * 6]} s={[0.45, 8 + Math.abs(x) * 0.5 - 2, 0.45]} c="#d8d4cc" />))}
      <Cyl r1={0.9} h={0.7} c={tight ? '#4a9a5a' : '#d84a2a'} p={[-42, 5, 7.4]} rot={[Math.PI / 2, 0, 0]} seg={6} />
      <M p={[0, -2, 0]} s={[240, 1, 120]} c="#2a78b0" />
    </group>
  );
};
export const StoryProps: React.FC<{ specs?: PropSpec[]; W: (v: V3) => V3; frame: number }> = ({ specs, W, frame }) => (
  <>{(specs ?? []).map((p, i) => {
    const w = W([p.x, p.y ?? 0, p.z]); const a = p.a ?? {}; const f = frame;
    let node: React.ReactNode = null;
    switch (p.k) {
      case 'hatch': node = <Hatch n={a.n ?? 1} open={a.open ?? 0} wing={!!a.wing} />; break;
      case 'boat': node = <Boat name={a.name} c={a.c} />; break;
      case 'picnic': node = <Picnic c={a.c} />; break;
      case 'icetruck': node = <IceTruck />; break;
      case 'lighthouse': node = <Lighthouse />; break;
      case 'gateplate': node = <GatePlate f={f} />; break;
      case 'neon': node = <NeonSign text={a.text} color={a.color ?? '#ff2ad0'} w={a.w} on={a.on ?? 1} />; break;
      case 'scissors': node = <Scissors snap={a.snap ?? 0} />; break;
      case 'bills': node = <Bills />; break;
      case 'log': node = <Log blink={a.blink ?? 0} water={a.water !== false} />; break;
      case 'digits': node = <Digits text={a.text} f={f} />; break;
      case 'pigeon': node = <Pigeon flap={a.flap ?? 0} />; break;
      case 'bridge': node = <Bridge tight={a.tight ?? 1} />; break;
      case 'clipboard': node = <group><M s={[1.8, 2.4, 0.15]} c="#8a5a30" /><M p={[0, 0, 0.1]} s={[1.5, 2.0, 0.05]} c="#f4f0e0" /></group>; break;
      case 'box': node = <M s={a.bs ?? [1, 1, 1]} c={a.c ?? '#888'} />; break;
      default: break;
    }
    return <group key={i} position={w} rotation={[a.rx ?? 0, p.r ?? 0, a.rz ?? 0]} scale={p.s ?? 1}>{node}</group>;
  })}</>
);
