# Short-Video Style Guide (v4 — from the reference recording + house rules)

**Source:** your screen recording `reference/ref.mp4`. I looked at frames (every 0.5 s) and measured the audio. Each line is tagged:
- **SEEN** = I looked at the frames. **MEASURED** = computed from the file. **TRANSCRIBED** = Whisper (free, local) on the audio.
- **NOT VERIFIED** = I can't tell from the file (I can't hear). **MY CHOICE** = my design for our original videos.

Nothing from the reference (character, script, logos, music, voice) is reused. Only the format and craft are studied.

## 1. File facts (MEASURED)
- Length **47.0 s** = **~43 s of story + ~4 s TikTok end-card** (platform outro; ignore it). Story speech ends at 42.5 s.
- **9:16 vertical**, recording is 576×1024 at 30 fps (the original may be higher resolution).
- Audio: stereo AAC, 44.1 kHz.

## 2. Art style (SEEN)
- Flat vector cartoon, thick dark outlines, saturated colors, subtle texture on backgrounds.
- Characters have big expressive faces (heavy-lidded to wide-eyed, sweat drops, "!" marks). Faces and hair are detailed with shapes and freckles/blemishes.
- Rooms are cluttered with storytelling props (pizza boxes, cash, posters). Background is a dark teal bedroom; flashbacks switch to a different color world (purple stage, pale bathroom tiles, lined notebook paper).
- Layered UI overlays: calendar badges, phone notification banners, group-chat window, a progress-bar HUD at the top, choice cards.
- Lighting is simple: spotlight cones, glow, vignette-like dark corners. Not 3D.

## 3. Shot timing (SEEN + MEASURED cuts)
~15 cuts in 43 s, so a new shot every ~2.9 s on average (range 1.1–6.9 s). Cut times (s): 3.0, 5.0, 6.9, 11.7, 15.1, 16.2, 19.4, 20.6, 22.9, 24.0, 25.6, 32.4, 34.6, 38.9, 43.

| Time | Shot (SEEN) |
|---|---|
| 0–3.0 | Hero close-up of the lead at his desk. "DAY 0" tag, age and calendar-stat badges pop in |
| 3.0–5.0 | Wide shot of the room, floating cash |
| 5.0–6.9 | Prop insert (toothbrush in package) with "NEW!" then "EW!" |
| 6.9–11.7 | Lead with phone; notification banner slides in; countdown badge pops; face goes shocked |
| 11.7–15.1 | Group-chat window; messages appear one by one |
| 15.1–16.2 | Extreme close-up reaction (eyes wide, "!") |
| 16.2–25.6 | Flashback sequence (4–5 shots, 1.1–3.2 s each) in a new color world, with "10 YEARS AGO • REC" overlay |
| 25.6–32.4 | Back to present; "30 DAYS" HUD; A/B choice cards |
| 32.4–34.6 | Gross-out prop shot ("GROSS!") |
| 34.6–38.9 | Cliffhanger prop: mystery box with "?" and caution tape |
| 38.9–43 | Poll call-to-action: A/B cards, "COMMENT", "FOLLOW" tag |

## 4. Camera movement (SEEN, partly NOT VERIFIED)
- Mostly **static framing with hard cuts**. Close-up for emotion, wide for context, insert shots for props.
- Motion comes from **elements popping, sliding and floating in** (badges, banners, bills, messages), not big camera moves.
- Small push-ins or drifts inside shots **NOT VERIFIED**: I sampled at 2 fps.

## 5. Transitions (SEEN)
- **Hard cuts** on narration beats. No wipes or fades seen at 2 fps.
- Scene changes are sold by a **color-world change + overlay text** (purple "SENIOR PROM"-style flashback, "REC" overlay) rather than an effect.

## 6. Captions (SEEN)
- **2–3 words at a time**, changing about every 0.5–0.7 s, in step with the voice.
- ALL CAPS, condensed bold sans, white with a thick dark outline; one key word per chunk in **yellow**.
- Position: **lower-middle, roughly 60–68 % down the frame**, centered, clear of the platform watermark on the right.
- Extra on-screen text is separate from captions: sticker-style labels ("NEW!", "GROSS!", "COMMENT!").

## 7. Narration pacing (TRANSCRIBED + MEASURED)
- **158 words in 42.5 s = 3.7 words/second** (about 220 wpm). That is fast.
- Single narrator. Sentences are short. Pauses of 0.36–0.56 s only after sentence ends (8 of them); everything else runs continuously. No silent gaps.
- Voice pitch (MEASURED): median ~131 Hz (10th–90th percentile 99–222 Hz). **Tone, emotion, accent and whether it's a human or synthetic voice: NOT VERIFIED** (I can't hear).

## 8. Music and sound effects (MEASURED, rest NOT VERIFIED)
- Sound is **continuous, with no silence from 0 to ~43 s**. Between words the level stays at about −27 dBFS, versus about −24 dBFS for speech. So something other than the voice plays under it throughout.
- Integrated loudness **−18.8 LUFS**, peak ~0 dBFS, loudness range 9 LU. A loud peak (~−7 dBFS) near 43 s is the TikTok end-card sting.
- **What the music is (genre, mood, tempo, instruments) and what the sound effects are: NOT VERIFIED.** I need your description.

## 9. Story structure (SEEN + TRANSCRIBED)
A "series episode" format:
1. **0–7 s Intro stats:** meet the lead with funny, specific numbers on screen.
2. **7–15 s Inciting event:** a phone notification and a countdown (30 days).
3. **15–25 s Flashback:** emotional backstory with a sympathetic wound.
4. **25–33 s Challenge:** "you control the glow-up", a progress HUD and an A/B choice.
5. **33–39 s Cliffhanger prop:** a mystery object with a hook line.
6. **39–43 s Call to action:** comment A or B, follow for the next day.

## 0. HARD RULES (set by you; apply to every video)
1. **Length: every video must be LONGER than 60 seconds. Target 65-75 seconds.** `build.py` enforces this: any story whose resolved timeline is 60 s or less is **blocked before rendering**, and a finished file of 60 s or less is deleted with an error.
2. **No padding.** Reach the length with new story beats, surprises and animation, not slow pauses or repeated shots. Keep the fast pace (about 3.5-3.7 spoken words/s, pauses under about 0.4 s).
3. **Keep the A/B choice ending** (both options on screen with pictures, read aloud, held long enough to read, then "Follow to see the winner").
4. **Natural character animation:** arms and legs must move like a person's (tapered limbs, hands with fingers, slight natural bend at rest, follow-through on swings).
5. Original characters, script, music and sounds every time; nothing from the reference is reused.

## 10. Our defaults for original videos (MY CHOICE)
| Area | Choice |
|---|---|
| Length / format | **65–75 s (must be > 60 s)**, 9:16, 1080×1920, 30 fps, no platform end-card |
| Characters | Original humans, never based on real people; made-up names |
| Art | Flat vector with bold outlines, richer shading and lighting than the reference |
| Hook | Something weird or funny in frame 1, a short caption from 0 s, a funny sound in the first second; open with the transformation |
| Shot cadence | New shot every 2–3 s; one big element pop at least every 2 s |
| Captions | 2–3 words, uppercase condensed bold, white with dark outline, key word in accent color, ~65 % down |
| Narration | ~3.2–3.5 words/s (slightly slower than the reference for clarity), pause only at sentence ends |
| Audio | Original synthesized music bed under the voice, ~−18 LUFS; original synthesized SFX; no copied music or voices |
| Structure | Same six-part series arc, with all-new content |

## 11. Pipeline
- Free and local: Piper and `espeak-ng` voices, Pillow drawing at 2× with supersampling, `ffmpeg` mux, numpy-synthesized music and effects. Already installed in `shortmaker/`.
- Reanimate: frame extraction and filmstrips (done), and comparing our test video with the reference at the shot-cut level.
