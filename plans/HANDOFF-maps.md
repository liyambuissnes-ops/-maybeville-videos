# HANDOFF: silk-camera maps (Dec 11, 2026), branch `bug-guard` (local only)

## Direction from Liyams (latest, Dec 11)
- All 5 maps = **city / town looking** scenes, like the 5 Zenith reels. Follow each reel's layout + camera feel, but **don't copy it exactly**: swap in our own buildings, our own landmark pieces, add different things.
- Map 1 (beach) is good. Next pass: change the buildings (different tower shapes), swap the water-slide pier for something of our own, add a few new things.
- The old map 3/4/2 ideas (wild lake basin, cliff highway, generic city) are dropped: they must look like the town/city reels.

## Reel layouts (from one frame each, seen Dec 10)
1. Beach: high centred view from above a rooftop pool, road + taxis, beach crowd, two glass towers framing, slide pier, cruise ship, island, clouds. (DONE as map_beach.py)
2. Seaside boulevard: beach + sea on the left, multi-lane road with tram tracks + red double-decker straight down the middle, wall of towers on the right, big domed brick hotel closing the end, wind turbines far off.
3. Lake town: view from a high balcony (railing across the bottom). Lake on the left with a dock, blossom-tree promenade + road down the middle, rows of grey-roofed houses on the right, wooded hills with a village + terraced fields across the lake, big snow-capped peak behind.
4. Bridge city: above a junction (zebra crossings, red buses, brick block with market awnings), road runs up the middle onto a white cable-stayed bridge over a bay, tower skyline + Ferris wheel on the far side.
5. Street canyon: straight down a street between tall buildings with big billboards, an enclosed walkway bridge over the street, towers + crane at the end, something low (dig/sunken plaza) in the foreground; camera goes from high to low.

## Kit (kit/maps/)
- `render_map.py -- <module> OUT [--test] [--still F]`, `encode_mp4.py -- FRAMES OUT.mp4` (fixed for Blender 5.2).
- `map_common.py` (terrain grids, sky, sun, palm, silk camera), `map_props.py` (sailboat, motorboat, lifeguard tower, pier café, window_grid, tower + storefronts, car, bus, person, cruise ship, water slide, cloud).
- Rules learned: no vehicle overlaps (check every 4th frame), buildings never on roads, no bare-box bases.

## Sessions (all stopped at the usage limit, Dec 11 00:50)
- Map sessions 2-5 have half-built work on branches `claude/map-city-8e7690`, `claude/map-lake-aec440`, `claude/map-highway-0cb71d`, `claude/map-reveal-a7dfe2`: old direction, review before reuse.
- Motion sessions: `claude/kit-audit-b92d28`, `claude/fix-carries-hugs-c5291f`, `claude/fix-bandage-sit-37c993` (s1 seat + bandage reported scanning 0; not yet merged/checked).
