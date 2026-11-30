---
name: roblox-horror-short
description: Make 60s+ vertical (9:16) Roblox-style horror storytime shorts for TikTok. Original scripts, Kokoro voice, one-word lime captions, a reusable library of the user's own Roblox clips with animated placeholders, synthesised SFX and music, Remotion render, QC and a phone report. Use for the daily batch of 5 videos or for any single new short, re-render, or library question.
---

# Roblox horror storytime shorts (free tools only)

For the **daily batch of 5 videos** follow `DAILY.md` in this folder. It is the full runbook used by the scheduled task.

## Standing rules from the user (always apply)
- **Free only:** no paid plans, paid API credits or watermarks. Verify licences from official sources, install only inside `video/`, and **ask before adding any new tool or dependency**.
- **Never post anything to TikTok.** Output is files plus a private phone page only.
- **Originality:** every story is new (narrator, setting, threat, twist) and logged in `state/story_log.json`; never repeat one; never reuse any creator's script, footage or audio (reference videos are for analysis only).
- **Format:** 9:16, 1080x1920, 30 fps, at least 60 s, a new shot about every 3 s with push-ins, close-ups and camera movement; red sky, particles and black roots (own design); one lowercase word at a time, heavy rounded font, #EDFD00, black outline, drop shadow, about 65% down the frame; Kokoro voice (af_heart / am_michael / bm_george), quiet dark music, scary SFX, clear voice, about -16.8 LUFS.
- **Footage:** a reusable library of the user's own Roblox clips, mixed differently per video. Always tell the user which clips are missing, mark the 5 most important, and explain recording to a beginner (`RECORDING_GUIDE.md`, `library/STATUS.md`). Without clips use animated placeholders and put `DRAFT` in the file name and in the report.
- **Every run:** check length, resolution, audio and captions (the pipeline does), fix failures, and report anything that could not be fixed or finished. Save every script. No script approval is needed for scheduled runs.
- **Delivery:** dated folder `out/<date>/` plus a private Artifact page for phones, with title, caption and hashtags per video.
- **Schedule:** one daily scheduled cloud task around 3:00 AM America/New_York (cloud, because the user's computer may be off and the library, story log, fonts, tools and this skill all live in the git branch `claude/cool-cannon-vekgu9`). The schedule is only turned on after the user approves a full sample video and the timed 5-video test; report plan usage (see DAILY.md) and the confirmed next run time.

## Movie-mood theme and quality rules (user, 2026-11-30)
- **Theme:** stories inspired by the *mood* of films and shows like Stranger Things: mystery, horror, small towns, strange worlds. Original characters, places, monsters and plots only. Never copy names, scenes, logos, dialogue or music (no "Upside Down", no franchise names, no lookalike creatures or character names). Hook of 8 words or fewer, clear story, twist, cliffhanger; check `state/story_log.json` for repeats.
- **Visual quality:** clean, cinematic, true 3D (Three.js + @remotion/three, own procedural models, no placeholders), close to the reference style: wide lens, red sky, fog, particles, chunky roots, rounded blocky avatar, bloom and soft shadows, smooth animation.
- **Technical bar:** at least 60 s, 1080x1920, 30 fps, readable one-word captions, clear voice, balanced sound (about -16.8 LUFS). The visuals must show what the narration says; no placeholders.
- **Reuse:** reuse base avatar models and sets, but change outfits, hair and locations for each story.
- **Delivery:** send each video as soon as it passes its checks. If time is short, deliver fewer good videos and say so rather than several poor ones. Never post anything.

## Style (analysed from a reference, nothing copied)
1080x1920 @30fps, 60-85 s. Cuts about every 3 s with slow push-ins/pull-backs and handheld shake. ONE lowercase word at a time, heavy rounded
Lilita One, lime-yellow #EDFD00, thick black outline and drop shadow, about 65% down the frame. Red sky, floating particles, black roots (our own
placeholder art in `Short.tsx`). Voice about -16.8 LUFS final mix, quiet ducked dark music, original synthesised SFX.
Story beats: hook (<=9 words) -> world -> three rules -> incident -> warning -> twist -> cliffhanger.

## Layout (under `video/`)
- `daily/<date>/<NN-slug>/{script.txt,plan.json}` saved scripts; `state/story_log.json` (never repeat) and `state/clip_usage.json` (clip rotation).
- `remotion/public/library/clips/<tag>__<n>.mp4` the user's clips; tags and instructions in `scripts/tags.json`; status in `library/STATUS.md`.
- `scripts/pipeline.py run <date> [job...]` does everything: Kokoro voice + word timing, shots from library clips (least-used first, fallback tags,
  else labelled placeholder), music/SFX mix with two-pass loudnorm, Remotion render (`remotion/render.mjs`), encode under 14.3 MB, QC, report.
- `scripts/bootstrap.sh` (fresh container setup), `scripts/make_sfx.sh`, `scripts/make_music.sh`, `scripts/tts_align.py`.
- Output (git-ignored): `out/<date>/NN-slug[_DRAFT].mp4`, `index.html` (phone page), `REPORT.md`. DRAFT = at least one placeholder shot.
- For the user: `RECORDING_GUIDE.md` (beginner clip recording guide).

## QC the pipeline enforces
length >= 60 s, 1080x1920, 30 fps, audio present, loudness -16.8 +-1 LUFS (auto re-gain), no clipping, caption pixels visible in 85% of sampled
words (auto re-render once), cut rate, hook <= 4.3 s, script similarity to earlier scripts < 8% 5-gram overlap, slug unique.

## Licences (verified from official sources)
Remotion free licence (individual; check remotion.dev/license if the team grows beyond 3), Kokoro code and weights Apache-2.0, yt-dlp Unlicense (analysis only),
Lilita One OFL-1.1, SFX/music generated by ffmpeg (original). No new tools or dependencies without asking the user.
