# HANDOFF: asset library build (Dec 3 2026, evening) — read this first in a new chat

User = Liyams (ADHD: next action first, short numbered steps, restate where we are each message).
Goal: a full reusable asset library in `kit/library/` so every future video only picks from it, matching the
reference reels (tinyplanetlab, littlenostalgiahub, key.to_hope). Faces + movement are the top priority.
Index of everything: `kit/library/INDEX.md`.

## Decisions (newest win)
- **Everything is built from scratch in Python. No downloads, nothing bought.** The free Quaternius body was tried
  (`kit/charlib/`, `assets/_downloads/quaternius_ubc/`) and REJECTED by the user (realistic splayed fingers). Do not reuse it.
- Bodies: skin modifier + subsurf toy body on a custom rig, rigid chunky finger segments, round head, 3-layer painted face.
- Renders on the user's GPU: Cycles HIP, 32-48 samples + OIDN. Lineup 1600x760 = ~10 s.

## Done
1. People: 8 kinds, 12 outfits, 12 hair styles, 21 expressions, pose helpers. Checks passed (out/lineup.png, out/face_sheet.png).
2. Props: 40+ props in 4 groups, sheets checked (out/props_all.png). Rug + rocking chair fixed after review.
3. Sets: 10 sets with anchors + default cameras, one still each (out/sets_all.png). Rugs, car light, sky gradient fixed after review (not re-rendered yet).
4. Light presets: lights.py (7 presets).
5. Motions: motions.py written for batches A, B, C. Walk verified on a 6-frame strip (stride, knee swing, arm swing OK).
   Batch A render: `sh checks/run_batch.sh A` -> out/motions_A.mp4 + out/motions_A_sheet.png (4 s/frame, 16 samples).

## People REBUILT to the tinyplanetlab look (user said the first version looked eerie)
- Normal-ish proportions (adult head ~1/6.7, kid ~1/4.7), egg heads (people.HEAD_SHAPE, HEAD_GROW), short thick necks,
  arms built at 25 deg and relaxed to the sides (pose.relax), mitten-like packed fingers, cloth thickness step at hems,
  thick helmet hair with high hairlines, thin-line faces (faces.SX/YOFF, MOUTH_K), short jaw beard.
- References saved in kit/library/refs/. Check: out/people_vs_ref.png, out/face_sheet.png (3 rounds of fixes).
- Waiting for Liyams to approve the people before re-running motions on them.

## Left
1. Review batch A sheet + MP4, fix, send to the user. Then `run_batch.sh B` and `C` the same way.
2. Re-render set stills after the fixes (`checks/set_still.py`).
3. Story-file template (one scene script driven by a per-video story file) + 5 s garage test (dad fixes bike chain, kid watches) with captions (tools/finish_clip.py), label and sound.

## Known issues
- Grandpa bald fringe is barely visible; floor planks material is plain.
- Cuffs disabled (looked like bracelets). Overall straps seams are slightly jagged.
