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

## Step 1 (B + phone moves) — Dec 9, 2026
1. `kit/library/screens.py`: `screen(kind, **content)` renders a flat, readable screen ONCE in its own Blender (EEVEE, emission, Segoe UI + MDL2 icons, invented apps) and caches it in `kit/library/cache/`; `portrait()` renders kit characters (Cycles 12, kit look) for avatars, video calls, photo grids, `framed_photo` + `polaroid` props. Demo of every kind: `screens.py -- demo`.
2. Stories: `screens=[dict(on='phone', kind=..., f=, scroll=(fa, fb), ...)]`; cast ids as values become portraits; `dict(f=, insert='phone')` = screen insert shot.
3. `kit/library/handling.py` (story beats look here first): grab / release (object stays put) / place (eat_drink steering) + hold_phone, phone_scroll, phone_type, phone_photo, show_phone, phone_drop_to_lap, phone_call (new: motions.phone_call popped at the start and tipped the phone the wrong way).
4. Tests: `kit/stories/test_phone_*`, `test_show_phone`, `test_photos`, joined in `test_phone` (all 0 pops; probe: hand-to-phone 0.024-0.032 constant while held, dropped phone stays at (1.08, 0.14, 0.53)).
5. story_run: group auto-framing now looks across the line between people (side-by-side on a sofa no longer hides one behind the other).
6. Anchors fix: the step-0 view check was too strict (living room lost pair_a/b); ANCHORS.md rebuilt. Still no pair spot (cluttered or narrow view, use seats): classroom, cafeteria, cars, basement, teen_bedroom, empty_bedroom, kid_night.
7. KNOWN: in the insert shot the thumb shows as two blocky pieces over the screen (kit hand style). Night living room faces are dark (room light, not this pack).
8. Next: step 2 = kid + baby care (D) + wipe_tears, hold_face, brush_hair, tie_shoes.

## Step 2 (D + care moves) — Dec 9, 2026 (finished by a new account; the old one left it uncommitted)
1. `handling.py` step 2: pick_up_crying_kid, carry_on_hip, sit_on_lap, tickle, lift_overhead, bottle_feed, burp_on_shoulder, wipe_tears, hold_face, brush_hair, tie_shoes, read_bedtime_story (+ kid_on_shoulders / spin_kid wrap motions.py). Props: `props3.baby_bottle`, `props3.hairbrush`. Tests: `kit/stories/test_<move>`, joined: `join_shots.ps1 -Video test_care`.
2. New helper `_skin(per, pt, out, gap)`: hand on the real posed skin (ray onto the mesh), not a guessed bone offset. `place()` no longer runs away when out of reach (keeps the best try, prints PLACEMISS).
3. Fixes this step: pickup (mom squats + lifts with legs, kid raises arms, free hand on the kid's front leg: was 0.33 m hand miss); brush_hair (mom leans in, stands right behind: was 0.9 m runaway); tie_shoes (kid's foot up on dad's knee, dad looks down: was 0.55 m miss + head-in-kid); airplane (held at the belly, higher + further out, knees bend only once up).
4. `tools/scan_all.sh <stories>` -> `kit/stories/scan_summary.txt`: pops + hand misses + body overlap per story, text only.
5. Scan result (all 9): 0 pops each. Hand misses <= 0.08 m except airplane.
6. KNOWN airplane: hands 0.15 m off the belly at the top, kid's calves graze dad's chest ~9 cm for a few frames going up (f34-37) and down (f91-94). Needs a redesign: dad takes a half step back as he lifts (kid starts too close for short arms).
7. KNOWN small: lap_tickle dad forearm 7.5 cm into the kid (f33); bottle_feed f1 cradle arm 9 cm miss / 5 cm overlap; wipe_face 0.11 m miss f72 (2-4 frames, the let-go); burp 4 cm.
8. KNOWN kit bugs (not this pack): `outfit='puffer'` on `kind='kid'` renders long yellow spikes from the arms (skin weights; test_tie_shoes switched to hoodie). `motions.clip_check` gives false ~0.30 m "inside" hits (limbs 0.3 m apart); scan_all counts >= 0.15 m as misfires. Both belong to the bug-guard job.
9. Next: step 3 = bike + car + stroller + swing (C).

## Step 3 (C: riding, pushing, vehicles) — Dec 9-10, 2026, PART 1
1. New `kit/library/riding.py` (hooked into handling.py at its end; story props as `RI.<fn>`): `bike3` (matte, ride-able: wheel/steer/crank pivots, level pedals, kid size with swept bars, training_wheels/basket options), `ride_bike` + `bike_follow`, `stroller3` + `push_stroller`, `swing_pivot` + `push_swing`, `drive`. Old props.bike stays (static, has shiny rims + kickstand).
2. Tests (all 0 pops, looked at frames): `test_ride_bike` (street sidewalk, trucking camera; no hand/foot misses), `test_push_stroller` (JT 0.13; baby in the seat), `test_push_swing` (park; hands <= 0.12 m off her back at the peak = fingers on her, 0 overlap), `test_drive` (car_front through the windshield).
3. FOUND: the JCHECK pops on every walk are not a walk bug. A real swinging foot at 24 fps is 0.06-0.11 m/frame^2; the 0.025 limit is for hands/heads. Tried smoothing walk's curves: no change, reverted (motions.py untouched). Walking stories: `JT=0.13`. Real fix for the bug-guard job: a per-joint limit (feet higher) in story_run JCHECK.
4. FOUND: `camera aim='^kid'` does not follow a moving person; use start/end + aim/aim_end.
5. KNOWN car rooms: built small for kit adults: a man's head top ~1.29 m vs roof 1.28 m, the wheel sits at mouth height (he sits 6 cm down in test_drive). Fix in rooms_places `_car` (lower the dash + wheel ~8 cm, raise the roof) before a driving video.
6. NOT DONE in C yet: teach_bike, fall_off_bike, walk_bike, scooter/trike, buckle_seatbelt / buckle_car_seat, wave_from_car, slide_down, sled_pull, kid in the cart seat, rock the stroller.
7. Step 2 test render (Dec 10): `kit/stories/test_care/test_care.mp4` + `_sheet.png` (722 frames, 56 min, ~4 s/frame). Bedtime was broken in it (kid lying inside the wall: `bed_1` is the bed-EDGE seat, not the mattress) -> story uses the mattress (-1.27, 0.13, 0.52) and a foot-of-bed camera; read_bedtime_story now sizes the blanket from the kid's body (feet to chest) with side drapes. Burp (night nursery) is dark; airplane still grazes (see Step 2 note 6).
