---
name: tt-profile
description: Score a TikTok channel profile out of 100 with a 12-part rubric and rewrite the weakest parts (display name, bio, pinned videos, series identity, covers, cadence). Use when the user asks to optimize the profile, bio or channel, or why viewers do not follow.
---
Adapted for TikTok from the MIT-licensed postzen-dev/instagram-agent-skill (Copyright (c) 2026 Jake Schincariol). See NOTICE.md and LICENSE in this folder. This is NOT the Hook Machine, Audience Bullseye Builder or Content Strategy Audit skills.

# tt-profile
Read `rubric.json` (12 items, 100 points; limits are not stated because they change: read them off the app). Ask the user to paste or screenshot display name, handle, bio, link (if any), pinned videos and the first nine covers. Never log in for them or ask for a password.
Score every item honestly (first passes are usually in the 30s-40s), show the table, then rewrite in order of points lost, with three options for the display name and the bio first line, and a plan for the pinned videos. Run rewrites through tt-human. Re-score and show the real delta. The user edits the profile; nothing is changed by this skill.
Audience note: this skill describes the viewer a profile must convince (arrived from one video, decides in seconds). It does not build an audience profile by itself.
