# Short-Video Style Guide (v2 — human characters, cold-open hooks)

**Provenance:** I did not watch or hear the TikTok reference. Every value below is **my choice (default)**, picked from your descriptions and instructions. Nothing here is measured from the reference. Edit any line and the pipeline follows it.

| Area | Default (my choice) |
|---|---|
| Length | 30 s (range 25–35 s) |
| Aspect ratio / size | 9:16 vertical, 1080×1920, 30 fps |
| Art style | Flat 2D cartoon: bold shapes, no outlines, soft grain, five-color palette per story, big expressive eyes, simple parallax backgrounds |
| **Characters** | **Human only (no animal leads).** Original designs, never based on a real person, celebrity or public figure. Simple, readable shapes: round or squarish heads, 2–3 signature props or colors per character, exaggerated emotion. Varied ages, builds and skin tones. Made-up names. |
| **Story tone** | Human and relatable: work, roommates, commuting, school, family, small embarrassments, small kindnesses. The weird part is the situation, not mean-spirited humor. No real brands or logos. |
| **Cold open (first second)** | Something weird, funny or surprising **before any setup**. Big movement in frame 1. A 3–4 word hook caption on screen from 0 s. A funny sound in the first second. |
| Surprise cadence | A new surprise, gag or reveal at least every 4 s |
| Shot timing | 8–10 shots, 2–4 s each. Hook shot ≤ 3 s. Final shot holds ~2 s |
| Camera movement | Virtual camera on flat layers: push-in on emotional beats, pans and parallax for travel, short shake on impacts, whip-pan at the story turn. Never static for more than 3 s |
| Transitions | Mostly hard cuts on the beat. One whip-pan or smash cut at the turn |
| Captions | Hook caption large at the top third (auto-fit so it never clips). Narration/dialogue captions word-by-word, white bold sans (Inter Black) with dark outline, lower-middle (about 65 % down), ≤ 4 words on screen, current word highlighted in the accent color with a small pop-in. Inside TikTok-safe margins |
| Narration pacing | About 2.6 words/second, roughly 55–70 words for 30 s since the open eats time. Short sentences. A 0.3–0.5 s pause before the twist. Character lines use a different synthetic voice from the narrator |
| Music | Original synthesized loop, soft and warm, ~90 BPM, ducked 12 dB under voices |
| Sound effects | Original synthesized: whoosh on cuts, pop on caption beats, a funny hook sound, a bright chime or swell at the payoff |
| Story structure | **Weird cold open → quick context (one line) → escalation with a new surprise every ~4 s → twist → warm payoff → ending built to loop into the first frame (rewatch bait)** |

## Pipeline defaults
- Voices: Piper `en_US-lessac-medium` (narrator) and `espeak-ng` (second, higher synthetic voice). Free, local, not a clone of any real person.
- Drawing: Python (Pillow) draws each frame at 2× and downsamples for anti-aliasing. A reusable **human character rig** (head, torso, arms, expressions, props) replaces the earlier animal rigs.
- Motion: keyframes and easing for camera and characters.
- Audio: numpy-synthesized music and SFX, mixed with `ffmpeg`.
- Reanimate is used for frame-by-frame inspection only if a reference recording is supplied later.
- Fully original every time: new characters, script, music and effects.

## Known fix queued
- In the first test stills, the 2-line hook caption ran past the screen edges. The hook will be auto-fit to the frame width.
