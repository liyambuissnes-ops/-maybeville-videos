# Cloud build prompt: video 013 (redo)

Work on branch `video-013-cloud`: commit there and push there.

Build Maybeville video 013, "What your mom did after she turned off the light", with the kit in this repo. Read `skill/SKILL.md` (the video skill), `AGENTS.md`, `plans/AUDIT.md` and `plans/013-plan.md` (the story; the shot list below REPLACES its beats). A previous build of 013 was thrown out. Its files are in `kit/stories/013*` and `kit/stories/013/sound.py`; reuse the sets and props, but rebuild the shots.

## Cloud setup (this is Linux; the .ps1 tools are for Windows)
- Install Blender 5.2 for Linux (official tarball from download.blender.org), headless, rendering on the CPU.
- Use the kit's Python directly instead of the PowerShell wrappers. Read `tools/make_video.ps1`, `tools/bug_check.ps1` and `tools/join_shots.ps1` to see exactly what they call, then run the same thing with `blender -b --factory-startup -P kit/story_run.py -- <story.py> <out>` and the scan scripts they use.
- The bug scan is still REQUIRED on every section: pops=0 clips=0 room=0 poses=0. Never skip it or loosen it.
- Use ffmpeg for the MP4.

## Why the last build failed (do not repeat)
- 10 prop actions in 22 s, so everything looked rushed.
- Mom reached at the air with no item in her hand, and the backpack looked like a red box.
- The kitchen shot was wide and far: tiny hands, and her face dark under the pendant lamp.
- The "hidden" boy stood in plain view at the doorstep in every kitchen shot, which spoiled the twist.
- The lamp click didn't change the light.
- The test-frame stop was skipped.

## Story
Mom puts her 5-year-old son to bed, then makes his lunch, zips his backpack and writes him a note. Twist: he was watching from the hallway the whole time. No voiceover. A big serif title at the top for the first 3 s, "What your mom did after she turned off the light", with "light" in yellow. Small captions at the bottom.

## Shots (about 24 s, 576 frames at 24 fps, 540x960, final 1080x1920)
1. **0–4 s, bedroom, medium-close.** Mom tucks the blanket and kisses his forehead. Her hand clicks the lamp and the room REALLY goes blue-dark: the lamp light goes off and only cool window light is left.
2. **4–9 s, kitchen at night, CLOSE on her hands at the table.** Warm pendant light on her face and hands. The sandwich goes into the lunchbox, the lid closes, she presses the star sticker on. ONE continuous action. Every item is parented to her hand while she holds it.
3. **9–13 s, CLOSE on her hands.** She holds a real backpack (straps, front pocket, zipper; not a box) and zips it shut. The zipper pull is parented to her fingers.
4. **13–18 s, mom at the table writing a note.** Pen parented to her hand, face lit and readable. Then a 2 s note close-up: "You're braver than you think. Love, Mom ♥". She tucks it into the lunchbox.
5. **18–21 s, TWIST.** Cut to the dark hallway. The boy's face is lit by the kitchen light as he peeks around the doorframe holding his teddy. This is the FIRST time he is clearly seen. Before this shot he must NOT be visible anywhere: at most a tiny dark shape at the very edge of the doorway in shot 2.
6. **21–24 s.** He tiptoes back and jumps into bed with his eyes shut tight, smiling. Mom's hand reaches for the lamp, so the last frame matches frame 0 and the video loops.

## Rules
- Each action is held for 3 s or more. No more than 1 prop action per shot.
- Use only moves marked OK in `plans/AUDIT.md`: tuck_blanket, kiss_forehead, lie_asleep, peek, walk. `items.write_note` is untested, so test it first.
- Do NOT use carries, sit_on_lap, kneel_hug or tie_shoes.
- No clay look, no shine, flat crisp finish, no noses. Faces readable in every shot.
- Copy only the style of tinyplanetlab; never copy their shots.
- 12 samples (16 at most), one section at a time.

## Order (do not skip steps)
1. Build the shots, render ONE still test frame per shot, and show all 6 to Liyams. STOP and wait for their yes. After the yes the plan is locked.
2. Before each full render, render 6 consecutive frames from the middle of every prop action and look at them yourself. The item must be in her hand and moving with it, with nothing floating or reaching at air. Fix it before rendering.
3. Render each section, look at its sheet AND consecutive frames, and list anything off.
4. Write `cues.txt` per section (frame of the lamp click, kiss, lid, sticker, zip start and end, pen start and end, footsteps, bed creak). Update `kit/stories/013/sound.py` to the new frames, then build sound.wav with: `blender -b --factory-startup -P kit/stories/013/sound.py -- kit/stories/013/sound.wav`
5. Join into `kit/stories/013/013.mp4` with the sound. Commit the MP4 and the contact sheet (force-add past .gitignore) and push to `video-013-cloud`.
6. Nothing gets posted or scheduled. Liyams watches it with sound first.

Talk to Liyams short: next action first, numbered steps, plain words.
