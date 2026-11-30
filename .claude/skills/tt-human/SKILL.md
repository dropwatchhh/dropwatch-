---
name: tt-human
description: Strip AI-sounding phrases, em dashes and invisible characters from a script or caption and score it with five local heuristics. Use on every script and caption before it is saved, or when text sounds written instead of spoken.
---
Adapted for TikTok from the MIT-licensed postzen-dev/instagram-agent-skill (Copyright (c) 2026 Jake Schincariol). See NOTICE.md and LICENSE in this folder. This is NOT the Hook Machine, Audience Bullseye Builder or Content Strategy Audit skills.

# tt-human
```bash
python3 -I .claude/skills/tt-human/humanize.py draft.txt -o clean.txt --report
python3 -I .claude/skills/tt-human/detect.py before.txt after.txt
```
Local only, nothing is uploaded. It auto-fixes invisible characters, typography and stock phrases (`slop.json`, edit it freely) and only flags structural tells for you to rewrite. For a narrated story, read the script aloud in your head: contractions, short sentences, concrete nouns. The scores are heuristics, not any commercial detector; never claim text is undetectable. Do not let the cleaner change names or the story facts.
