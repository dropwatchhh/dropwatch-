import React, { useLayoutEffect } from 'react';
import * as THREE from 'three';
import { AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig, Easing } from 'remotion';
import { ThreeCanvas } from '@remotion/three';
import { useThree } from '@react-three/fiber';
import { EffectComposer, Bloom, DepthOfField, Vignette, N8AO } from '@react-three/postprocessing';
import { Avatar3D } from './Avatar3D';
import { Sky, Street, Market, Shelter, Particles, Root } from './World';
import type { Expr } from './textures';

type V3 = [number, number, number];

const Rig: React.FC<{ pos: V3; look: V3; fov: number; roll?: number }> = ({ pos, look, fov, roll = 0 }) => {
  const { camera } = useThree();
  useLayoutEffect(() => {
    camera.position.set(...pos); camera.up.set(Math.sin(roll), Math.cos(roll), 0); camera.lookAt(...look);
    (camera as THREE.PerspectiveCamera).fov = fov; (camera as THREE.PerspectiveCamera).near = 0.3; (camera as THREE.PerspectiveCamera).far = 1500; camera.updateProjectionMatrix();
  }, [pos[0], pos[1], pos[2], look[0], look[1], look[2], fov, roll]);
  return null;
};

export type PostMode = string; // e.g. 'ao,dof,bloom,vig' or 'none'
const Post: React.FC<{ focus: V3; bokeh?: number; bloom?: number; ao?: number; mode?: PostMode }> = ({ focus, bokeh = 3, bloom = 0.9, ao = 3, mode = 'ao,dof,bloom,vig' }) => {
  const m = mode.split(',');
  if (mode === 'none') return null;
  return (
    <EffectComposer multisampling={0}>
      {m.includes('ao') ? <N8AO aoRadius={ao} distanceFalloff={1.2} intensity={2.4} quality="performance" /> : <></>}
      {m.includes('dof') ? <DepthOfField target={focus} focalLength={0.05} bokehScale={bokeh} height={480} /> : <></>}
      {m.includes('bloom') ? <Bloom intensity={bloom} luminanceThreshold={0.62} luminanceSmoothing={0.25} mipmapBlur /> : <></>}
      {m.includes('vig') ? <Vignette eskil={false} offset={0.25} darkness={0.7} /> : <></>}
    </EffectComposer>
  );
};

const Frame: React.FC<{ children: React.ReactNode; fov?: number }> = ({ children, fov = 70 }) => {
  const { width, height } = useVideoConfig();
  return (
    <AbsoluteFill style={{ background: '#000' }}>
      <ThreeCanvas width={width} height={height} shadows camera={{ fov, near: 0.3, far: 1500, position: [0, 3, 10] }} gl={{ antialias: true, preserveDrawingBuffer: true }}>
        {children}
      </ThreeCanvas>
    </AbsoluteFill>
  );
};

const ExteriorLights: React.FC<{ key2?: number }> = () => (
  <>
    <fogExp2 attach="fog" args={['#8c1313', 0.0105]} />
    <hemisphereLight args={['#ff5a48', '#3a1a1c', 1.25]} />
    <directionalLight position={[-40, 38, 28]} intensity={2.6} color="#ffb09a" castShadow shadow-mapSize={[2048, 2048]} shadow-camera-left={-70} shadow-camera-right={70} shadow-camera-top={60} shadow-camera-bottom={-60} shadow-camera-near={1} shadow-camera-far={220} shadow-bias={-0.0004} />
  </>
);

// A: reference-style wide street shot with the avatar mid-ground (lens ~72)
export const ShotA: React.FC<{ mode?: string }> = ({ mode = 'ao,dof,bloom,vig' }) => (
  <Frame fov={72}>
    <ExteriorLights /><Sky /><Street />
    <Avatar3D position={[-2, 0, 0]} expr="neutral" armL={0.2} armR={-0.2} />
    <Particles frame={10} center={[0, 12, -6]} spread={[40, 24, 50]} />
    <Rig pos={[-4, 3.1, 13]} look={[-1.5, 3.6, -10]} fov={72} />
    <Post mode={mode}  focus={[-2, 3, 0]} bokeh={2.5} />
  </Frame>
);

// B: supermarket interior, avatar turned 3/4, strong orange window glow
export const ShotB: React.FC<{ mode?: string }> = ({ mode = 'ao,dof,bloom,vig' }) => (
  <Frame fov={66}>
    <fogExp2 attach="fog" args={['#3a1a14', 0.006]} />
    <hemisphereLight args={['#ff8a60', '#2a1a14', 0.55]} />
    <Market />
    <Avatar3D position={[1.5, 0, -2]} rotationY={-0.7} expr="worry" armL={0.5} armR={-0.15} />
    <Particles frame={10} center={[0, 8, -20]} spread={[24, 10, 50]} n={60} />
    <Rig pos={[5.2, 3.6, 10]} look={[1, 3.3, -6]} fov={66} />
    <Post mode={mode}  focus={[1.5, 3, -2]} bokeh={3} ao={2.5} bloom={1.1} />
  </Frame>
);

// C: wide-lens close-up of the face, hanging bulb key light, blurred shelter behind
export const ShotC: React.FC<{ e?: Expr; mode?: string }> = ({ e = 'worry', mode = 'ao,dof,bloom,vig' }) => (
  <Frame fov={78}>
    <fogExp2 attach="fog" args={['#2a2a22', 0.01]} />
    <hemisphereLight args={['#aaa890', '#1a1a14', 0.45]} />
    <Shelter />
    <Avatar3D position={[0, 0, 0]} rotationY={0.25} expr={e} headYaw={0.12} />
    <Rig pos={[0.3, 5.0, 4.4]} look={[0, 4.6, 0]} fov={78} />
    <Post mode={mode}  focus={[0, 4.8, 0]} bokeh={4} ao={1.5} bloom={1.4} />
  </Frame>
);

// D: camera move through the street (5 s): high push-in, drops toward the avatar, slight roll and sway
export const ShotD: React.FC<{ mode?: string }> = ({ mode = 'ao,dof,bloom,vig' }) => {
  const f = useCurrentFrame();
  const t = interpolate(f, [0, 149], [0, 1], { easing: Easing.inOut(Easing.cubic) });
  const pos: V3 = [interpolate(t, [0, 1], [-9, -4]) + Math.sin(f / 18) * 0.25, interpolate(t, [0, 1], [15, 3.1]) + Math.sin(f / 11) * 0.06, interpolate(t, [0, 1], [46, 13])];
  const look: V3 = [interpolate(t, [0, 1], [-2, -1.5]), interpolate(t, [0, 1], [5, 3.6]), interpolate(t, [0, 1], [-30, -10])];
  return (
    <Frame fov={78}>
      <ExteriorLights /><Sky /><Street />
      <Avatar3D position={[-2, 0, 0]} expr="neutral" armL={0.2 + Math.sin(f / 20) * 0.04} armR={-0.2 - Math.sin(f / 20) * 0.04} />
      <Particles frame={f} center={[0, 12, -10]} spread={[44, 26, 80]} />
      <Rig pos={pos} look={look} fov={interpolate(t, [0, 1], [82, 72])} roll={interpolate(t, [0, 1], [0.12, 0.0]) + Math.sin(f / 25) * 0.01} />
      <Post mode={mode}  focus={[-2, 3, 0]} bokeh={2.2} />
    </Frame>
  );
};
