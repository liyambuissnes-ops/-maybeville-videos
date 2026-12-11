# 010: "What if AI disappeared from Earth?" (city, fixed camera like 003, 35 s, captions + music, no voice)

## Agreed with the user (Dec 10)
- Like 003 (cars video): ONE locked camera on a city, time jumps, the story is what happens to the city, not one person.
- Safe moves until the bug guard exists: crowds walk in separate lanes, nobody touches anyone, no stairs.

## The shot
One locked camera, a bit high, on a downtown corner: a crosswalk, a cafe, a bus stop, a big billboard screen, apartment
windows above. Round people, the warm Maybeville look. Top-left label: `DAYS WITHOUT AI` + count.

## Sections (5 s each, same camera, joined with join_shots.ps1)
| # | Day | What happens | Caption | Who |
|---|---|---|---|---|
| 1 | 0, 8 AM | Busy normal morning: robo-taxis, delivery drones, an ad on the billboard, everyone on phones. Then everything FREEZES: cars stop mid-crosswalk, drones drift down, billboard turns to an error screen. | one morning, every AI on Earth *stopped*. | Opus (set, camera, the freeze) |
| 2 | 1 | Stalled cars everywhere. People stand around holding dead phones. A cop in the middle of the road directs traffic by hand. | no maps. no answers. no *help*. | Sonnet |
| 3 | 3 | Chalk signs in shop windows ("CASH ONLY", "ASK US FOR DIRECTIONS"), a paper map, a line at an old payphone. | so people asked each *other*. | Sonnet |
| 4 | 7 | The city runs like 2005: normal yellow taxis WITH drivers are back, people hail them with a raised arm, cars driven by people, a newspaper stand, someone reading a paper map, cash at the cafe, a street musician. The dead robo-taxis are gone. | the city got *louder*. | Sonnet |

**Rule (Liyams, Dec 10):** AI vanishing does NOT stop the world. Only AI things stop (robo-taxis, drones, AI screens,
assistants). From day 3 on, everything runs the way it did around 2005: normal taxis and cars with human drivers,
paper maps, cash, newspapers, payphones, people asking each other. Traffic keeps flowing (normal cars) in sections 3-7;
only section 1 (the freeze) and section 2 (day 1 chaos) have stalled self-driving cars.
| 5 | 14, golden | Cafe tables spill into the empty road, strangers sharing tables, kids drawing chalk on the asphalt. | strangers became *neighbours*. | Sonnet |
| 6 | 30, night | Billboard dark. Every apartment window lit: families at dinner tables, no screens. | and every night, everyone came *home*. | Opus (windows) |
| 7 | 31, morning | Opens ON the moment AI comes back: screens flicker on one by one, a drone lifts off, the billboard lights up "AI IS BACK. RECONNECT?  [YES] [NO]". The whole street stops (taxis, walkers) and looks up. Freeze on the choice. | would you go *back*? | Opus (twist) |

End card: "would you go back? comment YES or NO." (comments drive the Short; first comment via Metricool: "YES or NO? 👇")

## FINAL VISION (Liyams approved all 4 upgrades, Dec 10) - overrides the table above where they differ
Arc: loss -> chaos -> old ways -> people find each other -> the choice.
1. **Silence hook:** frame 1 = the loudest, busiest morning (horns, notification pings, screens everywhere). At ~2 s
   everything dies at once and the sound cuts to dead silence.
2. **Colour story:** day 0 = cold blue screen light everywhere. Each section warmer (golden, lamps, lit windows).
   Section 7: blue creeps back screen by screen over the warm city.
3. **Sound story:** pings + engines -> silence -> human sounds growing (voices, street musician, bikes, laughter).
   The very last sound = ONE notification ping coming back.
4. **Thread character:** a little girl in a yellow raincoat (with her dad nearby, NOT touching) in the same spot by
   the bus stop in every section: day 0 glued to a tablet; day 3 helps read a paper map; day 14 draws chalk on the empty
   road; day 31 everyone looks up at the RECONNECT billboard except her: she looks at her dad.
Captions: 1 "at 8:02 AM, every AI on Earth went *dark*." / 2 "nobody knew how to get *anywhere*." / 3 "so we did it the
*old* way." / 4 "the city sounded *different*." / 5 "people started looking *up*." / 6 "and at night, everyone was
*home*." / 7 "AI came back... would you go *back*?"  End card: "comment YES or NO." Loop: the last frame freezes on the
billboard; frame 1 shows the same billboard.

## Why it's different
- Downtown corner at eye level-ish, daytime + golden + night: NEW angle and light (003 was a high canyon of towers at
  dusk with no people story). Billboard, payphone, robo-taxis, drones, cafe street tables: NEW props.
- Music: fingerpicked acoustic guitar + soft brushes, 76 bpm, A minor -> C major from section 4 (guitar unused).
  City sound: traffic hum that goes SILENT at the freeze, then birds, bikes, voices, music grows each section.

## Who does what
- **Opus (this chat):** the city set + camera (built from 003's city pieces, in the Round look), section 1 (the freeze),
  6 (lit windows) and 7 (the twist), the sound, the bug checks.
- **Sonnet (optional cheaper chat):** sections 2-5 (same set, swap props, extras and light), LOG.md, thumbnail,
  Metricool post draft (posted only after your yes). Without Sonnet, Opus does it all.
- **The script (0% usage, your PC):** glitch scan -> render each section -> join -> captions + label + sound ->
  1080x1920 MP4 -> contact sheet. `tools\join_shots.ps1 -Video 010 -Render`.

## Cost + time
- Usage: about 6-9% of a week (the new city set is the big part), about 5-7% if Sonnet does 2-5. Renders cost 0%.
- Render: a city with crowds is heavier, about 6-8 s per frame = about 1.5-2 h for 840 frames (frame 1 measured first;
  over 20 s per frame = stop and simplify).
