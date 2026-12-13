> REPLACED by plans/HANDOFF-maps-astra.md (Dec 12). Use that file, not this one.

# Prompts for Astra: maps 2-5 (Dec 11, 2026)
Give Astra ONE prompt at a time. Map 1 (beach) is done and locked. Paste the SHARED block first, then the map's block.

---
## SHARED (paste before every map prompt)
Project: C:\Users\sisso\maybeville-videos (Maybeville YouTube Shorts, Blender 5.2 + Python, renders on this PC).
Read AGENTS.md and plans/BOARD.md first and follow them. Then read plans/HANDOFF-maps.md and the map kit in kit/maps/:
map_beach.py (map 1, the finished example: copy its quality and approach), map_props.py, map_common.py, render_map.py, encode_mp4.py.
Note: drafts map_boulevard.py and map_lake.py exist UNCOMMITTED in the main folder (not on the branch); copy them into your worktree if your map has one.

Goal: one 8-second aerial "silk camera" clip, 1080x1920, a single slow smooth camera push, of a detailed city/town.
Inspired by Zenith What If reels (density, detail, camera feel), never copied: our own buildings, landmarks, colours; no logos or text from them.

Quality bar (Liyams checks closely):
- Dense and detailed: window grids, shopfronts with awnings, balconies, rooftop detail (AC units, water tanks, gardens), street lamps, benches,
  traffic lights, signs, lots of cars/buses/people, trees, varied building shapes and heights.
- Never: plain boxes, empty grey ground, a visible world edge, shiny or clay look. Flat matte, crisp, bright clear light, big soft clouds.
- No overlaps: vehicles never inside each other or buildings (check positions every 4th frame), buildings never on roads, people never inside props.

Steps:
1. Render test stills at frames 1, 96, 192: blender -b --factory-startup -P kit/maps/render_map.py -- <module> OUT --test --still F
   (Blender: C:/Program Files/Blender Foundation/Blender 5.2/blender.exe). Look at them yourself, fix, repeat until great.
2. Send Liyams the 3 stills and WAIT for OK. Then the test clip: render_map.py -- <module> OUT --test, then encode_mp4.py -- OUT/frames OUT.mp4.
Rules: one render at a time (check for a running blender.exe first, never stop someone else's), no push, no downloads, don't touch
kit/library (motion code) or kit/009. Commit only on your own branch codex/<map>, then write the handoff + board line as AGENTS.md says.

---
## MAP 2: Seaside Boulevard (module kit/maps/map_boulevard.py, draft exists)
Feel: high centred view straight down a long seaside boulevard at rush hour. Left: wide sand beach and sea, wind turbines far off.
Middle: a multi-lane road with lane markings and tram tracks, packed with traffic: a red double-decker bus, taxis, cars, a small roundabout
with a fountain. Right: a wall of tall towers close to camera. Closing the far end: a big grand hotel of our own design (e.g. brick with
two domed turrets). Add an overhead pedestrian crosswalk bridge across the road. Bright day, puffy clouds. Camera: slow push forward down the road.

## MAP 3: Lake Town (module kit/maps/map_lake.py, draft exists)
Feel: from a high balcony (a dark metal railing across the bottom of the frame) looking out over a lakeside town. Left: deep blue lake with a
small dock and a few boats. A shore promenade lined with pink blossom trees runs from the bottom into the distance, next to a road with cars.
Right: neat rows of small houses with grey roofs and a few bigger white buildings. Across the lake: layered wooded hills, a small village and
terraced fields on the far slope, a big snow-capped mountain of our own shape behind. Bright clear day. Camera: slow push over the railing toward the lake.

## MAP 4: Bridge City (new module kit/maps/map_bridge.py)
Feel: high above a busy city crossing. Bottom: a junction with zebra crossings, red double-decker buses and cars; a red-brick block with a row
of striped market-stall awnings and blossom trees. A road runs straight up the middle onto a big white cable-stayed bridge (two tall pylons,
fan of cables, lamp posts, railings) over a wide blue bay, with cars driving across. Far side: a dense skyline of pale towers and a big Ferris
wheel on the shore. Bright day, puffy clouds. Camera: slow push up the road toward the bridge.

## MAP 5: Street Canyon (new module kit/maps/map_canyon.py)
Feel: tall-to-low reveal straight down a city street canyon. Both sides: tall buildings close to camera with big billboard panels (our own
words and pictures: e.g. a beach-day poster, a summer-sale poster, a huge screen with a sun over the sea at the far end). An enclosed
walkway bridge crosses the street mid-distance. Far end: taller towers and a construction crane. Foreground street level: barriers, road, a
sunken plaza or a construction dig with yellow machines. Bright day, puffy clouds. Camera: starts high among the building tops and slowly
descends and pushes forward down the canyon toward street level.
