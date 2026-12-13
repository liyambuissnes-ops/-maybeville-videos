# 012: What if you saw where dad was every time you came home late?
DRAFT, Dec 11. Locked once Liyams approves the test frame. New ideas after that go to 013.

## Idea (one line)
Every night you came home late, dad was at the front window. He always pretended he wasn't. Then one night it's YOUR window.

## The 4 retention rules (from 011, 37% avg)
1. **22 s, 5 sections**, no repeated beat.
2. **Strongest image at frame 0:** dark living room, dad's face lit by car headlights sweeping across it at the window. Caption on screen by frame 6.
3. **Loop:** the last frame (you at the window, same spot, same light) cuts straight back to frame 0 (dad at the window).
4. **Twist at ~75%** (empty chair), then end fast. No 2 s outro.

## Camera + room
- One locked camera inside a NEW room `window_living` (designed for this video, rooms_v2 #53): front window with curtain on the left,
  his armchair + reading lamp beside it, front door on the right. Night every section.
- Camera at chest height, 3/4 on the window, so the waiter's face is 35-45% of the frame height and lit by the headlight sweep.
- Signature VFX: headlights sweep across the ceiling and his face (moving area light from outside). One per section, different car each time.

## Sections (24 fps)
| # | frames | age | what happens | moves | caption |
|---|---|---|---|---|---|
| 1 | 1-120 | you're 16 | dad at the window, headlights sweep his face, he hurries to the chair and opens a book upside down as the door opens | wait_by_window, look_back, sit_chair, read_book | he said he never waited up. |
| 2 | 121-216 | you're 17 | he fell asleep in the chair by the window, wakes at the headlights, shuts his eyes again and pretends, tiny smile | fall_asleep_sitting, act(smile) | he pretended he was asleep. |
| 3 | 217-324 | you're 22 | you leave with a suitcase; he waves, then stays at the window long after the car is gone | goodbye_at_door, carry_suitcase, wave_goodbye, wait_by_window, hold_back_tears | then you moved out. |
| 4 | 325-396 | you're 30 | headlights; he's already at the window, checks his watch, unlocks the door before you knock | check_watch, unlock_door, laugh_together | he never stopped. |
| 5 | 397-528 | you're 40 | TWIST: his chair is empty, his book on it. YOU stand at the same window, same light, same pose as frame 0 | wait_by_window, look_back, sigh | now it's your window. (gold) |

Label: **NIGHTS HE WAITED UP**: 1 / 365 / 2,190 / 5,110 / then **you: 1**. Sub: YOU'RE 16 ... YOU'RE 40.
No "send this to..." outro (it ended 011 slowly). The loop does the work.

## Rules learned (009, 010, 011)
- Avoid broken moves: carries, sit_on_lap, kneel_hug, tie_shoes, hug release. Untested moves (acting.py, items.py) must pass the scan here.
- Bug check gate on every section: `SCAN pops=0 clips=0 room=0 poses=0`. No -AllowClips/-SkipScan/-MaxPops.
- Faces readable, no noses, no clay, no shine. Copy only the style of the reference reels.
- Watch the final MP4 WITH sound before scheduling.

## Sound + VFX (new for this video, nothing from LOG.md)
- Music: reed organ (harmonium) drone + solo clarinet, 70 bpm, D major, goes to B minor at section 5, back to D on the last
  bar so the loop is seamless. Banned (used before): piano, kick, synth, Rhodes, brushes, upright bass, music box, string pad,
  guitar, bells, harp, pizzicato, vibraphone, cello.
- SFX on exact frames: tires on a wet street + engine passing (each section a different car), clock tick, chair creak, page turn,
  key in the lock, door, suitcase wheels, car door, a long exhale. No whoosh, glitch, alert or shake.
- VFX: headlight sweep (each section), dust in the lamp light (s1), rain on the glass (s3), warm porch light (s4), cold blue window at s5.

## Thumbnail
A separate picture, never in the video: dad's face at the dark window in the headlight sweep, text "HE ALWAYS WAITED".

## Who does what
- Build thread (Opus): room, story files, sound, scan, render, checks. Script `tools/make_video.ps1` + `tools/join_shots.ps1 -Render`.
- Cost target: 3-7% of the week.
