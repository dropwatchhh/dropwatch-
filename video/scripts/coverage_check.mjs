// Empty-area check: for every planned camera (start/middle/end of each shot) cast a grid of rays into the merged town.
// A ray is "empty" when it looks down at bare ground > 70 units away, or points at the horizon band and hits nothing within 400 units.
// Usage: node scripts/coverage_check.mjs <town-core.mjs> <props3d.json>
import * as THREE from '/home/user/dropwatch-/video/remotion/node_modules/three/build/three.module.js';
import fs from 'fs';
const core = await import(process.argv[2]); const props = JSON.parse(fs.readFileSync(process.argv[3], 'utf8'));
const cfgs = JSON.parse(fs.readFileSync('/home/user/dropwatch-/video/out/town/towns.json', 'utf8')); const cfg = cfgs[props.town];
const built = core.buildTown(cfg); const meshes = ['wall', 'solid', 'glass'].filter((k) => built[k]).map((k) => new THREE.Mesh(built[k], new THREE.MeshBasicMaterial({ side: THREE.DoubleSide })));
const scene = new THREE.Scene(); meshes.forEach((m) => { m.updateMatrixWorld(); scene.add(m); }); const ray = new THREE.Raycaster(); ray.far = 400;
// skyline ring + tree ring exist in the renderer (not in this geometry): treat anything beyond 330 units in any direction as covered
const lerp = (a, b, u) => a + (b - a) * u; const ease = (u) => u * u * (3 - 2 * u);
let worst = 0; const rows = [];
props.shots.forEach((s, idx) => {
  if (s.set === 'room' || s.set === 'woods') return;
  const res = [];
  for (const u of [0, 0.5, 1]) {
    const e = ease(u); let d = s.dist, h = s.h, ang = s.ang;
    switch (s.cam) { case 'push': d = lerp(d * 1.2, d * 0.82, e); break; case 'pull': d = lerp(d * 0.8, d * 1.2, e); break; case 'high': h = lerp(h * 2.4, h, e); d = lerp(d * 1.3, d * 0.9, e); break; case 'orbit': ang += lerp(-0.45, 0.45, e); break; case 'dutch': d = lerp(d * 1.1, d * 0.85, e); break; case 'low': h = lerp(h, h * 1.25, e); d = lerp(d * 1.1, d * 0.9, e); break; case 'close': d = lerp(d * 1.1, d * 0.85, e); break; case 'rise': h = lerp(h * 0.5, h * 1.7, e); break; }
    const a = s.set === 'tower' ? cfg.anchors.landmark : s.set === 'woods' ? cfg.anchors.woods : cfg.anchors.street; const F = [a[0] + s.focus[0], s.focus[1], a[2] + s.focus[2]];
    const pos = new THREE.Vector3(F[0] + Math.sin(ang) * d, F[1] + h, F[2] + Math.cos(ang) * d); const cam = new THREE.PerspectiveCamera(s.fov, 9 / 16, 0.3, 2000); cam.position.copy(pos); cam.lookAt(F[0], F[1], F[2]); cam.updateMatrixWorld(true);
    let empty = 0, tot = 0, near = 0, all = 0;
    for (let i = 0; i < 9; i++) for (let j = 0; j < 16; j++) {
      const nd = new THREE.Vector3((i + 0.5) / 9 * 2 - 1, -((j + 0.5) / 16 * 2 - 1), 0.5).unproject(cam).sub(pos).normalize();
      ray.set(pos, nd); const hit0 = ray.intersectObjects(scene.children)[0]; all++; if (hit0 && hit0.distance < 6.0 && hit0.point.y > 1.5) near++;
      if (nd.y > 0.3) continue; tot++;
      const hit = hit0;
      if (nd.y < -0.02) { const gd = -pos.y / nd.y; if ((!hit || hit.distance > gd) && gd > 70 && gd < 330) empty++; }
      else if (!hit) { const far = pos.clone().addScaledVector(nd, 330); if (Math.hypot(far.x, far.z + 100) < 300) empty++; }
    }
    res.push(empty / Math.max(1, tot)); if (near / all > 0.05) rows.push([idx, s.set, s.cam, 'BLOCKED ' + (near / all * 100).toFixed(0) + '% of view within 6 units of the camera']);
  }
  const m = Math.max(...res); worst = Math.max(worst, m); rows.push([idx, s.set, s.cam, (m * 100).toFixed(0) + '%']);
});
const bad = rows.filter((r) => String(r[3]).startsWith('BLOCKED') || parseInt(r[3]) > 40);
console.log(`town ${props.town}: ${rows.length} outdoor shots checked, worst empty ${(worst * 100).toFixed(0)}%, flagged (>40%): ${bad.length}`); bad.forEach((r) => console.log('  FLAG shot', r.join(' ')));
