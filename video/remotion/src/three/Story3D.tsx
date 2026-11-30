import React, { useLayoutEffect } from 'react';
import * as THREE from 'three';
import { AbsoluteFill, Sequence, useCurrentFrame, useVideoConfig } from 'remotion';
import { ThreeCanvas } from '@remotion/three';
import { useThree } from '@react-three/fiber';
import { Avatar3D, Anim } from './Avatar3D';
import { Bus, HollowWalker, Room, RoomKind } from './Sets';
import { TownScene, TOWNS, getTown } from './Town3D';
import { Crowd3D } from './Crowd3D';
import { StoryProps, PropSpec } from './StoryProps';
import type { CrowdCfg } from './crowd-gen';
import { toWorld } from './town-core';
import type { Expr } from './textures';
import { CaptionWord, fontCss, Word } from '../Short';

type V3 = [number, number, number];
export type ActorSpec = { o: string; x: number; z: number; y?: number; r?: number; e?: Expr; a?: Anim; s?: number; to?: [number, number]; talk?: boolean; look?: number };
export type ShotSpec = {
  from: number; to: number; set: 'street' | 'redstreet' | 'room' | 'market' | 'woods' | 'tower'; room?: RoomKind;
  focus: V3; cam: string; dist: number; h: number; fov: number; ang: number; roll?: number;
  actors: ActorSpec[]; props?: PropSpec[]; monster?: { x: number; z: number; r?: number; s?: number; to?: [number, number] }; bus?: { x: number; z: number; r?: number }; lamps?: boolean;
};
export type Story3DProps = { durationInFrames: number; words: Word[]; shots: ShotSpec[]; sets: string[]; town: string; crowd?: CrowdCfg };
const ROOM_AT: V3 = [600, 0, 0];

const Rig: React.FC<{ pos: V3; look: V3; fov: number; roll: number }> = ({ pos, look, fov, roll }) => {
  const { camera } = useThree();
  useLayoutEffect(() => {
    camera.position.set(...pos); camera.up.set(Math.sin(roll), Math.cos(roll), 0); camera.lookAt(...look);
    const c = camera as THREE.PerspectiveCamera; c.fov = fov; c.near = 0.3; c.far = 2000; c.updateProjectionMatrix();
  }, [pos[0], pos[1], pos[2], look[0], look[1], look[2], fov, roll]);
  return null;
};
const ease = (u: number) => u * u * (3 - 2 * u);
const lerp = (a: number, b: number, u: number) => a + (b - a) * u;

const Scene: React.FC<{ shot: ShotSpec; frame: number; town: string; crowd?: CrowdCfg }> = ({ shot, frame, town, crowd }) => {
  const cfg = TOWNS[town] ?? TOWNS.marlow;
  const doors = getTown(cfg).doors; const az = cfg.anchors.street[2];
  const crowdW = crowd ? { ...crowd, area: { xs: crowd.area.xs, zs: [crowd.area.zs[0] + az, crowd.area.zs[1] + az] as [number, number] } } : null;
  const u = Math.min(1, Math.max(0, (frame - shot.from) / Math.max(1, shot.to - shot.from - 1))); const e = ease(u), t = frame / 30;
  const inRoom = shot.set === 'room';
  const W = (v: V3): V3 => (inRoom ? [ROOM_AT[0] + v[0], v[1], ROOM_AT[2] + v[2]] : toWorld(cfg, shot.set, v));
  const [fx, fy, fz] = shot.focus; let d = shot.dist, h = shot.h, ang = shot.ang, roll = shot.roll ?? 0; const fov = shot.fov;
  switch (shot.cam) {
    case 'push': d = lerp(d * 1.2, d * 0.82, e); break; case 'pull': d = lerp(d * 0.8, d * 1.2, e); break;
    case 'high': h = lerp(h * 2.4, h, e); d = lerp(d * 1.3, d * 0.9, e); break; case 'orbit': ang = ang + lerp(-0.45, 0.45, e); break;
    case 'dutch': roll = lerp(0.14, 0.06, e); d = lerp(d * 1.1, d * 0.85, e); break; case 'low': h = lerp(h, h * 1.25, e); d = lerp(d * 1.1, d * 0.9, e); break;
    case 'close': d = lerp(d * 1.1, d * 0.85, e); break; case 'rise': h = lerp(h * 0.5, h * 1.7, e); break; default: break;
  }
  const sh = Math.sin(frame / 7 + shot.from) * 0.05, sh2 = Math.cos(frame / 9 + shot.from) * 0.04;
  const focusW = W([fx, fy, fz]); const pos: V3 = [focusW[0] + Math.sin(ang) * d + sh, focusW[1] + h + sh2, focusW[2] + Math.cos(ang) * d];
  const act = (a: ActorSpec, i: number) => {
    const p0 = W([a.x, a.y ?? 0, a.z]); const p1 = a.to ? W([a.to[0], a.y ?? 0, a.to[1]]) : p0;
    const px = lerp(p0[0], p1[0], a.to ? u : 0), pz = lerp(p0[2], p1[2], a.to ? u : 0);
    const dist = Math.hypot(p1[0] - p0[0], p1[2] - p0[2]), spd = a.to ? dist / Math.max(0.1, (shot.to - shot.from) / 30) : 0;
    const rot = a.to ? Math.atan2(p1[0] - p0[0], p1[2] - p0[2]) : a.r ?? 0;
    const ex: Expr = a.talk ? (['talkA', 'talkB', 'neutral', 'talkB'][Math.floor(frame / 4) % 4] as Expr) : a.e ?? 'neutral';
    return <Avatar3D key={i} outfit={a.o} position={[px, p0[1], pz]} rotationY={rot} scale={a.s ?? 1} expr={ex} anim={a.a ?? (a.to ? (spd > 6 ? 'run' : 'walk') : a.talk ? 'talk' : 'idle')} t={t + i} headYaw={a.look ?? 0} speed={a.to ? spd : undefined} talking={!!a.talk} />;
  };
  const mon = shot.monster, busS = shot.bus;
  const mp0 = mon ? W([mon.x, 0, mon.z]) : null, mp1 = mon?.to ? W([mon.to[0], 0, mon.to[1]]) : mp0;
  const bp = busS ? W([busS.x, 0, busS.z]) : null;
  const [fc, fd]: [string, number] = inRoom ? ['#2a1614', 0.004] : shot.h > 200 ? [cfg.fog[0], 0.0001] : cfg.fog;
  return (
    <>
      <fogExp2 attach="fog" args={[fc, fd]} />
      <group visible={!inRoom}><TownScene cfg={cfg} frame={frame} weatherCenter={[focusW[0], focusW[1], focusW[2] - 6]} /></group>
      {!inRoom && crowdW && <Crowd3D cfg={crowdW} doors={doors} frame={frame} camPos={pos} avoid={shot.actors.map((a) => { const w = W([a.x, 0, a.z]); return [w[0], w[2]] as [number, number]; })} />}
      {inRoom && <hemisphereLight args={['#d8b8a0', '#3a2a24', 0.85]} />}
      <directionalLight position={[pos[0] * 0.6 + 2, pos[1] + 6, pos[2] * 0.6 + 8]} intensity={inRoom ? 1.5 : 1.15} color="#ffc8a0" />
      <group position={ROOM_AT} visible={inRoom}><Room kind={shot.room ?? 'bedroom'} frame={frame} /></group>
      {shot.actors.map(act)}
      <StoryProps specs={shot.props} W={W} frame={frame} />
      {mon && mp0 && mp1 && <HollowWalker position={[lerp(mp0[0], mp1[0], mon.to ? e : 0), 0, lerp(mp0[2], mp1[2], mon.to ? e : 0)]} rotationY={mon.r ?? 0} scale={mon.s ?? 0.55} t={t} />}
      {busS && bp && <group position={bp} rotation={[0, busS.r ?? 0, 0]}><Bus /></group>}
      <Rig pos={pos} look={focusW} fov={fov} roll={roll} />
    </>
  );
};

export const Story3D: React.FC<Story3DProps> = ({ words, shots, town, crowd }) => {
  const frame = useCurrentFrame(); const { width, height, fps } = useVideoConfig();
  const shotIdx = Math.max(0, shots.findIndex((s) => frame >= s.from && frame < s.to)); const shot = shots[shotIdx] ?? shots[shots.length - 1];
  if (!shot) return <AbsoluteFill style={{ background: '#000' }} />;
  return (
    <AbsoluteFill style={{ background: '#000' }}>
      <style>{fontCss}</style>
      <ThreeCanvas key={shotIdx} width={width} height={height} dpr={[0.25, 2]} shadows camera={{ fov: 100, near: 0.3, far: 2000, position: [0, 3, 10] }} gl={{ antialias: true, preserveDrawingBuffer: true }}>
        <Scene shot={shot} frame={frame} town={town} crowd={crowd} />
      </ThreeCanvas>
      <AbsoluteFill style={{ background: 'radial-gradient(ellipse at center, transparent 50%, rgba(0,0,0,0.6) 100%)' }} />
      {words.map((w, i) => {
        const from = Math.round(w.start * fps); const next = words[i + 1]; const endT = Math.min(next ? next.start : w.end + 0.4, w.end + 0.45);
        return <Sequence key={i} from={from} durationInFrames={Math.max(3, Math.round(endT * fps) - from)} layout="none"><CaptionWord text={w.text} /></Sequence>;
      })}
    </AbsoluteFill>
  );
};
