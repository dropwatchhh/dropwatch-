import React, { useMemo } from 'react';
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import { Expr, FaceOpt, faceTex, torsoTex, pocketTex } from './textures';

type V3 = [number, number, number];
export type Outfit = { skin: string; hair: string; hairStyle: 0 | 1 | 2 | 3 | 4 | 5; face?: FaceOpt; lashes?: boolean; jacket: string; hoodie: string; pants: string; boots: string; patch?: string; sleeveBare?: boolean; acc?: ('shades' | 'cap' | 'sunhat' | 'bun' | 'headband' | 'beanie' | 'tophat' | 'glasses' | 'labcoat')[]; vest?: string; shorts?: boolean };

export const OUTFITS: Record<string, Outfit> = {
  field: { skin: '#e6ac88', hair: '#2a2523', hairStyle: 0, jacket: '#4a5230', hoodie: '#8a8a84', pants: '#2f2d31', boots: '#5c3a28' },
  wren: { skin: '#d9a07c', hair: '#4a2a1c', hairStyle: 2, jacket: '#2f6a6a', hoodie: '#e8e0cc', pants: '#2a3446', boots: '#2a2220', patch: '#e8c34a' },
  jonah: { skin: '#b9825c', hair: '#1c1614', hairStyle: 1, jacket: '#2f4a6a', hoodie: '#c8c0b0', pants: '#3a3a3a', boots: '#6a4a32', patch: '#d84a3a' },
  arlo: { skin: '#f0c3a0', hair: '#a8782a', hairStyle: 0, jacket: '#6a5a3a', hoodie: '#3a5a4a', pants: '#2a2a30', boots: '#4a3022', patch: '#4a8ad8' },
  priya: { skin: '#a8714c', hair: '#14100e', hairStyle: 2, jacket: '#3a2f4a', hoodie: '#e0b04a', pants: '#2a2a2e', boots: '#1e1a1a', patch: '#d84a8a' },
  sam: { skin: '#e8b898', hair: '#6a3a1c', hairStyle: 1, jacket: '#3a6a4a', hoodie: '#c8d0d8', pants: '#2e3a52', boots: '#3a2a22', patch: '#2a8a5a' },
  kid: { skin: '#e8b898', hair: '#3a2a1c', hairStyle: 1, jacket: '#5a7a9a', hoodie: '#e8e0d0', pants: '#3a4a6a', boots: '#5a3a28' },
  surf: { skin: '#c88a62', hair: '#d8b058', hairStyle: 3, jacket: '#e8604a', hoodie: '#f4f0e0', pants: '#2a9ab8', boots: '#e8e0d0', patch: '#ffd23a', sleeveBare: true, shorts: true, acc: ['shades'], vest: '#18b8c8' },
  neon: { skin: '#a8714c', hair: '#ff4ad0', hairStyle: 4, jacket: '#2a2a46', hoodie: '#18e8ff', pants: '#1e1e30', boots: '#f4f4f0', patch: '#ff4ad0', acc: ['shades', 'headband'], vest: '#7a3ad8' },
  bayou: { skin: '#8a5a3c', hair: '#1c1614', hairStyle: 2, jacket: '#6a7a3a', hoodie: '#e8d878', pants: '#4a4a30', boots: '#3a2a1a', patch: '#e8c34a', acc: ['sunhat'], vest: '#8a6a3a' },
  harbor: { skin: '#f0c3a0', hair: '#7a3a1c', hairStyle: 4, jacket: '#e8884a', hoodie: '#3a6a8a', pants: '#e8dcc0', boots: '#6a4a32', patch: '#f4f0e0', acc: ['cap'], vest: '#2f4a6a', shorts: true },
  // ---- leads (consistent in every video). Rico skin is one medium-brown tone; lighting changes how it reads.
  nova1: { skin: '#e2a67e', hair: '#2a1710', hairStyle: 5, jacket: '#f4f0e6', hoodie: '#18b8c8', pants: '#e8dcc0', boots: '#f4f0e0', patch: '#ff6a8a', sleeveBare: true, shorts: true, acc: ['shades'], vest: '#ff6a8a', face: { lash: true, iris: '#3a2412', lip: '#c8505a' } },
  nova2: { skin: '#e2a67e', hair: '#2a1710', hairStyle: 2, jacket: '#2a2a46', hoodie: '#ff4ad0', pants: '#1e1e30', boots: '#f4f4f0', patch: '#18e8ff', vest: '#7a3ad8', acc: ['headband'], face: { lash: true, iris: '#3a2412', lip: '#d8386a' } },
  nova3: { skin: '#e2a67e', hair: '#2a1710', hairStyle: 4, jacket: '#6a7a3a', hoodie: '#e8d878', pants: '#4a4a30', boots: '#3a2a1a', patch: '#e8c34a', vest: '#8a6a3a', face: { lash: true, iris: '#3a2412', lip: '#b8484e' } },
  rico1: { skin: '#a8714c', hair: '#14100e', hairStyle: 1, jacket: '#f4f0e6', hoodie: '#2a9ab8', pants: '#e8dcc0', boots: '#f4f0e0', patch: '#ffd23a', sleeveBare: true, shorts: true, acc: ['shades'], vest: '#e8604a', face: { iris: '#2a1810' } },
  rico2: { skin: '#a8714c', hair: '#14100e', hairStyle: 0, jacket: '#1e1e30', hoodie: '#18e8ff', pants: '#2a2a46', boots: '#f4f4f0', patch: '#ff4ad0', vest: '#7a3ad8', acc: ['beanie'], face: { iris: '#2a1810' } },
  rico3: { skin: '#a8714c', hair: '#14100e', hairStyle: 1, jacket: '#2f4a6a', hoodie: '#e8e0cc', pants: '#3a3a3a', boots: '#6a4a32', patch: '#d84a3a', vest: '#8a6a3a', acc: ['cap'], face: { iris: '#2a1810' } },
  calder: { skin: '#d8a888', hair: '#6a6a6e', hairStyle: 1, jacket: '#4a5a6a', hoodie: '#e8e8e0', pants: '#2a2e3a', boots: '#2a2220', patch: '#d8b848', acc: ['cap'], vest: '#2a3446' },
  voss: { skin: '#e8c0a0', hair: '#8a6a3a', hairStyle: 1, jacket: '#8a5a3a', hoodie: '#e8e0cc', pants: '#4a4a52', boots: '#3a2a22', patch: '#d8a848', acc: ['glasses'], vest: '#6a4a2a' },
  pike: { skin: '#c89878', hair: '#3a2a1c', hairStyle: 1, jacket: '#6a7040', hoodie: '#a89868', pants: '#4a4a2e', boots: '#3a2a18', patch: '#d8c868', acc: ['sunhat'] },
  okafor: { skin: '#7a4e34', hair: '#14100e', hairStyle: 3, jacket: '#f4f4f0', hoodie: '#e8f0f0', pants: '#3a4a5a', boots: '#e8e8e0', patch: '#18b8b0', face: { lash: true, iris: '#2a1810', lip: '#a8484a' } },
  mayor: { skin: '#e0b090', hair: '#8a8a8e', hairStyle: 1, jacket: '#2a2a4a', hoodie: '#f4f0e6', pants: '#2a2a3a', boots: '#1e1a1a', patch: '#d84a4a', acc: ['tophat'], vest: '#8a2a2a' },
  ghoul: { skin: '#b8b0a8', hair: '#1a1816', hairStyle: 1, jacket: '#2a2a2a', hoodie: '#555', pants: '#222', boots: '#111' },
};

const RB: React.FC<{ s: V3; r: number; p: V3; color: string; rough?: number; clear?: number; rot?: V3; seg?: number }> = ({ s, r, p, color, rough = 0.55, clear = 0.0, rot = [0, 0, 0], seg = 5 }) => {
  const geo = useMemo(() => new RoundedBoxGeometry(s[0], s[1], s[2], seg, r), [s[0], s[1], s[2], r, seg]);
  return (<mesh geometry={geo} position={p} rotation={rot} castShadow receiveShadow><meshPhysicalMaterial color={color} roughness={rough} metalness={0} clearcoat={clear} clearcoatRoughness={0.35} /></mesh>);
};
const Decal: React.FC<{ tex: THREE.Texture; w: number; h: number; p: V3 }> = ({ tex, w, h, p }) => (
  <mesh position={p}><planeGeometry args={[w, h]} /><meshStandardMaterial map={tex} transparent roughness={0.7} polygonOffset polygonOffsetFactor={-2} depthWrite={false} /></mesh>
);

export type Anim = 'idle' | 'walk' | 'run' | 'freeze' | 'reach' | 'cower' | 'point' | 'hold' | 'wave' | 'talk' | 'think' | 'shrug';
// Origin = ground between feet. Classic R6-style proportions, rounded edges, own design.
export const Avatar3D: React.FC<{ outfit?: Outfit | string; expr?: Expr; anim?: Anim; t?: number; position?: V3; rotationY?: number; scale?: number; headYaw?: number; headPitch?: number; speed?: number; talking?: boolean }> = ({ outfit = 'field', expr = 'neutral', anim = 'idle', t = 0, position = [0, 0, 0], rotationY = 0, scale = 1, headYaw = 0, headPitch = 0, speed, talking = false }) => {
  const o: Outfit = typeof outfit === 'string' ? OUTFITS[outfit] || OUTFITS.field : outfit;
  // blink every ~3.4 s (0.14 s), staggered per character by t offset
  const blinkNow = ((t * 1000 + 700) % (3400 + (Math.floor(t / 3.4) % 3) * 500)) < 140 && expr !== 'fear' && expr !== 'shock';
  const fo: FaceOpt = { ...(o.face ?? {}), blink: blinkNow };
  const face = useMemo(() => faceTex(expr, fo), [expr, blinkNow, o.face?.lash, o.face?.iris, o.face?.brow, o.face?.lip]);
  const torso = useMemo(() => torsoTex(o.hoodie, o.patch), [o.hoodie, o.patch]);
  const pocket = useMemo(() => pocketTex(), []);
  // procedural animation (all angles in radians)
  // cadence follows travel speed (stride ~4.6 walking / ~6.7 running world units per cycle) so feet do not slide
  const wW = speed ? Math.min(9, Math.max(3.2, 1.366 * speed / scale)) : 6.2, wR = speed ? Math.min(13, Math.max(8, 0.94 * speed / scale)) : 11;
  const kW = speed ? Math.min(1, (2 * Math.PI * speed) / (wW * 4.6 * scale)) : 1, kR = speed ? Math.min(1, (2 * Math.PI * speed) / (wR * 6.7 * scale)) : 1;
  const sw = anim === 'walk' ? Math.sin(t * wW) * 0.62 * kW : anim === 'run' ? Math.sin(t * wR) * 1.0 * kR : 0;
  const idle = Math.sin(t * 1.6) * 0.03;
  let aL = 0.12 + idle, aR = -0.12 - idle, lL = 0, lR = 0, bob = 0, lean = 0, zA = 0;
  if (anim === 'walk' || anim === 'run') { aL = -sw * 0.9; aR = sw * 0.9; lL = sw; lR = -sw; bob = Math.abs(Math.cos(t * (anim === 'run' ? wR : wW))) * (anim === 'run' ? 0.18 * kR : 0.08 * kW); lean = anim === 'run' ? -0.18 : 0; }
  if (anim === 'freeze') { aL = 0.02; aR = -0.02; }
  if (anim === 'reach') { aL = -1.5; aR = -1.45; }   // arms forward
  if (anim === 'cower') { aL = -1.9; aR = -1.9; lean = 0.2; zA = 0.0; }
  if (anim === 'point') { aL = 0.1; aR = -1.55; }
  if (anim === 'hold') { aL = 0.1; aR = -0.7; }
  if (anim === 'talk') { aL = 0.1 + Math.sin(t * 2.1) * 0.25; aR = -0.55 + Math.sin(t * 3.3) * 0.5 + Math.sin(t * 1.1) * 0.2; }
  if (anim === 'think') { aL = 0.1; aR = -2.3 + Math.sin(t * 1.3) * 0.05; }
  if (anim === 'shrug') { aL = -0.5; aR = -0.5; bob = 0.12 + Math.sin(t * 2) * 0.03; }
  if (anim === 'wave') { aL = 0.1; aR = -2.7 + Math.sin(t * 8) * 0.35; }
  const armX = (side: -1 | 1, rx: number) => (
    <group position={[side * 1.5, 4, 0]} rotation={[rx, 0, side * (anim === 'reach' || anim === 'cower' || anim === 'point' ? 0.08 : 0.1)]}>
      <RB s={[1, 1.55, 1]} r={0.14} p={[0, -0.78, 0]} color={o.sleeveBare ? o.skin : o.jacket} rough={0.7} />
      <RB s={[0.96, 0.55, 0.96]} r={0.16} p={[0, -1.77, 0]} color={o.skin} rough={0.5} clear={0.15} />
    </group>
  );
  return (
    <group position={[position[0], position[1] + bob, position[2]]} rotation={[lean, rotationY, 0]} scale={scale}>
      {[-0.5, 0.5].map((x, i) => (
        <group key={x} position={[x, 2, 0]} rotation={[i === 0 ? lL : lR, 0, 0]}>
          <RB s={[1, 2, 1]} r={0.1} p={[0, -0.92, 0]} color={o.pants} rough={0.75} />
          <Decal tex={pocket} w={1} h={1} p={[0, -0.45, 0.506]} />
          {o.shorts && <RB s={[1.02, 1.0, 1.02]} r={0.1} p={[0, -1.4, 0]} color={o.skin} rough={0.5} />}
          <RB s={[1.04, 0.5, 1.14]} r={0.16} p={[0, -1.75, 0.05]} color={o.boots} rough={0.5} clear={0.2} />
          <RB s={[1.06, 0.14, 1.16]} r={0.06} p={[0, -1.93, 0.05]} color="#a8602e" rough={0.8} />
        </group>
      ))}
      <RB s={[2, 2, 1]} r={0.14} p={[0, 3, 0]} color={o.jacket} rough={0.7} />
      <Decal tex={torso} w={2} h={2} p={[0, 3, 0.506]} />
      {o.vest && [-1, 1].map((sd) => (<RB key={`v${sd}`} s={[0.62, 2.04, 1.1]} r={0.12} p={[sd * 0.72, 3, 0]} color={o.vest!} rough={0.65} />))}
      {armX(-1, aL)}{armX(1, aR)}
      <group position={[0, 4.78, 0]} rotation={[headPitch + Math.sin(t * 0.9) * 0.025 + (talking ? Math.sin(t * 5.2) * 0.04 : 0), headYaw + Math.sin(t * 0.55) * 0.07 + (anim === 'walk' || anim === 'run' ? 0 : Math.sin(t * 0.23) * 0.05), Math.sin(t * 0.4) * 0.015]}>
        <RB s={[1.58, 1.54, 1.52]} r={0.34} p={[0, 0, 0]} color={o.skin} rough={0.42} clear={0.35} seg={8} />
        <Decal tex={face} w={1.3} h={1.3} p={[0, -0.02, 0.768]} />
        <RB s={[1.72, 0.46, 1.66]} r={0.2} p={[0, 0.74, -0.02]} color={o.hair} rough={0.45} clear={0.5} seg={6} />
        <RB s={[1.68, 0.95, 0.5]} r={0.2} p={[0, 0.2, -0.62]} color={o.hair} rough={0.5} clear={0.3} />
        <RB s={[0.26, 0.62, 1.12]} r={0.1} p={[-0.84, 0.36, 0.1]} color={o.hair} rough={0.5} />
        <RB s={[0.26, 0.62, 1.12]} r={0.1} p={[0.84, 0.36, 0.1]} color={o.hair} rough={0.5} />
        {o.hairStyle !== 1 && [[-0.58, 0.9, 0.58, 0.6], [0.02, 1.0, 0.64, 0.64], [0.62, 0.88, 0.56, 0.6]].map(([x, y, z, w], i) => (
          <RB key={i} s={[w, 0.46, 0.54]} r={0.22} p={[x, y, z]} color={o.hair} rough={0.38} clear={0.7} seg={6} rot={[0.15, 0, (i - 1) * 0.12]} />
        ))}
        {o.hairStyle === 0 && <RB s={[0.9, 0.38, 0.9]} r={0.2} p={[-0.2, 1.08, 0.25]} color={o.hair} rough={0.38} clear={0.7} seg={6} />}
        {o.hairStyle === 2 && (<group><RB s={[0.34, 2.2, 1.0]} r={0.14} p={[-0.9, -0.5, -0.1]} color={o.hair} rough={0.45} clear={0.4} /><RB s={[0.34, 2.2, 1.0]} r={0.14} p={[0.9, -0.5, -0.1]} color={o.hair} rough={0.45} clear={0.4} /><RB s={[1.8, 1.8, 0.4]} r={0.14} p={[0, -0.3, -0.85]} color={o.hair} rough={0.5} /></group>)}
        {o.hairStyle === 1 && <RB s={[1.6, 0.34, 1.0]} r={0.14} p={[0, 0.6, 0.56]} color={o.hair} rough={0.45} clear={0.5} />}
        {o.hairStyle === 5 && (<group><RB s={[0.7, 2.0, 0.6]} r={0.25} p={[0, -0.3, -1.0]} color={o.hair} rough={0.4} clear={0.6} seg={7} rot={[0.18 + Math.sin(t * 2.2) * 0.05, 0, 0]} /><RB s={[0.5, 0.5, 0.5]} r={0.2} p={[0, 0.55, -0.85]} color={o.hair} rough={0.5} /></group>)}
        {o.hairStyle === 3 && <RB s={[2.05, 1.1, 2.0]} r={0.5} p={[0, 0.85, -0.05]} color={o.hair} rough={0.4} clear={0.6} seg={8} />}
        {o.hairStyle === 4 && (<group><RB s={[0.75, 0.75, 0.75]} r={0.3} p={[0, 1.35, -0.35]} color={o.hair} rough={0.4} clear={0.6} seg={8} /></group>)}
        {o.acc?.includes('shades') && (<group><RB s={[0.56, 0.3, 0.1]} r={0.05} p={[-0.34, 0.1, 0.8]} color="#14121a" rough={0.15} clear={1} /><RB s={[0.56, 0.3, 0.1]} r={0.05} p={[0.34, 0.1, 0.8]} color="#14121a" rough={0.15} clear={1} /><RB s={[0.3, 0.07, 0.08]} r={0.03} p={[0, 0.14, 0.8]} color="#14121a" /></group>)}
        {o.acc?.includes('cap') && (<group><RB s={[1.78, 0.55, 1.75]} r={0.22} p={[0, 0.78, 0]} color="#e8e0d0" rough={0.6} /><RB s={[1.3, 0.1, 0.8]} r={0.04} p={[0, 0.62, 1.05]} color="#d84a3a" rough={0.6} /></group>)}
        {o.acc?.includes('sunhat') && (<group><RB s={[2.7, 0.14, 2.7]} r={0.06} p={[0, 0.72, 0]} color="#d8b868" rough={0.8} /><RB s={[1.5, 0.55, 1.5]} r={0.2} p={[0, 1.0, 0]} color="#d8b868" rough={0.8} /><RB s={[1.54, 0.14, 1.54]} r={0.05} p={[0, 0.86, 0]} color="#c0392b" rough={0.6} /></group>)}
        {o.acc?.includes('tophat') && (<group><RB s={[2.4, 0.18, 2.4]} r={0.06} p={[0, 0.75, 0]} color="#1e1e32" rough={0.5} /><RB s={[1.6, 1.4, 1.6]} r={0.1} p={[0, 1.5, 0]} color="#1e1e32" rough={0.5} /><RB s={[1.64, 0.22, 1.64]} r={0.05} p={[0, 1.0, 0]} color="#d84a4a" rough={0.5} /></group>)}
        {o.acc?.includes('glasses') && (<group><RB s={[0.6, 0.5, 0.08]} r={0.04} p={[-0.34, 0.1, 0.8]} color="#2a2a30" rough={0.3} clear={0.8} /><RB s={[0.6, 0.5, 0.08]} r={0.04} p={[0.34, 0.1, 0.8]} color="#2a2a30" rough={0.3} clear={0.8} /><RB s={[0.46, 0.36, 0.1]} r={0.04} p={[-0.34, 0.1, 0.82]} color="#bfe8f4" rough={0.1} /><RB s={[0.46, 0.36, 0.1]} r={0.04} p={[0.34, 0.1, 0.82]} color="#bfe8f4" rough={0.1} /></group>)}
        {o.acc?.includes('headband') && <RB s={[1.66, 0.2, 1.6]} r={0.06} p={[0, 0.5, 0]} color="#ff4ad0" rough={0.4} clear={0.8} />}
        {o.acc?.includes('beanie') && <RB s={[1.72, 0.7, 1.7]} r={0.3} p={[0, 0.7, 0]} color="#3a4a6a" rough={0.9} />}
      </group>
    </group>
  );
};
