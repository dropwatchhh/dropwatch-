import React, { useLayoutEffect, useMemo, useRef } from 'react';
import * as THREE from 'three';
import { random } from 'remotion';
import { buildTown, TownCfg } from './town-core';
import { TOWNS } from './town-cfgs';
import { sidingTex } from './textures';

const CACHE = new Map<string, ReturnType<typeof buildTown>>();
export const getTown = (cfg: TownCfg) => { if (!CACHE.has(cfg.id)) CACHE.set(cfg.id, buildTown(cfg)); return CACHE.get(cfg.id)!; };
export { TOWNS };

const Sky: React.FC<{ c: [string, string, string] }> = ({ c }) => {
  const geo = useMemo(() => {
    const g = new THREE.SphereGeometry(900, 32, 24); const pos = g.attributes.position; const col: number[] = [];
    const a = new THREE.Color(c[0]), b = new THREE.Color(c[1]), h = new THREE.Color(c[2]), d = new THREE.Color(c[0]).multiplyScalar(1.4);
    for (let i = 0; i < pos.count; i++) { const t = Math.max(-0.1, pos.getY(i) / 900); const k = new THREE.Color(); if (t < 0) k.copy(d); else if (t < 0.18) k.lerpColors(h, b, t / 0.18); else k.lerpColors(b, a, Math.min(1, (t - 0.18) / 0.6)); col.push(k.r, k.g, k.b); }
    g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); return g;
  }, [c[0], c[1], c[2]]);
  return <mesh geometry={geo}><meshBasicMaterial vertexColors side={THREE.BackSide} fog={false} depthWrite={false} /></mesh>;
};

const Inst: React.FC<{ n: number; fill: (m: THREE.Matrix4, i: number, c: THREE.Color) => void; geo: React.ReactNode; color?: string; deps?: any[]; mat?: React.ReactNode }> = ({ n, fill, geo, color = '#1c0f0e', deps = [], mat }) => {
  const ref = useRef<THREE.InstancedMesh>(null);
  useLayoutEffect(() => { const m = new THREE.Matrix4(); const c = new THREE.Color(); for (let i = 0; i < n; i++) { fill(m, i, c); ref.current!.setMatrixAt(i, m); } ref.current!.instanceMatrix.needsUpdate = true; }, deps);
  return <instancedMesh ref={ref} args={[undefined as any, undefined as any, n]} frustumCulled={false} castShadow receiveShadow>{geo}{mat ?? <meshStandardMaterial color={color} roughness={0.9} />}</instancedMesh>;
};

const WEATHER_OFF = true;
const Weather: React.FC<{ kind: TownCfg['weather']; frame: number; center: [number, number, number] }> = ({ kind, frame, center }) => {
  if (WEATHER_OFF) return null; // user rule: no floating white dots; rain pending user decision
  const ref = useRef<THREE.InstancedMesh>(null); const n = kind === 'rain' ? 240 : 150;
  useLayoutEffect(() => {
    const m = new THREE.Matrix4(); const q = new THREE.Quaternion(); const sp = kind === 'rain' ? [40, 30, 50] : [46, 26, 56];
    for (let i = 0; i < n; i++) {
      const sz = kind === 'rain' ? 1 : kind === 'snow' ? 0.12 + random(`ws${i}`) * 0.2 : kind === 'fireflies' ? 0.08 + random(`ws${i}`) * 0.08 : 0.1 + Math.pow(random(`ws${i}`), 2.2) * 0.55;
      const fall = kind === 'rain' ? 1.4 : kind === 'snow' ? 0.05 : kind === 'ash' ? 0.04 : 0;
      const x = center[0] + (random(`wx${i}`) - 0.5) * sp[0] + Math.sin(frame / 40 + i) * (kind === 'rain' ? 0 : 0.7) + (kind === 'dust' ? (frame * 0.05) % sp[0] - sp[0] / 2 : 0);
      let y = center[1] + 12 + (random(`wy${i}`) - 0.5) * sp[1] - fall * frame * (0.6 + random(`wf${i}`) * 0.6); y = ((y - center[1] + 40 * sp[1]) % sp[1]) + center[1] - 2;
      if (kind === 'fireflies') y = 2 + random(`wy${i}`) * 9 + Math.sin(frame / 25 + i) * 0.6;
      const z = center[2] + (random(`wz${i}`) - 0.5) * sp[2];
      const scale = kind === 'rain' ? new THREE.Vector3(0.05, 1.6, 0.05) : new THREE.Vector3(sz, sz, sz);
      m.compose(new THREE.Vector3(x, y, z), q, scale); ref.current!.setMatrixAt(i, m);
    }
    ref.current!.instanceMatrix.needsUpdate = true;
  }, [frame, kind, center[0], center[2]]);
  const color = kind === 'rain' ? '#bcd0ff' : kind === 'snow' ? '#ffffff' : kind === 'fireflies' ? '#e8ff8a' : kind === 'ash' ? '#c8b8b2' : '#ffd8cc';
  return (<instancedMesh ref={ref} args={[undefined as any, undefined as any, n]} frustumCulled={false}>{kind === 'rain' ? <boxGeometry args={[1, 1, 1]} /> : <sphereGeometry args={[1, 8, 6]} />}<meshBasicMaterial color={color} fog={false} transparent opacity={kind === 'rain' ? 0.45 : kind === 'fireflies' ? 0.95 : 0.65} /></instancedMesh>);
};

export const TownScene: React.FC<{ cfg: TownCfg; frame: number; weatherCenter: [number, number, number]; showTrees?: boolean }> = ({ cfg, frame, weatherCenter }) => {
  const built = useMemo(() => getTown(cfg), [cfg.id]);
  const siding = useMemo(() => sidingTex('#e8dcd2', [1, 1]), []);
  const L = cfg.anchors.landmark, Wd = cfg.anchors.woods;
  const treeAt = (i: number, cx: number, cz: number, r0: number, r1: number) => { const a = random(`ta${cfg.id}${i}`) * Math.PI * 2, r = r0 + Math.pow(random(`tr${cfg.id}${i}`), 0.7) * (r1 - r0); return [cx + Math.cos(a) * r, cz + Math.sin(a) * r] as [number, number]; };
  return (
    <group>
      <Sky c={cfg.sky} />
      <hemisphereLight args={[cfg.hemi[0], cfg.hemi[1], cfg.hemi[2] * 1.35]} />
      <directionalLight position={[-40, 38, 28]} intensity={cfg.keyI * 1.2} color={cfg.key} castShadow shadow-mapSize={[1024, 1024]} shadow-camera-left={-45} shadow-camera-right={45} shadow-camera-top={45} shadow-camera-bottom={-45} shadow-camera-near={1} shadow-camera-far={200} shadow-bias={-0.0004} />
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.05, -100]} receiveShadow><planeGeometry args={[1400, 1400]} /><meshStandardMaterial color={cfg.yard} roughness={1} /></mesh>
      {built.wall && <mesh geometry={built.wall} castShadow receiveShadow><meshStandardMaterial map={siding} vertexColors roughness={0.95} /></mesh>}
      {built.solid && <mesh geometry={built.solid} castShadow receiveShadow><meshStandardMaterial vertexColors roughness={0.85} /></mesh>}
      {built.glass && <mesh geometry={built.glass}><meshBasicMaterial vertexColors /></mesh>}
      {/* landmark hill + red beacon */}
      {!(cfg.water === 'bay' && cfg.layout !== 'ring') && <mesh position={[L[0], -6, L[2] - 60]} scale={[90, 18, 70]} receiveShadow><sphereGeometry args={[1, 24, 12]} /><meshStandardMaterial color={cfg.yard} roughness={1} /></mesh>}
      {cfg.landmark === 'radioTower' && <mesh position={[L[0], 78, L[2] - 60]}><sphereGeometry args={[1.1, 12, 10]} /><meshStandardMaterial color="#ff2a1a" emissive="#ff1a0a" emissiveIntensity={frame % 30 < 15 ? 5 : 0.4} /></mesh>}
      {/* skyline ring so every direction ends in buildings/trees, never in empty ground */}
      <Inst n={70} deps={[cfg.id, 'sky']} color={cfg.fog[0]} geo={<boxGeometry args={[1, 1, 1]} />} fill={(m, i) => { const a = (i / 70) * Math.PI * 2, r = 420 + random(`sr${i}`) * 60; const w = 24 + random(`sw${i}`) * 40, h = 24 + random(`sh${i}`) * 60; m.compose(new THREE.Vector3(Math.cos(a) * r, h / 2, -100 + Math.sin(a) * r), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, a, 0)), new THREE.Vector3(w, h, w)); }} />
      <Weather kind={cfg.weather} frame={frame} center={weatherCenter} />
    </group>
  );
};
