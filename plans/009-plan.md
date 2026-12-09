# 009 — "What if you knew it was the LAST time?"

## Agreed with the user (Dec 9, 3f round)
- **Idea:** "The LAST time" (Liyams asked for something stronger than the first 3 ideas: insane hook, aim 5K+ views).
- **Voice:** captions only (no voice).
- **Mood + music:** Claude's choice ("i trust u") → warm, brighter than 008, music box + harp (below).
- **Hook + ending:** mid-action hook, ending with a send prompt.
- **Change from 008:** nothing specific, just make it different (new room, lead, music, warmer mood).
- Honest note: no idea guarantees 5K. This one stacks the things that worked: a universal premise (003), one person to follow with a feeling (002, 62% stayed), plus a role-reversal twist.

## Idea (why it should perform)
A glowing tag appears the LAST time something happens between a dad and his daughter, and only the viewer sees it.
Everyone has a "last time" they never noticed (the last carry to bed, the last piggyback). Same stairs, one fixed shot,
the girl grows up in jumps. Twist: the old dad can't climb anymore, she walks him up, and the tag finally says **FIRST TIME**.
The ending sends the viewer to their own parent ("send this to the one who carried you").

**Why it's different:** stairs + upstairs landing (library room 7) = **NEW** (never used; 001-008 used street, cafe,
arcade, rooftop, intersection, bedroom, bus, classroom, supermarket, bus stop, hardware store, Walt's kitchen, porch, car).
Not reused: 0 of 1 places. Lead = dad + daughter at 5 ages (**NEW**: no dad/daughter lead before; 008's June was a child in a car).
Time = night → day → golden → night → morning → dusk (008 was one dark night). Music = music box + harp (**NEW**, not in LOG).

## Style
- **Set:** `rooms_home.build_stairs(variant)`, the library camera (fixed). Light changes per section: `night_lamp`
  (exposure lifted ~+0.4 for phones), `day_warm`, `golden`, `dawn`. Hard cut between ages with a 6-frame light dissolve.
- **Camera:** fixed library shot; slow 3% push in S1 (hook) and S6 (twist) only.
- **Cast (kit `people.py`):** Dad: `man` (34) → `man` gray at the temples (52) → `grandpa` (70), **no beard** (fixes the
  beard-hides-mouth limit), same green cardigan + glasses in every age. Daughter: `kid` age 4 (pyjamas) → `kid` 6 → `kid` 9 →
  `teen` 15 → `woman` 22 / 40, same yellow colour thread in her clothes every age so you know it's her.
- **The tag (graphic device):** small soft-gold pill with serif caps ("LAST TIME", "LAST piggyback"…), floating above the
  two of them, drawn in Pillow at the 2D point Blender exports per frame (no extra render pass). It fades in, holds,
  then breaks into a few gold dust specks (the one small VFX per beat).
- **Label (top-left, small):** `MAYBEVILLE` + `the last time · she's 4` (age updates per section).
- **Music:** music box + harp + soft string pad, **66 bpm, E-flat major**, new seed. Strings swell on the twist, music box
  alone on the hook. Not in LOG (used: piano+kick, felt piano, analog synth, lo-fi Rhodes, guitar+vibes).
- **SFX:** stair creaks, soft socked steps, glass-bell ping on every tag, fabric rustle, far clock tick at night. -15 LUFS.
- **Colour mood:** warm lamp against a cool window (3m family), brighter overall than 008.

## Section table (35 s, 7 × 5 s, 24 fps; section N = frames (N−1)×120+1 … N×120)
| # | Time | On screen | Caption (stressed word) | Tag | Model | Why |
|---|---|---|---|---|---|---|
| 0 | — | Cast build + 2 s clip of dad carrying the 4-yr-old on the stairs (48 frames) + feet-on-steps check | — | — | **Opus** | new characters (5 ages), new carry pose, stair stepping |
| 1 | 0-5 | **Hook.** Night lamp. Dad carries his sleeping 4-yr-old up the stairs, her arm loose over his shoulder; slow push. Tag fades in above them on frame 1. | He didn't know it was the **LAST** time. | LAST TIME | **Opus** | hook + two-body carry |
| 2 | 5-10 | Day. She's 6 on his shoulders coming down the stairs, arms up, both laughing. | Nobody tells you **which** one is the last. | LAST shoulder ride | **Opus** | contact (piggyback) |
| 3 | 10-15 | Golden. She's 9, holding his hand going up… she lets go halfway and runs ahead. He looks at his empty hand. | One day she just… **let go.** | LAST hand-hold | **Opus** | contact + hand release |
| 4 | 15-20 | Night. She's 15, runs up past him with a phone; he waits at the bottom, arms half open, lowers them. | He still waited at the **bottom.** | LAST goodnight hug | **Opus** | (was Sonnet; Liyams Dec 9: all Opus for quality) |
| 5 | 20-25 | Morning. She's 22, carries the last box down (`carry_box`); he sits on the third step and watches the door. | Then **she** was the one leaving. | LAST morning here | **Opus** | (was Sonnet; all Opus) |
| 6 | 25-30 | **Twist.** Dusk. Dad is 70, hand on the rail, stuck on the first step. She (40) comes in, puts his arm over her shoulder and walks him up, step by step; slow push. The tag turns warm gold: | Then one night… **YOU** walked him up. | **FIRST TIME** | **Opus** | twist + two-body contact |
| 7 | 30-35 | Hold on them at the top under the lamp, she switches it off; end card fades in. Last frame = lamp-lit stairs, loops to frame 1. | Send this to the one who **carried** you. | — | **Opus** | (was Sonnet; all Opus) |
| — | — | Overlays (captions, tags, label, end card), music + SFX, encode, contact sheets, thumbnails, LOG, commits | — | — | Sonnet | per 3b |

Captions: y ≈ 1255, centred x = 540, ≤ 760 px, serif italic, stressed word in accent gold. One line at a time.

## Number table (ages, every frame must match)
| Section | Frames | Label age | Daughter | Dad |
|---|---|---|---|---|
| 1 | 1-120 | she's 4 | kid, 4 | 34 |
| 2 | 121-240 | she's 6 | kid, 6 | 36 |
| 3 | 241-360 | she's 9 | kid, 9 | 39 |
| 4 | 361-480 | she's 15 | teen, 15 | 45 |
| 5 | 481-600 | she's 22 | woman, 22 | 52 (gray temples) |
| 6-7 | 601-840 | she's 40 | woman, 40 | 70 (grandpa) |
Ages only go up; thumbnail pill matches ("SHE WAS 4").

## Thumbnails (designed posters, rendered in Blender + Pillow, 1080×1920 + 1280×720)
- **A (setup):** dad front-facing on the stairs holding the sleeping 4-yr-old, warm lamp, dark gradient. Headline
  "THE **LAST** TIME" (LAST in yellow), red pill "SHE WAS 4", the gold tag floating over them.
- **B (twist):** old dad and grown daughter arm-in-arm on the bottom step. Headline "NOW IT'S **HER** TURN", pill "FIRST TIME".

## Post (for later, needs Liyams' yes)
- Title: "What if you knew it was the LAST time? #Shorts" · first comment: "Who carried you up the stairs? One name."

## Render-time gate (measured Dec 9, RX 5500 XT, Cycles HIP, 12 samples + OIDN, 540×960)
| Frame | Build | Render |
|---|---|---|
| stairs `night` | 3.4 s | **5.8 s** |
| stairs `day` | 3.3 s | **4.6 s** |
| stairs `golden` | 2.9 s | **4.7 s** |
Room only (this room has no `PEOPLE` hook). With two characters expect ~5-7 s (mom's last bite: 4.4 s with 2 people).
Budget 17 s → passes. 840 frames ≈ **70-100 min** of GPU time total. Re-measured on the section 0 clip; if a frame
goes over 10 s, stop and find why. No volumes, one pass, ≤ 12 samples.

## Usage estimate (rough; Claude can't see the real allowance, check Settings → usage)
- **Opus for everything:** about **15-25%** of the weekly usage. Biggest cost: Opus building the 5-age cast and the
  carry / piggyback / walk-him-up contact shots (expect 1-2 fix rounds each) plus looking at every section's frames.
- **Split as in the table (Opus 0-3, 6; Sonnet 4, 5, 7, overlays, music):** about **10-15%**.
- Renders cost time, not usage.

## Risks (said up front)
- Feet on the stair treads while climbing is the hardest part (old `climb` move had 2 glitches). Section 0 tests it first.
- Dad 34 → 70 must read as the same man: same cardigan, glasses, hair colour going gray.
- Library night is dark on a phone: exposure lift + warmer lamp for S1/S4.

## Order after "go"
1. Opus: section 0 (cast + 2 s carry clip), bug gate, preview MP4 to Liyams.
2. Opus: sections 1, 2, 3, 6 (each: full 120-frame render → overlay → preview MP4 + contact sheet → bug gate).
3. Sonnet: sections 4, 5, 7, music + SFX, overlays, final encode, Shorts check, thumbnails, LOG.md.
