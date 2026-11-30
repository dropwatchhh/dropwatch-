---
name: tt-caption
description: Write and lint a TikTok caption (first line, one ask, a few specific hashtags) for a horror-story short. Use after the story is written or when asked for a caption, title, description or hashtags.
---
Adapted for TikTok from the MIT-licensed postzen-dev/instagram-agent-skill (Copyright (c) 2026 Jake Schincariol). See NOTICE.md and LICENSE in this folder. This is NOT the Hook Machine, Audience Bullseye Builder or Content Strategy Audit skills.

# tt-caption
```bash
python3 -I .claude/skills/tt-caption/caption.py caption.txt --truncate 80 --limit 2200 --hashtag-limit 5 --keywords "scary story,roblox horror"
```
The numbers are **house defaults, not verified TikTok rules**: check the current caption length, how much shows before the cut, and hashtag guidance in the TikTok app and set the flags to match.

Rules: the video already hooks the viewer, so the caption's job is one ask (comment a word, ask who they would trust, "part 2?") plus the words people search; first line concrete; 3-5 specific hashtags (#roblox plus story-specific, avoid piles of generic ones); no links; write what the plan.json `caption` and `hashtags` fields hold, then run the linter and fix every FAIL. Run tt-human first.
