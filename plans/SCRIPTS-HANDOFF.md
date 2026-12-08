# Maybeville SCRIPTS handoff (Thu 2026-12-03, 14:10)

Everything listed here was copied to your PC in C:\Users\sisso\maybeville-videos\ (kit\008, kit\demo, tools). The cloud copies in /home/claude/work008/ may disappear when the session ends, so the PC copies are the safe ones.

## 1. Video 008 (car) — kit\008\
- `scene_car.py`: the Blender scene. Modes: `-- main START END` (renders frames to frames\f_NNNN.png, 540x960, 24 fps, global numbering: section N = frames (N-1)*120+1 .. N*120), `-- debug FRAME`, `-- dry START END` (prints hand-contact gaps for the s5 carry), `-- eyes ...` (old mirror-eyes pass). Env: SAMPLES (default 9), ONEPASS=1 (mirror eyes rendered inside the same run). Prints `FRAME n X.Xs` per frame. Needs the Blender Python module `bpy` (pip) or Blender's `-b -P` mode (UNTESTED on your PC).
- `overlay_008.py START END`: draws the captions, MAYBEVILLE label, top-left label (EXTRA MINUTES HE DROVE, number, AGE N) and the end card on frames from frames\ (s1 frames from out\s1_dec\) into out\ov\f_NNNN.png. Counter/age table and captions are inside it. s5 ("He KNEW." and "= 60 HOURS") is already in the script.
- `music_008.py` / `music_008.wav`: the generated music bed (35 s, -15.1 LUFS, seed 8208). Unlistened. The loop reads as a re-strike.
- Rendered clips: s1, s2, s3, s4, s6, s7 .mp4 (5 s each) and `008_partial_noS5.mp4` (captions + music, s5 is a grey placeholder card).
- Speeds measured: s1-s2 25 s/frame (12 samples, 2 passes), s3-s7 17.6-18.6 s/frame at 9 samples, s5 about 20-21 s/frame at 8 samples. All Cycles on 2 CPUs.

## 2. Video 008 — known bugs
- s5 (frames 481-600, the carry) FAILED the visual check: the door swings the wrong way, the open door and seat fill the lower frame, Dad's head covers June's face (f515-549), June small and cluttered (f566-600). Workers were stopped; the fixed test frames may exist (frames\f_0481..f_0528) but were never reviewed. Nothing is running now. Claude Code on your PC can pick this up directly (see section 6).

## 6. Running this in Claude Code (your PC)
1. Open a terminal in C:\Users\sisso\maybeville-videos and run `claude`.
2. First message to paste: "Read plans\SCRIPTS-HANDOFF.md and plans\HANDOFF-2026-12-03.md. Finish 008 section 5 (frames 481-600) in kit\008\scene_car.py using the Blender on this PC. Use model Sonnet. Render, build a contact sheet, show me before anything else."
3. Renders then run locally with no cloud limit. Blender: `"C:\Program Files\Blender Foundation\Blender X.X\blender.exe" -b -P kit\008\scene_car.py -- main 481 600`.
- s7 frames about 805-840: the son's head runs off the bottom edge; frame 840 does not match frame 1 (loop broken).
- Mirror eyes are blocky while the people are soft clay (style mismatch).
- June is about 27% of the frame height in s2 (target 30-35%).

## 3. 3 s demo of the new Reel style — kit\demo\
- `demo_scene.py` (+ `demo_common.py`, which holds `make_round_char`): night living room, mom tucks a sleeping kid in. Run `python3 demo_scene.py -- main START END` (or `blender -b -P demo_scene.py -- main START END`), env ENGINE=cycles to force Cycles. NOTE: when copied to the PC these files were renamed; scene.py imports `common`, so rename `demo_common.py` back to `common.py` (and `demo_scene.py` to `scene.py`, `demo_overlay.py` to `overlay.py`, `demo_finish.sh` to `finish.sh`) inside kit\demo\.
- Status: scripts written, 4 test frames only, NEVER fully rendered. The user HATED test frame 60: characters too small, a lot of empty wall, mom's pose awkward at the window edge, grainy rug. Wanted fixes: closer camera (characters about 35-45% of frame height), mom beside the couch bending over the kid with both hands on the blanket, no grain (EEVEE or more denoise), keep the warm lamp glow and blue window light. The worker was stopped before applying them. The user said they would handle the demo in a NEW chat.
- The Cycles engine was used; EEVEE was never tested.

## 4. PC render tool — tools\
- `run_section.bat` / `run_section.ps1`: double-click, answer 4 questions (scene script path, start frame, end frame, name). It finds Blender in C:\Program Files\Blender Foundation, renders with `blender -b -P SCENE -- main START END`, stops by itself if the first 10 frames average over 20 s per frame, then encodes out\NAME.mp4 and a contact sheet with ffmpeg if ffmpeg is on PATH. UNTESTED. Blender is installed on the PC; ffmpeg is unknown.

## 5. Next steps (in order)
1. Finish 008 s5 (worker running), look at its contact sheet, fix s7 only if the user wants to post 008, assemble the final cut (overlay for all sections, music, 1080x1920 upscale), user approves BEFORE any voice.
2. Demo: apply the fixes above, 24-frame test, look at a contact sheet, then 72 frames.
3. Test run_section.bat once on the PC and paste the output to Claude.
