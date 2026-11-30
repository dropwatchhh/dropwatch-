---
name: roblox-horror-short
description: Make a 60s+ vertical (9:16) Roblox-style horror storytime short for TikTok - original script, Kokoro voiceover, one-word-at-a-time lime captions, shot-by-shot clips, free music, rendered with Remotion. Use when the user wants a new short in this style or wants to re-render with new clips, script or voice.
---

# Roblox horror storytime short (free tools only)

Style (analysed from a reference, not copied): vertical 1080x1920 @30fps, 60-75s, first-person narrated story,
cuts every ~3s between Roblox-style shots with slow push-ins + subtle handheld shake, ONE lowercase word at a time
in heavy rounded lime-yellow (#EDFD00) with thick black outline at ~65% of frame height, continuous quiet
ambient bed under the voice (~-16 LUFS voice, bed ~-30 LUFS).
Story structure: hook (first 3s) -> world -> rules -> incident -> warning -> twist -> cliffhanger (no resolution).

Project layout (all under `video/`): `story/script.txt` (one sentence/line), `story/shots.json` (shot per line/frac),
`scripts/tts_align.py` (Kokoro voice + per-word timing), `scripts/build.sh` (voice, loudness, clips manifest),
`remotion/` (React composition), `remotion/public/clips/S01.mp4...` (user's recorded clips), `out/` (renders).
Recording guide for the user: `video/RECORDING_GUIDE.md`.

## Workflow
1. Write/ask for an ORIGINAL script into `story/script.txt` (>=200 words ~ 75-85s at speed 1.05). Never reuse a
   reference video's script, footage or audio. Get the user's OK on the script first.
2. Edit `story/shots.json`: one entry per shot `{id, line, frac, title, camera, move}`. `line` = script line index,
   `frac` = where in that line the shot starts (0-1). Aim for a cut every 2-4s. Keep ids S01, S02...
3. `cd video && scripts/build.sh <voice> <speed>` (voices: af_heart, am_michael, bm_george; default af_heart 1.05).
   This writes `remotion/public/{voice.wav,timing.json,shots.json,clips.json}`.
4. Clips: files named by shot id in `remotion/public/clips/` (e.g. `S07.mp4`) replace the placeholder cards automatically
   (re-run build.sh to refresh clips.json). Missing clips stay as labelled placeholders.
5. Music: `remotion/public/music.wav` (synthesised dark drone, 95s, original). Replace with a CC0 track if wanted
   (check the license page; keep credit info for CC-BY).
6. Test (10s): `cd video/remotion && npx remotion render src/index.ts Short ../out/test_10s.mp4 --frames=0-299 --codec=h264 --crf=20`
7. Full: same command without `--frames` -> `../out/full.mp4`. Then verify: `ffprobe -v error -show_entries format=duration -of csv=p=0 out/full.mp4`
   (must be >= 60s) and look at a frame contact sheet.

## Setup notes (reproducible)
- Remotion 4.0.547 pinned (free for individuals / <=3-person companies; check remotion.dev/license for anything bigger).
- `python3 -m venv .venv-tts` with Python 3.12 (kokoro needs <3.13): `pip install torch --index-url https://download.pytorch.org/whl/cpu; pip install kokoro==0.9.4 soundfile` (Apache-2.0).
- Rendering uses `/opt/pw-browsers/chromium` (set in `remotion.config.ts`); on other machines remove that line.
- Captions come from Kokoro's own word timestamps (no whisper needed). For a human voiceover instead, transcribe with
  `@remotion/install-whisper-cpp` and map to the same `timing.json` shape.
- Caption style lives in `remotion/src/Short.tsx` (`CaptionWord`, `CAPTION_COLOR`).
