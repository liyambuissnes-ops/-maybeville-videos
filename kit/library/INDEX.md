# Maybeville asset library (kit/library) — built from scratch Dec 3 2026, no downloads

Run anything with Blender 5.2 in the background:
`"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b --factory-startup -P <script.py> -- <args>`
Every module is plain Python; add `kit/library` to `sys.path` and import.

## People — `people.py`, `faces.py`, `hair.py`, `pose.py`
- `people.build_person(name, kind, hair, outfit, skin, colors, hair_col, beard, stubble, freckles, wrinkles, glasses, expr, loc, yaw_deg)` -> Person (`.arm`, `.body`, `.head`, `.face`, `.parts`, `.J`)
- **kinds:** man, woman, teen, kid, toddler, baby, grandpa, grandma
- **outfits:** tartan_shirt, tshirt (print star/planet/heart), tshirt_shorts, sweater, turtleneck, cardigan, pajamas, dress, overalls, hoodie, onesie, swaddle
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
- C: `kneel`, `wave`, `point`, `jump`, `turn_around`, `cry_shake`, `laugh_bounce`
- faces over time: `expr(per, f, 'smile')`, `expr(per, f, eyes=..., mouth=...)`, `gaze(per, f, dx, dy)`, `blinks(per, f0, f1)`

## Checks — `checks/`
- `set_still.py -- SET`, `motion_clip.py -- CLIP OFFSET`, `sh checks/run_batch.sh A|B|C` (frames + MP4 + sheet), `grid.py` (contact sheets)
- `lineup.py` -> out/lineup.png, `face_sheet.py` -> out/face_sheet.png, `props_sheet.py -- lights|furniture|decor|small`

## Status / next
See `plans/HANDOFF-2026-12-03-library.md`.
