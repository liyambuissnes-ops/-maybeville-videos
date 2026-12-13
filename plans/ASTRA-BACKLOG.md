# Big job list for GPT-6.3 Astra (Dec 11, 2026)
Rules are in `AGENTS.md`. What it must match: `plans/ASTRA-REFS.md` (pictures + links). Work top to bottom, one job at a time.
One branch per wave (`codex/wave-1` ...) in your own worktree. Each job: check it doesn't exist yet -> build -> bug check OK -> one
still next to its reference -> commit -> tick it here. Handoff note after every wave.
STOP and show Liyams a contact sheet after the first 3 jobs, then after every wave. Never continue past an unapproved wave.
HANDS OFF: video 011 and its room, `lie_asleep`, `kit/maps`, `kit/009`, the checker's limits.

## Wave 1: make what we have trustworthy
- [ ] 1 Fix carries: `carry_asleep_shoulder`, `carry_kid`, `carry_on_hip`, `piggyback`, `pick_up_crying_kid`
- [ ] 2 Fix close contact: `sit_on_lap`, `kneel_hug`, `hug_from_behind`, the `hug` release, `bottle_feed`, `brush_hair` (kid seated)
- [ ] 3 Fix `tie_shoes` at its cause (thigh twist in `PO.two_bone`, see HANDOFF-bug-guard item 7), then rescan EVERY move that uses it
- [ ] 4 Fix `open_door`, `crawl`, `facepalm`, `stretch_yawn`, `run`, `slip_fall`, `swing_round`, `lie_floor`
- [ ] 5 Fix seat and bed anchors in the room files (they cause most `sit_chair`, `sit_floor`, `stand_up`, `climb_couch` hits)
- [ ] 6 FIRST audit ever of every move in `acting.py`, `items.py`, `riding.py` (about 70). Add them to `tools/kit_audit.ps1`, fix the worst 15
- [ ] 7 Audit every move at every size: man, woman, teen, kid, toddler, grandparent. List which pairs break
- [ ] 8 Make chains clean: walk -> sit, sit -> stand -> walk, walk -> hug, walk -> kneel, hug -> walk away. No pop, no slide
- [ ] 9 Rescan all old rows, so `plans/AUDIT.md` is true today

## Wave 2: faces and feeling (what people share)
- [ ] 10 Expression sheet of every face at close-up size. Mark the ones that read wrong without a caption, fix those
- [ ] 11 New faces if missing: holding back tears, crying while smiling, proud, relieved, guilty, tired parent, pretending to be fine, fake asleep
- [ ] 12 Smooth changes between any two faces (no one-frame swap), eyes move before the head turns
- [ ] 13 Tears that roll, stop at the chin, and can be wiped
- [ ] 14 Breathing, weight shifts and small hand moves, so nobody stands frozen. Different for kids, adults and old people
- [ ] 15 Talking mouths that follow caption timing

## Wave 3: new moves for family stories
- [ ] 16 Parent: check on a sleeping kid from the door, sit on the bed edge, fall asleep beside the bed, carry a kid from car to house, wait up in a chair, look at the clock, wave until a car is gone
- [ ] 17 Kid: run to a parent, tug a sleeve, hide behind a leg, fake sleep with one eye open, reach up to be carried, jump on a bed, sulk with arms crossed, show a drawing
- [ ] 18 Teen: door shut behind, headphones on, pull away from a hug, stop and turn back, text under the table
- [ ] 19 Old people: slow walk with a cane, get up from a chair in two tries, shaky hands with a photo, walk on a younger arm
- [ ] 20 Two people: shared blanket, forehead to forehead, hand squeeze, dancing in a kitchen, teaching to shave, cook or drive
- [ ] 21 Pets: dog (sit, wait at the door, tail wag, lie down, greet) and cat (curl up, walk, jump on a lap)

## Wave 4: people
- [ ] 22 One character at 6 ages who is clearly the same person (face, hair colour, one thread colour), as a one-line option
- [ ] 23 8 new hair styles that hug the head, plus natural grey versions
- [ ] 24 12 outfits: work uniforms, pajamas, school, winter, graduation, wedding, hospital gown, sports
- [ ] 25 Accessories: glasses, backpack, scarf, apron, cane, headphones, watch, cap

## Wave 5: places and objects (rooms, not maps)
- [ ] 26 One house where the rooms connect and look like the same home: hall, kitchen, living room, two bedrooms
- [ ] 27 "Years pass" option for 10 rooms: new, lived in, old, empty
- [ ] 28 Season and weather outside every window: rain, snow, autumn, sunset, storm
- [ ] 29 15 story objects people recognise: lunch box, growth marks on a door, voicemail machine, old phone, photo album, ticket stubs, birthday candles, house keys, medicine box, trophy, baby monitor, spare blanket, packed suitcase, handwritten recipe, worn chair
- [ ] 30 Night light check of all 51 rooms: a face must be readable in each. List and fix the dark ones

## Wave 6: visual effects in Blender
- [ ] 34 Small effects: dust in light, steam, breath in cold air, rain on glass, fireflies, candle flicker. Under 1 s extra per frame each

## Wave 7: tools that save work on every video
- [ ] 35 Checker finds floating hands, feet and objects (the known gap). Prove it on 5 known floating cases
- [ ] 36 Checker warns when the main face is under 15% of the frame height or too dark (the 010 problem)
- [ ] 37 Fast preview: a whole story in under 3 minutes at low quality, to judge timing before the real render
- [ ] 38 Continue a stopped render, with a live finish time
- [ ] 40 Separate thumbnail poster from a short story file, never placed in the video

## NOT for ChatGPT: Claude does these
Sound effects, music, sound checks, video reviews and story ideas. ChatGPT does Blender work only: moves, faces, people,
rooms, objects, visual effects, and checker/render tools. Never make or edit sound files.
