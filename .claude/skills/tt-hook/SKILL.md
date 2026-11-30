---
name: tt-hook
description: Write and rank hooks for a TikTok horror-story short (spoken line, on-screen line, first shot), score them with hookscore.py and time the script with beats.py. Use when writing or checking the first line of any new story, or when asked for hooks, hook options or hook ranking for this channel.
---
Adapted for TikTok from the MIT-licensed postzen-dev/instagram-agent-skill (Copyright (c) 2026 Jake Schincariol). See NOTICE.md and LICENSE in this folder. This is NOT the Hook Machine, Audience Bullseye Builder or Content Strategy Audit skills.

# tt-hook

Hook = line 0 of `script.txt`. For this channel it must be **9 words or fewer**, a shocking statement that ends before **3 seconds**, and the **first shot must show what the hook says** (shot 1 tag = `line_tags[0][0]`; the first captions are the on-screen hook).

Tools (stdlib only, no network, they read only the file you give them):
```bash
python3 -I .claude/skills/tt-hook/hookscore.py hooks.txt        # rank options, one per line
python3 -I .claude/skills/tt-hook/hookscore.py --hook "one line"
python3 -I .claude/skills/tt-hook/beats.py script.txt --target 75   # beat sheet: flags hooks over 3 s, beats over 4 s
```
Formulas: `hooks.json` (26). Horror stories mostly use: Nobody Tells You, Negative Command, The Reveal, Mid-Sentence Start, The Callout, The Verbatim Question.

## Loop for every new story
1. Write **5 hooks** in different formulas, each tied to a concrete first image the clip library can show (tags in scripts/tags.json).
2. Put the 5 spoken lines in a file; run hookscore.py; show the ranking.
3. Pick the winner; explain why in two lines (concrete detail, front-loaded stake, speaks to the viewer, first shot match).
4. Write the on-screen line (6 words or fewer) and name the first shot.
5. Check the whole script with beats.py; fix flags.

## Honest limits (from the original authors' own tests)
The scorer removes weak hooks (it flagged bad ones well) but it did **not** reliably pick winners among decent hooks (AUC 0.56 vs 0.50 coin flip). Only the SPECIFICITY check separated strong from weak. It was tested on short-form transcripts, not horror stories. Use it to cut bad hooks, then judge with TikTok retention data. Never present its score as a prediction.
