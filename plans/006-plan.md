# 006 — What if you felt a tap on your shoulder every time someone thought about you?

Status: plan, waiting for "go" to build. Under 40 s (35 s), 1080x1920, 24 fps, MIX look.

## Why it's different (checked against every LOG.md row)
- Locations: Walt's kitchen, rainy bus stop, hardware store aisle, son's front porch at night. None used in 001-003 (005 was never made).
- Lead: Walt, 70, brown cardigan, gray hair, blocky gray mustache, glasses. New (no blue-shirt guy, no kid lead).
- Supporting: Sam (his son, 40s, navy jacket), Lily (granddaughter, 7, yellow raincoat), bus-stop crowd (teen with headphones, woman in red coat, bride in white), store kid.
- Color mood: cold blue-gray morning → warm amber evening once the taps start. New (001 warm sunny, 002 warm→night, 003 neon dusk).
- Music: solo cello + music box, 70 bpm, D minor → D major at the twist; soft chime on every tap. New (piano, felt piano, analog synth so far).
- Tap effect: a small glowing gold blocky hand that presses the shoulder, plus a gold ripple. Counter "TAPS TODAY" at top.

## Sections (5 s each)
| # | Time | On screen | Caption / narrator | Counter | Model |
|---|---|---|---|---|---|
| 1 | 0-5 | Hook. Walt alone at the kitchen table, one plate, one mug, blue morning light. Slow push-in. Title over him. | "Everyone feels a tap when someone thinks of them." | TAPS TODAY: 0 | Opus (hook, new set, new character) |
| 2 | 5-10 | Rainy bus stop. Gold hands tap the teen (again and again), the woman in red, a bride running past gets dozens. Walt waits. Nothing. | "Some people feel hundreds." / "Walt feels none." | 0 | Opus (crowd, tap effect) |
| 3 | 10-15 | Hardware store aisle. Walt stacks paint cans. A kid bumps his shoulder, he spins around hopeful. It was just the kid. | "Every bump, he hopes." | 0 | Opus (two-body contact) |
| 4 | 15-20 | Kitchen, evening. Walt holds an old framed photo: him and a little boy. Phone on the table. He reaches for it… pulls his hand back. | "He hasn't called his son in 11 years." | 0 | Sonnet (same kitchen set, simple pose) |
| 5 | 20-25 | Clock hits 7:00. TAP. Walt freezes. Another. Then many, the counter races. He touches his shoulder, eyes wet, smiling. | "Then, at 7 PM…" | 1 → 2 → 3 → 47 | Opus (face, tap effect, the twist) |
| 6 | 25-30 | Son's porch at night, across town. Sam holds the same photo. Lily sits next to him and taps HIS shoulder with a gold hand. Sam picks up his phone. | "Across town, someone had been thinking of him every night." | 47 | Opus (new set, two characters, contact) |
| 7 | 30-35 | Back to the kitchen. The phone on the table rings. Walt picks it up. Cut to end card; the last frame matches frame 1 for the loop. | "Who tapped you today?" | 47 | Sonnet (re-use kitchen) |

## Narrator script (one voice, calm, captions match word for word)
1. "Everyone feels a tap when someone thinks of them."
2. "Some people feel hundreds. Walt feels none."
3. "Every bump, he hopes."
4. "He hasn't called his son in eleven years."
5. "Then, at seven…"
6. "Across town, someone had been thinking of him every night."
7. "Who tapped you today?"

## Thumbnail (2 options to render)
- A: Walt close-up, wet eyes, glowing gold hand on his shoulder, text "47 TAPS".
- B: Walt alone at the table, counter "0 TAPS" in red.

## Render plan
450x800, 5 samples, adaptive, about 11 s/frame: 840 frames ≈ 2.5 h. Each section passes the visual bug gate (skill 4b) before the user sees it.
