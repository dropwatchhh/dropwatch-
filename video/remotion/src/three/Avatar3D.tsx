import React, { useMemo } from 'react';
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import { Expr, faceTex, torsoTex, pocketTex } from './textures';

type V3 = [number, number, number];
const SKIN = '#e6ac88', HAIR = '#2a2523', JACKET = '#4a5230', PANTS = '#2f2d31', BOOT = '#5c3a28', SOLE = '#a8602e';

const RB: React.FC<{ s: V3; r: number; p: V3; color: string; rough?: number; clear?: number; rot?: V3; seg?: number }> = ({ s, r, p, color, rough = 0.55, clear = 0.0, rot = [0, 0, 0], seg = 5 }) => {
  const geo = useMemo(() => new RoundedBoxGeometry(s[0], s[1], s[2], seg, r), [s[0], s[1], s[2], r, seg]);
  return (
    <mesh geometry={geo} position={p} rotation={rot} castShadow receiveShadow>
      <meshPhysicalMaterial color={color} roughness={rough} metalness={0} clearcoat={clear} clearcoatRoughness={0.35} />
    </mesh>
  );
};
const Decal: React.FC<{ tex: THREE.Texture; w: number; h: number; p: V3; rot?: V3 }> = ({ tex, w, h, p, rot = [0, 0, 0] }) => (
  <mesh position={p} rotation={rot}>
    <planeGeometry args={[w, h]} />
    <meshStandardMaterial map={tex} transparent roughness={0.7} polygonOffset polygonOffsetFactor={-2} depthWrite={false} />
  </mesh>
);

// Origin = ground between the feet. Classic R6-style proportions, rounded edges, own design.
export const Avatar3D: React.FC<{ expr?: Expr; armL?: number; armR?: number; position?: V3; rotationY?: number; scale?: number; headYaw?: number }> = ({ expr = 'neutral', armL = 0.12, armR = -0.12, position = [0, 0, 0], rotationY = 0, scale = 1, headYaw = 0 }) => {
  const face = useMemo(() => faceTex(expr), [expr]);
  const torso = useMemo(() => torsoTex(), []);
  const pocket = useMemo(() => pocketTex(), []);
  const arm = (side: -1 | 1, rz: number) => (
    <group position={[side * 1.5, 4, 0]} rotation={[0, 0, rz]}>
      <RB s={[1, 1.55, 1]} r={0.14} p={[0, -0.78, 0]} color={JACKET} rough={0.7} />
      <RB s={[0.96, 0.55, 0.96]} r={0.16} p={[0, -1.77, 0]} color={SKIN} rough={0.5} clear={0.15} />
      {side === -1 && <mesh position={[-0.505, -0.45, 0]} rotation={[0, -Math.PI / 2, 0]}><planeGeometry args={[0.7, 0.55]} /><meshStandardMaterial color="#9a8a58" roughness={0.8} polygonOffset polygonOffsetFactor={-2} /></mesh>}
    </group>
  );
  return (
    <group position={position} rotation={[0, rotationY, 0]} scale={scale}>
      {/* legs + boots */}
      {[-0.5, 0.5].map((x) => (
        <group key={x}>
          <RB s={[1, 2, 1]} r={0.1} p={[x, 1.08, 0]} color={PANTS} rough={0.75} />
          <Decal tex={pocket} w={1} h={1} p={[x, 1.55, 0.506]} />
          <RB s={[1.04, 0.5, 1.14]} r={0.16} p={[x, 0.25, 0.05]} color={BOOT} rough={0.5} clear={0.2} />
          <RB s={[1.06, 0.14, 1.16]} r={0.06} p={[x, 0.07, 0.05]} color={SOLE} rough={0.8} />
        </group>
      ))}
      {/* torso */}
      <RB s={[2, 2, 1]} r={0.14} p={[0, 3, 0]} color={JACKET} rough={0.7} />
      <Decal tex={torso} w={2} h={2} p={[0, 3, 0.506]} />
      {arm(-1, armL)}{arm(1, armR)}
      {/* head: big rounded block, no neck */}
      <group position={[0, 4.78, 0]} rotation={[0, headYaw, 0]}>
        <RB s={[1.58, 1.54, 1.52]} r={0.34} p={[0, 0, 0]} color={SKIN} rough={0.42} clear={0.35} seg={8} />
        <Decal tex={face} w={1.3} h={1.3} p={[0, -0.02, 0.768]} />
        {/* chunky swept hair made of rounded lumps */}
        <RB s={[1.72, 0.46, 1.66]} r={0.2} p={[0, 0.74, -0.02]} color={HAIR} rough={0.45} clear={0.5} seg={6} />
        <RB s={[1.68, 0.95, 0.5]} r={0.2} p={[0, 0.2, -0.62]} color={HAIR} rough={0.5} clear={0.3} />
        <RB s={[0.26, 0.62, 1.12]} r={0.1} p={[-0.84, 0.36, 0.1]} color={HAIR} rough={0.5} />
        <RB s={[0.26, 0.62, 1.12]} r={0.1} p={[0.84, 0.36, 0.1]} color={HAIR} rough={0.5} />
        {[[-0.58, 0.9, 0.58, 0.6], [0.02, 1.0, 0.64, 0.64], [0.62, 0.88, 0.56, 0.6]].map(([x, y, z, w], i) => (
          <RB key={i} s={[w, 0.46, 0.54]} r={0.22} p={[x, y, z]} color={HAIR} rough={0.38} clear={0.7} seg={6} rot={[0.15, 0, (i - 1) * 0.12]} />
        ))}
        <RB s={[0.9, 0.38, 0.9]} r={0.2} p={[-0.2, 1.08, 0.25]} color={HAIR} rough={0.38} clear={0.7} seg={6} />
      </group>
    </group>
  );
};
