# Short-Video Style Guide (v0 — default choices)

**Provenance:** I did not watch or hear the TikTok reference. Every value below is **my choice (default)**, picked because you said "use defaults". Nothing here is measured from the reference. Edit any line and the pipeline will follow it (values live in `config.json`).

| Area | Default (my choice) |
|---|---|
| Length | 30 s (range 25–35 s) |
| Aspect ratio / size | 9:16 vertical, 1080×1920, 30 fps |
| Art style | Flat 2D cartoon: bold shapes, no outlines, soft grain, 5-color palette per story, big round eyes, simple parallax backgrounds |
| Shot timing | 8–10 shots, 2–4 s each. Hook shot ≤ 2 s. One new visual idea every 3 s. Final shot holds 2 s |
| Camera movement | Virtual camera on flat layers: slow push-in (100→108 %) on emotional beats, gentle pan/parallax on travel beats, quick shake (4 frames) on impacts. Never static for more than 3 s |
| Transitions | Mostly hard cuts on the beat. One whip-pan or iris wipe at the story turn. No fancy effects |
| Captions | Word-by-word, white bold sans (Inter Black), dark outline, lower-middle of frame (about 65 % down), ≤ 4 words on screen, current word highlighted in the story's accent color, small pop-in (scale 90→100 % in 3 frames). Stays inside TikTok-safe margins (clear of right-side buttons and bottom 15 %) |
| Narration pacing | ~2.6 words/second, ~78 words for 30 s. Short sentences. Pause 0.3–0.5 s before the twist. Single narrator |
| Music | Original synthesized loop, soft and warm, ~90 BPM, ducked 12 dB under the voice. No melodies copied from anywhere |
| Sound effects | Original synthesized: soft whoosh on cuts, pop on caption beats, one low rumble and one bright chime for the payoff |
| Story structure | Hook (0–3 s: a question or problem) → Setup (3–10) → Trouble rises (10–20) → Twist (20–25) → Payoff + one-line moral (25–30) |

## Pipeline defaults
- Voice: Piper `en_US-lessac-medium` (free, local, synthetic voice — not a real person's clone).
- Drawing: Python (Pillow / cairosvg) draws each layer; `ffmpeg` assembles video.
- Motion: camera and character moves driven by a keyframe + easing table (ease-out for arrivals, ease-in-out for pans). Reanimate is used to verify motion and compare the test video against the reference **only if** you later supply one.
- Audio: numpy-synthesized music and SFX, mixed with `ffmpeg`.
- Fully original: new characters, script, music and effects each time.
