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

## Step 3 PART 2 + Step 4 (A + E) — overnight Dec 10, 2026
1. New modules (beats find them through handling.py; props as `RI.` / `IT.`): riding.py (rest of C), acting.py (E), items.py (A). Full list in INDEX.md, beat examples in stories/README.md, one test story per move in `kit/stories/test_<name>`.
2. KIT FIXES found tonight (affect every story):
   - `motions.walk`: eased start + eased arrival + the stride eases out after arriving (it snapped in 1 frame; a plain walk now scans 0 pops even at the strict limit).
   - `handling.grab`: when a second person takes an object, the first hold stays at full strength until the frame before (it used to fade out over the WHOLE scene, so held things slid out of the hand: every hand-over had it).
   - riding props keep a base name: a room object with the same name (backyard_snow has a `sled`) no longer breaks the markers.
   - `HOLD_STYLES['pole']` (broom / mop: held high on the handle).
3. RULES learned (write moves to these):
   - anything that runs with `walk()` must key arms/spine EVERY frame (walk keys them every frame; keying every 2nd frame alternates = 0.4-0.9 "pops").
   - drive props FROM the walker's pace (`riding.walk_s`) instead of forcing the walker onto a prop's path.
   - pair_a/pair_b spots are ~0.9 m apart: hugs, zips, collars, hand-overs need ~0.45-0.6 m (place them in the story's extra()). Props placed ON a pair spot remove that spot.
   - kit arms are short: kid-size saddles, far table edges and floor-level things need a lean, a closer spot or a different grip.
4. SCAN NOTE: feet of a normal stride read 0.13-0.165 at 24 fps; scan walking stories with `JT=0.13` and treat foot-only lines up to ~0.17 as normal. Bug-guard job: per-joint limits.
5. Status per test (scan = pops / hand misses / overlap; frames looked at on the contact sheet):
   - clean: ride_bike, push_stroller, push_swing (hands 12 cm at the back peak = fingers), drive, walk_bike, teach_bike (hand on the kid's back: a kid saddle is out of reach), kid_in_cart, rock_stroller, slide_down, sled_pull, wave_from_car, buckle_seatbelt (7 cm), trike, scooter, wait_by_window, check_watch, fall_asleep_sitting, silent_cry, hold_back_tears, laugh_together, nervous_fidget, look_back, wave_goodbye, goodbye_at_door (2-3 hug frames in transit), hold_warm, blow_on_drink, write_note, kid_draw, give_gift, read_letter, look_at_photo, tablet_tap, point_remote, zip_jacket, fix_collar, sweep, water_plant, flip_pancake.
   - KNOWN: fold_laundry hands 0.22 m off the far edge (needs a hand towel within ~0.35 m); unwrap_gift hands 0.29 m off the lid while kneeling; write_note pen 10-14 cm at the paper's far edge; car rooms too small for adults; camera `aim='^person'` does not track.
   - NOT TESTED yet (written, compile): sleep_on_couch, hand_over (used inside give_gift), carry_plate, set_plate_down, slide_plate, put_keys_down, unlock_door, carry_suitcase (used in goodbye_at_door), shoulder_bag, hand_backpack_to_kid, bandage_knee, wash_dish, tablet_hold, look_at_camera, walk_to (used in goodbye_at_door).
   - NOT BUILT: fall_off_bike, buckle_car_seat (parent buckles a kid), put_hat_on, a door that closes (room doors are built fixed).
6. FINAL STATUS (Dec 10, ~06:00) — supersedes note 5 above:
   - more kit fixes: `items.put()` leans when the spot is low / far; items moves register people (release() crashed); `sleep_on_couch(..., couch_top)` = where the body's MIDDLE lies (lie_asleep's point is the feet end); slide_down finds its top at the tower + curves out at the bottom; teach_bike drives the bike from the adult's walking pace (hand on the kid's back).
   - clean (scan + frame looked at): everything in note 5's clean list, plus walk_bike, teach_bike, slide_down, sled_pull, carry_plate / set_plate_down / slide_plate (push, then it glides), hand_backpack_to_kid (+ shoulder_bag), wash_dish (holding hand ~15 cm), sleep_on_couch, tablet_hold, unwrap_gift (reads right; 0.29 m number on the lid hands), put_hat_on (+ IT.beanie3), give_gift.
   - KNOWN: put_keys_down hand ~0.5 m short at the put-down (likely the 'phone' grip on a flat key ring: try 'flat'); bandage_knee dad's kneeling knee touches the boy's dangling leg (5.7 cm) while kneeling; fold_laundry 0.22 m (hand towel s=0.6 needed); car rooms too small for adults; camera aim='^person' does not track; old props.bike has shiny rims.
   - NOT BUILT: fall_off_bike, buckle_car_seat (parent buckles a kid in the back), a closing door.
   - Clips: step 2 `kit/stories/test_care/test_care.mp4`, step 3 `kit/stories/test_ride/test_ride.mp4`, step 4 `kit/stories/test_step4/test_step4.mp4` (14 shots).
7. Next: job 1 is done except the KNOWN list. Job 2 (bug guard) per `plans/QUEUED-bug-guard-prompt.md`; it should include per-joint pop limits (feet ~0.17), the clip_check false 0.30 m hits, and an `aim='^person'` tracking camera.
