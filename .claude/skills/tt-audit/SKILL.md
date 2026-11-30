---
name: tt-audit
description: Audit TikTok performance and each daily batch of horror shorts: which stories, hooks, voices and visuals work, what to stop, and a ranked fix list. Use when the user pastes TikTok analytics or asks what is working, to review a video or batch, or after each daily batch.
---
Adapted for TikTok from the MIT-licensed postzen-dev/instagram-agent-skill (Copyright (c) 2026 Jake Schincariol). See NOTICE.md and LICENSE in this folder. This is NOT the Hook Machine, Audience Bullseye Builder or Content Strategy Audit skills.

# tt-audit

No PostZen, no API: input is what the user pastes or screenshots from TikTok's own analytics (names vary, read what the screen shows): views, average watch time, watched-full-video %, traffic source (For You share), new followers, shares, saves, comments, audience territories and follower activity. Also read `video/state/story_log.json`, `video/daily/*/*/plan.json` and `video/daily/*/REPORT.md` so each result is tied to a hook formula, voice, narrator, threat and real-footage %.

## A. Performance audit (when numbers exist)
Rank by **outlier multiple** (views / the channel's own median), shares per view and average watch time, not raw views. Compare top 5 vs bottom 5 on hook formula, length, voice, threat type, twist type, real vs placeholder footage, posting day last. Say the sample size and confidence. A video with views but no follows is a profile problem (tt-profile); one with no views is a hook problem (tt-hook). Retention graphs of the best and worst three are the most valuable input.

## B. Batch audit (run after every daily batch, no numbers needed)
Check and score each video: (1) hook: line 0 length, strength, matches the first shot; (2) story: structure beats present, originality vs the log, twist clarity, cliffhanger; (3) visuals: real vs placeholder %, variety of shots, does each shot show what the voice says; (4) audio: voice clarity, loudness, SFX placement; (5) captions and pacing; (6) variety across the 5 (voices, settings, threats, twists); (7) caption/hashtags. Output: scores, then a **fix list in priority order** (biggest effect on retention first), then what to repeat.

## Honest limits
Heuristics only; a 6-post sample shows no pattern and you must say so. Do not invent metrics. This is not the user's Content Strategy Audit skill (not available in this session).
