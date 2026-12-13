# 013: What your mom did after she turned off the light

DRAFT v2 by Claude, Dec 12, built from Liyams' idea. Not locked until Liyams says yes. Once locked, nothing changes.

**Liyams' idea:** mom puts him to bed, makes his lunchbox, packs his backpack and writes him a note. BOOM: at the end, the kid was watching the whole time.

## Why it hooks (012 had no hook)
- Frame 0 is already moving: a dark bedroom, mom's hand clicking off the lamp. The top title asks the question.
- Rewatch bait: the kid is hidden in the doorway, half dark, in beats 2–4. Nobody spots him the first time. The twist makes people scroll back, and the loop sends them straight back in.
- Style from the tinyplanetlab reel (night kitchen, one warm lamp, a big top title with one yellow word, small bottom captions). Our beats are our own.

## Basics
- 22 seconds, 528 frames at 24 fps, 540x960, **12 samples**, rendered one section at a time, with the bug scan on every section.
- Lead: a BOY, about 5, in pajamas. Mom: hair in a bun, cardigan. No noses, no clay look.
- Sets: `kid_bedroom` (night, blue window), `kitchen` (night, one warm pendant lamp over the table), `hallway` doorway.
- Top title for the first 3 s: "What your mom did after she turned off the **light**", with "light" in yellow.
- **NO voiceover** (Liyams, Dec 12). The lines in the VO column are on-screen captions only (small, at the bottom, like the reference).
- Sound (made by Claude): soft music plus close-up sound effects. Each one lands exactly on its frame:
  - Kiss smooch on the forehead (beat 1)
  - Lamp click off (beat 1, and the matching click at the loop)
  - Knife and crinkle sounds while making the lunch, plus a sticker pat (beat 2)
  - Backpack ZIP (beat 3)
  - Pen scratch (beat 4)
  - Floorboard creak and soft footsteps for the boy (beats 5–6)
- The section scripts must log the frame number of each of these moments so the sound lines up.

## Beats

| # | Frames | Sec | What you see | VO / caption |
|---|---|---|---|---|
| 1 HOOK | 0–71 | 0–3 | Kid's bedroom. Mom tucks the blanket (tuck_blanket), kisses his forehead (kiss_forehead) and clicks off the lamp. Blue dark. He looks asleep (lie_asleep). | "The night before my first day of school…" |
| 2 LUNCH | 72–167 | 3–7 | Kitchen under the warm lamp. Mom makes the lunchbox: sandwich, cuts the crusts off, apple slices, a star sticker on the lid. **Hidden: a small dark shape in the doorway behind her.** | "She made my lunch. Crusts off." |
| 3 BACKPACK | 168–263 | 7–11 | Mom packs the red backpack: crayons, a folded little jacket. She writes his name on the tag. **The shape in the doorway again, a little closer.** | "Packed my bag. Wrote my name on everything." |
| 4 NOTE | 264–383 | 11–16 | Mom at the table writes a note (write_note). Close-up card: "You're braver than you think. Love, Mom ♥". She tucks it into the lunchbox and wipes her eye. | "And she wrote me a note… because I couldn't read yet." |
| 5 TWIST (about 72%) | 384–455 | 16–19 | Reverse shot from behind mom, toward the hallway: the boy in pajamas, peeking around the doorframe (peek), holding his teddy. He was watching the whole time. | "She never knew…" |
| 6 LOOP | 456–527 | 19–22 | The boy tiptoes back and jumps into bed, eyes shut tight, smiling. Mom's hand reaches for the lamp, matching frame 0. | "…I was watching the whole time." |

## Moves (AUDIT status)
- OK: tuck_blanket, kiss_forehead, lie_asleep, peek, walk.
- **write_note** (items.py) is untested. Test it first in the beat 4 test frame and scan it. If it fails, mom writes with the arm hidden behind the lunchbox.
- Not used (broken): carries, sit_on_lap, kneel_hug, tie_shoes.

## New small pieces
- Lunchbox with sandwich, apple slices and star sticker.
- Red backpack (`props3.backpack`) with a name tag.
- Note close-up card.
- Teddy.
- Lamp click (lamp on, then off).
- Hidden boy silhouette in the doorway for beats 2–3.

## Thumbnail
- The boy peeking around the doorframe in the dark, warm kitchen light on his face. Text: **"HE SAW EVERYTHING"**.

## Order of work
1. Write `kit/stories/013/` and one still test frame per beat. Liyams approves, then LOCKED.
2. `make_video.ps1` per section, one at a time, 12 samples.
3. Claude makes the VO and sound, then `join_shots.ps1 -Render`.
4. Watch with sound, then schedule.
