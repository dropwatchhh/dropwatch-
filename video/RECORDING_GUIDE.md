# How to record your Roblox clips (beginner guide)

**What you are making:** a library of short, silent video clips. The daily robot mixes them differently into every video,
about one new clip every 3 seconds. Until a clip type exists, the video shows an animated red-sky placeholder
and the file name says `_DRAFT`. See `library/STATUS.md` for what is missing today (it updates every morning).

## The 5 clips to record first (★ they cover most of every story)
Record **3 different takes of each** (different place, angle, or character pose), 5–8 seconds each:

| # | File name | What to film |
|---|---|---|
| 1 | `street_wide__01.mp4` | Wide shot down a street under a red sky with floating particles. Move the camera very slowly forward. |
| 2 | `face_scared__01.mp4` | Close-up of your character's face looking scared. Camera very close, tiny wobble. |
| 3 | `run_behind__01.mp4` | Camera behind your character as they run down a street or hallway. |
| 4 | `creature_silhouette__01.mp4` | A tall monster or figure with glowing eyes standing far away, or in a doorway. |
| 5 | `door_close__01.mp4` | A closed door: hand on the handle, a lock, a slam, or a knock. Static camera is fine. |

Number the takes `__01`, `__02`, `__03`. After these 15 clips, record the rest of the list in `library/STATUS.md`
(the other tags are described there with a one-line instruction each).

## Free tools (no payment, no watermark)
1. **Roblox Studio** (free from roblox.com/create): build or edit your own world. To get the look: in the *Lighting* service
   tint the sky red (Atmosphere / ColorCorrection), add a *ParticleEmitter* for floating dust, and use free models from the Creator Store
   (dark houses, roots, doors). Press **Play** to walk around in it.
2. **OBS Studio** (free, open source, obsproject.com) to record the screen. Steps:
   1. Settings → Video: Base and Output resolution **1080x1920**, FPS **30**.
   2. Settings → Output: Recording format **mp4**, quality "High".
   3. Sources → + → **Window Capture** → pick Roblox. Drag the picture so your character is in the middle.
   4. Press **Start Recording**, do the camera move, press **Stop Recording**.
3. **Other options:** the Roblox app's own recorder, or your phone's built-in screen recorder with the phone held upright. Check the result is vertical.

## Rules for every clip
- Vertical (9:16). If you can only record wide (16:9), keep the subject in the **middle third**; the video crops the sides.
- 1080p or better, 30 fps or 60 fps, mp4 (H.264).
- Hide the Roblox menus, chat, names and health bars before recording. No text on screen.
- Start still for 1 second, move the camera slowly for 5 seconds, hold 1 more second. Slow beats fast: the editor adds the shake and zoom.
- No voice or music needed. Keep each file **under 25 MB** (shorter clips or lower bitrate if bigger).
- Only use your own builds or free models you are allowed to use, and check Roblox's and TikTok's rules before posting.

## How to give the clips to the daily robot
The daily job runs in the cloud and only sees what is in the git repository.
1. Open the repo on github.com → switch branch to `claude/cool-cannon-vekgu9`.
2. Go to `video/remotion/public/library/clips/` → **Add file → Upload files** → drag your mp4s → **Commit changes** to that branch.
3. Next morning's batch uses them automatically; clip names must start with a tag from the list, then `__`, e.g. `door_close__02.mp4`.
