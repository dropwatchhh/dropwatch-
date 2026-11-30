import React, { useLayoutEffect } from 'react';
import * as THREE from 'three';
import { AbsoluteFill, Sequence, useCurrentFrame, useVideoConfig } from 'remotion';
import { ThreeCanvas } from '@remotion/three';
import { useThree } from '@react-three/fiber';
import { Avatar3D, Anim } from './Avatar3D';
import { Sky, Street, Market, Particles } from './World';
import { Room, RoomKind, Woods, Tower, Bus, HollowWalker } from './Sets';
import type { Expr } from './textures';
import { CaptionWord, fontCss, Word } from '../Short';

type V3 = [number, number, number];
export type ActorSpec = { o: string; x: number; z: number; y?: number; r?: number; e?: Expr; a?: Anim; s?: number; to?: [number, number]; talk?: boolean; look?: number };
export type ShotSpec = {
  from: number; to: number; set: 'street' | 'redstreet' | 'room' | 'market' | 'woods' | 'tower'; room?: RoomKind;
  focus: V3; cam: string; dist: number; h: number; fov: number; ang: number; roll?: number;
  actors: ActorSpec[]; monster?: { x: number; z: number; r?: number; s?: number; to?: [number, number] }; bus?: { x: number; z: number; r?: number }; lamps?: boolean;
};
export type Story3DProps = { durationInFrames: number; words: Word[]; shots: ShotSpec[]; sets: string[]; fogs?: Record<string, [string, number]> };

const FOG: Record<string, [string, number]> = { street: ['#7a1010', 0.0135], redstreet: ['#8a0e0e', 0.019], room: ['#2a1614', 0.004], market: ['#3a1a14', 0.006], woods: ['#6a0d0d', 0.02], tower: ['#7a0e0e', 0.012] };

const Rig: React.FC<{ pos: V3; look: V3; fov: number; roll: number }> = ({ pos, look, fov, roll }) => {
  const { camera } = useThree();
  useLayoutEffect(() => {
    camera.position.set(...pos); camera.up.set(Math.sin(roll), Math.cos(roll), 0); camera.lookAt(...look);
    const c = camera as THREE.PerspectiveCamera; c.fov = fov; c.near = 0.3; c.far = 1500; c.updateProjectionMatrix();
  }, [pos[0], pos[1], pos[2], look[0], look[1], look[2], fov, roll]);
  return null;
};

const ease = (u: number) => u * u * (3 - 2 * u);
const lerp = (a: number, b: number, u: number) => a + (b - a) * u;

const Scene: React.FC<{ shot: ShotSpec; frame: number; sets: string[] }> = ({ shot, frame, sets }) => {
  const u = Math.min(1, Math.max(0, (frame - shot.from) / Math.max(1, shot.to - shot.from - 1)));
  const e = ease(u), t = frame / 30;
  // camera presets
  const [fx, fy, fz] = shot.focus; let d = shot.dist, h = shot.h, ang = shot.ang, roll = shot.roll ?? 0, fov = shot.fov;
  switch (shot.cam) {
    case 'push': d = lerp(d * 1.2, d * 0.82, e); break;
    case 'pull': d = lerp(d * 0.8, d * 1.2, e); break;
    case 'high': h = lerp(h * 2.4, h, e); d = lerp(d * 1.3, d * 0.9, e); break;
    case 'orbit': ang = ang + lerp(-0.45, 0.45, e); break;
    case 'dutch': roll = lerp(0.14, 0.06, e); d = lerp(d * 1.1, d * 0.85, e); break;
    case 'low': h = lerp(h, h * 1.25, e); d = lerp(d * 1.1, d * 0.9, e); break;
    case 'close': d = lerp(d * 1.1, d * 0.85, e); break;
    case 'rise': h = lerp(h * 0.5, h * 1.7, e); break;
    default: break;
  }
  const sh = Math.sin(frame / 7 + shot.from) * 0.05, sh2 = Math.cos(frame / 9 + shot.from) * 0.04;
  const pos: V3 = [fx + Math.sin(ang) * d + sh, fy + h + sh2, fz + Math.cos(ang) * d];
  const look: V3 = [fx, fy, fz];
  const fogKey = shot.set; const [fc, fd] = FOG[fogKey];
  const tint = shot.set === 'room' ? ['#d8b8a0', '#3a2a24', 0.85] : shot.set === 'market' ? ['#ff8a60', '#2a1a14', 0.55] : ['#ff4a3c', '#2a1214', 0.95];
  const outside = shot.set === 'street' || shot.set === 'redstreet' || shot.set === 'woods' || shot.set === 'tower';
  const act = (a: ActorSpec, i: number) => {
    const px = a.to ? lerp(a.x, a.to[0], e) : a.x, pz = a.to ? lerp(a.z, a.to[1], e) : a.z;
    const rot = a.to ? Math.atan2(a.to[0] - a.x, a.to[1] - a.z) : a.r ?? 0;
    const ex: Expr = a.talk ? (['talkA', 'talkB', 'neutral', 'talkB'][Math.floor(frame / 4) % 4] as Expr) : a.e ?? 'neutral';
    return <Avatar3D key={i} outfit={a.o} position={[px, a.y ?? 0, pz]} rotationY={rot} scale={a.s ?? 1} expr={ex} anim={a.a ?? (a.to ? 'walk' : 'idle')} t={t + i} headYaw={a.look ?? 0} />;
  };
  return (
    <>
      <fogExp2 key={fogKey} attach="fog" args={[fc, fd]} />
      <hemisphereLight args={[tint[0] as string, tint[1] as string, tint[2] as number]} />
      <Sky />
      <directionalLight position={[pos[0] * 0.6 + 2, pos[1] + 6, pos[2] * 0.6 + 8]} intensity={shot.set === 'room' ? 1.5 : 0.55} color="#ffc0aa" />
      {outside && <directionalLight position={[-40, 38, 28]} intensity={shot.set === 'woods' ? 1.5 : 1.9} color="#ff9a86" castShadow shadow-mapSize={[1024, 1024]} shadow-camera-left={-45} shadow-camera-right={45} shadow-camera-top={45} shadow-camera-bottom={-45} shadow-camera-near={1} shadow-camera-far={200} shadow-bias={-0.0004} />}
      {sets.includes('street') && <group visible={shot.set === 'street' || shot.set === 'redstreet'}><Street lampsOn={shot.lamps ?? false} length={150} /></group>}
      {sets.includes('market') && <group visible={shot.set === 'market'}><Market /></group>}
      {sets.includes('woods') && <group visible={shot.set === 'woods'}><Woods /></group>}
      {sets.includes('tower') && <group visible={shot.set === 'tower'}><Tower frame={frame} /></group>}
      {sets.includes('room') && <group visible={shot.set === 'room'}><Room kind={shot.room ?? 'bedroom'} frame={frame} /></group>}
      {shot.actors.map(act)}
      {shot.monster && <HollowWalker position={[shot.monster.to ? lerp(shot.monster.x, shot.monster.to[0], e) : shot.monster.x, 0, shot.monster.to ? lerp(shot.monster.z, shot.monster.to[1], e) : shot.monster.z]} rotationY={shot.monster.r ?? 0} scale={shot.monster.s ?? 0.55} t={t} />}
      {shot.bus && <group position={[shot.bus.x, 0, shot.bus.z]} rotation={[0, shot.bus.r ?? 0, 0]}><Bus /></group>}
      <Particles frame={frame} center={[fx, 12, fz - 6]} spread={[44, 24, 60]} n={shot.set === 'room' ? 30 : 110} seed={shot.set} />
      <Rig pos={pos} look={look} fov={fov} roll={roll} />
    </>
  );
};

export const Story3D: React.FC<Story3DProps> = ({ words, shots, sets }) => {
  const frame = useCurrentFrame();
  const { width, height, fps } = useVideoConfig();
  const shotIdx = Math.max(0, shots.findIndex((s) => frame >= s.from && frame < s.to));
  const shot = shots[shotIdx] ?? shots[shots.length - 1];
  if (!shot) return <AbsoluteFill style={{ background: '#000' }} />;
  return (
    <AbsoluteFill style={{ background: '#000' }}>
      <style>{fontCss}</style>
      <ThreeCanvas key={shotIdx} width={width} height={height} dpr={[0.25, 2]} shadows camera={{ fov: 100, near: 0.3, far: 1500, position: [0, 3, 10] }} gl={{ antialias: true, preserveDrawingBuffer: true }}>
        <Scene shot={shot} frame={frame} sets={sets} />
      </ThreeCanvas>
      <AbsoluteFill style={{ background: 'radial-gradient(ellipse at center, transparent 50%, rgba(0,0,0,0.6) 100%)' }} />
      {words.map((w, i) => {
        const from = Math.round(w.start * fps); const next = words[i + 1]; const endT = Math.min(next ? next.start : w.end + 0.4, w.end + 0.45);
        return <Sequence key={i} from={from} durationInFrames={Math.max(3, Math.round(endT * fps) - from)} layout="none"><CaptionWord text={w.text} /></Sequence>;
      })}
    </AbsoluteFill>
  );
};
