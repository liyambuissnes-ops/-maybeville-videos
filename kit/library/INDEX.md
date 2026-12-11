# Maybeville asset library (kit/library) — built from scratch Dec 3 2026, no downloads

Run anything with Blender 5.2 in the background:
`"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b --factory-startup -P <script.py> -- <args>`
Every module is plain Python; add `kit/library` to `sys.path` and import.

## People — `people.py`, `faces.py`, `hair.py`, `pose.py`
- `people.build_person(name, kind, hair, outfit, skin, colors, hair_col, beard, stubble, freckles, wrinkles, glasses, expr, loc, yaw_deg, wear)` -> Person (`.arm`, `.body`, `.head`, `.face`, `.parts`, `.J`)
- **kinds:** man, woman, teen, kid, toddler, baby, grandpa, grandma
- **outfits:** tartan_shirt, tshirt (print star/planet/heart), tshirt_shorts, sweater, turtleneck, cardigan, pajamas, dress, overalls, hoodie, onesie, swaddle, puffer
- **wear=[...]** (wear.py): beanie, cap, scarf, apron, snow_boots, rain_boots, mittens, glasses. colors: hat, hat2, pom, pompom=False, scarf, apron, boot, fur, frame, mitten. Check: checks/wear_sheet.py (YAW, OUT), checks/wear_close.py OUTFIT KIND [YAW] [OUT] (env ZOOM, RAISE, WEAR)
- **colors keys:** top, bottom, accent, shoe, sole, tartan_base, pj1, pj2, print, print_col, tie, sock, dress_pattern
- **hair:** short, buzz, receding, bowl, bob, bun, pigtails (with ties), ponytail, curly, long, bald_fringe, baby
- **faces (`faces.EXPR`):** neutral, soft, smile, grin, laugh, laugh_closed, joy, sad, teary, cry, surprised, worried, angry, sleepy, eyes_closed, asleep, whistle, wink, talk_a, talk_e, talk_o
  - `faces.set_expr(person.face, 'smile')` or `set_expr(face, eyes='blink', mouth='talk_a')` (eyes and mouth swap separately: blink while talking)
  - `faces.set_gaze(person.face, dx, dy)` moves the eyes (degrees on the head)
- **rig:** root, pelvis, spine_01-03, neck_01, Head, clavicle/upperarm/lowerarm/hand, index/middle/ring/pinky/thumb _01/_02, thigh/calf/foot/ball (_l/_r)
  - +X rotation = flex (bend forward, elbow/knee bend, finger curl)
- **pose.py:** `setr`, `addr`, `abduct`, `curl(per, side, amount)`, `relax(per)`, `hand_to(per, side, world_pt)`, `foot_to(...)`, `two_bone(...)`, `key(...)`

## Props — `props.py` (each `fn(name, loc, rot, coll, **opts)` -> root Empty)
- **lights:** floor_lamp, table_lamp, wall_lamp, ceiling_lamp, string_lights, fluorescent_tube
- **furniture:** couch (green, pillows, throw), armchair, bed, crib (+mobile), rocking_chair, table_set (gingham cloth + chairs), chair, shelves (books, plant, photo), tv_stand (+tv, console), workbench
- **decor:** picture_frame (landscape/sunset/family/flowers), wall_clock (time=(h,m)), plant, rug_braided, curtains (gingham, open_), books, door (open_deg), window (sky day/golden/night, optional light)
- **small:** phone (screen chat), controller (+cable, plugged=False), tv, toys (truck, bear, ball, blocks, duck), plate_food, mug, cake (candles lit), shopping_cart, groceries, bike, tools_pegboard
- helpers: `geo.py` (box/cyl/ball/torus/rod/tube/plane/text/lights), `mats.py` (solid, emission, tartan, gingham, stripes, knit, denim, wood, planks, image_mat)

## Props v2 (NO CLAY, Dec 4) — `props2.py` (hard-surface, 3-8 mm bevels, matte master materials; old `props.py` kept for small items)
- **living:** couch2 (corduroy, piping), armchair2, side_table2, floor_lamp2, frame2 (moulding + mat), wall_shelf2, door_opening2, switch2, outlet2, baseboard2, room_shell2
- **kitchen/dining:** counter2 (shaker doors, drawers, sink), upper_cab2, fridge2 (magnets + drawing), stove2, dining_table2, chair2, pendant2, window2 (sky day/night, cafe curtain), pot2, kettle2, fruit_bowl2
- **bedrooms:** bed2 (quilt gingham/plaid/knit, tucked=True), bunk_bed2, nightstand2 (+lamp), dresser2, wardrobe2, desk2 (+lamp), toy_box2, rug2 (rect/round), mirror2
- **hallway:** height_marks2 (pencil marks + names), night_light2, coat_hooks2 (coats + backpack), runner2, stairs2
- **bathroom:** tub2 (bubbles), toilet2, vanity2 (toothbrushes, soap), towel_rail2
- **porch/outside:** front_door2 (glass, mail slot, open_), porch2 (deck, steps, railing, posts), door_mat2, porch_light2, planter2, mailbox2, siding(), grass(snow), car2, tree2 (snow), fence2, streetlight2, curb_sidewalk2
- **garage:** garage_door2 (sectional, open_frac), workbench2 (vise, toolbox, paint), pegboard2 (tools, hose), metal_shelf2, concrete()
- **places:** car_interior2 + car_seat2, booth2, diner_table2, milkshake2, condiments2, jukebox_sign2, _checker floor, aisle_shelf2 (products), checkout2, exam_table2, eye_chart2, doctor_stool2, china_hutch2, crt_tv2, wall_clock2, doily_table2
- **seasonal:** xmas_tree2 (lights, gifts), stockings2, string_lights2, pumpkin2 (carved, lit), cobweb2

## Rooms v2 — `checks/match_<room>.py [-- night]`, batch: `sh checks/rooms_all.sh living kitchen ...` -> out/<room>_day|night.png + out/rooms_sheet.png
living, kitchen, bedroom (kid), hallway, porch, bunk, parents, bathroom, grandma, garage, driveway (+sidewalk), backyard, backyard_snow, carseat, diner, supermarket (+checkout), doctor, christmas, halloween, nursery (crib + baby; night: dad leans over), fair (stall alley, ferris wheel, string lights, balloon)
fair props (props2): fair_stall2(colour, sign, lit), ferris2(r, lit), balloon2(colour, h), cotton_candy2. car2 = one hatchback shell.
(shared setup: `checks/scene_common.py`)
- **Anchors (Dec 9):** `registry.build(key, variant)` -> (info, variant, spec) with `spec['anchors']` (named spots: seat_N, bed_N, step_N, floor_N, stand_N, front_N, table, top_N, door_N, window_N, pair_a/b, trio_a/b/c, centre, cam). All 50 rooms listed in `rooms_v2/ANCHORS.md` (rebuild: `anchors.py -- all`, one room: `anchors.py -- <room>`). Hand fixes: `anchors.FIX`. Stories use them as `'#seat_1'` (see `kit/stories/README.md`).

## Screens + photos — `screens.py` (Dec 9, step 1 of the handling pack)
- `screen(kind, device=, **content)` -> cached PNG (rendered once in its own Blender, flat, readable at 540x960). kinds: chat (name, msgs=[dict(me, text, emoji='heart'|'smile', time)], typing, read, day, draft, avatar), call (mode incoming|active|missed, timer, list=[(name, n, time)]), video_call (who, me, timer), lock (time, date, notes=[dict(app, title, text, col, icon)]), voicemail (list, new, playing), photos (images=[...], mode grid|one), home (badge), tv (show cartoon|game|news, headline), laptop (page doc|email). Invented apps only.
- `portrait(person or [people], expr, bg, size, framing)` -> PNG of kit characters (cast-style dicts); used inside screens (avatar=, who=, images=) and in `framed_photo(...)` (wall / stand=True) + `polaroid(...)` (fridge, magnet)
- `screen_on(device_root, kind, f=, **content)` / `put_screen(...)`: shows it on any prop with a `screen` part (props.phone, props.tv, props3.laptop); `scroll=(fa, fb)` scrolls a long chat; several per device switch at `f`
- cache: `kit/library/cache/` (safe to delete; bump `SCREEN_V` when a layout changes)

## Handling moves — `handling.py` (story beats look here first, then motions.py)
- grip core: `grab(per, side, obj, f, style)`, `release(obj, f)` (object STAYS where it was let go), `place(...)` (eat_drink steering), a new move cuts the old move's later keys on that arm
- phone: `hold_phone(per, f0, phone)`, `phone_scroll(per, f0, f1, phone, flick=11)` (thumb flicks, head bends), `phone_type(per, f0, f1, phone)` (two thumbs, other hand on the far edge), `phone_photo(per, f0, phone, at='^kid')` (landscape, both hands, shutter tap), `show_phone(per, other, f0, phone)` (screen turned to their eyes, they look), `phone_drop_to_lap(per, f0, phone, face_down=True)` (seated, lets go, arm back to the lap), `phone_call(per, f0, phone, talk_frames)` (replaces motions.phone_call: no pops, top at the ear)
- camera: `dict(f=, insert='phone')` = full-frame close-up of the screen in the hand (camera up = phone top)
- kids + babies + care (step 2, Dec 9; adult first, then kid): `pick_up_crying_kid(adult, kid, f0, dur=42, reach=18)` (squat, kid lifts arms, lift with the legs, onto the hip), `carry_on_hip(adult, kid, f0, f1, side)` (free hand on the kid's front leg), `sit_on_lap(adult, kid, f0, f1)` (adult already seated), `tickle(adult, kid, f0, f1)`, `lift_overhead(adult, kid, f0, dur, hold)` ("airplane", kid starts in front facing away), `bottle_feed(adult, baby, f0, f1, bottle)` (props3.baby_bottle), `burp_on_shoulder(adult, baby, f0, f1)`, `wipe_tears(adult, kid, f0)`, `hold_face(adult, kid, f0, hold)`, `brush_hair(adult, kid, f0, f1, brush)` (adult behind a seated kid, leans in; props3.hairbrush), `tie_shoes(adult, kid, f0, f1, foot)` (kneels, kid's foot up on the adult's knee), `read_bedtime_story(adult, kid, f0, f1, book, bed_top)`, `kid_on_shoulders` (= motions.shoulder_ride), `spin_kid` (= motions.swing_round)
- helpers: `_skin(per, pt, out, gap)` = a point on a person's real skin (ray onto the posed mesh): use it for any hand ON a body instead of a guessed bone offset. `place()` now keeps its closest try and prints `PLACEMISS` when a held object can't reach its target (it used to run away)
- riding (step 3, Dec 9; `riding.py`, beats find it through handling.py, props as `RI.<fn>`): `bike3(name, loc, rot, paint, s=1.0|0.72 kid, training_wheels, basket)` (matte, wheels/steer/crank pivots, pedals stay level, kid bars swept back), `ride_bike(per, f0, f1, bike, path, ramp, z)` (smooth path, wheel + crank synced to distance, lean + steer in turns, hands on grips + feet on pedals every frame), `bike_follow(bike, ...)` (bike alone), `stroller3(name, loc, col, canopy)` + `push_stroller(per, f0, f1, path, stroller, baby=)` (push_cart walk, wheels roll, baby sits in the seat), `swing_pivot(swing, seat)` + `push_swing(adult, kid, f0, f1, swing, seat, amp)` (park rk.swing_set: real pendulum period, kid holds the chains + pumps legs, adult placed behind and pushes at each back peak), `drive(per, f0, f1, wheel='wheel', steer=[(f, deg)], mirror=[f])` (car rooms: 9-and-3 on the wheel, the wheel turns, hands ride the rim, mirror glance)
- riding extras (step 3, Dec 10): `walk_bike(per, f0, f1, bike, path, side)` (beside the bike: outer hand on its grip, bike-side hand on the saddle), `teach_bike(adult, kid, f0, f1, bike, path, let_go, side)` (jogs alongside holding the saddle, lets go, claps), `kid_in_cart(adult, kid, f0, f1, path, cart)` (props.shopping_cart + a child seat), `rock_stroller(per, f0, f1, stroller)`, `slide_down(kid, f0, slide)` (park rk.slide), `sled3` + `sled_pull(adult, kid, f0, f1, path, sled)` (rope band, sled trails the adult's track), `wave_from_car(per, f0, side)`, `buckle_seatbelt(per, f0, out)` (belt straps wrap the chest), `trike3` (ride_bike with gear=1), `scooter3` + `ride_scooter(per, f0, f1, scooter, path)` (kick cycle). Helpers: `band(name)` + `band_to(b, p0, p1, f)` = a stretchy rope / strap between two points.
- acting (step 4 E, `acting.py`): `walk_to(per, f0, target, face)`, `look_back(per, f0, f1, path, at)`, `wait_by_window(per, f0, f1, window, side)`, `check_watch(per, f0, side)` (adds a wristwatch), `fall_asleep_sitting(per, f0, f1)`, `sleep_on_couch(per, f0, f1, couch_top, yaw)`, `silent_cry(per, f0, f1)`, `hold_back_tears(per, f0, f1)`, `sigh(per, f0)`, `nervous_fidget(per, f0, f1)`, `laugh_together(a, b, f0, f1)`, `wave_goodbye(per, f0)`, `look_at_camera(per, f0, cam='#cam')`, `goodbye_at_door(leaver, stayer, f0, door, out, bag)`. Sit/stand on a bed edge, stair step or floor = `sit_chair` / `stand_up` / `sit_floor` with the room's `#bed_N` / `#step_N` / `#floor_N` anchors.
- items (step 4 A, `items.py`, props as `IT.<fn>`): core `take(per, side, obj, f0, style)` / `carry(per, side, obj, f, O)` / `put(per, side, obj, f, spot)` (real grips, no pop at the grab). Props: tablet3, remote3, letter3 (unfolds), pen3 (crayon=True), broom3, watering_can3, keys3, suitcase3, pan3 (pancake), towel3 (folds). Moves: hand_over, hold_warm, blow_on_drink, carry_plate, set_plate_down, slide_plate, give_gift, unwrap_gift, read_letter, look_at_photo, tablet_hold, tablet_tap, point_remote, write_note, kid_draw, sweep, water_plant, put_keys_down, unlock_door, carry_suitcase, shoulder_bag, hand_backpack_to_kid, zip_jacket, fix_collar, bandage_knee (plaster stays on), wash_dish, flip_pancake, fold_laundry
- checks: `sh tools/scan_all.sh test_a test_b ...` -> `kit/stories/scan_summary.txt` (pops + hand misses + body overlap per story, text only, no render)

## Pipeline — `kit/story_run.py`, `tools/make_video.ps1`, `tools/join_shots.ps1`
- one story = one shot; `camera=dict(shots=[...])` = cuts inside a story, `on='mom', size='close|medium|two'` = auto framing
- `join_shots.ps1 -Video <name> [-Render]`: several story folders -> one 1080x1920 MP4 (captions/label over the whole video, one sound.wav)

## Sets — `sets.py`  (`sets.build(name, light)` -> dict(cam=(loc, look, lens), anchors={...}, room=...))
- living_room (green couch, braided rug, lamps, frames, clock, window + curtains, shelves; tv=True adds a TV stand)
- nursery / kid_bedroom (crib or bed, rocking chair, string lights, dresser + lamp, night window)
- kitchen (green cabinets, sink window, fridge, stove, round gingham table with breakfast)
- hallway (front door, runner, coats, bench, shoes, wall lamps, frames)
- garage (pegboard, workbench + lamp, bike, fluorescent, window, garage door)
- supermarket (aisle with stocked shelves, sign, cart), car (interior from the back seat), porch (house, deck, string lights, tree, fence), fair (booths, awnings, string lights, ferris wheel)
- anchors per set, e.g. living_room: couch_seats, rug, window; garage: bike_rear; car: driver, passenger, back_left

## Light presets — `lights.py`  (`lights.apply(preset, room)`; sets apply their default)
sunny_window, golden_hour, night (warm lamps + blue window), garage_fluorescent, store, outdoor_day, outdoor_dusk

## Motions — `motions.py` (keyframes on the rig; faces via a timeline + `install_face_handler()` before rendering)
- A: `idle`, `look_at`, `turn_to`, `walk(per, f0, f1, path)`, `walk_hand_in_hand(adult, kid, ...)`, `talk(per, f0, f1)`
- B: `reach_grab`, `sit_chair`, `sit_floor`, `stand_up`, `lean_over`, `carry(adult, baby)`, `hug(a, b)`, `lie_asleep`
- C: `kneel`, `wave`, `point`, `jump` (dip, V arms, tuck), `turn_around`, `cry_shake` (fists to eyes)
- S (stairs + holds, video 009): `stair_climb(per, f0, f1, climb=(j_l, j_r, n), up=True, lane_x=, frames_per_step=, u_of_f=)` (one foot per tread, rooms_v2 stairs default, returns landing frames for creaks), `climb_plan`, `stair_tread`, `flat_foot`; `carry_asleep_shoulder(adult, kid, f0, f1)` (sleeping kid, cheek on his right shoulder, face out); `shoulder_ride(adult, kid, f0, f1, cheer=(fa, fb))`; `clip_check(people, frames)` (mesh overlap between people, names the parts: run it on every contact shot)
- D-F: `pick_up`, `eat_drink`, `hold_controller`, `take_photo`, `pat_head`, `kiss_forehead`, `tuck_blanket`, `crouch`, `crawl`, `run`, `sit_cross_legged`, `rock_baby`, `give_object`, `high_five`, `shrug`, `nod`, `shake_head`, `clap`, `stretch_yawn`, `peek`, `hold_hands`, `kneel_hug`, `hand_on_shoulder`, `hug_from_behind`, `group_hug`, `sit_side_by_side`, `lean_on_shoulder`
- G: `push_cart(per, f0, f1, path, cart)`, `open_door(per, f0, hinge)`, `climb_couch(kid, f0, seat_front, yaw)`, `lie_floor`, `sleep_toss`, `piggyback(adult, kid, f0, f1)`, `swing_round(adult, kid, f0)`
- ALWAYS LAST in a scene: `feet_on_floor(f0, f1)` (IK-lifts any sinking ankle) then `secondary(f0, f1)` (hair bounce + head lag). `ground_lock(per, f0, f1, both, xy)` for custom crouch-type moves. `walk(..., plant=True)` pins the stance foot.
- axes: neck/Head Y = turn, Z = tilt, X = nod
- faces over time: `expr(per, f, 'smile')`, `expr(per, f, eyes=..., mouth=...)`, `gaze(per, f, dx, dy)`, `blinks(per, f0, f1)`

## Checks — `checks/`
- `set_still.py -- SET`, `motion_clip.py -- CLIP OFFSET`, `sh checks/run_batch.sh A..H` (frames + MP4 + sheet), `sh checks/check_all.sh [clips]` (no-render foot/hand checks -> out/motion_checks.txt), `grid.py` (contact sheets)
- `lineup.py` -> out/lineup.png, `face_sheet.py` -> out/face_sheet.png, `props_sheet.py -- lights|furniture|decor|small`

- **Bug guard (Dec 11):** `checks/scene_check.py` scans a story without rendering: POP (joint jumps, per-joint limits), CLIP (body in body; heads closer than 1.5 cm), ROOM (body in furniture/walls), POSE (neck > 70 deg turn / 15 deg tilt, spine, elbows/knees backwards). Run `tools\bug_check.ps1 <story.py> [...]` (OK/BUGS per story, `scan.txt` beside it). Joint limits live in `pose.py` (`LIMITS`, `limit_pass`, `rest_head` for sleeping heads; `LIMITS=0` = measure only). Whole-kit audit: `tools\kit_audit.ps1` -> `plans/AUDIT.md`. Notes: `plans/HANDOFF-bug-guard.md`.

## Status / next
See `plans/HANDOFF-library.md` and `plans/LIBRARY-CHECKLIST.md`. Old `sets.py` rooms are the clay versions; use the Rooms v2 scripts.
