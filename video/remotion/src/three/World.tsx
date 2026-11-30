import React, { useLayoutEffect, useMemo, useRef } from 'react';
import * as THREE from 'three';
import { random } from 'remotion';
import { sidingTex, brickTex, paverTex, asphaltTex, stripesTex, tileTex, woodTex, wallTex, signTex } from './textures';

type V3 = [number, number, number];
const WALLS = ['#c9a089', '#b98f7c', '#d1b09a', '#a8826f', '#c2957d', '#b08a78'];

// ---------- red sky dome + fog ----------
export const Sky: React.FC<{ top?: string; mid?: string; horizon?: string }> = ({ top = '#1f0305', mid = '#7a0909', horizon = '#c0301c' }) => {
  const geo = useMemo(() => {
    const g = new THREE.SphereGeometry(900, 32, 24); const pos = g.attributes.position; const col: number[] = [];
    const a = new THREE.Color(top), b = new THREE.Color(mid), c = new THREE.Color(horizon), d = new THREE.Color('#2a0709');
    for (let i = 0; i < pos.count; i++) {
      const t = Math.max(-0.1, pos.getY(i) / 900); const k = new THREE.Color();
      if (t < 0) k.copy(d); else if (t < 0.18) k.lerpColors(c, b, t / 0.18); else k.lerpColors(b, a, Math.min(1, (t - 0.18) / 0.6));
      col.push(k.r, k.g, k.b);
    }
    g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); return g;
  }, [top, mid, horizon]);
  return <mesh geometry={geo}><meshBasicMaterial vertexColors side={THREE.BackSide} fog={false} depthWrite={false} /></mesh>;
};

export const NO_ROOTS = true;
// ---------- chunky black roots: chain of tapered spheres along a spline ----------
export const Root: React.FC<{ pts: V3[]; r0: number; r1: number }> = ({ pts, r0, r1 }) => {
  if (NO_ROOTS) return null; // user rule: no black roots/cables anywhere
  const ref = useRef<THREE.InstancedMesh>(null);
  const n = useMemo(() => { const c = new THREE.CatmullRomCurve3(pts.map((p) => new THREE.Vector3(...p))); return Math.max(20, Math.ceil(c.getLength() / (Math.min(r0, r1) * 0.45))); }, [pts, r0, r1]);
  useLayoutEffect(() => {
    const c = new THREE.CatmullRomCurve3(pts.map((p) => new THREE.Vector3(...p))); const P = c.getPoints(n - 1); const m = new THREE.Matrix4(); const q = new THREE.Quaternion();
    P.forEach((p, i) => { const t = i / (n - 1); const r = r0 + (r1 - r0) * t; m.compose(p, q, new THREE.Vector3(r, r, r)); ref.current!.setMatrixAt(i, m); });
    ref.current!.instanceMatrix.needsUpdate = true;
  }, [pts, n, r0, r1]);
  return (
    <instancedMesh ref={ref} args={[undefined as any, undefined as any, n]} castShadow receiveShadow frustumCulled={false}>
      <sphereGeometry args={[1, 14, 10]} /><meshPhysicalMaterial color="#0c0607" roughness={0.42} clearcoat={0.4} />
    </instancedMesh>
  );
};

// ---------- drifting particles (large soft dots at many depths) ----------
export const Particles: React.FC<{ frame: number; n?: number; center?: V3; spread?: V3; seed?: string }> = ({ frame, n = 260, center = [0, 14, -30], spread = [50, 30, 80], seed = 'pt' }) => {
  if (NO_ROOTS) return null; // user rule: no floating white particles
  const ref = useRef<THREE.InstancedMesh>(null);
  useLayoutEffect(() => {
    const m = new THREE.Matrix4(); const q = new THREE.Quaternion();
    for (let i = 0; i < n; i++) {
      const sz = 0.06 + Math.pow(random(`${seed}s${i}`), 3) * 0.3;
      const x = center[0] + (random(`${seed}x${i}`) - 0.5) * spread[0] + Math.sin(frame / 40 + i) * 0.6;
      const y = center[1] + (random(`${seed}y${i}`) - 0.5) * spread[1] - ((frame * (0.03 + random(`${seed}f${i}`) * 0.06)) % spread[1]) + spread[1] * 0.0;
      const z = center[2] + (random(`${seed}z${i}`) - 0.5) * spread[2];
      m.compose(new THREE.Vector3(x, ((y - (center[1] - spread[1] / 2) + spread[1] * 10) % spread[1]) + center[1] - spread[1] / 2, z), q, new THREE.Vector3(sz, sz, sz)); ref.current!.setMatrixAt(i, m);
    }
    ref.current!.instanceMatrix.needsUpdate = true;
  }, [frame, n]);
  return (<instancedMesh ref={ref} args={[undefined as any, undefined as any, n]} frustumCulled={false}><sphereGeometry args={[1, 10, 8]} /><meshBasicMaterial color="#ffe9e2" fog={false} transparent opacity={0.6} /></instancedMesh>);
};

// ---------- generic helpers ----------
const Bx: React.FC<{ s: V3; p: V3; color?: string; map?: THREE.Texture; rough?: number; emissive?: string; ei?: number; rot?: V3; cast?: boolean }> = ({ s, p, color = '#fff', map, rough = 0.85, emissive, ei = 0, rot, cast = true }) => (
  <mesh position={p} rotation={rot} castShadow={cast} receiveShadow><boxGeometry args={s} /><meshStandardMaterial color={color} map={map} roughness={rough} emissive={emissive} emissiveIntensity={ei} /></mesh>
);

// ---------- terraced house (facade faces +Z, ground at y=0, front wall plane at z=-0.4) ----------
const TRIM = '#e9d9cf';
const Win: React.FC<{ x: number; y: number; lit: boolean; w?: number; h?: number }> = ({ x, y, lit, w = 3.4, h = 4.6 }) => (
  <group position={[x, y, 0]}>
    <Bx s={[w + 0.8, 0.45, 0.6]} p={[0, h / 2 + 0.25, -0.1]} color={TRIM} />{/* lintel */}
    <Bx s={[w + 1.2, 0.35, 1.0]} p={[0, -h / 2 - 0.2, 0.1]} color={TRIM} />{/* sill */}
    <Bx s={[0.4, h, 0.6]} p={[-w / 2 - 0.1, 0, -0.1]} color={TRIM} /><Bx s={[0.4, h, 0.6]} p={[w / 2 + 0.1, 0, -0.1]} color={TRIM} />
    <mesh position={[0, 0, -0.34]}><planeGeometry args={[w, h]} /><meshStandardMaterial color={lit ? '#ffb765' : '#2b1618'} emissive={lit ? '#ff9a3c' : '#000'} emissiveIntensity={lit ? 1.4 : 0} roughness={0.25} /></mesh>
    <Bx s={[0.22, h, 0.3]} p={[0, 0, -0.2]} color={TRIM} cast={false} /><Bx s={[w, 0.22, 0.3]} p={[0, 0.3, -0.2]} color={TRIM} cast={false} />
  </group>
);
export const House: React.FC<{ w: number; h: number; d: number; kind: 'porch' | 'flat' | 'shop'; seed: number }> = ({ w, h, d, kind, seed }) => {
  const wallC = WALLS[seed % WALLS.length];
  const brick = seed % 3 === 0;
  const map = useMemo(() => (brick ? brickTex(wallC, [w / 8, h / 8]) : sidingTex(wallC, [w / 8, h / 8])), [wallC, w, h, brick]);
  const fences = useRef<THREE.InstancedMesh>(null);
  const nPick = Math.floor(w / 1.0);
  useLayoutEffect(() => { if (!fences.current) return; const m = new THREE.Matrix4(); for (let i = 0; i < nPick; i++) { m.makeTranslation(-w / 2 + 0.5 + i * (w / nPick), 1.3, 9.2); fences.current.setMatrixAt(i, m); } fences.current.instanceMatrix.needsUpdate = true; }, [w, nPick]);
  const lit = (i: number) => random(`lit${seed}${i}`) < 0.42;
  const floors = Math.floor((h - 2) / 9.5);
  const wins: React.ReactNode[] = [];
  for (let f = 0; f < floors; f++) for (let c = 0; c < 2; c++) {
    if (f === 0 && kind !== 'flat' && c === 0 && kind === 'porch') continue;
    if (kind === 'shop' && f === 0) continue;
    wins.push(<Win key={`${f}${c}`} x={(c === 0 ? -1 : 1) * (w / 4)} y={5.2 + f * 9.5} lit={lit(f * 2 + c)} />);
  }
  return (
    <group>
      <mesh position={[0, h / 2, -0.4 - d / 2]} castShadow receiveShadow><boxGeometry args={[w, h, d]} /><meshStandardMaterial map={map} roughness={0.95} /></mesh>
      <Bx s={[w + 0.3, 1.8, 1]} p={[0, 0.9, -0.1]} color="#5a3a34" />{/* plinth */}
      <Bx s={[w + 1.2, 0.9, 1.6]} p={[0, h + 0.2, -0.2]} color={TRIM} />{/* cornice */}
      <Bx s={[w + 1.2, 0.5, 0.5]} p={[0, h - 1.2, 0.1]} color={TRIM} cast={false} />
      <Bx s={[w, 2.2, 0.5]} p={[0, h + 1.4, -d + 0.1]} color={wallC} />{/* parapet back */}
      <Bx s={[1.8, 4.4, 1.8]} p={[w / 3, h + 3, -d / 2]} map={brickTex('#8a5a4c', [0.3, 0.6])} /><Bx s={[2.2, 0.5, 2.2]} p={[w / 3, h + 5.4, -d / 2]} color="#3a2a28" />
      {wins}
      {kind === 'porch' && (
        <group>
          <Bx s={[3.6, 7.6, 0.5]} p={[w / 4, 3.9, -0.1]} color={TRIM} />
          <mesh position={[w / 4, 3.6, -0.34]}><boxGeometry args={[3, 7, 0.3]} /><meshStandardMaterial color="#2a1512" roughness={0.6} /></mesh>
          <mesh position={[w / 4 + 0.7, 4.6, -0.12]}><planeGeometry args={[1.1, 1.3]} /><meshStandardMaterial color="#f0b7c0" emissive="#e8909a" emissiveIntensity={0.7} /></mesh>
          <Bx s={[w * 0.62, 0.7, 6.4]} p={[w / 8, 0.35, 3.2]} color="#9a7a70" rough={0.9} />{/* porch floor */}
          <Bx s={[w * 0.5, 0.35, 1.4]} p={[w / 8, 0.17, 7.2]} color="#9a7a70" /><Bx s={[w * 0.5, 0.35, 1.4]} p={[w / 8, 0.5, 6.4]} color="#8a6a60" />
          <Bx s={[w * 0.62, 0.6, 7]} p={[w / 8, 9.4, 3.3]} color="#4a3030" />{/* porch roof */}
          <Bx s={[0.55, 9, 0.55]} p={[w / 8 - w * 0.29, 4.8, 6.4]} color={TRIM} /><Bx s={[0.55, 9, 0.55]} p={[w / 8 + w * 0.29, 4.8, 6.4]} color={TRIM} />
          <Bx s={[w * 0.62, 0.35, 0.4]} p={[w / 8, 8.7, 6.4]} color={TRIM} cast={false} />
        </group>
      )}
      {kind === 'shop' && (
        <group>
          <Bx s={[w - 2, 6, 0.4]} p={[0, 3.8, -0.1]} color="#2a1a30" />
          <mesh position={[0, 3.6, 0.12]}><planeGeometry args={[w - 3.2, 5]} /><meshStandardMaterial color="#9a78d8" emissive="#7c5cc8" emissiveIntensity={1.1} roughness={0.15} /></mesh>
          <mesh position={[0, 7.9, 1.9]} rotation={[0.45, 0, 0]} castShadow><boxGeometry args={[w, 0.25, 4]} /><meshStandardMaterial map={stripesTex('#f0e2d6', '#d4553a')} roughness={0.9} /></mesh>
          <mesh position={[0, 9.4, 0.15]}><planeGeometry args={[w * 0.5, 1.8]} /><meshStandardMaterial map={signTex(['BAKERY', 'DELI', 'CAFE', 'SHOP'][seed % 4], '#2a1a1a', '#e8c9a0')} emissive="#503020" emissiveIntensity={0.4} /></mesh>
        </group>
      )}
      {kind !== 'shop' && (
        <group>
          <instancedMesh ref={fences} args={[undefined as any, undefined as any, nPick]} castShadow receiveShadow><boxGeometry args={[0.42, 2.6, 0.22]} /><meshStandardMaterial color="#e8cfc6" roughness={0.85} /></instancedMesh>
          <Bx s={[w, 0.3, 0.2]} p={[0, 0.9, 9.0]} color="#e8cfc6" /><Bx s={[w, 0.3, 0.2]} p={[0, 2.0, 9.0]} color="#e8cfc6" />
        </group>
      )}
    </group>
  );
};

// ---------- street props ----------
export const Lamp: React.FC<{ side: 1 | -1; on?: boolean }> = ({ side, on = false }) => (
  <group>
    <mesh position={[0, 7.5, 0]} castShadow><cylinderGeometry args={[0.22, 0.32, 15, 10]} /><meshStandardMaterial color="#1d1718" roughness={0.5} /></mesh>
    <Bx s={[4, 0.3, 0.3]} p={[-side * 2, 15, 0]} color="#1d1718" />
    <mesh position={[-side * 3.8, 14.8, 0]} castShadow><boxGeometry args={[3.4, 0.35, 1.5]} /><meshStandardMaterial color="#cfc0bc" roughness={0.4} emissive={on ? '#ffe0b0' : '#9a8a86'} emissiveIntensity={on ? 2 : 0.25} /></mesh>
    {on && <pointLight position={[-side * 3.8, 13.5, 0]} intensity={900} distance={50} color="#ffd9a0" decay={2} />}
  </group>
);
const Hydrant: React.FC = () => (<group><mesh position={[0, 1.4, 0]} castShadow><cylinderGeometry args={[0.55, 0.7, 2.8, 12]} /><meshStandardMaterial color="#b22a22" roughness={0.5} /></mesh><mesh position={[0, 2.9, 0]}><sphereGeometry args={[0.6, 12, 8]} /><meshStandardMaterial color="#b22a22" /></mesh></group>);
const Mailbox: React.FC = () => (<group><Bx s={[0.5, 4, 0.5]} p={[0, 2, 0]} color="#3a2a2a" /><Bx s={[1.4, 1.1, 2.2]} p={[0, 4.3, 0]} color="#3a5a8a" rough={0.5} /></group>);
const Bin: React.FC = () => (<mesh position={[0, 1.6, 0]} castShadow><cylinderGeometry args={[1.1, 0.95, 3.2, 12]} /><meshStandardMaterial color="#4a5a52" roughness={0.6} /></mesh>);
const Sign: React.FC<{ text: string }> = ({ text }) => (<group><Bx s={[0.3, 9, 0.3]} p={[0, 4.5, 0]} color="#3a3032" /><mesh position={[0, 9.4, 0.2]}><planeGeometry args={[4.4, 1.1]} /><meshStandardMaterial map={signTex(text, '#245a3a', '#f2f2ea')} roughness={0.6} /></mesh></group>);

// ---------- the whole street ----------
export const Street: React.FC<{ lampsOn?: boolean; length?: number; depthScale?: number }> = ({ lampsOn = false, length = 330 }) => {
  const dash = useRef<THREE.InstancedMesh>(null);
  const nDash = Math.floor(length / 9);
  useLayoutEffect(() => { const m = new THREE.Matrix4(); for (let i = 0; i < nDash; i++) { m.compose(new THREE.Vector3(0, 0.04, 20 - i * 9), new THREE.Quaternion().setFromEuler(new THREE.Euler(-Math.PI / 2, 0, 0)), new THREE.Vector3(1, 1, 1)); dash.current!.setMatrixAt(i, m); } dash.current!.instanceMatrix.needsUpdate = true; }, [nDash]);
  const asph = useMemo(() => asphaltTex([2.25, length / 8]), [length]);
  const pave = useMemo(() => paverTex([2, length / 8]), [length]);
  const houses: React.ReactNode[] = [];
  [-1, 1].forEach((s) => {
    let z = s < 0 ? 14 : 4; let k = 0;
    while (z > -length + 20) {
      const seed = k * 2 + (s < 0 ? 0 : 1) + 3;
      const w = 15 + Math.floor(random(`w${seed}`) * 4) * 1.5; const h = [19, 19, 28.5, 19][seed % 4]; const kind = seed % 7 === 0 ? 'shop' : seed % 2 ? 'porch' : 'flat';
      houses.push(<group key={`${s}${k}`} position={[s * 25.2, 0, z - w / 2]} rotation={[0, s < 0 ? Math.PI / 2 : -Math.PI / 2, 0]}><House w={w} h={h} d={26} kind={kind as any} seed={seed} /></group>);
      z -= w + (seed % 5 === 0 ? 5 : 0.4); k++;
    }
  });
  const props: React.ReactNode[] = [];
  for (let i = 0; i < 12; i++) {
    const z = 4 - i * 28;
    [-1, 1].forEach((s) => {
      props.push(<group key={`l${i}${s}`} position={[s * 8.4, 0, z - (s < 0 ? 0 : 12)]}><Lamp side={s as 1 | -1} on={lampsOn} /></group>);
    });
    if (i % 2 === 0) props.push(<group key={`h${i}`} position={[-8.2, 0, z - 7]}><Hydrant /></group>);
    if (i % 3 === 1) props.push(<group key={`m${i}`} position={[12.5, 0, z - 4]}><Mailbox /></group>);
    if (i % 3 === 0) props.push(<group key={`b${i}`} position={[-12.8, 0, z - 6]}><Bin /></group>);
    if (i === 2) props.push(<group key="sg" position={[8.5, 0, z - 18]}><Sign text="MAIN ST" /></group>);
  }
  const roots: React.ReactNode[] = [];
  [-16, -42, -76, -118].forEach((z, i) => {
    roots.push(<Root key={`a${i}`} pts={[[-24, 6 + i, z], [-14, 16 + i * 2, z - 1], [0, 22 + i * 3, z], [13, 17 + i * 2, z + 1.5], [24, 8 + i, z]]} r0={1.5} r1={1.2} />);
    roots.push(<Root key={`b${i}`} pts={[[-24, 3, z + 5], [-10, 8, z + 4], [4, 11, z + 6], [24, 5, z + 5]]} r0={0.9} r1={0.7} />);
  });
  [-1, 1].forEach((s) => [-10, -36, -64, -95, -140].forEach((z, i) => {
    roots.push(<Root key={`c${s}${i}`} pts={[[s * 23.8, 0, z], [s * 24.4, 6, z - 2], [s * 23.6, 12, z + 1.5], [s * 24.2, 19, z - 1], [s * 23.8, 25, z + 2]]} r0={1.5} r1={0.5} />);
  }));
  return (
    <group>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, -length / 2 + 20]} receiveShadow><planeGeometry args={[18, length + 60]} /><meshStandardMaterial map={asph} roughness={0.95} /></mesh>
      {[-1, 1].map((s) => (<mesh key={s} rotation={[-Math.PI / 2, 0, 0]} position={[s * 12.5, 0.18, -length / 2 + 20]} receiveShadow><planeGeometry args={[7, length + 60]} /><meshStandardMaterial map={pave} roughness={0.9} /></mesh>))}
      {[-1, 1].map((s) => (<Bx key={`k${s}`} s={[0.7, 0.4, length + 60]} p={[s * 9.2, 0.18, -length / 2 + 20]} color="#a89088" />))}
      {[-1, 1].map((s) => (<mesh key={`y${s}`} rotation={[-Math.PI / 2, 0, 0]} position={[s * 36, 0.05, -length / 2 + 20]} receiveShadow><planeGeometry args={[40, length + 60]} /><meshStandardMaterial color="#4a2a28" roughness={1} /></mesh>))}
      <instancedMesh ref={dash} args={[undefined as any, undefined as any, nDash]} receiveShadow><planeGeometry args={[0.7, 4.5]} /><meshStandardMaterial color="#e8ddd4" roughness={0.7} /></instancedMesh>
      {houses}{props}{roots}
      <Bx s={[140, 60, 10]} p={[0, 30, -length - 5]} color="#3a0f10" />
    </group>
  );
};

// ---------- interiors ----------
export const Market: React.FC = () => {
  const cans = useRef<THREE.InstancedMesh>(null);
  const tile = useMemo(() => tileTex([8, 16]), []);
  const N = 520;
  useLayoutEffect(() => {
    const m = new THREE.Matrix4(); const col = new THREE.Color(); let i = 0;
    [-1, 1].forEach((s) => { for (let sh = 0; sh < 4; sh++) for (let k = 0; k < 65 && i < N; k++) {
      const x = s * 12.3 - s * (random(`cx${i}`) * 0.8); const y = 2.55 + sh * 2.2; const z = 10 - k * 0.95 - sh * 0.1;
      const hh = 1.1 + random(`ch${i}`) * 0.8; m.compose(new THREE.Vector3(x, y + hh / 2, z), new THREE.Quaternion(), new THREE.Vector3(0.7, hh, 0.7));
      cans.current!.setMatrixAt(i, m); col.setHSL(random(`cc${i}`) * 0.12 + (random(`cd${i}`) > 0.5 ? 0.02 : 0.5), 0.25 + random(`ce${i}`) * 0.3, 0.45 + random(`cf${i}`) * 0.2); cans.current!.setColorAt(i, col); i++; } });
    cans.current!.instanceMatrix.needsUpdate = true; if (cans.current!.instanceColor) cans.current!.instanceColor.needsUpdate = true;
  }, []);
  return (
    <group>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, -30]} receiveShadow><planeGeometry args={[40, 140]} /><meshStandardMaterial map={tile} roughness={0.14} metalness={0.1} /></mesh>
      <Bx s={[40, 0.4, 140]} p={[0, 14, -30]} color="#6f6560" cast={false} />
      <Bx s={[0.5, 14, 140]} p={[-20, 7, -30]} map={wallTex('#7d6f68', [8, 2])} /><Bx s={[0.5, 14, 140]} p={[20, 7, -30]} map={wallTex('#7d6f68', [8, 2])} />
      <Bx s={[40, 14, 0.5]} p={[0, 7, -85]} color="#6f6560" />
      {/* red-orange windows far away */}
      <mesh position={[0, 8, -84.6]}><planeGeometry args={[34, 8]} /><meshStandardMaterial color="#ff4a1a" emissive="#ff3a10" emissiveIntensity={2.2} /></mesh>
      {[-1, 1].map((s) => (<group key={s}><Bx s={[2.4, 10, 70]} p={[s * 13.6, 5, -22]} color="#5a4a42" />{[0, 1, 2, 3].map((sh) => <Bx key={sh} s={[3.4, 0.3, 66]} p={[s * 12.4, 2.4 + sh * 2.2, -20]} color="#3a2e2a" />)}</group>))}
      <instancedMesh ref={cans} args={[undefined as any, undefined as any, N]} castShadow><cylinderGeometry args={[0.5, 0.5, 1, 14]} /><meshStandardMaterial roughness={0.6} /></instancedMesh>
      {[0, -22, -46, -70].map((z) => (<group key={z}><Bx s={[7, 0.3, 3]} p={[0, 13.6, z]} color="#fff" emissive="#fff4e0" ei={3} cast={false} /><pointLight position={[0, 12, z]} intensity={420} distance={46} color="#ffd9b0" decay={2} /></group>))}
      <Root pts={[[-6, 14, -18], [-3, 9, -17], [-5, 4, -14]]} r0={1.1} r1={0.5} />
      <Root pts={[[7, 14, -40], [9, 8, -38], [6, 3, -36]]} r0={1.2} r1={0.5} />
    </group>
  );
};

export const Shelter: React.FC = () => (
  <group>
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, -8]} receiveShadow><planeGeometry args={[40, 40]} /><meshStandardMaterial color="#58554f" roughness={0.18} metalness={0.15} /></mesh>
    <Bx s={[40, 0.5, 40]} p={[0, 14, -8]} color="#46453f" cast={false} />
    <Bx s={[0.5, 14, 40]} p={[-14, 7, -8]} map={wallTex('#7a7a6a', [3, 1])} /><Bx s={[0.5, 14, 40]} p={[14, 7, -8]} map={wallTex('#7a7a6a', [3, 1])} />
    <Bx s={[28, 14, 0.5]} p={[0, 7, -14]} map={wallTex('#7a7a6a', [3, 1])} />
    <mesh position={[3, 12.3, -5]}><sphereGeometry args={[0.55, 16, 12]} /><meshStandardMaterial color="#fff" emissive="#fff0c8" emissiveIntensity={6} /></mesh>
    <pointLight position={[3, 11.4, -5]} intensity={520} distance={60} color="#ffe2b0" decay={2} castShadow shadow-mapSize={[1024, 1024]} />
    <Bx s={[0.08, 2, 0.08]} p={[3, 13.2, -5]} color="#111" cast={false} />
    {/* bunk bed */}
    <Bx s={[7, 0.5, 13]} p={[-10, 3.4, -9]} color="#6a4a32" /><Bx s={[7, 0.5, 13]} p={[-10, 7.2, -9]} color="#6a4a32" />
    {[[-13.2, -14.8], [-6.8, -14.8], [-13.2, -3.2], [-6.8, -3.2]].map(([x, z], i) => <Bx key={i} s={[0.5, 8.6, 0.5]} p={[x, 4.3, z]} color="#5a3a26" />)}
    <Bx s={[6.4, 0.7, 12]} p={[-10, 3.9, -9]} color="#4a5a48" />
    {/* ladder */}
    <Bx s={[0.3, 12, 0.3]} p={[9.4, 6, -12.8]} color="#2b2b2b" /><Bx s={[0.3, 12, 0.3]} p={[11.2, 6, -12.8]} color="#2b2b2b" />
    {[2, 4, 6, 8, 10].map((y) => <Bx key={y} s={[1.9, 0.25, 0.25]} p={[10.3, y, -12.8]} color="#2b2b2b" />)}
    <Root pts={[[10, 14, -3], [12, 8, -1], [10, 3, 2]]} r0={0.9} r1={0.4} />
  </group>
);
