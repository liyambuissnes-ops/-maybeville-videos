# BUILD BRIEF: Handling pack: holding things, screens, riding, kid care (Dec 9, 2026)

Read this, `kit/library/INDEX.md`, `kit/stories/README.md` and `skill/SKILL.md` first. Liyams (ADHD): next action first,
short numbered steps, state where we are every message, specific time estimates. **Nothing gets bought.** Free downloads
only, ask before each one (file, source, size, licence). Ask before any git push. Never touch `kit/009/` (another chat owns it).

## Why
Every video is now one short story file (`kit/stories/<name>/story.py`) run by `tools/make_video.ps1`. A video stays
cheap (3-7% of a week) only when the kit already has the move. Hands on objects are the most common gap. On Dec 9 the
mug sip was wrong: the cup hung under the knuckles, never reached the lips, was never put down, and the arm dropped
beside the chair. `motions.eat_drink` (v3) is now the **reference pattern**: copy how it works for every grip below.

## Rules for every item (hard)
1. **Real grip:** use the `hand_prop` socket + `HOLD_STYLES` + `hold_item(f_on, f_off)`, steer the hand with
   `_put(sock=..., T=, P=)` and correct it until the held object's contact point lands on its target (see `place()` in
   eat_drink). The hand comes in from a natural side, fingers wrap, the thumb is placed right. Nothing floats, nothing
   snaps or spins at the grab or release.
2. **Put back / hand over cleanly:** the object ends where the story says (table, other person's hand, pocket). The arm
   returns to the pose it had before (lap when seated, side when standing), never a standing rest pose on a seated person.
3. **Beat-callable:** `fn(person(s), f0, ...)` so a story writes `dict(f=, who=, do='fn', ...)`. People first, then `f0`.
4. **Checks before it counts as done:** glitch scan 0 pops (`JCHECK=1`), contact probe (`PROBE=<object>` in
   `kit/story_run.py`: hand-to-object distance stays constant while held, object back on its spot after), one 2 s clip
   contact sheet. Save each as a small test story in `kit/stories/test_<move>/story.py`.
5. **Look:** flat matte, crisp edges, no clay, no shine, no noses, warm palette (`palette.py`). Screens are the only
   glowing things.
6. **Document:** one line per item in `kit/library/INDEX.md` + a beat example in `kit/stories/README.md`.
7. Rebuild nothing that exists. Extend it.

## A. Holding and handling (grips + moves)
| Item | Moves needed |
|---|---|
| mug / cup / glass | DONE (eat_drink v3); add `hold_warm` (both hands around a mug, resting), `blow_on_drink` |
| phone | `phone_scroll` (one hand, thumb), `phone_type` (two thumbs), `phone_call` (exists, check grip), `phone_photo` (landscape, both hands), `show_phone` (turn screen to another person), `phone_drop_to_lap` |
| tablet | `tablet_hold` (two hands), `tablet_tap`, kid watching on lap (with `sit_on_lap`) |
| TV remote | `point_remote` at a TV, press |
| book / letter / photo print | `read_book` (exists, check), `read_letter` (unfold, read, lower), `look_at_photo`, `hand_over` (one person gives a flat item to another) |
| keys | `unlock_door` (key in lock, turn), `put_keys_down` |
| pen / pencil / crayon | `write_note`, `kid_draw` on paper at a table |
| plate / tray / bowl | `carry_plate`, `set_plate_down`, `slide_plate` (across a table to someone) |
| bag / backpack / suitcase | `shoulder_bag`, `carry_suitcase`, `hand_backpack_to_kid` |
| gift | `give_gift`, `unwrap_gift` (paper comes off) |
| everyday chores | `wash_dish`, `flip_pancake` (pan + spatula), `fold_laundry`, `sweep`, `water_plant` |
| clothes on a kid | `zip_jacket`, `tie_shoes` (kneeling), `put_hat_on`, `brush_hair` (parent brushes a child's hair) |
| care | `wipe_tears` (thumb on another person's cheek), `bandage_knee`, `hold_face` (both hands on a kid's cheeks), `fix_collar` |

## B. Screens: phone, tablet, laptop, TV (texture system, per-video text)
`screens.py`: `screen(kind, **content)` -> image texture for the device's screen (emission, slightly dim), readable at
540x960 (big text, few words). Content set per video in the story file:
- `chat`: name at the top, bubbles left/right, timestamps, "typing...", a "Read 11:42 PM" line, emoji allowed
- `call`: incoming call (name + photo + green/red buttons), call timer, missed calls list ("Dad (3)")
- `video_call`: a character's face in the screen (render a person to a texture, see `portrait` below)
- `lock`: big time + date + 1-3 notifications; `voicemail` ("1 new voicemail · Mom · 0:42")
- `photos`: gallery grid / one full photo; `home`: app icons (no real brand logos, invent simple ones)
- `tv`: cartoon / game / news-looking colour blocks; `laptop`: doc or email
- `portrait(person, expr, bg)`: render a kit character into an image, used for phone photos, framed photos on walls,
  polaroids on the fridge, photo albums. Liyams wants real "pictures" inside the videos.
- A **screen insert shot** helper: a full-frame close-up of the phone screen held in a hand (thumb visible), for the
  moment the text matters.

## C. Riding, pushing and vehicles
| Item | Moves |
|---|---|
| bike (exists as a prop) | `ride_bike` (pedal cycle synced to wheel spin, steer, lean in turns), `teach_bike` (parent runs holding the seat, lets go), training wheels, `fall_off_bike` (soft), `walk_bike` |
| scooter / tricycle | `ride_scooter`, `ride_trike` |
| stroller | `push_stroller` (baby inside), park, rock |
| car | `drive` (hands on wheel, glance at the mirror), `buckle_seatbelt` / `buckle_car_seat` (parent buckles a kid), `wave_from_car` |
| park | `push_swing` (kid swings, parent pushes), `slide_down`, `sled_pull` (snow) |
| cart | `push_cart` exists, add a kid sitting in the cart seat |

## D. Kids and babies
`carry_on_hip`, `lift_overhead` ("airplane"), `kid_on_shoulders`, `sit_on_lap`, `bottle_feed`, `burp_on_shoulder`,
`teach_walk` (hold both hands, toddler steps), `pick_up_crying_kid`, `tickle`, `read_bedtime_story` (sitting on the bed,
kid under the covers), `kid_runs_into_hug`, `spin_kid` (exists as swing_round, check).

## E. Acting gaps I (Claude) found that the reels use a lot
- `wait_by_window` (hand on the curtain, looks out), `check_watch`, `fall_asleep_sitting` (head nods, chin drops),
  `sleep_on_couch` (with a blanket), `silent_cry` (no shake, just tears + lip), `hold_back_tears` (looks up, blinks),
  `laugh_together`, `sigh` (shoulders drop), `nervous_fidget` (hands), `goodbye_at_door` (hug, bag, door closes),
  `wave_goodbye` slow, `look_back` (over the shoulder while walking away)
- `walk_to(per, f0, target, face=...)`: walk that finds its own straight path, stops facing a target
- `stand_up` / `sit_down` variants for couch, bed edge, floor, stairs step (check what exists first)
- `look_at_camera` (for the last beat, rare)

## H. Pipeline gaps (these cut usage per video the most, do them FIRST, before section A)
1. **Room anchors:** every rooms_v2 builder returns `anchors` in its spec: seat points (chair/couch/bed edge/stairs
   step, with the facing yaw), table-top centre + height, door, window, floor spots in front of furniture, a default
   2-person and 3-person blocking. `kit/story_run.py` resolves `'#seat_1'` style names from them, so a story never needs
   hand-measured coordinates. Print them with a tiny `rooms_v2/anchors.py <room>` (text only, no render).
2. **Multi-shot videos:** `tools/join_shots.ps1 -Video <name>` glues several story folders (one per shot, in order) into
   ONE 1080x1920 MP4 with captions + label across the whole video + one sound.wav (finish_clip.py already does
   text/sound for one frame range, extend it). Also allow camera cuts inside one story: `camera=dict(shots=[...])` with
   a start frame per shot.
3. **Do not duplicate 009:** the 009 chat is adding its dad-holds-daughter carry/piggyback/hold fixes to motions.py
   right now. Pull before you start and reuse them.
Note: sound is NOT part of this pack (Claude makes it per video).

## F. Order (stop and show Liyams after each step, one contact sheet per step)
0. Section H (anchors + join_shots + camera cuts). About half a session.
1. Screens (B) + `portrait` + the phone moves from A: these unblock the most stories. About 1 session.
2. Kid and baby care (D) + the care moves from A (wipe tears, hold face, brush hair, tie shoes).
3. Bike + car + stroller + swing (C).
4. The rest of A and E.
After each step: commit locally, update INDEX.md + stories/README.md, write a 10-line note in `plans/HANDOFF-handling.md`.

## G. Keep usage low
Scripts, not chat. Render 2 s test clips in the background and wait for the notification. Look at ONE contact sheet per
move, use the probe numbers instead of pictures where you can, max 2 fix rounds, then move on.
