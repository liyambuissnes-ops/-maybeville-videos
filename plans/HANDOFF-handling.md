# HANDOFF: handling pack (brief: plans/BUILD-BRIEF-handling-pack.md)

## Step 0 (section H) — Dec 9, 2026: room anchors, join_shots, camera cuts
1. Anchors: `rooms_v2/anchors.py` + `registry.build()`. It reads what the builders already place (`rk.sit/person`, `Room.door/window`, via `rk.ANCH_LOG`) and scans for seat cushions / mattresses / treads / table roots. All 50 rooms: `rooms_v2/ANCHORS.md` (read it, no Blender). Hand fixes: `anchors.FIX` (car_back / car_front seats).
2. Stories: `'#seat_1'`, `'.yaw'`, `'.xy'`, `'.out'`, `'+dx,dy,dz'` in cast / props / beats / camera; anchor yaw auto-fills `yaw=`; `face='^boy'` sets the yaw that faces it. `ANCHORS=1` prints a story's anchors (after its drop/props).
3. Cuts: `camera=dict(shots=[dict(f=1), dict(f=25, on='girl', size='close', push=0.06)])`; auto framing checks line of sight.
4. `tools/join_shots.ps1 -Video <v> [-Render]` + `tools/join_shots.py`: hard-links shot frames into `<v>/frames`, then the old finish_clip + contact_sheet. Test: `kit/stories/test_shots` (+ `_s1`, `_s2`).
5. Room fix: kitchen_day chair was backwards (back to the table), now rot -90. The anchors print `BACK TO TABLE?` for any such chair.
6. KNOWN: every `walk()` fails the JCHECK pop scan (toe snaps at push-off, jerk 0.08-0.11 on a 0.9 m walk, not from feet_on_floor/secondary/plant). Fix it inside section E `walk_to`.
7. KNOWN: no pair/trio blocking where the floor is full (classroom, cafeteria, teen_bedroom, cars) — use seats there.
8. motions.py was NOT touched (009 chat has uncommitted edits in it); nothing of kit/009 touched.
9. Next: step 1 = screens (B) + `portrait` + phone moves.
