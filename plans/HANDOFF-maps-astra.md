# HANDOFF for Astra: finish the 5 silk-camera city maps (Dec 12, 2026)
Give Astra this whole file. It replaces `plans/PROMPTS-maps-astra.md`.
This job is the one exception to "HANDS OFF kit/maps" in `plans/ASTRA-BACKLOG.md`: Liyams gave the maps to Astra.

## Where the maps are today
| # | Map | Module | State | Your job |
|---|---|---|---|---|
| 1 | Golden Hour Beach | `map_beach.py` | Done, approved by Liyams | Don't touch. It is the quality example |
| 2 | Seaside Boulevard | `map_boulevard.py` | Built, stills in `kit/maps/out_boulevard_stills/`, never approved | **REMODEL** (see below) |
| 3 | Lake Town | `map_lake.py` | Draft built, stills never checked | Finish it |
| 4 | Bridge City | `map_bridge.py` | Not started | Build it |
| 5 | Street Canyon | `map_canyon.py` | Not started | Build it |

Order: map 3, then 2 (remodel), then 4, then 5. One map at a time.

## FIRST: copy the map work (it is NOT in git)
All newest map code is uncommitted, only in the main folder `C:\Users\sisso\maybeville-videos\kit\maps\`:
`map_beach.py`, `map_common.py`, `map_props.py`, `render_map.py` (modified) and `map_boulevard.py`, `map_lake.py` (new).
`map_props.py` has the new detailed cars (6 types), buses, people, towers with storefronts, clouds. Start your worktree
(`codex/maps`, from `bug-guard`), copy the WHOLE `kit/maps/` folder over it, commit that copy first ("maps: import WIP"), then build.
Never edit the main folder's `kit/maps/`.

## Why map 2 gets remodelled (Claude's pick)
Map 2 repeats map 1: sea + sand on one side, glass towers, red double-decker, palms. In a series it reads as "the beach again".
Remodel it into a **canal / harbour town boulevard**: keep the long straight road + tram down the middle and the slow push,
but swap the beach for a canal with moored boats, small bridges and a quay with café terraces; swap the glass towers for
4-7 storey brick and painted townhouses (gables, balconies, shutters, flower boxes); keep a landmark at the far end (our own:
e.g. a clock-tower market hall), hills behind. Warmer colours than map 1. No sand, no palms, no glass towers.

## Rules (from AGENTS.md, plus what Liyams asked for)
- Read `AGENTS.md`, `plans/BOARD.md`, `plans/HANDOFF-maps.md` (reel layouts), then `map_beach.py` (the example).
- Goal per map: one 8 s aerial "silk camera" clip, 1080x1920, one slow smooth push, a detailed city/town.
- Inspired by the Zenith What If reels (density, detail, camera feel). **Never copied**: our own buildings, landmarks, colours,
  no logos or text from them. Liyams: "I don't want to match it exactly ... make things of our own".
- Quality is the point (Liyams: quality is what gets views). Dense: window grids, shopfronts + awnings, balconies, rooftop
  detail, lamps, benches, signs, lots of cars / buses / people, trees, varied shapes and heights.
- Never: plain boxes, bare grey ground, a visible world edge, clay or shine. Flat matte, crisp, bright clear light, big soft clouds.
- No overlaps: check every vehicle against every other vehicle and building every 4th frame (0 overlaps). Buildings never on
  roads, people never inside props.

## Steps for each map
1. Test stills at frames 1, 96, 192:
   `"C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -P kit/maps/render_map.py -- <module> OUT --test --still F`
2. Look at them yourself, fix, repeat until they're great. Then send Liyams the 3 stills and WAIT for OK.
3. Test clip: `render_map.py -- <module> OUT --test`, then `encode_mp4.py -- OUT/frames OUT.mp4`. Send it, wait for OK.
4. Commit on `codex/maps`, write `plans/handoffs/<date>-map-<n>.md`, tick the map in the table above and on `plans/BOARD.md`.

## Hard rules
- One render at a time. Check for a running `blender.exe` first; never stop someone else's. Motion fixes may be running on
  this PC today (Claude sessions): if Blenders are running, wait.
- No push, post, upload, schedule, download or purchase. No Obsidian.
- Don't touch `kit/library/` (motion code), `kit/009`, `kit/stories/`, or any video.
