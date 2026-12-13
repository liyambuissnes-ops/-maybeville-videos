# BUILD BRIEF: Bug guard: no clipping, no broken necks, ever (Dec 9, 2026). DO THIS BEFORE the handling pack.

Liyams (ADHD): next action first, short numbered steps, say where we are every message. Nothing gets bought. Ask before
any git push. Never edit `kit/009/` (read it only).

## Why
009 went out with visible bugs a viewer sees at once (check `kit/009/frames/all/`):
- f41: the girl's face is buried in dad's head (she is on his shoulder/hip, heads intersect).
- f401: dad's head is bent sideways at the top of the stairs: the "broken neck".
- f611: dad's arm reaches through the handrail.
- f671-821: the girl's chest goes through the handrail and balusters, her face sinks into dad's head, feet sink into steps.
Causes:
1. `PO.setr(neck_01)` + `PO.setr(Head)` add their angles on top of each other with no limit (e.g. z -22 + -30 = 52 deg
   twist plus a sideways roll). Nothing stops an impossible neck.
2. 009's `clip_check` only tests person vs person (body + head). It never tests people vs the room (rail, balusters,
   steps, walls), and nothing stopped the render when it found clips.
3. The stair is too narrow for two people side by side plus the rail, and nothing warned about it.
4. JCHECK only catches pops (sudden jumps), not shapes that are wrong while smooth.

## Build (in this order)
1. **Neck/joint limits in the kit.** One place (`pose_ops` / `PO.setr` and every look/turn move) clamps the SUM of
   neck_01 + Head: turn (z) max 70, nod (x) -35..+40, side roll (y) max 15, roll changes slowly. Same idea for spine
   bend and the elbows/knees (no backwards bend). Old scripts that over-rotate just get clamped.
2. **`kit/library/checks/scene_check.py`**, run by `story_run.py` with `SCAN=1` (text only, no render, 0% usage):
   - person vs person: 009's `clip_check` moved into the kit (body, head, hair, clothes).
   - person vs room: body/head/hand vertices inside any room mesh (rail, balusters, steps, furniture, walls). Feet
     standing ON a step are fine (allow 1 cm), feet INSIDE a step are not.
   - pose limits: report any frame where the limits in step 1 had to clamp a lot (>10 deg), so the story gets fixed.
   - prints `CLIP f671 kid chest inside handrail 0.06 m` style lines + `SCAN pops=0 clips=0 poses=0`.
3. **`tools/make_video.ps1` and `tools/join_shots.ps1` stop** before rendering when clips or poses > 0 (same as pops),
   unless `-AllowClips` is passed. Print the bad frames so Claude fixes the story file, not by looking at pictures.
4. **Stairs and narrow spots:** `ANCHORS.md` gives each stair a lane width; `story_run.py` warns when two people share
   a lane that is too narrow and moves the second person one step behind instead of side by side. The helping-up-the-
   stairs pose (one arm around the back) keeps the helper on the WALL side, away from the rail.
5. **Carry / shoulder / hug heads:** carry_asleep_shoulder, shoulder_ride, hug, carry_on_hip keep a head gap
   (cheek next to cheek, never inside); test each one with the new scan.
6. **Proof:** run the scan on 009's sections (copy the scene to a scratch folder, read-only use) and show it catches
   f41, f401, f611, f671. Then run it on `kit/stories/test_template`, `mom_waited_up`, `test_shots`: must be 0.
7. Update `kit/library/INDEX.md`, `kit/stories/README.md` (one "Checks" section), `skill/SKILL.md` (rule: no video
   renders with clips/poses > 0). Commit locally. Then go back to the handling pack and run every new move through
   the scan.

8. **Kit audit (after step 7):** `tools/kit_audit.ps1` plays every move in `motions.py` / `handling.py` in the
   main room types (stairs, kitchen chair, couch, bed edge, doorway, two people close) through the scan, text only.
   One report `plans/AUDIT.md`: `move | room | OK or what's wrong + frames`. Fix the failing moves worst first, rerun
   until all OK. Every new move gets added to the audit list.

## Keep usage low
Text output from the scan, not pictures. One contact sheet at the end of the proof step.
