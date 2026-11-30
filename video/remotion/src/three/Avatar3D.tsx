import React, { useMemo } from 'react';
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import { Expr, faceTex, torsoTex, pocketTex } from './textures';

type V3 = [number, number, number];
export type Outfit = { skin: string; hair: string; hairStyle: 0 | 1 | 2; jacket: string; hoodie: string; pants: string; boots: string; patch?: string; sleeveBare?: boolean };
export const OUTFITS: Record<string, Outfit> = {
  field: { skin: '#e6ac88', hair: '#2a2523', hairStyle: 0, jacket: '#4a5230', hoodie: '#8a8a84', pants: '#2f2d31', boots: '#5c3a28' },
  wren: { skin: '#d9a07c', hair: '#4a2a1c', hairStyle: 2, jacket: '#2f6a6a', hoodie: '#e8e0cc', pants: '#2a3446', boots: '#2a2220', patch: '#e8c34a' },
  jonah: { skin: '#b9825c', hair: '#1c1614', hairStyle: 1, jacket: '#2f4a6a', hoodie: '#c8c0b0', pants: '#3a3a3a', boots: '#6a4a32', patch: '#d84a3a' },
  arlo: { skin: '#f0c3a0', hair: '#a8782a', hairStyle: 0, jacket: '#6a5a3a', hoodie: '#3a5a4a', pants: '#2a2a30', boots: '#4a3022', patch: '#4a8ad8' },
  priya: { skin: '#a8714c', hair: '#14100e', hairStyle: 2, jacket: '#3a2f4a', hoodie: '#e0b04a', pants: '#2a2a2e', boots: '#1e1a1a', patch: '#d84a8a' },
  sam: { skin: '#e8b898', hair: '#6a3a1c', hairStyle: 1, jacket: '#3a6a4a', hoodie: '#c8d0d8', pants: '#2e3a52', boots: '#3a2a22', patch: '#2a8a5a' },
  kid: { skin: '#e8b898', hair: '#3a2a1c', hairStyle: 1, jacket: '#5a7a9a', hoodie: '#e8e0d0', pants: '#3a4a6a', boots: '#5a3a28' },
  ghoul: { skin: '#b8b0a8', hair: '#1a1816', hairStyle: 1, jacket: '#2a2a2a', hoodie: '#555', pants: '#222', boots: '#111' },
};

const RB: React.FC<{ s: V3; r: number; p: V3; color: string; rough?: number; clear?: number; rot?: V3; seg?: number }> = ({ s, r, p, color, rough = 0.55, clear = 0.0, rot = [0, 0, 0], seg = 5 }) => {
  const geo = useMemo(() => new RoundedBoxGeometry(s[0], s[1], s[2], seg, r), [s[0], s[1], s[2], r, seg]);
  return (<mesh geometry={geo} position={p} rotation={rot} castShadow receiveShadow><meshPhysicalMaterial color={color} roughness={rough} metalness={0} clearcoat={clear} clearcoatRoughness={0.35} /></mesh>);
};
const Decal: React.FC<{ tex: THREE.Texture; w: number; h: number; p: V3 }> = ({ tex, w, h, p }) => (
  <mesh position={p}><planeGeometry args={[w, h]} /><meshStandardMaterial map={tex} transparent roughness={0.7} polygonOffset polygonOffsetFactor={-2} depthWrite={false} /></mesh>
);

export type Anim = 'idle' | 'walk' | 'run' | 'freeze' | 'reach' | 'cower' | 'point' | 'hold' | 'wave';
// Origin = ground between feet. Classic R6-style proportions, rounded edges, own design.
export const Avatar3D: React.FC<{ outfit?: Outfit | string; expr?: Expr; anim?: Anim; t?: number; position?: V3; rotationY?: number; scale?: number; headYaw?: number; headPitch?: number }> = ({ outfit = 'field', expr = 'neutral', anim = 'idle', t = 0, position = [0, 0, 0], rotationY = 0, scale = 1, headYaw = 0, headPitch = 0 }) => {
  const o: Outfit = typeof outfit === 'string' ? OUTFITS[outfit] || OUTFITS.field : outfit;
  const face = useMemo(() => faceTex(expr), [expr]);
  const torso = useMemo(() => torsoTex(o.hoodie, o.patch), [o.hoodie, o.patch]);
  const pocket = useMemo(() => pocketTex(), []);
  // procedural animation (all angles in radians)
  const sw = anim === 'walk' ? Math.sin(t * 6.2) * 0.62 : anim === 'run' ? Math.sin(t * 11) * 1.0 : 0;
  const idle = Math.sin(t * 1.6) * 0.03;
  let aL = 0.12 + idle, aR = -0.12 - idle, lL = 0, lR = 0, bob = 0, lean = 0, zA = 0;
  if (anim === 'walk' || anim === 'run') { aL = -sw * 0.9; aR = sw * 0.9; lL = sw; lR = -sw; bob = Math.abs(Math.cos(t * (anim === 'run' ? 11 : 6.2))) * (anim === 'run' ? 0.18 : 0.08); lean = anim === 'run' ? -0.18 : 0; }
  if (anim === 'freeze') { aL = 0.02; aR = -0.02; }
  if (anim === 'reach') { aL = -1.5; aR = -1.45; }   // arms forward
  if (anim === 'cower') { aL = -1.9; aR = -1.9; lean = 0.2; zA = 0.0; }
  if (anim === 'point') { aL = 0.1; aR = -1.55; }
  if (anim === 'hold') { aL = 0.1; aR = -0.7; }
  if (anim === 'wave') { aL = 0.1; aR = -2.7 + Math.sin(t * 8) * 0.35; }
  const armX = (side: -1 | 1, rx: number) => (
    <group position={[side * 1.5, 4, 0]} rotation={[rx, 0, side * (anim === 'reach' || anim === 'cower' || anim === 'point' ? 0.08 : 0.1)]}>
      <RB s={[1, 1.55, 1]} r={0.14} p={[0, -0.78, 0]} color={o.jacket} rough={0.7} />
      <RB s={[0.96, 0.55, 0.96]} r={0.16} p={[0, -1.77, 0]} color={o.skin} rough={0.5} clear={0.15} />
    </group>
  );
  return (
    <group position={[position[0], position[1] + bob, position[2]]} rotation={[lean, rotationY, 0]} scale={scale}>
      {[-0.5, 0.5].map((x, i) => (
        <group key={x} position={[x, 2, 0]} rotation={[i === 0 ? lL : lR, 0, 0]}>
          <RB s={[1, 2, 1]} r={0.1} p={[0, -0.92, 0]} color={o.pants} rough={0.75} />
          <Decal tex={pocket} w={1} h={1} p={[0, -0.45, 0.506]} />
          <RB s={[1.04, 0.5, 1.14]} r={0.16} p={[0, -1.75, 0.05]} color={o.boots} rough={0.5} clear={0.2} />
          <RB s={[1.06, 0.14, 1.16]} r={0.06} p={[0, -1.93, 0.05]} color="#a8602e" rough={0.8} />
        </group>
      ))}
      <RB s={[2, 2, 1]} r={0.14} p={[0, 3, 0]} color={o.jacket} rough={0.7} />
      <Decal tex={torso} w={2} h={2} p={[0, 3, 0.506]} />
      {armX(-1, aL)}{armX(1, aR)}
      <group position={[0, 4.78, 0]} rotation={[headPitch, headYaw, 0]}>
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
      </group>
    </group>
  );
};
