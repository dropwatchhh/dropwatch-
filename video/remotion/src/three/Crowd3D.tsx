import React, { useLayoutEffect, useMemo, useRef } from 'react';
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import { CrowdCfg, Npc, makeCrowd, poseOf } from './crowd-gen';
import { faceTex } from './textures';

// Whole crowd drawn with instanced body parts: ~16 draw calls for any number of residents.
type PartDef = { name: string; size: [number, number, number]; r: number; per: number };
const rb = (s: [number, number, number], r: number) => new RoundedBoxGeometry(s[0], s[1], s[2], 3, r);
const M4 = new THREE.Matrix4(), TMP = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), V = new THREE.Vector3(), S1 = new THREE.Vector3(1, 1, 1);
const col = new THREE.Color();
const local = (px: number, py: number, pz: number, rx = 0, ry = 0, rz = 0, sx = 1, sy = 1, sz = 1) => { E.set(rx, ry, rz); Q.setFromEuler(E); return TMP.compose(V.set(px, py, pz), Q, S1.set(sx, sy, sz)).clone(); };

export const Crowd3D: React.FC<{ cfg: CrowdCfg; doors: [number, number][]; frame: number; camPos?: [number, number, number]; avoid?: [number, number][] }> = ({ cfg, doors, frame, camPos, avoid = [] }) => {
  const npcs = useMemo(() => makeCrowd(cfg, doors), [cfg.n, cfg.seed, doors.length]);
  const N = npcs.length;
  const geos = useMemo(() => ({
    leg: rb([1, 2, 1], 0.1), torso: rb([2, 2, 1], 0.14), sleeve: rb([1, 1.55, 1], 0.14), hand: rb([0.96, 0.55, 0.96], 0.16), head: rb([1.58, 1.54, 1.52], 0.34),
    cap: rb([1.72, 0.46, 1.66], 0.2), back: rb([1.68, 0.95, 0.5], 0.2), boot: rb([1.04, 0.5, 1.14], 0.16), hat: rb([1.8, 0.5, 1.8], 0.16), brim: rb([1.3, 0.12, 0.8], 0.05), pack: rb([1.4, 1.8, 0.8], 0.14), face: new THREE.PlaneGeometry(1.3, 1.3), hairL: rb([0.34, 1.8, 1.0], 0.14),
  }), []);
  const faces = useMemo(() => ({ neutral: faceTex('neutral'), fear: faceTex('fear'), talk: faceTex('talkA') }), []);
  const R = useRef<Record<string, THREE.InstancedMesh | null>>({});
  const set = (k: string) => (m: THREE.InstancedMesh | null) => { R.current[k] = m; };
  // static colours (set once)
  useLayoutEffect(() => {
    const sc = (k: string, fn: (n: Npc, i: number) => string, per = 1) => { const m = R.current[k]; if (!m) return; npcs.forEach((n, i) => { for (let j = 0; j < per; j++) { col.set(fn(n, i)); m.setColorAt(i * per + j, col); } }); if (m.instanceColor) m.instanceColor.needsUpdate = true; };
    sc('leg', (n) => n.pants, 2); sc('boot', (n) => n.boots, 2); sc('torso', (n) => n.shirt); sc('sleeve', (n) => n.shirt, 2); sc('hand', (n) => n.skin, 2); sc('head', (n) => n.skin);
    sc('cap', (n) => n.hair); sc('back', (n) => n.hair); sc('hairL', (n) => n.hair, 2); sc('hat', (n) => n.hat ?? '#000000'); sc('brim', (n) => n.hat ?? '#000000'); sc('pack', (n) => n.shirt === '#2a2a30' ? '#8a2a2a' : '#3a3a44');
    ['faceN', 'faceF', 'faceT'].forEach((k) => sc(k, () => '#ffffff'));
  }, [npcs]);
  useLayoutEffect(() => {
    const t = frame / 30; const put = (k: string, idx: number, m: THREE.Matrix4) => { const im = R.current[k]; if (im) im.setMatrixAt(idx, m); };
    npcs.forEach((n, i) => {
      const p = poseOf(n, t, cfg, npcs); let vis = p.visible; const tt = t + n.phase;
      if (camPos && Math.hypot(p.x - camPos[0], p.z - camPos[2]) < 5.0) vis = false;                    // never block the camera
      if (avoid.some((a) => Math.hypot(p.x - a[0], p.z - a[1]) < 2.6)) vis = false;                      // never clip into the hero
      let aL = 0.1, aR = -0.1, lL = 0, lR = 0, bob = 0, lean = 0, crouch = 0;
      if (p.anim === 'walk') { const w = Math.min(9, Math.max(3.2, 1.366 * n.speed / n.scale)); const k = Math.min(1, (2 * Math.PI * n.speed) / (w * 4.6 * n.scale)); const s = Math.sin(tt * w) * 0.62 * k; aL = -s * 0.9; aR = s * 0.9; lL = s; lR = -s; bob = Math.abs(Math.cos(tt * w)) * 0.08 * k; }
      else if (p.anim === 'run') { const w = Math.min(13, Math.max(8, 0.94 * n.speed / n.scale)); const k = Math.min(1, (2 * Math.PI * n.speed) / (w * 6.7 * n.scale)); const s = Math.sin(tt * w) * 1.0 * k; aL = -s * 0.9; aR = s * 0.9; lL = s; lR = -s; bob = Math.abs(Math.cos(tt * w)) * 0.16 * k; lean = -0.2; }
      else if (p.anim === 'cower') { aL = -2.5; aR = -2.5; lean = 0.18; crouch = 0.35; }
      else if (p.anim === 'wave') { aL = 0.1; aR = -1.3 + Math.sin(tt * 7) * 0.4; }
      else if (p.anim === 'talk') { aL = -0.5 + Math.sin(tt * 3) * 0.2; aR = -0.6 + Math.sin(tt * 2.4) * 0.2; }
      else { aL = 0.1 + Math.sin(tt * 1.6) * 0.04; aR = -0.1 - Math.sin(tt * 1.6) * 0.04; }
      const root = new THREE.Matrix4().compose(V.set(p.x, bob - crouch, p.z), Q.setFromEuler(E.set(lean, p.rot, 0)), S1.set(vis ? n.scale : 0, vis ? n.scale : 0, vis ? n.scale : 0));
      const L = (px: number, py: number, pz: number, rx = 0, ry = 0, rz = 0, sx = 1, sy = 1, sz = 1) => new THREE.Matrix4().multiplyMatrices(root, local(px, py, pz, rx, ry, rz, sx, sy, sz));
      // legs + boots (pivot at hip y=2)
      [-0.5, 0.5].forEach((x, k) => { const a = k === 0 ? lL : lR; const hip = L(x, 2, 0, a); put('leg', i * 2 + k, new THREE.Matrix4().multiplyMatrices(hip, local(0, -0.92, 0))); put('boot', i * 2 + k, new THREE.Matrix4().multiplyMatrices(hip, local(0, -1.75, 0.05))); });
      put('torso', i, L(0, 3, 0));
      [-1, 1].forEach((sd, k) => { const sh = L(sd * 1.5, 4, 0, k === 0 ? aL : aR, 0, sd * 0.1); put('sleeve', i * 2 + k, new THREE.Matrix4().multiplyMatrices(sh, local(0, -0.78, 0))); put('hand', i * 2 + k, new THREE.Matrix4().multiplyMatrices(sh, local(0, -1.77, 0))); });
      const head = L(0, 4.78, 0); put('head', i, head);
      put('cap', i, new THREE.Matrix4().multiplyMatrices(head, local(0, 0.74, -0.02))); put('back', i, new THREE.Matrix4().multiplyMatrices(head, local(0, 0.2, -0.62)));
      [-1, 1].forEach((sd, k) => put('hairL', i * 2 + k, new THREE.Matrix4().multiplyMatrices(head, n.style === 2 ? local(sd * 0.9, -0.5, -0.1, 0, 0, 0, 1, 1, 1) : local(sd * 0.84, 0.36, 0.1, 0, 0, 0, 1, 0.34, 1))));
      put('hat', i, new THREE.Matrix4().multiplyMatrices(head, n.hat ? local(0, 0.95, 0, 0, 0, 0) : local(0, 0, 0, 0, 0, 0, 0, 0, 0))); put('brim', i, new THREE.Matrix4().multiplyMatrices(head, n.hat ? local(0, 0.78, 0.95) : local(0, 0, 0, 0, 0, 0, 0, 0, 0)));
      put('pack', i, new THREE.Matrix4().multiplyMatrices(root, n.pack ? local(0, 3.3, -0.95) : local(0, 0, 0, 0, 0, 0, 0, 0, 0)));
      const fm = (show: boolean) => new THREE.Matrix4().multiplyMatrices(head, show ? local(0, -0.02, 0.775) : local(0, 0, 0, 0, 0, 0, 0, 0, 0));
      put('faceN', i, fm(p.expr === 'neutral')); put('faceF', i, fm(p.expr === 'fear')); put('faceT', i, fm(p.expr === 'talk'));
    });
    Object.values(R.current).forEach((m) => { if (m) m.instanceMatrix.needsUpdate = true; });
  }, [frame, npcs, camPos?.[0], camPos?.[2], avoid.length]);
  const body = (k: string, g: THREE.BufferGeometry, n: number, rough = 0.7) => <instancedMesh key={k} ref={set(k)} args={[g, undefined as any, n]} castShadow receiveShadow frustumCulled={false}><meshStandardMaterial roughness={rough} /></instancedMesh>;
  const face = (k: string, tex: THREE.Texture) => <instancedMesh key={k} ref={set(k)} args={[geos.face, undefined as any, N]} frustumCulled={false}><meshStandardMaterial map={tex} transparent roughness={0.7} polygonOffset polygonOffsetFactor={-2} depthWrite={false} /></instancedMesh>;
  return (
    <group>
      {body('leg', geos.leg, N * 2)}{body('boot', geos.boot, N * 2, 0.5)}{body('torso', geos.torso, N)}{body('sleeve', geos.sleeve, N * 2)}{body('hand', geos.hand, N * 2, 0.5)}{body('head', geos.head, N, 0.45)}
      {body('cap', geos.cap, N, 0.45)}{body('back', geos.back, N)}{body('hairL', geos.hairL, N * 2)}{body('hat', geos.hat, N)}{body('brim', geos.brim, N)}{body('pack', geos.pack, N)}
      {face('faceN', faces.neutral)}{face('faceF', faces.fear)}{face('faceT', faces.talk)}
    </group>
  );
};
