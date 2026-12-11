# HANDOFF: bug guard (Dec 10, 2026), branch `bug-guard` (local only, not pushed)
1. **Check any story for bugs (no render):** `powershell -File tools\bug_check.ps1 kit\stories\<name>\story.py` (globs OK, `-Step 2` faster, `-Measure` = raw poses). Prints OK/BUGS per story, writes scan.txt next to it.
2. **Scan code:** `kit/library/checks/scene_check.py`. Finds POP (joint jumps), CLIP (body in body, heads < 1.5 cm apart), ROOM (body in furniture), POSE (neck > 70 deg turn / 15 deg tilt, elbow/knee backwards).
3. **Joint limits:** `kit/library/pose.py` (LIMITS, `limit_pass`, `rest_head` lets sleeping heads tilt 30 deg). `LIMITS=0` = measure only.
4. **Render block:** `make_video.ps1` and `join_shots.ps1 -Render` scan first and stop on any bug. Override: `-AllowClips` (say why).
5. **Stairs:** step anchors carry a lane width; under 1.25 m = single file, the runner puts the 2nd climber 2 treads behind (`_stair_lanes` in story_run.py).
6. **Proof:** 009 bugs f41 (heads touching), f401 (neck 67 deg tilt), f611 (arm in newel/handrail), f671-821 (girl head in dad arm) are all caught. kit/009 never edited.
7. **Clean (0):** test_template, mom_waited_up, test_shots_s2, test_stairs_two, test_shoulder_ride.
8. **Still failing:** test_shots_s1 (dad 6.5 cm into chair seat), carry_asleep_shoulder (kid leg 9.6 cm in dad), carry_on_hip (kid thigh 10 cm in mom), bandage (boy foot 5.8 cm in dad), hugs (arm-on-arm 4.1-4.3 cm, 1-2 frames).
9. **Not done:** step 7 docs (INDEX.md, stories/README.md, SKILL.md), step 8 kit audit (~95 moves in motions.py + 25 in handling.py, write plans/AUDIT.md, fix worst first).
10. **Tolerances** (scene_check DEPTH): body-body 4 cm, head 1.5 cm, hands 4.5 cm, room 2 cm, hands-room 3.5 cm, seat 4.5 cm, feet 1.6 cm. Commit with the identity from `git log -1 --format=%an 1093b91`.
