# START HERE: handoff for a fresh Claude account (Dec 9, 2026)

You know nothing about this project yet. This file tells you everything you need. Read it all first.

## Who you work for
- **Liyams.** They have ADHD.
  - Put the next action first.
  - Use short numbered steps.
  - Say where we are in every message.
  - Be blunt.
- Always ask before:
  - any **git push**;
  - any **download**;
  - anything in **Obsidian** (the `D:\roblox build` vault or any `Notes\` folder): reading, saving or editing.
- Nothing gets bought.

## The project
- **What it is:** Maybeville YouTube Shorts. Cute 3D toy-style family stories (dad, mom, kids, baby).
- **Repo:** `C:\Users\sisso\maybeville-videos`, branch `main`. Commit locally freely. Push only when Liyams says yes.
- **Big files on D:**
  - `D:\Maybevillevideos\kit.blend` (the whole kit in one file)
  - `D:\Maybevillevideos\kit_characters\*.fbx`
- **Tools:** Blender 5.2, run headless from Python: `blender -b --factory-startup -P script.py -- args`.
  - There is **no ffmpeg**. `tools/make_preview.py` makes the MP4s.
  - Renders run on this PC, about 4-15 s per frame.

## The skill (read it first, every time)
`skill/SKILL.md` is the how-to for making a video. Ignore `SKILL.old-backup.md`. Read the files in this order:
1. `skill/SKILL.md`
2. `kit/library/INDEX.md`: every module, move, prop and room in the kit.
3. `kit/stories/README.md`: how a video is written as a story file and rendered.
4. `plans/HANDOFF-handling.md`: what the handling pack has built so far, step by step.
5. The brief for the job you're on (below).

## Hard rules (Liyams has been angry about every one of these before)
1. **No clay or Play-Doh look and no shine. Ever.**
   - Crisp silhouettes, flat matte finish (roughness about 0.75-0.88, low specular).
   - Thin hair shells that hug the head.
   - No puffy blobs, no rounded blob shoes.
2. **No noses.** `people.NOSE_DEFAULT = 'none'`.
3. **Faces and movement come first.**
   - Long soft-arched brows (no short brows), solid black oval eyes.
   - Grin and laugh have smiling open eyes.
4. **Limbs:**
   - Short arms: a hanging hand stops at the hip.
   - Arms hang close, palms face the thighs.
   - Wrists turn with the action. No locked elbows or knees.
5. **Glitch scan before sending any motion:**
   - Run `JCHECK=1` (it prints POP lines) and check consecutive frames, not just spaced-out sheets.
   - One owner per bone per frame.
   - Target is 0 pops.
6. **Style:** match the look of the tinyplanetlab reels (refs in `kit/library/refs/`). Copy only style and lighting, never their layouts, shots, poses or rooms.
7. **Rooms:** design each video's room fresh to match the look. Don't drop the prebuilt rooms in as they are.
8. **Save usage:**
   - Script anything repeatable.
   - Read text reports, not pictures.
   - Send at most one contact sheet per step.
   - Run long renders in the background.
9. **Never edit `kit/009`.** It's a finished video. Read it only.
10. After stopping a render loop, kill its leftover Blender processes.
11. **Don't drop quality for speed.**

## Where we are (Dec 9, 2026, evening)
**Job 1: the handling pack.** Brief: `plans/BUILD-BRIEF-handling-pack.md`. Order of work is in section F.
- Step 0 (room anchors, join_shots, camera cuts): DONE, commit 22eeec3.
- Step 1 (screens, portraits, phone moves): DONE, commit 1093b91.
- **Step 2 (kid and baby care, section D): IN PROGRESS.**
  - Test scenes so far: airplane, bedtime, bottle, brush_hair, burp, lap_tickle, pickup_hip, tie_shoes, wipe_face.
  - Status: being fixed and re-scanned.
  - See the latest "Step 2" notes in `plans/HANDOFF-handling.md` and the newest "step 2 WIP" commit (`git log --oneline -5`).
- Step 3 (bike, car, stroller, swing, section C): TODO.
- Step 4 (the rest of sections A and E): TODO.
- After each step:
  - commit locally;
  - add a section to `plans/HANDOFF-handling.md`;
  - send Liyams one contact sheet and keep going. Liyams said to keep building without waiting, but without dropping quality.

**Job 2, only after job 1 is fully done: the bug guard.** The prompt to run is saved word for word in `plans/QUEUED-bug-guard-prompt.md`. Brief: `plans/BUILD-BRIEF-bug-guard.md`.

## Next action
1. Run `git log --oneline -5` and `git status` in `C:\Users\sisso\maybeville-videos`.
2. Read the files in the order listed under "The skill".
3. Carry on with handling pack step 2 from the latest notes in `plans/HANDOFF-handling.md`.
