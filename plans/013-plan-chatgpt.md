# 013 • What Mom Did Before Your First Day at School

**22 seconds · 5 sections · 31 spoken words.** Mom gets her son’s backpack and lunch ready before his first day at school. The cut to the stairs reveals he saw everything. Years later, he still has the photo she packed.

## The first second

- **Frame 0 (0.00 s).** Mom’s face fills about 40% of the frame on the left. On the right, her hand is already lowering a snapshot of herself and her little boy into his open yellow lunchbox. Put the photo in front of a plain lid so both faces in it read. The sandwich and apple make the box unmistakable.
- **Voice starts at frame 2 (0.08 s).** “Mom packed herself in my lunchbox.” Show the whole caption from frame 0. The grown son tells the story from the first word.
- **Hook check.** Play the first second muted at phone size. A fresh viewer should recognize the lunchbox, the photo and Mom’s hand moving the photo inside. Reframe before approving the shot if any of those read slowly.

## Section plan

24 fps, inclusive frame numbers. 528 frames total. Keep captions centered in the safe area. Read the captions word for word, calmly, like 004.

| Frames | What happens | Moves | Room | Camera | Spoken line | Caption |
|---|---|---|---|---|---|---|
| **0–83** | Mom lowers the photo into the open lunchbox. Start in the middle of her movement. | `hold_item`; photo placement | `kitchen_day / day`, predawn light | Tight three-quarter close-up, Mom at 40% frame height, lunchbox and photo beside her face. | Mom packed herself in my lunchbox. | Mom packed herself in my lunchbox. |
| **84–215** | Mom puts a pencil case in his little blue backpack. Then show her separating the two halves of his sandwich and fitting them in the box. | `hold_item`, `reach_grab`; packing inserts | `kitchen_day / day`, predawn light | Medium shot for the bag, then a quick hand insert for the sandwich. | She packed my bag and cut my sandwich. | She packed my bag and cut my sandwich. |
| **216–367** | Mom finishes writing **“I can’t wait to hear about your day.”** She slides the note in beside the photo. The lunchbox closes on the last beat. | `write_note`, `hold_item`; note placement and lunchbox close | `kitchen_day / day`, predawn light | Close on the pen for the last stroke, then hold the finished note long enough to read it. Keep the photo edge visible. | Then she left me a note. | Then she left me a note. |
| **368–443** | **Reveal at 15.33 s (70%).** Her son is already sitting barefoot in pajamas on the upstairs landing. He’s been watching through the railing the whole time. A small smile lands when the lunchbox closes. | `idle`, `act` (smile); preset seated pose | `stairs / day`, matched predawn light | Hard cut at the lunchbox close. Floor-height camera on the landing, boy’s face about 40%. Frame between two rails and keep one edge of the lit kitchen low behind him. | She thought I was asleep. | She thought I was asleep. |
| **444–527** | **Years later.** The grown son lifts the same photo, now with a worn corner. Keep his face visible under the last line. | `hold_item`, `look_at` | `kitchen_day / day`, morning light | Match the first shot. Adult son on the left, photo on the right at the same angle. Keep his eyes up for the last line. | I still have that picture, Mom. | I still have that picture, Mom. |

**Loop.** Match the size and position of the photo in frames 527 and 0. The worn corner flashes back to a clean one on the cut. Finish the last line by about frame 511 and clear its caption before the cut.

**Why send it?** It’s a way to tell Mom you remember the little things she did when she thought nobody was looking.

**Label/counter.** None. Let the matching photo and adult cast show the time jump.

**Look.** Flat matte toy-like 3D, crisp edges, no shine, no noses, no clay. A new kitchen prep table by warm lamplight and a blue window. The reveal uses the stairs kit from 009 at a new floor-height angle through the rails. Give the boy and grown son the same dark curls and one eyebrow shape. Keep the stairs invisible before the reveal.

**Mood.** Quiet and tender, with the small nerves of a first school morning.

**Separate thumbnail.** Close portrait of Mom holding the photo over the yellow lunchbox, with **SHE PACKED THIS** above. Keep the stairs reveal out of the thumbnail. Thumbnail stays outside the video.

## Room and move check

“Tested” means there’s a passing audit row or a documented test for the listed setup. The exact story blocking still needs its own check.

| Room, move or contact | Status | Evidence or check |
|---|---|---|
| `kitchen_day / day`, `hold_item`, `reach_grab`, `look_at` | **Tested** | Dec 12 audit. Use the day geometry and change the light. Block Mom standing clear of the table apron. |
| `stairs / day`, `idle`, `act` | **Tested** | Dec 12 `stairs_solo` audit. Use the same day geometry and change the light. |
| `write_note` in `kitchen_day / day` | **Tested with a known issue** | `test_write_draw` and handling handoff. The pen missed at the far edge. Stage the visible last stroke close to Mom and check tip contact. If it still misses, use the tested `hold_item` grip, hide the tip behind her fingers and cut to the finished note. |
| Photo and note placement, packing inserts, lunchbox close, seated pose by the railing | **Untested** | Scan and inspect these first. Use short grip shots and matched cuts between prop states if continuous contact drifts. Pose the boy already seated on the landing and leave clear space from the rails. |

## Build risks

1. **The hook reads like an ordinary lunch.** Make the photo large enough to read and keep Mom’s face clear. Test frame 0 at phone size before locking the camera.
2. **The kitchen feels too dark.** Let the window read predawn while the lamp lights Mom’s eyes, hands and props. Give the boy a soft spill from below. His expression needs to read between the rails.
3. **The grown-up cut feels like a second ending.** Keep it to one shot. The same photo, same side of frame and matching face cues should make the time jump clear.
4. **Grip, pen or rail contact slips.** Run the bug check at `-Step 1` on every section with zero pops, clips, room hits and pose errors. Inspect a still of each contact and the boy by the rails before full render.

[Audit](AUDIT.md), [kit index](../kit/library/INDEX.md), [handling handoff](HANDOFF-handling.md), [bug-guard handoff](HANDOFF-bug-guard.md), [012 hook plan](012-plan-chatgpt.md).
