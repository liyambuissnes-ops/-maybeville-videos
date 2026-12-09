# Rooms v2 library — handoff (Dec 8, 2026)

## Done
- All 50 rooms built in `kit/library/rooms_v2/` (our own layouts; tinyplanetlab **style + light only**, per Liyams).
- Rooms only, no people (Liyams, Dec 8). `PEOPLE=1` env adds two kit characters for scale.
- 101 room variants (each room = default preset + at least one more).
- Light presets: `light_presets.py` (day_warm, golden, night_lamp, dawn, store, garage, outdoor_sun, outdoor_golden, outdoor_night, snow).
  Per-preset exposure: -0.35 standard, night -1.15, dawn -0.8, outdoor night -0.9.
- Room kit: `rk.py` (walls with real holes, windows with painted views, doors, wall decor, props, outdoor helpers).
- Builders: `rooms_home.py` 1-8, `rooms_bed.py` 9-16, `rooms_other.py` 17-23, `rooms_grand.py` 24-26, `rooms_out.py` 27-35,
  `rooms_places.py` 36-50. Registry `registry.py`. Notes per room `notes.txt`.
- Reference frames: `rooms_v2/refs/` (74 reel frames, on disk only, gitignored).
- Commits (local only, not pushed): ec60407, 1c75932, c9ceaae, b78c4b0, b19406f (+ final one with INDEX).

## Commands
```
sh kit/library/rooms_v2/run.sh living:day kitchen_night:night        # render, log -> logs/times.txt
sh kit/library/rooms_v2/run.sh $(cat kit/library/rooms_v2/logs/all_variants.txt)   # all 101 (~20 min)
blender -b --factory-startup -P kit/library/rooms_v2/tools/group_sheet.py -- all     # sheets/<group>.jpg
blender -b --factory-startup -P kit/library/rooms_v2/tools/make_index.py             # INDEX.md
sh kit/library/rooms_v2/cmp.sh stills/<still>.png <ref_stem> [ref_stem]             # side by side -> logs/cmp.jpg
```
Render time: 8-14 s per still (RX 5500 XT, HIP, 56 samples + OIDN, 540x960).

## Polish round (Dec 8, done)
- Outdoor kit in `rk.py` (section "OUTDOOR v2"): `grass_mat` (patches, mowing stripes, blade speckle + bump), `grass_tufts`
  (foreground blades), `leaf_mat` + `clump` + `tree` + `bush2` (leafy storybook trees/shrubs), `backdrop` (hill + hazy treeline),
  `school_bus` (side-on bus, door open). `rk.lawn`/`rk.bush`/`P2.grass` now route to the new look.
- Sky: `light_presets.sky_world(..., clouds=(col, cover, shade))` painted cumulus in all outdoor presets; outdoor night moon 0.32, fill 13.
- Bus stop rebuilt (bus side-on at the curb). Cars: open sunroof (sky + branches by day, stars by night), visors, grab handles,
  tablet + colouring book on seat backs.

## Polish round 2 (Dec 8, done)
- Garage (22) rebuilt: camera into the back-right corner, door rolled up (sections on overhead tracks) with sun on the
  concrete (`L['door_sun']` in the garage preset), full pegboard, birdhouse project, red tool chest, bike, skateboard,
  opener, overhead rack, licence plates, ladder, shop vac.
- `rk.wingback` (wing + arm = one extruded piece via `rk.prism`, rolled arms, camel top, piping) + `rk.granny_mat` afghan.
- `rk.gable_body` / `rk.neighbour`: real house bodies (side walls, gables, two-slope roof, chimney) behind `house_front(eave=False)`.
- Foliage: `rk.clump` sets `facet_deg=34` (render_util.reel_look honours an object's `facet_deg`), so trees are soft low-poly.
- Outdoors widened (Liyams: "too zoomed in"): all outdoor cameras 20 mm and pulled back; porch/driveway/street now show
  whole houses with roofs, neighbours and the street; backyard got side fences, patio, grill.

## Polish round 3 (Dec 9, done)
- Window views: real 3D plates rendered once from the outdoor kit (`tools/make_views.py` -> `views/*.png`: garden
  day/golden/dawn/snow/night, street day/night). `rk.view_mat` maps them in metres on the view plane (no stretching),
  each window seed shows a different slice. Old painted views stay as fallback (interior/city).
  Re-make: `blender -b --factory-startup -P kit/library/rooms_v2/tools/make_views.py -- [name ...]` (~17 s each).
  The plates are PNGs, so gitignored: on a fresh checkout run make_views.py first (rk prints a WARNING if one is missing).
- Shops rebuilt bigger (Liyams: "make the store and shops bigger"), all one-point views down a long room: supermarket = MAYBE MART, checkout =
  its 5-lane front end with street windows + glowing entrance, ice cream = long parlour (booths, 24-tub case, neon SCOOPS).
- Outdoor night: exposure -0.6, moon 0.45, camera fill scales with distance (readable on a phone, still moody).
- Street car moved out of frame. Stairs: under-stair cupboard + hooks. Entry: tile border + runner. Boy/bunk room:
  bed along the wall / camera pulled back. Basement ceiling toned down. Station, shed: props + warm vs cool light.
- `fill_col` in L: rooms can ask for a cool fill against their warm key (light_presets._fill).
- `tex2.grain` now caches (wood textures were regenerated every call: station build 13 s -> ~3 s).

- Diner (MAYBEVILLE DINER) + fast food (BURGER BUDDY) rebuilt as one-point rooms like the shops.
- School rooms + hospital: ceiling panels toned down (emission 1.1, softer panel lights).
- `geo._obj` caches the parent's collection (users_collection made big builds quadratic): supermarket 15.0 -> 13.6 s.

## Left / weakest (next step)
Nothing weak left: all 50 rooms / 101 stills rated good, every still 9-14 s. Next work would be new rooms or using
the rooms in videos.
