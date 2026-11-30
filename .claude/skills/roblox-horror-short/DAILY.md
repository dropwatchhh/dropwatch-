# Daily run: 5 new horror shorts (runs in a fresh cloud container, ready by 8:00 AM America/New_York)

Rules from the user: all free tools, no paid APIs, no watermarks; never post anything to TikTok; do not add new tools or
dependencies without asking; no script approval needed but SAVE every script; never repeat a story; never reuse any
creator's script, footage or audio; label videos DRAFT when any shot is a placeholder.

## Steps
1. `cd /home/user/dropwatch- && git fetch origin claude/cool-cannon-vekgu9 && git checkout -B claude/cool-cannon-vekgu9 origin/claude/cool-cannon-vekgu9`
   (the user authorised this branch for the daily job; push only there).
2. `DATE=$(TZ=America/New_York date +%F)`. If `python3 video/scripts/pipeline.py status $DATE` prints 5 or more, a batch for today already exists: just report that and stop.
3. `video/scripts/bootstrap.sh` (installs Kokoro, Remotion deps, SFX inside video/; takes a few minutes).
4. Read `video/state/story_log.json` (every past story) and `video/library/STATUS.md`.
5. Write 5 stories into `video/daily/$DATE/NN-slug/{script.txt,plan.json}` (see "Story rules" and "plan.json").
6. `python3 video/scripts/pipeline.py run $DATE` (renders everything, runs QC with auto-fixes, writes `video/out/$DATE/` with
   the mp4s, `index.html`, `REPORT.md`). It prints one QC line per video.
7. Read `video/out/$DATE/REPORT.md`. For any FAILED/QC problem: fix the cause (rewrite a too-short or too-similar script, change tags,
   etc.) and rerun only that job: `python3 video/scripts/pipeline.py run $DATE NN-slug`. Report anything you could not fix.
8. Commit and push to `claude/cool-cannon-vekgu9`: `video/daily/$DATE`, `video/state`, `video/library/STATUS.md` (never the mp4s, never `video/out`, never venvs).
   If the push is rejected, `git fetch origin claude/cool-cannon-vekgu9 && git merge --no-edit FETCH_HEAD`, then push again.
9. Phone page: load the `artifact-design` skill, then publish `video/out/$DATE/index.html` with the Artifact tool, passing the mp4 files in `files`
   (published path = file name; each file is under 15 MB). One publish carries at most 64 MB, so publish `index.html` with the first 3 videos,
   then republish to the same `url` with the other videos (files you leave out are kept). Title: "Shorts $DATE". Keep it private.
10. If PushNotification is available, send: "5 shorts for $DATE are ready" (say how many are DRAFT).
11. Measure the run: note start/end times (`date +%s`) for bootstrap, story writing, pipeline and publishing, and the number of videos; report them so the user can judge plan usage. Be honest that exact plan-usage numbers are only visible in the user's claude.ai usage page unless a tool reports them.
12. Final message: per video title/caption/hashtags, DRAFT or FINAL, QC result, the page URL, and the top missing clips (★ list in REPORT.md).

## Story rules
- 5 different original stories: new narrator name, setting, threat and twist each. Compare against `story_log.json` first; vary the threat type
  (e.g. light/dark, sound, doubles, places that change, objects, rules of a building) and the twist type.
- Structure, one sentence per script line: hook (line 0, **9 words or fewer**, a shocking statement) -> world -> rules (always three) -> incident -> warning
  (a text, radio or voice) -> twist -> cliffhanger (no resolution). 18-22 lines, **200-250 words** total (that gives about 70-80 s; under 60 s fails QC).
- First person, simple spoken words, PG-13 (no gore, no real people, no brands, no self-harm). Cinematic, tense, concrete details.
- Voices rotate so every day uses all three: af_heart (female narrator), am_michael (male), bm_george (British male). Narrator gender must match.
  Use the previous day's order shifted by one. Pick the narrator's name to fit the voice.
- Visuals only exist for the tags in `video/scripts/tags.json` (red-sky town, street, houses, doors, stairs, hallways, shops, phone/radio, creature),
  so keep settings shootable with those. Write what the viewer HEARS; the pictures are generic.

## plan.json (fields)
`title` (<=60 chars hook-style), `slug` (unique, kebab-case), `voice`, `narrator`, `caption` (1-2 lines + emoji), `hashtags` (5, starts with #roblox, #fyp),
`setting`, `threat`, `twist`, `logline` (these four go into the story log), `speed` 1.05, `line_tags`: one list of 1-3 tags per script line
(the shot engine cuts about every 3 s, cycling through the tags of that line), `sfx`: `[{"line":N,"frac":0-1,"name":...}]` with names from
knock, door_slam, heartbeat, whoosh, riser, sting, static, bell, creak, growl, wind, whisper (4-7 per video, put a sting on the twist), `music`: `{"seed": any integer}`.
Use `video/daily/2026-11-30/` as the working example.

## Final message must end with
- **Could not finish / needs you:** every item that failed, was skipped or is a placeholder, and what the user must do (for example record the top missing clips).
