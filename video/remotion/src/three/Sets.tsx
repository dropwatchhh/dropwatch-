import React, { useLayoutEffect, useMemo, useRef } from 'react';
import * as THREE from 'three';
import { random } from 'remotion';
import { Root } from './World';
import { wallTex, woodTex, tileTex } from './textures';

type V3 = [number, number, number];
const Bx: React.FC<{ s: V3; p: V3; color?: string; map?: THREE.Texture; rough?: number; emissive?: string; ei?: number; rot?: V3 }> = ({ s, p, color = '#fff', map, rough = 0.85, emissive, ei = 0, rot }) => (
  <mesh position={p} rotation={rot} castShadow receiveShadow><boxGeometry args={s} /><meshStandardMaterial color={color} map={map} roughness={rough} emissive={emissive} emissiveIntensity={ei} /></mesh>
);

// ---------------- ROOMS ----------------
export type RoomKind = 'basement' | 'bedroom' | 'kitchen';
export const Room: React.FC<{ kind: RoomKind; frame?: number }> = ({ kind, frame = 0 }) => {
  const pal = kind === 'basement' ? { wall: '#6d6a62', floor: '#4a4742', ceil: '#3d3a35' } : kind === 'kitchen' ? { wall: '#8a7a5a', floor: '#5a4a38', ceil: '#6a6050' } : { wall: '#6a4a52', floor: '#4a3228', ceil: '#5a4048' };
  const wt = useMemo(() => wallTex(pal.wall, [4, 2]), [pal.wall]);
  const ft = useMemo(() => (kind === 'basement' ? wallTex(pal.floor, [6, 6]) : woodTex([5, 5])), [kind]);
  const flick = 0.85 + 0.15 * Math.sin(frame * 0.9) * Math.sin(frame * 0.37);
  return (
    <group>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, 0]} receiveShadow><planeGeometry args={[34, 34]} /><meshStandardMaterial map={ft} color={kind === 'basement' ? '#fff' : '#b8a090'} roughness={0.5} /></mesh>
      <Bx s={[34, 0.5, 34]} p={[0, 14, 0]} color={pal.ceil} />
      <Bx s={[0.5, 14, 34]} p={[-17, 7, 0]} map={wt} /><Bx s={[0.5, 14, 34]} p={[17, 7, 0]} map={wt} />
      <Bx s={[34, 14, 0.5]} p={[0, 7, -17]} map={wt} /><Bx s={[34, 14, 0.5]} p={[0, 7, 17]} map={wt} />
      <Bx s={[34, 0.7, 0.5]} p={[0, 0.35, -16.6]} color="#2a2220" />
      {/* hanging bulb */}
      <mesh position={[0, 11, -2]}><sphereGeometry args={[0.55, 14, 10]} /><meshStandardMaterial color="#fff" emissive="#ffe6b8" emissiveIntensity={5 * flick} /></mesh>
      <Bx s={[0.06, 3, 0.06]} p={[0, 12.5, -2]} color="#111" />
      <pointLight position={[0, 10.2, -2]} intensity={620 * flick} distance={55} color="#ffdcae" decay={2} castShadow shadow-mapSize={[1024, 1024]} shadow-bias={-0.0006} />
      {kind === 'basement' && (<group>
        <mesh position={[-11, 5, -12]} castShadow><cylinderGeometry args={[2.6, 2.6, 10, 18]} /><meshStandardMaterial color="#3a3836" roughness={0.45} metalness={0.4} /></mesh>
        {[0, 1, 2].map((i) => <Bx key={i} s={[3.4, 3, 3.4]} p={[10 + (i % 2) * 1.2, 1.5 + Math.floor(i / 2) * 3, -13 + i * 0.4]} color="#8a6a42" rough={0.8} />)}
        <Bx s={[10, 0.4, 3]} p={[-6, 6, 15]} color="#4a3a2a" /><Bx s={[10, 0.4, 3]} p={[-6, 9, 15]} color="#4a3a2a" />
        {[0, 1, 2, 3, 4, 5].map((i) => <Bx key={`st${i}`} s={[5, 0.5, 1.4]} p={[13, 0.4 + i * 1.5, 4 - i * 1.4]} color="#5a4a3a" />)}
        <mesh position={[0, 6.2, -16.7]}><planeGeometry args={[7, 8]} /><meshStandardMaterial color="#ff2a10" emissive="#ff1a08" emissiveIntensity={2.6 + Math.sin(frame * 0.25) * 0.4} /></mesh>
        <pointLight position={[0, 6, -14]} intensity={380} distance={30} color="#ff3a1a" decay={2} />
        <Root pts={[[-3, 2, -16.2], [-2, 6, -15], [-4, 11, -14.5]]} r0={0.8} r1={0.4} /><Root pts={[[3.2, 1, -16.2], [2.4, 6, -15.2], [4, 12, -14.6]]} r0={0.9} r1={0.4} />
      </group>)}
      {kind === 'bedroom' && (<group>
        <Bx s={[8, 2.2, 14]} p={[-11, 1.1, -8]} color="#6a4a3a" /><Bx s={[7.4, 1, 13]} p={[-11, 2.6, -8]} color="#7a3a3a" rough={0.9} /><Bx s={[5, 0.9, 2.4]} p={[-11, 3.4, -13]} color="#e0d8c8" />
        <Bx s={[3, 3.2, 3]} p={[-5, 1.6, -14]} color="#5a3a28" />
        <mesh position={[-5, 4.4, -14]}><cylinderGeometry args={[1, 1.3, 1.6, 14]} /><meshStandardMaterial color="#ffd49a" emissive="#ffb766" emissiveIntensity={2.2} /></mesh>
        <pointLight position={[-5, 4.6, -13]} intensity={160} distance={26} color="#ffb870" decay={2} />
        <mesh position={[8, 8, -16.7]}><planeGeometry args={[7, 6]} /><meshStandardMaterial color="#d8301a" emissive="#b81808" emissiveIntensity={1.8} /></mesh>
        <Bx s={[7.6, 0.4, 0.5]} p={[8, 11, -16.5]} color="#e8d6cc" /><Bx s={[7.6, 0.4, 0.5]} p={[8, 5, -16.4]} color="#e8d6cc" /><Bx s={[0.4, 6, 0.5]} p={[4.2, 8, -16.5]} color="#e8d6cc" /><Bx s={[0.4, 6, 0.5]} p={[11.8, 8, -16.5]} color="#e8d6cc" /><Bx s={[0.3, 6, 0.4]} p={[8, 8, -16.4]} color="#e8d6cc" />
        <Root pts={[[6, 3, -17.6], [8, 8, -17.2], [11, 12, -17.4]]} r0={0.8} r1={0.5} />
        <Bx s={[4.2, 10, 0.6]} p={[12, 5, 16.5]} color="#4a2a22" /><Bx s={[4.8, 0.5, 0.8]} p={[12, 10.2, 16.5]} color="#e8d6cc" />
      </group>)}
      {kind === 'kitchen' && (<group>
        <Bx s={[10, 0.7, 6]} p={[0, 3.6, -6]} map={woodTex([2, 1])} /><Bx s={[0.8, 3.4, 0.8]} p={[-4.2, 1.7, -4]} color="#5a3a28" /><Bx s={[0.8, 3.4, 0.8]} p={[4.2, 1.7, -4]} color="#5a3a28" /><Bx s={[0.8, 3.4, 0.8]} p={[-4.2, 1.7, -8]} color="#5a3a28" /><Bx s={[0.8, 3.4, 0.8]} p={[4.2, 1.7, -8]} color="#5a3a28" />
        {[[-3, -2.2], [3, -2.2], [-3, -9.8], [3, -9.8]].map(([x, z], i) => <group key={i}><Bx s={[2.2, 0.4, 2.2]} p={[x, 2.2, z]} color="#6a4a34" /><Bx s={[2.2, 2.6, 0.3]} p={[x, 3.6, z + (z < -6 ? -1 : 1)]} color="#6a4a34" /></group>)}
        <Bx s={[5, 11, 4]} p={[-13, 5.5, -13]} color="#c8c2b4" rough={0.35} />
        <mesh position={[12.5, 8, -16.7]}><planeGeometry args={[7, 6]} /><meshStandardMaterial color="#d8301a" emissive="#b81808" emissiveIntensity={1.8} /></mesh>
        <Root pts={[[10, 3, -17.6], [12, 8, -17.2], [15, 12, -17.4]]} r0={0.8} r1={0.5} />
      </group>)}
    </group>
  );
};

// ---------------- WOODS ----------------
export const Woods: React.FC<{ density?: number }> = ({ density = 150 }) => {
  const trunks = useRef<THREE.InstancedMesh>(null);
  const ground = useMemo(() => wallTex('#2e1a18', [30, 30]), []);
  useLayoutEffect(() => {
    const m = new THREE.Matrix4();
    for (let i = 0; i < density; i++) {
      const a = random(`ta${i}`) * Math.PI * 2, r = 10 + Math.pow(random(`tr${i}`), 0.7) * 110; const h = 28 + random(`th${i}`) * 22; const w = 0.8 + random(`tw${i}`) * 0.9;
      m.compose(new THREE.Vector3(Math.cos(a) * r, h / 2, Math.sin(a) * r - 20), new THREE.Quaternion().setFromEuler(new THREE.Euler((random(`tx${i}`) - 0.5) * 0.08, 0, (random(`tz${i}`) - 0.5) * 0.08)), new THREE.Vector3(w, h, w));
      trunks.current!.setMatrixAt(i, m);
    }
    trunks.current!.instanceMatrix.needsUpdate = true;
  }, [density]);
  return (
    <group>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, -20]} receiveShadow><planeGeometry args={[400, 400]} /><meshStandardMaterial map={ground} roughness={1} /></mesh>
      <instancedMesh ref={trunks} args={[undefined as any, undefined as any, density]} castShadow receiveShadow frustumCulled={false}><cylinderGeometry args={[0.55, 1, 1, 9]} /><meshStandardMaterial color="#1c0f0e" roughness={0.9} /></instancedMesh>
      {[0, 1, 2, 3, 4, 5, 6, 7].map((i) => { const a = (i / 8) * Math.PI * 2 + 0.3; const r = 16 + random(`wr${i}`) * 22; const x = Math.cos(a) * r, z = Math.sin(a) * r - 20;
        return <Root key={i} pts={[[x, 0, z], [x * 0.96, 9, z], [x * 0.9, 18, z + 3], [x * 0.7, 26, z + 2]]} r0={1.3} r1={0.4} />; })}
    </group>
  );
};

// ---------------- RADIO TOWER + HILL ----------------
export const Tower: React.FC<{ frame?: number }> = ({ frame = 0 }) => {
  const g = useMemo(() => wallTex('#32201e', [20, 20]), []);
  const braces: React.ReactNode[] = [];
  for (let i = 0; i < 9; i++) {
    const y = 4 + i * 8, w = 7 - i * 0.55;
    braces.push(<Bx key={`h${i}`} s={[w * 2, 0.5, 0.5]} p={[0, y, w]} color="#2a2020" />);
    braces.push(<Bx key={`g${i}`} s={[w * 2, 0.5, 0.5]} p={[0, y, -w]} color="#2a2020" />);
    braces.push(<Bx key={`d${i}`} s={[0.4, 9.5, 0.4]} p={[w * 0.6, y + 4, w]} color="#2a2020" rot={[0, 0, 0.5]} />);
  }
  return (
    <group>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, -30]} receiveShadow><planeGeometry args={[500, 500]} /><meshStandardMaterial map={g} roughness={1} /></mesh>
      <mesh position={[0, -6, -60]} scale={[90, 18, 70]} receiveShadow castShadow><sphereGeometry args={[1, 24, 12]} /><meshStandardMaterial color="#2a1816" roughness={1} /></mesh>
      {[[-6, -6], [6, -6], [-6, 6], [6, 6]].map(([x, z], i) => <Bx key={i} s={[0.8, 76, 0.8]} p={[x * 0.55, 38, z * 0.55 - 60]} color="#2a2020" rot={[0, 0, 0]} />)}
      <group position={[0, 0, -60]}>{braces}</group>
      <mesh position={[0, 78, -60]}><sphereGeometry args={[1.1, 12, 10]} /><meshStandardMaterial color="#ff2a1a" emissive="#ff1a0a" emissiveIntensity={frame % 30 < 15 ? 5 : 0.4} /></mesh>
      <Bx s={[9, 6, 7]} p={[14, 3, -50]} color="#4a3a38" /><mesh position={[14, 6.4, -50]}><boxGeometry args={[9.6, 0.6, 7.6]} /><meshStandardMaterial color="#2a1a1a" /></mesh>
      <mesh position={[14, 3, -46.4]}><planeGeometry args={[2, 3]} /><meshStandardMaterial color="#ffb765" emissive="#ff9a3c" emissiveIntensity={1.4} /></mesh>
      {Array.from({ length: 14 }, (_, i) => <Bx key={`f${i}`} s={[0.3, 4, 0.3]} p={[-22 + i * 3.2, 2, -42]} color="#4a3a38" />)}
      <Bx s={[44, 0.3, 0.3]} p={[0, 3.4, -42]} color="#4a3a38" />
    </group>
  );
};

// ---------------- BUS ----------------
export const Bus: React.FC<{ glow?: number }> = ({ glow = 1 }) => (
  <group>
    <mesh position={[0, 3.6, 0]} castShadow receiveShadow><boxGeometry args={[7.2, 6, 24]} /><meshStandardMaterial color="#b9a45a" roughness={0.5} /></mesh>
    <mesh position={[0, 6.8, 0]} castShadow><boxGeometry args={[6.8, 0.8, 23.4]} /><meshStandardMaterial color="#8a7a3a" /></mesh>
    {[-1, 1].map((s) => Array.from({ length: 6 }, (_, i) => (
      <group key={`${s}${i}`}><mesh position={[s * 3.62, 4.6, -9 + i * 3.4]} rotation={[0, s * Math.PI / 2, 0]}><planeGeometry args={[2.6, 2]} /><meshStandardMaterial color="#ffe0a0" emissive="#ffc866" emissiveIntensity={1.7 * glow} /></mesh>
        {(i + (s > 0 ? 1 : 0)) % 2 === 0 && <mesh position={[s * 3.2, 4.2, -9 + i * 3.4]}><boxGeometry args={[0.9, 1.1, 0.9]} /><meshStandardMaterial color="#120d0c" /></mesh>}</group>)))}
    {[[-3.2, -8], [3.2, -8], [-3.2, 8], [3.2, 8]].map(([x, z], i) => <mesh key={i} position={[x, 1.1, z]} rotation={[0, 0, Math.PI / 2]} castShadow><cylinderGeometry args={[1.4, 1.4, 1.2, 16]} /><meshStandardMaterial color="#111" roughness={0.9} /></mesh>)}
    <mesh position={[0, 4.3, 12.05]}><planeGeometry args={[6, 2.6]} /><meshStandardMaterial color="#e8d8a0" emissive="#ffe0a0" emissiveIntensity={1.4 * glow} /></mesh>
    {[-2.4, 2.4].map((x) => <mesh key={x} position={[x, 2, 12.1]}><sphereGeometry args={[0.55, 10, 8]} /><meshStandardMaterial color="#fff" emissive="#fff0c0" emissiveIntensity={6} /></mesh>)}
    <pointLight position={[0, 3, 16]} intensity={500} distance={46} color="#ffe0a0" decay={2} />
    <mesh position={[0, 6.2, 12.06]}><planeGeometry args={[4, 0.8]} /><meshStandardMaterial color="#201010" emissive="#ff3a1a" emissiveIntensity={1.2} /></mesh>
  </group>
);

// ---------------- ORIGINAL MONSTER: the Hollow Walker ----------------
export const HollowWalker: React.FC<{ position?: V3; rotationY?: number; scale?: number; t?: number; glow?: number }> = ({ position = [0, 0, 0], rotationY = 0, scale = 1, t = 0, glow = 1 }) => {
  const bark = '#170b0a';
  const sway = Math.sin(t * 1.3) * 0.04;
  return (
    <group position={position} rotation={[0, rotationY, 0]} scale={scale}>
      <group rotation={[0, 0, sway]}>
        {[-0.9, 0.9].map((x) => (<mesh key={x} position={[x, 4, 0]} castShadow><cylinderGeometry args={[0.28, 0.46, 8, 10]} /><meshStandardMaterial color={bark} roughness={0.7} /></mesh>))}
        <mesh position={[0, 10.8, 0]} castShadow><boxGeometry args={[2.2, 6.4, 1.3]} /><meshStandardMaterial color={bark} roughness={0.65} /></mesh>
        <mesh position={[0, 15.6, 0.1]} scale={[1.05, 1.9, 1.0]} castShadow><sphereGeometry args={[1, 18, 14]} /><meshStandardMaterial color={bark} roughness={0.55} /></mesh>
        <mesh position={[0, 14.7, 0.98]}><planeGeometry args={[1.5, 0.28]} /><meshStandardMaterial color="#ff2810" emissive="#ff1a08" emissiveIntensity={4.5 * glow} /></mesh>
        {[-0.45, 0.45].map((x) => <mesh key={x} position={[x, 16.4, 0.9]}><sphereGeometry args={[0.16, 8, 8]} /><meshStandardMaterial color="#ff2810" emissive="#ff3a14" emissiveIntensity={6 * glow} /></mesh>)}
        <pointLight position={[0, 15, 3]} intensity={140 * glow} distance={26} color="#ff2a10" decay={2} />
        {[-1, 1].map((s) => (<Root key={`a${s}`} pts={[[s * 1.3, 13, 0], [s * 2.8, 9, 0.6], [s * 3.2, 4, 1.4 + Math.sin(t * 1.1 + s) * 0.3], [s * 2.8, 0.5, 2.6]]} r0={0.5} r1={0.2} />))}
        {[-1, 0, 1].map((k) => (<Root key={`c${k}`} pts={[[k * 0.5, 17, 0], [k * 1.1, 19, 0.2], [k * 1.8, 21.5, 0.1]]} r0={0.3} r1={0.08} />))}
      </group>
    </group>
  );
};
