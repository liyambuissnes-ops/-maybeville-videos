# 006 (parked) — What if you felt a tap on your shoulder every time someone thought about you?

**Status:** full plan, waiting for Liyams to say **"go"**. Nothing is built past the location test frames and the 12 s voice test.
**Format:** Story (the 002 format that won: people, dramatic first second, under 40 s). 37 s = 35 s story + 2 s end card that loops into frame 1. 1080×1920, 24 fps, MIX look.
**Voice:** undecided — Liyams picks after comparing `tests/006-test-voice.mp4` vs `tests/006-test-captions.mp4`. If no voice: captions + music only, nothing else in this plan changes.

## The idea and why it should perform
- Everyone feels a small glowing **gold hand** on their shoulder whenever someone thinks of them. Walt (70) feels none. He has not called his son in 11 years.
- **Twist:** across town, his son Sam has felt one tap **every night at 7 PM for 11 years**. It was always Walt thinking of him. Tonight Sam finally calls — and Walt feels his first tap.
- Why it works: one simple visual rule (gold hand = someone thought of you), a number that climbs (0 vs 4,015), an emotional reversal, and a comment-bait end question ("Who tapped you today?"). Hook = "What if you…" + a stake, the pattern that scores best.

## Why it's different (checked against every LOG.md row: 001, 002, 002-vo/calm/final, 003, 005-not-made)
| | 006 | Already used |
|---|---|---|
| Locations | Walt's kitchen (sage walls, teal cabinets, checker floor); rainy **harbor** bus stop (green shelter, railing, water, crane in fog); hardware-store paint aisle; Sam's porch at night (teal clapboard, porch swing, lamp) | 001 main street, coffee shop, sidewalk, bench · 002 street POV, cafe, arcade, rooftop, shop-window mirror · 003 big-city intersection. None repeat. |
| Lead | Walt, 70 — gray hair, glasses, mustache, brown cardigan | 001/002 blue-shirt guy (retired), 003 no lead |
| Cast | Sam (40s, navy jacket, beard), Lily (7, lilac pajamas, buns), bus-stop teen (headphones, green hoodie), woman in red coat, running bride, store kid (red tee, blue cap) | all new |
| Color mood | cold blue-gray rain → cool fluorescent → blue evening + one warm lamp → navy night + yellow porch light → **gold** when the tap lands | 001 warm sunny, 002 warm→night, 003 neon dusk |
| Music | solo cello + music box + soft string pad, **70 bpm, D minor → D major** at the twist | 001/002 piano + kick, 002 felt piano 66 bpm Am, 003 analog synth 92 bpm F#m, (005 kalimba, never made) |
| SFX | tap = felt thump + celesta ping; rain hiss, store hum, wall-clock tick, crickets, old phone trill, air whoosh, low hook boom | 003 glass shimmer, sub drop, digital clicks, horns |

## 1. The hook — exact first second
- **Frames 1–2 (0.00–0.08 s):** thumbnail design A (below) so the default Shorts thumbnail is the designed one.
- **0.08–1.6 s:** extreme close-up of Walt at his kitchen table at 7:01 PM — phone at his ear, wet eyes, shaky smile, a **glowing gold hand pressing his shoulder** with a gold ripple ring. Camera pushes in (1.0 → 1.10, cropped from the section-7 raw frames, hook recipe). White flash on frame 1, gold bloom pulsing.
- **On screen from frame 1:** title, 3 lines, centred on x = 540, y 300–600: "What if you felt **a tap** / every time someone / thought about you?" ("a tap" in gold). A gold "+1" pops off the hand at 0.25 s.
- **Sound on frame 1:** low boom + the tap sound (felt thump + celesta ping) + music-box D-major chord.
- 1.6 s: whoosh cut to the bus stop (the story starts at 0 taps).

## 2. Style
### Sets (all new, test frames rendered — see `tests/006-locations.png`)
1. **Walt's kitchen** — sage plaster, teal cabinets, tiled backsplash, checker floor, fridge with Sam's childhood crayon drawing, wall clock (shows 6:58 → 7:00), table with one plate, one mug, his phone, **an empty chair** (Sam's old seat), pendant lamp.
2. **Harbor bus stop, rain** — green glass shelter, "12 · HARBOR LINE" sign, wet asphalt with puddle ripples, railing, gray water, fog hills, orange crane, street lamp still on.
3. **Hardware store, Aisle 7 · Paint** — orange uprights, paint cans in 9 colours, price strips, fluorescent tubes, red cart, brush end-cap.
4. **Sam's porch, night** — teal clapboard, red door, porch lamp with moths, porch swing, potted plants, Lily's pink bike on the lawn, picket fence, neighbours' lit windows.

### Lead and cast
Walt (lead) · Sam (son) · Lily (granddaughter) · bus stop: teen with headphones, woman in red coat, bride running in the rain · store kid. Built in `kit/006/scene_tap.py`.

### Gold tap hand (the motif)
Blocky glowing yellow-gold hand (pure emission, slightly see-through so it never reads as skin) + expanding gold ring + post bloom. In the final build the bloom uses a Blender object-index mask (the 12 s test uses a colour key).

### Color mood and camera per section
| # | Time | Set | Color mood | Camera |
|---|---|---|---|---|
| 1 | 0–5 | hook ECU → bus stop | gold on blue night → cold blue-gray rain | 50 mm ECU push-in → **drone descent** 6 m → 1.5 m onto the shelter |
| 2 | 5–10 | bus stop | cold blue-gray, teal shadows, gold accents | **low angle across a puddle**, slow dolly left with the running bride, rack focus to Walt |
| 3 | 10–15 | paint aisle | cool fluorescent green-white | **over-the-shoulder long lens** (85 mm) down the aisle; whip-pan when Walt spins |
| 4 | 15–20 | kitchen, evening | blue window + one warm lamp pool | **locked** wide (28 mm), slow 3 % push |
| 5 | 20–25 | kitchen → porch | warm lamp → navy night + yellow porch light | top-down on the clock/photo → **cross-cut**, porch 3/4 low angle |
| 6 | 25–30 | porch | navy + yellow, gold glow on Sam | slow **orbit** 20° around Sam and Lily |
| 7 | 30–35 | kitchen | blue → **gold** as the tap lands | wide → **push-in to the exact hook framing** (loop) |
| End | 35–37 | — | blurred gold ECU | locked, crossfade back to frame 1 |

### Counter / HUD (top-left, x ≥ 60, y 244–430, house style)
- `[MAYBEVILLE]` yellow tag · small caps label · big serif number · one stats line.
- Sections 1–4 and 7: `WALT · TAPS TODAY` **0** (white) · `11 YEARS · NOT ONE`. In section 7 it flips **0 → 1** in gold with a red-edge pulse.
- Bus stop: small gold "+1" pops above the strangers (inside x 120–880), the bride's stack up fast ("+1 +1 +1…").
- Sections 5–6: `SAM · TAPS AT 7 PM` counts **1 → 4,015** (gold, ticks every frame) · `EVERY NIGHT · SINCE 2015`.

### Captions (2–4 word beats, bold upright serif, white, soft shadow + thin dark stroke, no box, centred on x = 540, y ≈ 468; margins checked in code)
| Time | Caption |
|---|---|
| 0–2.9 | Title (see hook) |
| 3.0–4.9 | Everyone feels them. |
| 5.2–7.2 | Some feel hundreds… |
| 7.4–9.8 | Walt feels none. |
| 10.3–12.2 | Every bump… |
| 12.4–14.7 | …he hopes. |
| 15.4–17.4 | His son, Sam. |
| 17.6–19.8 | 11 years. No call. |
| 20.3–22.4 | 7 PM. Like every night. |
| 22.7–24.8 | Across town… |
| 25.3–27.4 | Sam feels one tap. |
| 27.6–29.8 | Every night. From Dad. |
| 30.3–32.4 | Then his phone rang. |
| 33.0–35.0 | His first tap. |
| 35–37 | End card: **Who tapped you today?** (small: "Say their name below.") |

### Loop ending
The end card is a blurred version of the section-7 final push-in frame; at 36.9 s it crossfades into the un-blurred ECU that is also frame 3 of the video, so the replay starts on the same image (gold hand, wet eyes) with the same music-box chord.

### Music and SFX (synthesized fresh, seed 6006, `kit/006/music_tap.py`)
- 0–1.6 D-major music-box chord + cello swell + boom (hook).
- 1.6–15 D minor (Dm–B♭–F–C), low cello line, sparse music box, rain hiss, store hum, a tap ping each time a stranger is tapped.
- 15–22.5 cello alone + wall-clock tick, music thins out; one beat of silence at 7:00.
- 22.5 the first tap lands on Sam → **lift to D major** (D–A–Bm–G), cello melody F♯–A–B–A, crickets.
- 30–35 old phone trill, swell, the tap on Walt hits on the downbeat; end card = music box alone (loops into the hook chord).
- Loudness −15 LUFS. Note: the cello is synthesized (no real recording available here); if it sounds cheap in the test, I swap to a music-box-led arrangement rather than ship a fake-sounding cello.

### Thumbnails (mockups in `tests/006-thumb-A.png`, `tests/006-thumb-B.png`)
- **A (recommended):** Walt ECU, wet eyes, glowing gold hand on his shoulder, red arrow to the hand, "FIRST TAP / IN 11 YEARS" (gold + white, thick outline, y 500–800).
- **B:** split frame — Walt alone with a red **0** | Sam glowing with a gold **4,015**, "HE NEVER KNEW".

## 3. Voiceover (test first — Liyams decides)
Tested: `tests/006-test-voice.mp4` vs `tests/006-test-captions.mp4` (same 12 s: hook → Walt alone → twist line). If the voice wins, the full cast below is used; if not, captions + music only.

### Voice cast (ElevenLabs, built-in browser, Eleven v4)
| Role | Voice | Settings | Where |
|---|---|---|---|
| Narrator | Arthur - Chill Gen Z American Male (approved voice) | v4 default (stability 50, similarity 75) in the test; for the full read also try the approved v2 settings (0.65 / 0.75 / 0 / boost / 0.95) and keep the calmer one | deadpan, second person, ≈2.3 words/s |
| Walt (inner thoughts) | Michael Moody - Grandfatherly warm and deep (library) | v4 default | dry, close, slightly filtered |
| Sam | Romero – Warm, Grounded Storyteller | v4 default | one spoken line, room tone |
| Lily | none (caption only) — no child voice tested | — | — |
| Bus crowd | Mark - Natural Conversations + Gabe (short "oh!", a laugh) | v4, stability 40 | 8–10 dB under, panned L/R |

### Full voiced script (captions switch to these words, word for word, if the voice wins)
| Time | Voice | Line | Caption style |
|---|---|---|---|
| 0.15–3.4 | Narrator | What if you felt a tap every time someone thought about you? | title |
| 3.6–5.0 | Narrator | Everyone feels them. | white |
| 5.2–7.2 | Narrator | Some people feel hundreds. | white |
| 6.3–7.0 | Crowd (overlap) | "oh!" · laugh | — |
| 7.4–8.8 | Narrator | Walt feels none. | white |
| 10.3–11.6 | Narrator | Every bump… | white |
| 12.0–12.8 | Walt (thought) | …Sam? | italic soft yellow |
| 13.0–14.4 | Narrator | …he hopes. | white |
| 15.4–19.6 | Narrator | His son, Sam. Eleven years. No call. | white |
| 19.0–20.2 | Walt (thought) | Not tonight either. | italic soft yellow |
| 20.3–22.4 | Narrator | Seven o'clock. Like every night. | white |
| 22.7–24.6 | Narrator | Across town… | white |
| 25.3–29.6 | Narrator | Sam feels one tap. Every night at seven. For eleven years. | white |
| 29.0–29.8 | Sam | …Dad? | warm orange |
| 30.3–32.2 | Narrator | Then his phone rang. | white |
| 33.0–35.0 | Narrator | His first tap in eleven years. | white |
| 35.2–36.8 | Narrator | Who tapped you today? | end card |

**Mix:** narrator on top; thoughts 2 dB under, dry; Sam 1 dB under with room tone; crowd 8–10 dB under, panned; music ducked 6 dB under speech; 0.15 s pre-roll; −15 LUFS.
**Credits:** the 12 s test used 443 credits (4,631 → 4,188 left). Full script ≈ 600 characters across 4 voices; library voices cost more per character, so budget **≈ 1,500–2,000 credits**. No plan purchase needed.

## 4. Section table (5 s each)
| # | Time | On screen | Caption | Counter | Model | Why |
|---|---|---|---|---|---|---|
| 0 | 0–1.6 | Hook: Walt ECU, gold hand lands, tears, push-in, title | title | — (+1 pop) | **Opus** | hook; cropped from section 7 raw frames |
| 1 | 1.6–5 | Drone descends onto the rainy harbor stop; gold hands tap the teen and the red-coat woman | Everyone feels them. | WALT 0 | **Opus** | new set, crowd, camera move, tap effect |
| 2 | 5–10 | Low angle over a puddle: the bride runs past collecting taps; Walt under his umbrella checks his shoulder — nothing | Some feel hundreds… / Walt feels none. | WALT 0 | **Opus** | crowd, new characters, camera move |
| 3 | 10–15 | Paint aisle: the kid bumps Walt's arm, he spins round hopeful, sees it's just a kid, smile fades | Every bump… / …he hopes. | WALT 0 | **Opus** | two-body contact, whip-pan, new set |
| 4 | 15–20 | Kitchen, locked wide: Walt holds the old photo (him + little boy), reaches for the phone, pulls his hand back; clock 6:58 | His son, Sam. / 11 years. No call. | WALT 0 | **Sonnet** | reuses the approved kitchen + Walt, fixed camera (hand off to Opus if the photo/phone hands fail the bug check twice) |
| 5 | 20–25 | Clock hits 7:00, Walt closes his eyes (thinking of Sam) → cut: porch, a gold hand lands on **Sam's** shoulder | 7 PM. Like every night. / Across town… | WALT 0 → SAM 1 | **Opus** | the twist starts, new set, new characters |
| 6 | 25–30 | Orbit: Sam touches his shoulder, Lily asks "Is that Grandpa?" (caption), Sam looks at the same photo, dials | Sam feels one tap. / Every night. From Dad. | SAM 1 → 4,015 | **Opus** | the twist, two characters, contact (Lily's hand on his arm) |
| 7 | 30–35 | Kitchen: phone lights "SAM" and rings; Walt answers; gold hand lands on **Walt**; push-in to the exact hook framing | Then his phone rang. / His first tap. | WALT 0 → **1** | **Opus** | camera move + contact + the loop frame the hook is cut from |
| E | 35–37 | End card over blurred ECU, crossfade into frame 1 | Who tapped you today? | — | **Sonnet** | overlay only |
| — | all | Overlays (title, HUD, captions, pops, bloom), music + SFX, voice mix (if chosen), encode, contact sheets, thumbnails A/B, LOG.md, commit, Metricool (after "yes") | | | **Sonnet** | per the model split |
| — | high-stakes | Independent bug review of sections 0, 1, 2, 3, 5, 6, 7 and the final cut | | | **Opus** (separate agent) | skill 4b.6 |

Sonnet hands any section back to Opus after the same visual bug twice.

## 5. Location test frames + visual bug gate (done before showing Liyams)
Rendered at 720×1280, 16 samples, MIX look: `tests/006-locations.png` (hook f20, bus stop f169, aisle f289, kitchen f409, porch f649).
Bug gate (skill 4b) — every frame opened and checked; found and fixed before sending:
1. Gold hand rendered peach and read as a skin-coloured hand → switched to a pure-emission, slightly see-through yellow-gold material + bloom.
2. Bus stop: bride and Walt's umbrella cut by the frame edges → re-blocked the crowd and widened the shot.
3. Bus stop: stacked gold hands on the bride formed a yellow bar across her chin → removed the stacked 3D hands (her extra taps become "+1" pops in the overlay).
4. Puddle ripple rings were big opaque white circles → smaller and fainter.
5. Hook: title sat over Walt's eyes → re-aimed the camera so his face sits lower; title now only touches his hair.
6. Kitchen: the pendant lamp glowed right under the caption band → lamp raised to the ceiling.
7. Gold bloom also lit Walt's skin and cardigan → yellow-only colour key (final build: object-index mask).
8. Independent reviewer (separate agent, never saw the build) then flagged: Walt sitting on air with feet hanging, the photo reading as a blank card, the aisle bump not reading (Walt facing away, kid's arm clipping), Walt not separated from the crowd, the red-coat woman touching her own shoulder, a floating bouquet, a glass-panel-looking puddle, a ghost copy of the gold hand, the title over Walt's hair, tiny HUD stats text. All fixed and re-rendered: lower chair + table and sloped thighs (feet on the floor), bigger framed photo, kid now leans into Walt's arm while Walt faces the camera, Walt moved clear of the group, halo/bouquet/puddle removed, title moved up (y 250), HUD stats 30 px.
Still open (fix during the build, named honestly): Walt's umbrella edge touches the right frame edge in the bus-stop wide; Sam's phone arm is a bit stiff; the gold hands read small in the wide bus-stop shot (the "+1" pops and bloom carry it); the 12 s test uses a colour key for the bloom (final build: object-index mask).

## Render plan and time
- Scenes in `kit/006/scene_tap.py` (one `apply_frame(t)` branch per section), section by section: 3 test frames → overlay → strip → bug gate → full render → preview MP4 + contact sheet → Liyams OK.
- Full sections at 540×960, 10 samples + albedo/normal denoise (≈12 s/frame on 2 CPUs) → ≈25 min per 5 s section, **≈2.5–3 h of rendering** for ~800 frames (the hook reuses section 7 frames). Upscaled to 1080×1920 at encode. Thumbnails and the hook ECU rendered at 720×1280 / 16 samples.
- Encode: `libx264 -preset medium -crf 22 -maxrate 8M -bufsize 16M -pix_fmt yuv420p, aac 192k`.

## Files
- `kit/006/scene_tap.py` (sets, cast, tap hands, cameras), `kit/006/common.py`, `kit/006/music_tap.py` (score + SFX), `kit/006/test12.py` (12 s test builder)
- `tests/006-locations.png`, `tests/006-test-voice.mp4`, `tests/006-test-captions.mp4`, `tests/006-thumb-A.png`, `tests/006-thumb-B.png`

## Waiting on Liyams
1. **Voice or captions only?** (watch the two tests)
2. **Thumbnail A or B?**
3. **"go"** to build. Nothing gets posted or scheduled without a separate "yes".
