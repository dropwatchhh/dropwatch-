import fs from 'fs'; const core = await import('/home/user/dropwatch-/video/out/town/town-core.mjs'); const cfgs = JSON.parse(fs.readFileSync('/home/user/dropwatch-/video/out/town/towns.json','utf8')); const out = {};
for (const id of Object.keys(cfgs)) { const b = core.buildTown(cfgs[id]); out[id] = { anchor: cfgs[id].anchors.street, houses: b.houses.slice(0, 400) }; }
fs.writeFileSync('/home/user/dropwatch-/video/out/town/houses.json', JSON.stringify(out)); console.log(Object.keys(out).map(k => k + ':' + out[k].houses.length).join(' '));
