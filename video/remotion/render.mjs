// Usage: node scripts/render.mjs <jobs.json>   jobs: [{props: "path/props.json", out: "path/silent.mp4"}]
import { bundle } from '@remotion/bundler';
import { renderMedia, selectComposition } from '@remotion/renderer';
import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url';
const here = path.dirname(fileURLToPath(import.meta.url));
const root = here;
const jobs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const serveUrl = await bundle({ entryPoint: path.join(root, 'src/index.ts'), publicDir: path.join(root, 'public') });
for (const j of jobs) {
  const inputProps = JSON.parse(fs.readFileSync(j.props, 'utf8'));
  const composition = await selectComposition({ serveUrl, id: j.comp || 'Short', inputProps, browserExecutable: '/opt/pw-browsers/chromium' });
  let last = -1;
  await renderMedia({ composition, serveUrl, codec: 'h264', crf: j.crf || 18, outputLocation: j.out, inputProps, muted: true, concurrency: j.concurrency || 2, scale: j.scale || 1, frameRange: j.frameRange || null,
    browserExecutable: '/opt/pw-browsers/chromium', chromiumOptions: { gl: 'swangle' },
    onProgress: ({ progress }) => { const p = Math.floor(progress * 10); if (p !== last) { last = p; console.log(path.basename(j.out), p * 10 + '%'); } } });
  console.log('rendered', j.out);
}
