# 011: "What if you saw what she did after you fell ASLEEP?" (35 s, captions + music, no voice)

Status: DRAFT, waiting for Liyams' go. Nothing is built.

## Idea
You were 5 and asked mom to check under the bed for monsters. Once. She checked every night after that, for 13 years,
even after you told her to stop. Then you moved out, and she checked one more time. You had left her a note there.
Reel formula: a person everyone has + a small thing you asked for + a hidden act of love + one tiny detail + a last
line that sends viewers to their own memory. Formula only: own story, room, shots and words, nothing copied from a reel.

## Why it's different
- Place: a kid's bedroom at night that grows up with the child. NEW layout made for this video (004 used a bedroom, but
  not this one). Not the kit's `kid_night` as it is.
- Lead: mom (NEW lead), 30 -> 44, hair greys a little. Child 5 -> 18. Last two videos: dad + daughter, then a city.
- Light: cool moonlight + a warm night light + her flashlight. Music: see the SOUND + VFX block at the end (piano was already used in 001, 002, 008); ignore: slow
  strings from section 5 (check against LOG.md before writing it).

## Camera
One locked shot, low, from the foot end: the bed with the dark gap under it, the door behind, window on one side.
Mom's face must be readable: kneeling or standing she fills about 35-45% of the frame height.
One single cut in the whole video: the note, close up, in section 7.

## Label + numbers
Top-left `NIGHTS SHE CHECKED`, sub line = the child's age. Starts on the 5th birthday, 365.25 nights a year.
1 (age 5) / 730 (7) / 1,826 (10) / 3,286 (14, the fight) / 3,287 (same night, later) / 4,931 (18, moved out) / 4,931.

## Sections (5 s each)
| # | Age | On screen | Caption | Moves (audit state) |
|---|---|---|---|---|
| 1 hook | 5 | Frame 1: mom already on her knees, flashlight under the bed. Kid peeks over the blanket, scared. She looks up, thumbs-up smile. | you asked her to check for monsters. *once*. | kneel (4 rooms OK), look_at OK, flashlight NEW |
| 2 | 7 | Kid asleep. Door opens, she walks in, kneels, checks anyway. | she checked *every* night after that. | walk (fixed after the audit), kneel |
| 3 | 10 | Posters instead of bunnies. She checks, tucks the blanket, kisses the forehead. | even when you stopped *asking*. | tuck_blanket OK, kiss_forehead OK |
| 4 | 14 | Teen sits up with a phone, rolls the eyes. She stops at the door, nods, turns around. | then you told her to *stop*. | hold_phone OK, nod OK, turn_around OK |
| 5 | 14 | Same night, later. Teen asleep, phone on the blanket. The door opens a crack. She sneaks in and checks. | so she waited until you were *asleep*. | sneak OK, peek OK |
| 6 | 18 | Bed made, empty shelves, one box. She stands there, then kneels and turns the flashlight on. | then you moved out. she checked *anyway*. | walk, kneel |
| 7 twist | 18 | The light finds a note taped under the bed. CUT: "no monsters. thank you, mom." Back to her face: she laughs and cries. | you *knew*. | pick_up OK, face |
End line: send this to the one who checked on you. First comment: "what did you ask your mom to check for?"
Loop: her flashlight clicks off, frame 1 starts with the click on.

## Rules learned from 009 + 010
1. LOCK: one test frame (section 1, real camera, real light) goes to Liyams. After his yes the plan and camera don't
   change; new ideas go to video 012.
2. `bug_check.ps1` on every section before rendering. Any clip, broken neck or pop = fix first.
3. Not used, still broken in the audit: carries, lap sitting, tie_shoes, kneel_hug, open_door as a hand move (the
   door swings by itself, she is seen already coming in).
4. Riskiest parts, tested first: the child lying in bed (`lie_asleep` fails both audit rows) and her hand + head
   near the bed frame when she kneels. A clean scan is not enough: look at a still too (handoff note 3).
5. The finished MP4 is watched in order and its sound measured before scheduling is even mentioned.

## Who does what
- Opus: room, flashlight + note props, sections 1, 5, 7, all bug fixes.
- Sonnet: sections 2, 3, 4, 6 (same room, changed props and ages), sound, thumbnail, LOG.md, post draft.
- Scripts (0% usage, on the PC): bug check, render, join, captions, label, sound, export.

## Cost (rough guesses, not measured)
- Usage: about 5-8% of a week. Biggest cost: the new room and the bed fixes.
- Render: 840 frames at about 5 s = about 70 min, measured on the test frame first.

## UPDATE (Dec 11): overrides the sections above where they differ
Liyams keeps the under-the-bed check but doesn't want only that. Every section has its own action; each shows a new detail:
1. Age 5: under the bed, flashlight (the ask). 2. Age 7: the closet, while the kid sleeps. 3. Age 10: behind the curtain,
then the blanket + forehead kiss. 4. Age 14: "stop, mom", she nods and leaves. 5. Later that night: she sneaks back in
and checks under the bed; after she turns away the teen's EYES OPEN and he smiles (the clue that he always knew).
6. Age 18: empty room, she stands in it, sits down by the bed, then looks under it out of habit.
7. The note, dated the night he told her to stop: "no monsters. thank you, mom."

## Thumbnail: a separate picture, never in the video
- Own poster scene, 1080x1920, rendered apart from the video: mom lying on the floor, face lit by the flashlight under a
  dark bed, a small hand hanging over the edge. 2-4 big words, e.g. "SHE CHECKED. EVERY NIGHT." Saved as `thumbs/011-thumb.png`.
- Goes up through Metricool `videoThumbnailUrl` (works only if the channel is verified and YouTube has enabled Shorts
  thumbnails on it), or YouTube Studio on a computer: Content > Shorts > edit > Thumbnail > Upload file.
- If the channel doesn't have it: pick the best real frame with `videoCoverMilliseconds`. Never add a poster frame to the MP4.

## SOUND + VFX (Dec 11, Liyams: must match the video, nothing repeated from older videos)
Already used, so NOT allowed: piano / felt piano, kick bed, analog synth, Rhodes, brushes, upright bass, music box, string
pad, fingerpicked guitar, glass bells, harp (the 5 s test). Write all sounds fresh with new seeds; copy no old sfx script.
- **Music:** tiptoe waltz, 3/4, 88 bpm, E minor -> E major at the note. Plucked (pizzicato) strings that "sneak" with her
  steps + soft vibraphone. A solo cello enters in section 5 and carries sections 6-7. Section 6 drops to cello alone.
  One beat of silence right before the note is seen.
- **SFX, placed on the exact frame of the action:** 1 flashlight click, knees on carpet, cloth rustle. 2 closet door
  creak, hangers. 3 curtain rings, blanket, small kiss. 4 phone tap, her steps leaving, door closing. 5 door crack, one
  floorboard creak (she freezes), click. 6 empty-room echo on her steps, click. 7 tape peeling, paper, one shaky breath.
  Room bed under it: quiet crickets + house hum, a different night each section (light rain in 4-5).
- **VFX, one per section, made for the story:** 1 dust floating in the flashlight beam. 2 the beam sweeps across the
  clothes and throws one monster-like coat shadow that turns out to be a coat. 3 moonlight slides over the wall as the curtain
  moves. 4 phone light on the teen's face, rain shadows on the wall. 5 beam glow leaking from under the bed. 6 cold empty
  moonlight, dust. 7 warm bounce light from the paper onto her face.
- No glitch, white flash, alert card, shake or whoosh (010's effects). Time jumps: the light clicks off and on.
- Check: list every sound with its frame, compare each with the action on that frame, measure loudness per second.

## STATUS (Dec 11, later)
- STEP 1 built: room `grow_bedroom` (#52, `rooms_v2/rooms_011.py`, variants age5/7/10/14/18), `kit/library/bedtime.py` (flashlight3, note3,
  bunny3, drape_blanket, hands_on_edge, sit_up_in_bed, look_under_bed, thumbs_up, flashlight_on), `kit/stories/011_s1` (bug check OK).
- Test frame: `kit/stories/011_s1/test_frame.png`. WAITING for Liyams' yes on look + camera before sections 2-7.
- Liyams, Dec 11, in the build chat: "once ur done schedule and post it" = scheduling is OK once the finished MP4 is checked.
- The bug check does NOT see a hand hovering over the floor or feet under it: measure the lowest point of hands + feet, look at a still.
- Delivery gate (Dec 11): `bug_check.ps1 -Step 1` (every frame) must be OK (pops, clips, room, poses all 0) on every section and before the
  join. No -AllowClips / -SkipScan / -MaxPops on 011. Not clean after 2 fix rounds = show Liyams what is left. Plus one still per contact moment.
