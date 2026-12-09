# HANDOFF 009 "What if you knew it was the LAST time?" (Dec 9, ~1:30 AM)
Plan: `plans/009-plan.md` (stairs room #7, dad + daughter at 5 ages, captions only, 35 s = 7 × 120 frames, 24 fps).
Scripts: `kit/009/scene_009.py` (all sections), `music_009.py`, `finish_009.py`, `text_s1.json`. Blender 5.2, Cycles HIP 12 spp, ~4.4 s/frame.

## 1. State on disk (kit/009/frames/sN = 120 frames each, f_0001..f_0120)
| Sec | Story | Code | Frames on disk | Status |
|---|---|---|---|---|
| 1 | dad carries sleeping 4-yr-old UP (night), tag LAST TIME | done | 120 | usable, but rendered BEFORE the clip fix (KX 0.1 / KF 0.08): her right leg sinks ~9 cm into his hip. Re-render 1-120 |
| 2 | she's 6 on his SHOULDERS coming down (day), tag LAST shoulder ride | done (switched from piggyback: she was hidden behind him) | 120 STALE | frames are the old piggyback + 4 debug frames. Re-render 1-120 |
| 3 | she's 9, hand in hand going up, lets go at f50 and runs (golden), LAST hand-hold | done, 0 pops | none | clip check not run, render |
| 4 | she's 15 with phone passes him on the landing; his hug waits (night), LAST goodnight hug | done | none | own camera SECCAM[4] (aimed at landing), never looked at: check framing first (FRAMES=1,60,120) |
| 5 | she's 22 carries last box DOWN; he sits on the top step (dawn), LAST morning here | done, 0 pops | none | clip check + look |
| 6+7 | ONE 240-frame shot: dad 70 stuck on tread 3, she (40) comes up, his arm over her shoulders, they climb (golden, S7 exposure sinks). FIRST TIME | done | none | SEC 7 renders frames 121-240 of the same shot into s7/. Clip check not run (two bodies!) |
Music: `kit/009/audio/music_009.wav` (35 s, music box + pad + bass, 66 bpm F major, -17 dBFS RMS, no silent second). Steps creaks read `frames/sN/steps.json`, so re-run music after all renders.

## 2. Commands (bash, repo root; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe")
```
JCHECK=1 "$B" -b --factory-startup -P kit/009/scene_009.py -- 3        # pops + CLIP lines (mesh overlap, part names); no render
FRAMES=1,60,120 "$B" -b --factory-startup -P kit/009/scene_009.py -- 4  # 3 debug frames
"$B" -b --factory-startup -P kit/009/scene_009.py -- N [START END]      # full section N -> kit/009/frames/sN (~9 min)
"$B" -b --factory-startup -P kit/009/music_009.py -- kit/009/audio/music_009.wav
"$B" -b --factory-startup -P tools/contact_sheet.py -- kit/009/frames/sN kit/009/previews/sN_sheet.png 1,24,48,72,96,120 6 0.45
"$B" -b -P kit/009/finish_009.py -- kit/009/frames/sN 1 120 kit/009/text_sN.json kit/009/previews/sN.mp4 [wav]
```
Render order: 1, 2, 3, 4, 5, 6, 7 (one at a time: one GPU). Preview audio only lines up for S1 (wav starts at 0 s).
Final cut: copy sN/f_XXXX.png to one folder as f_0001..f_0840 ((N-1)*120+f), merge the tag.json files the same way,
write one text_all.json, then finish_009.py on that folder 1 840 with the wav -> videos/009-last-time.mp4.
NOTE finish_009 supports ONE tag per run: extend `tg` to a list for the full cut (each with start/end in global frames).
Text JSONs for s2-s7 not written yet; captions are in the plan's section table (S2 tag now "LAST shoulder ride").

## 3. Known issues / open choices
- Clip limits accepted by Liyams ("doesn't have to be perfect"): S2 ~3 cm at his shoulders, S1 <5 cm mostly hidden.
- S1/S3/S6 climbs are seen from behind (library-style camera); faces read via head turns. Landing camera was tested and rejected (hides her face, black void).
- S4: walk footfalls show jerk 0.1-0.14 in the scan (normal walk); S3/S6 fast climbs: foot jerk ~0.08-0.1 (quick steps).
- Captions are all white: VSE text can't colour one word gold (3e). Stress word is in CAPS. No ffmpeg / Pillow / scipy on this PC.
- Plan table still says "piggyback" for S2: update. 3f answers + all-Opus decision are in the plan.
- `kit/library/motions.py` shows as modified in git: NOT from this session.

## 4. Move to kit/library (reusable, all now in kit/009/scene_009.py unless named)
- `tread(j, down)`, `climb_plan(...)`, `stair_climb(per, f0, f1, plan, lane_x, up, ..., u_of_f)`: feet land on each tread, hips from leg reach, smoothed, any pace curve -> motions.py (stairs for any rooms_v2 stair).
- `_flat_foot(per, side, f)`: keeps the sole level after foot IK -> pose.py.
- `clip_check(people, frames)`: BVH mesh overlap test naming the body parts (e.g. thigh_r>pelvis 0.09) -> checks/ (use on every contact shot).
- `tag_anchor()` + `finish_009.py` tag block: a 3D point exported to 1080x1920 px per frame, VSE pill that follows it -> tools/finish_clip.py option.
- Poses (in the SEC blocks): sleeping child over the shoulder (S1, carry(cradle=False) + KX/KF/KZ -40), shoulder ride (S2, SR_* values),
  hand-in-hand climb + eased release (S3), turn on the spot with legs settling before walk() (S4), two-hand box carry on stairs +
  sitting on a top step with feet on lower treads (S5), assisted climb: arm over shoulders / arm round back, hand on wall + rail (S6).
- `music_009.py`: numpy-only synths `musicbox`, `pad`, `bass`, `creak`, `step`, `ping`, `shimmer`, `verb` -> kit/library/sound.py.
- Lessons: `MO.act()` keys the Head, so it fights per-frame head keys (use `MO.expr`); valid expression names = `F.EXPR`
  (no 'happy'/'excited'); people colours take `sole=` (white soles read as slabs from behind); stairs room: remove `laundry` basket.
