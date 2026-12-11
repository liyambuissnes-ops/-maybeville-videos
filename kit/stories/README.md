# Story files: how every Maybeville video is made (Dec 9, 2026)

**Goal: 3-7% of a weekly allowance per video.** Claude writes ONE short story file (40-80 lines) and the sound;
the kit does everything else. Do NOT write a scene script from scratch. Do NOT read the big library files: this page
and `kit/library/INDEX.md` list everything.

## Run (0% usage, it runs on the PC)
```
powershell -ExecutionPolicy Bypass -File tools\make_video.ps1 -Story kit\stories\<name>\story.py -Still   # frame 1 look check
powershell -ExecutionPolicy Bypass -File tools\make_video.ps1 -Story kit\stories\<name>\story.py          # full video
```
Full run = bug guard scan (stops on any pop, body-in-body, body-in-room or broken pose; `-AllowClips` overrides, say why) -> render -> captions/label (+ `sound.wav` from the story folder) -> MP4 ->
contact sheet. Output in the story folder: `<name>.mp4`, `<name>_sheet.png`, `frames\`, `log.txt`.
Options: `-Samples 12`, `-Start 1 -End 60`, `-SkipScan`, `-MaxPops 2`, `-AllowClips`.
Scan only, no render (fast, do this first): `powershell -ExecutionPolicy Bypass -File tools\bug_check.ps1 kit\stories\<name>\story.py` (OK/BUGS + `scan.txt`). Run it in the background and wait for the notification.

**Several shots, one video:** one story folder per shot (`<video>_s1`, `<video>_s2` ...), then
```
powershell -ExecutionPolicy Bypass -File tools\join_shots.ps1 -Video <video> -Render   # renders every shot, then joins
powershell -ExecutionPolicy Bypass -File tools\join_shots.ps1 -Video <video>           # shots already rendered: join only
```
`kit/stories/<video>/video.py`: `VIDEO = dict(shots=['<video>_s1', ('<video>_s2', 1, 60)], text=dict(...))` (text frames
count over the WHOLE video; shot text is ignored) + `sound.wav` in the same folder. Output: `<video>.mp4`,
`<video>_sheet.png` (first + last frame of every shot), `shots.txt`. Example: `kit/stories/test_shots/`.

**Room anchors (never measure coordinates):** `kit/library/rooms_v2/ANCHORS.md` lists every room's named spots
(seats, beds, steps, table, doors, windows, 2/3-person blocking). Read the room's block there, no Blender needed.
`ANCHORS=1` + the runner prints them for a story after its own `drop`/`props` (`$env:ANCHORS=1` then the blender line).

## Cheap workflow (keep to this)
1. Copy `kit/stories/test_template/story.py` to `kit/stories/<name>/story.py`, edit it.
2. `-Still` and look at frame 1 ONCE. Fix the biggest gap in the story file.
3. Write `sound.wav` (a short numpy script, `kit/sfx_mom_last_bite.py` is the pattern).
4. Full run. Look at the contact sheet ONCE. Max 2 fix rounds.
5. Something new and reusable got written in `extra()`? Move it into `kit/library` so the next video gets it free.

## STORY keys
| key | what |
|---|---|
| `frames`, `samples` | length at 24 fps (120 = 5 s); Cycles samples (16 default) |
| `room`, `variant` | a rooms_v2 key from `kit/library/rooms_v2/registry.py` (50 rooms) + day/night/golden/dawn/... |
| `drop` | room objects to delete (exact name or `prefix*`), e.g. the room's own table to put yours |
| `props` | `dict(fn='P2.chair2', name=, at=(x,y,z), rot=deg, **options)`; modules P (props), P2 (props2), P3 (props3), rk |
| `cast` | `dict(id, kind, hair, outfit, skin, hair_col, colors={top, bottom, ...}, at=(x,y), yaw, beard=, glasses=, wear=[...])`; palette names allowed (`mustard`, `navy`, `light`, `brown` ...) |
| `beats` | `dict(f=frame, who='mom' or ['dad','kid'], do=<move>, **args)`, see below |
| `camera` | `start`, `end` (eased move; omit end = still), `aim`, `aim_end`, `lens`, `lens_end`, `fstop`, `focus`, `push` (m dolly-in); aim/focus can be `'^mom'` (her head) or `'#table'`; omit all = the room's camera |
| `camera=dict(shots=[...])` | hard CUTS inside one story: `shots=[dict(f=1), dict(f=49, on='mom', size='close'), dict(f=80, start=..., aim=...)]`; each shot takes the keys above from its own `f` to the next shot; `on='mom'` or `on=['mom','kid']` + `size=close / medium / two` = automatic framing (3/4 to the face, nothing in the way); `dict(f=1)` = the room camera |
| `screens` | `[dict(on='phone', kind='chat', f=1, name='Mom', msgs=[dict(me=False, text='are you up?'), dict(me=True, text='yes', emoji='heart')], read='Read 11:42 PM', scroll=(1, 60))]`; kinds + keys in INDEX.md (screens.py). A cast id as a value (`who='mom'`, `avatar='dad'`, `images=['kid', ['dad','kid']]`) = a real portrait of that character. Several entries on one device switch at `f` |
| insert shot | `camera=dict(shots=[dict(f=1, on='mom', size='medium'), dict(f=40, insert='phone')])`: full-frame phone screen in her hand, words readable |
| photos in the set | `props=[dict(fn='SC.polaroid', at=..., person=KID), dict(fn='SC.framed_photo', at=..., person=[DAD, KID], stand=True)]` (person = a cast-style dict) |
| `light` | `preset` (else the room variant's), `lamps=[(x,y,z)]` bulbs to boost, `exposure`, `view_k` (brighten window views, 4.0 at night) |
| `text` | finish_clip spec: `captions=[dict(text, start, end, gold)]`, `label=dict(title, counts, sub)`, `brand` |
| `feet_on_floor`, `secondary` | safety + follow-through passes, both on by default |

### Beats
- Faces: `do='expr', name='smile'` (or `eyes=`, `mouth=`), `do='gaze', dx=, dy=`, `do='blinks'` (everyone blinks by default).
- Any move in `kit/library/motions.py` (list in INDEX.md): people go first, the beat frame becomes `f0`,
  `until=` becomes `f1`, other keys are the move's own arguments. Examples:
  - `dict(f=-6, who='mom', do='sit_chair', seat_world=(x,y,0.45), yaw=90, dur=2)` (negative f = already seated on frame 1)
  - `dict(f=18, who='mom', do='talk', until=40, end='smile')`
  - `dict(f=10, who='mom', do='look_at', target_world='^boy')`
  - `dict(f=30, who=['dad','kid'], do='hug', hold=40)`, `dict(f=1, who='dad', do='walk', until=60, path=[(0,0),(1,0.5)])`
  - stairs (room `stairs`): `dict(f=1, who='dad', do='stair_climb', until=120, climb=(5, 4, 9), frames_per_step=26)`, then
    `dict(f=1, who=['dad','kid'], do='carry_asleep_shoulder', until=120)` or `do='shoulder_ride', cheer=(38, 82)` (after the climb beat)
- Values: `'mom'` = that person, `'^mom'` = her head point, `'@chair_boy'` = an object by name.
- Anchors: `'#seat_1'` (point), `'#seat_1.yaw'`, `'#pair_a.xy'`, `'#door_1.out'` (beyond the door), `'#table+0.1,-0.2,0'`
  (offset). Work in `cast at=`, `props at=`, beats and camera. A beat with an anchor and no `yaw=` gets the anchor's yaw;
  `face='^boy'` (or `'#door_1'`) sets `yaw` / `yaw_deg` to face it. Example (no numbers at all):
  - `cast=[dict(id='dad', ..., at='#seat_1'), dict(id='mom', ..., at='#pair_a')]`
  - `dict(f=-6, who='dad', do='sit_chair', seat_world='#seat_1', dur=2)`
  - `dict(f=12, who='mom', do='turn_to', face='^dad', dur=24)`, `props=[dict(fn='P.mug', name='mug', at='#table+0.1,0,0')]`
- Phone (handling.py; the phone is `props=[dict(fn='P.phone', name='phone', at=...)]`, any spot: it is in the hand from the first move):
  - `dict(f=-24, who='mom', do='phone_scroll', until=200, phone='@phone')` (negative f = already looking at it on frame 1)
  - `dict(f=10, who='teen', do='phone_type', until=90, phone='@phone')`, `dict(f=4, who='mom', do='phone_photo', phone='@phone', at='^kid')`
  - `dict(f=30, who=['boy','dad'], do='show_phone', phone='@phone')`, `dict(f=60, who='mom', do='phone_drop_to_lap', phone='@phone')`
  - `dict(f=1, who='dad', do='phone_call', phone='@phone', talk_frames=60)`; `dict(f=-10, who='mom', do='hold_phone', phone='@phone')` = just in the hand
  - a later phone move on the same arm takes over (the earlier one is cut); sit/stand beats must come BEFORE the phone beat
- Kids + care (handling.py; adult first in `who`). Tests: `kit/stories/test_<move>`, all joined in `test_care`:
  - `dict(f=4, who=['mom','girl'], do='pick_up_crying_kid', dur=42, side='l', hold=36)` (kid in front, facing the adult)
  - `dict(f=1, who=['dad','kid'], do='sit_on_lap', until=26)` (dad already seated) then `do='tickle', until=80`
  - `dict(f=4, who=['dad','kid'], do='lift_overhead', dur=26, hold=36)` (kid ~0.36 m in front, facing away)
  - `dict(f=1, who=['mom','baby'], do='bottle_feed', until=48, bottle='@bottle')` + `props=[dict(fn='P3.baby_bottle', name='bottle', at=...)]`
  - `do='burp_on_shoulder', until=48`; `do='wipe_tears', strokes=2, hold=6`; `do='hold_face', hold=30`
  - `dict(f=1, who=['mom','girl'], do='brush_hair', until=84, brush='@brush')`: mom ~0.4 m right behind the seated girl (see `test_brush_hair` extra())
  - `dict(f=2, who=['dad','kid'], do='tie_shoes', until=108)`: dad ~0.58 m in front, facing the kid (see `test_tie_shoes` extra())
  - `do='read_bedtime_story', until=72, book='@book', bed_top=...` (see `test_bedtime`)
- Riding (riding.py, step 3). Props: `dict(fn='RI.bike3', name='bike', at=..., s=0.72)`, `dict(fn='RI.stroller3', name='stroller', at=...)`:
  - `dict(f=1, who='kid', do='ride_bike', until=120, bike='@bike', path=[(2.2, 1.5), (0.7, 1.85), (-2.2, 1.75)], z=0.12)` (z = ground height, street sidewalk 0.12)
  - `dict(f=1, who='mom', do='push_stroller', until=116, path=[...], stroller='@stroller', baby='baby')`
  - `dict(f=1, who=['dad','girl'], do='push_swing', until=120, swing='@swings', seat=0)` (room `park`; places dad itself)
  - `dict(f=-6, who='dad', do='sit_chair', seat_world='#driver+0,0,-0.06', dur=2)` then `dict(f=1, who='dad', do='drive', until=96, steer=[(20, 0), (44, 35), (70, 0)], mirror=[74])` (rooms car_front / car_back; film through the windshield)
  - the camera does NOT follow a moving person with `aim='^kid'` (it stays where it was): use `start`/`end` + `aim`/`aim_end` along the path
  - walking moves (push_stroller, walk): scan with `$env:JT=0.13` (a real swinging foot reads as a 0.09-0.11 "pop" at 0.025)
- Acting + items (acting.py / items.py, step 4). Every move has a test story `kit/stories/test_<name>` to copy from:
  - `dict(f=1, who='mom', do='wait_by_window', until=70, window='#window_1+0,0.25,1.5')`, `do='check_watch'`, `do='sigh'`
  - `dict(f=4, who='gpa', do='fall_asleep_sitting', until=110)` (sit beat first); `do='silent_cry', until=`; `do='hold_back_tears', until=`
  - `dict(f=1, who=['dad','gma'], do='laugh_together', until=90)`; `do='nervous_fidget', until=`; `do='wave_goodbye'`
  - `dict(f=1, who='dad', do='look_back', until=110, path=[...], at='^kid')`; `do='walk_to', target=(x, y), face=(x, y)`
  - `dict(f=4, who=['gma','girl'], do='goodbye_at_door', door='#door_1', out='#door_1.out', bag='@case')` (start them ~0.45 m apart: hugs, zips and collars need people close; the pair_a/b spots are ~0.9 m apart)
  - `dict(f=1, who='mom', do='hold_warm', until=66, mug='@mug')` then `do='blow_on_drink', mug='@mug'`
  - `dict(f=20, who=['dad','girl'], do='give_gift', gift='@gift')`; `do='unwrap_gift', gift='@gift'`; `do='hand_over', obj='@x'`
  - `do='read_letter', until=, letter='@letter'` (`IT.letter3`); `do='look_at_photo', until=, photo='@photo'` (`SC.polaroid`)
  - `do='tablet_tap', until=, tablet='@tablet'` (+ `screens=[dict(on='tablet', ...)]`); `do='point_remote', remote='@remote', at=(x,y,z)`
  - `do='write_note', until=, pen='@pen', paper='@note'`; `do='kid_draw', crayon='@crayon', paper='@drawing'`
  - `do='sweep', until=, broom='@broom'`; `do='water_plant', can='@can', plant=(x,y,z)`; `do='flip_pancake', pan='@pan'`; `do='fold_laundry', towel='@towel'`
  - `dict(f=1, who=['mom','boy'], do='zip_jacket')`, `do='fix_collar'`, `do='bandage_knee'` (kid seated)
- Checks before a contact shot counts as done: `sh tools/scan_all.sh <story> ...` (0 pops, hand misses, body overlap; text only)

### Hooks (only when the kit has no move for it)
```python
def extra(ctx): ...          # build one-off props (ctx: G, MT, P2, objs, cast, spec, Vector ...)
def per_frame(ctx, f): ...   # key something every frame (a fork, a sliding plate); runs after the beats
```
