# Rooms v2 library (kit/library/rooms_v2)

Our own room designs in the tinyplanetlab **style and light** (not copies of their shots). Rooms only; set env `PEOPLE=1` to add two kit characters for scale.
Standard: `plans/ROOM-LIGHT-GUIDE.md`. Look: AgX Medium High Contrast, exposure -0.35 (night -1.15, dawn -0.8), Cycles GPU 56 samples + OIDN, 540x960.

## How to use
```
blender -b --factory-startup -P kit/library/rooms_v2/render_room.py -- <key> [variant] [out.png]
sh kit/library/rooms_v2/run.sh living:day kitchen_night:night ...      # batch, log -> logs/times.txt
```
In your own scene script (after `sys.path` has `kit/library` and `kit/library/rooms_v2`):
```python
import light_presets as LP, rooms_home as RH, rk
LP.render_setup(samples=56)
spec = RH.build_living('night')        # builds the room, returns L (light context), cam, focus
LP.apply('night_lamp', spec['L'])        # or any preset: day_warm, golden, night_lamp, dawn, store, garage, outdoor_sun, outdoor_golden, outdoor_night, snow
rk.camera(*spec['cam'][:2], lens=spec['cam'][2], fstop=spec['fstop'], focus=spec['focus'])
```
Files: `light_presets.py` (presets + render setup), `rk.py` (room kit: shells with real openings, windows with painted views, doors, wall decor, props), `rooms_home.py` 1-8, `rooms_bed.py` 9-16, `rooms_other.py` 17-23, `rooms_grand.py` 24-26, `rooms_out.py` 27-35, `rooms_places.py` 36-50, `registry.py`, `tools/group_sheet.py` (contact sheets in `sheets/`), `tools/make_index.py` (this file).

## Core

Contact sheet (refs | ours): `sheets/core.jpg`

| # | Room | Call | Variants (still) | Render s | Notes |
|---|---|---|---|---|---|
| 1 | Living room (controller reel) | `rooms_home.build_living('day')` | [day](stills/01_living_day.png), [golden](stills/01_living_golden.png), [night](stills/01_living_night.png) | 10 | ours (reading nook, rust sofa, built-in shelves); warm light matches; strong |
| 2 | Living room with TV + console | `rooms_home.build_living_tv('day')` | [day](stills/02_living_tv_day.png), [night](stills/02_living_tv_night.png) | 8 | den with TV + console, pouf, floor cushions; good, a bit of empty floor |
| 3 | Kitchen at night | `rooms_home.build_kitchen_night('night')` | [night](stills/03_kitchen_night_night.png), [dawn](stills/03_kitchen_night_dawn.png) | 9 | pendant pool + blue window + under-cabinet glow; strong match |
| 4 | Kitchen by day (breakfast) | `rooms_home.build_kitchen_day('day')` | [day](stills/04_kitchen_day_day.png), [golden](stills/04_kitchen_day_golden.png) | 9 | sunny farmhouse breakfast; good, sun patch subtle |
| 5 | Dining room birthday | `rooms_home.build_dining_birthday('day')` | [day](stills/05_dining_birthday_day.png), [night](stills/05_dining_birthday_night.png) | 9 | yellow walls, gingham, cake, bunting; strong |
| 6 | Hallway + front door | `rooms_home.build_hallway('day')` | [day](stills/06_hallway_day.png), [night](stills/06_hallway_night.png) | 10 | teal front door, runner, height marks; good |
| 7 | Stairs + upstairs landing | `rooms_home.build_stairs('day')` | [day](stills/07_stairs_day.png), [night](stills/07_stairs_night.png) | 11 | good: stair + landing + window; under-stair cupboard door, picture, scarf hooks, shoes + ball basket |
| 8 | Entry with coat hooks | `rooms_home.build_entry('day')` | [day](stills/08_entry_day.png), [golden](stills/08_entry_golden.png) | 10 | good: real coats, cubby bench, backpacks; dark tile border + diamond runner break up the floor |

## Bedrooms

Contact sheet (refs | ours): `sheets/bedrooms.jpg`

| # | Room | Call | Variants (still) | Render s | Notes |
|---|---|---|---|---|---|
| 9 | Nursery (first night home) | `rooms_bed.build_nursery('night')` | [night](stills/09_nursery_night.png), [dawn](stills/09_nursery_dawn.png), [day](stills/09_nursery_day.png) | 10 | crib + mobile, rocker, border, letters; good |
| 10 | Boy's bedroom | `rooms_bed.build_boy_bedroom('day')` | [day](stills/10_boy_bedroom_day.png), [night](stills/10_boy_bedroom_night.png) | 10 | good: bed moved along the left wall, camera pulled back; open floor with rug + toys |
| 11 | Girl's bedroom | `rooms_bed.build_girl_bedroom('day')` | [day](stills/11_girl_bedroom_day.png), [night](stills/11_girl_bedroom_night.png) | 12 | string lights, vanity, dollhouse; good |
| 12 | Sibling bunk room | `rooms_bed.build_bunk_room('night')` | [night](stills/12_bunk_room_night.png), [day](stills/12_bunk_room_day.png) | 9 | good: star wallpaper + glow stars; camera pulled back so the bunk sits in the room |
| 13 | Teen bedroom | `rooms_bed.build_teen_bedroom('night')` | [night](stills/13_teen_bedroom_night.png), [day](stills/13_teen_bedroom_day.png) | 8 | desk lamp + laptop + cork board pool; ok after fix |
| 14 | Parents' bedroom | `rooms_bed.build_parents_bedroom('night')` | [night](stills/14_parents_bedroom_night.png), [dawn](stills/14_parents_bedroom_dawn.png) | 9 | lamp pools both sides; good |
| 15 | Grandma's bedroom | `rooms_bed.build_grandma_bedroom('day')` | [day](stills/15_grandma_bedroom_day.png), [night](stills/15_grandma_bedroom_night.png) | 10 | rose wallpaper, quilt, rocker; good |
| 16 | Kid's bedroom with night light | `rooms_bed.build_kid_night('night')` | [night](stills/16_kid_night_night.png), [dawn](stills/16_kid_night_dawn.png) | 9 | moon lamp is the main light; good |

## Other

Contact sheet (refs | ours): `sheets/other.jpg`

| # | Room | Call | Variants (still) | Render s | Notes |
|---|---|---|---|---|---|
| 17 | Bathroom | `rooms_other.build_bathroom('day')` | [day](stills/17_bathroom_day.png), [night](stills/17_bathroom_night.png) | 9 | mint tiles, clawfoot tub, striped curtain; good |
| 18 | Laundry room | `rooms_other.build_laundry('day')` | [day](stills/18_laundry_day.png), [night](stills/18_laundry_night.png) | 10 | washer/dryer, ironing board, rack; good |
| 19 | Home office / desk corner | `rooms_other.build_office('day')` | [day](stills/19_office_day.png), [night](stills/19_office_night.png) | 9 | desk under window, bookcases; good |
| 20 | Attic with boxes | `rooms_other.build_attic('day')` | [day](stills/20_attic_day.png), [golden](stills/20_attic_golden.png) | 9 | rafters, round window, boxes, rocking horse; strong |
| 21 | Basement playroom | `rooms_other.build_basement('day')` | [day](stills/21_basement_day.png), [night](stills/21_basement_night.png) | 9 | good: panelled playroom; ceiling tiles toned down, lights lower + softer |
| 22 | Garage with workbench | `rooms_other.build_garage('garage')` | [garage](stills/22_garage_garage.png), [night](stills/22_garage_night.png) | 10 | good (Dec 8 rebuild): bench + full pegboard + half-built birdhouse, red tool chest, door rolled up with sun on the floor, bike, skateboard, overhead rack |
| 23 | Empty bedroom after moving out | `rooms_other.build_empty_bedroom('day')` | [day](stills/23_empty_bedroom_day.png), [golden](stills/23_empty_bedroom_golden.png) | 9 | ghost frames, boxes, mattress; good mood |

## Grandparents

Contact sheet (refs | ours): `sheets/grandparents.jpg`

| # | Room | Call | Variants (still) | Render s | Notes |
|---|---|---|---|---|---|
| 24 | Grandma's kitchen | `rooms_grand.build_grandma_kitchen('day')` | [day](stills/24_grandma_kitchen_day.png), [night](stills/24_grandma_kitchen_night.png) | 10 | mint cabinets, doily table, copper pots; strong |
| 25 | Grandma's living room | `rooms_grand.build_grandma_living('day')` | [day](stills/25_grandma_living_day.png), [night](stills/25_grandma_living_night.png) | 10 | good: real wingback (wings flow into rolled arms), granny-square afghan, crochet pillow, ottoman |
| 26 | Grandpa's shed | `rooms_grand.build_grandpa_shed('day')` | [day](stills/26_grandpa_shed_day.png), [golden](stills/26_grandpa_shed_golden.png) | 8 | good: tools on nails, jars, straw hat, watering can, soil sack, fishing rod + tackle box; warm bulb vs cool door light |

## Outside

Contact sheet (refs | ours): `sheets/outside.jpg`

| # | Room | Call | Variants (still) | Render s | Notes |
|---|---|---|---|---|---|
| 27 | Front porch | `rooms_out.build_porch('sun')` | [sun](stills/27_porch_sun.png), [outnight](stills/27_porch_outnight.png), [dusk](stills/27_porch_dusk.png) | 9 | good (wide): whole house with roof, neighbours, sidewalk + street in front, clouds, treeline; night readable |
| 28 | Backyard with fence + tree | `rooms_out.build_backyard('sun')` | [sun](stills/28_backyard_sun.png), [dusk](stills/28_backyard_dusk.png) | 7 | good (wide): tire swing, picnic, clothesline, patio + grill, full neighbour houses, side fences |
| 29 | Backyard in snow | `rooms_out.build_backyard_snow('snow')` | [snow](stills/29_backyard_snow_snow.png), [outnight](stills/29_backyard_snow_outnight.png) | 7 | good (wide): snowman, sled, feeder, snow-capped trees; night readable |
| 30 | Driveway with family car | `rooms_out.build_driveway('sun')` | [sun](stills/30_driveway_sun.png), [dusk](stills/30_driveway_dusk.png) | 7 | good (wide): main house + garage with real roofs, car, hoop, chalk, sidewalk + street |
| 31 | Sidewalk + street | `rooms_out.build_street('sun')` | [sun](stills/31_street_sun.png), [outnight](stills/31_street_outnight.png) | 8 | good (wide): five houses with real roofs down the block, open sky, hydrant; parked car moved out of frame |
| 32 | Park with swings + slide | `rooms_out.build_park('sun')` | [sun](stills/32_park_sun.png), [dusk](stills/32_park_dusk.png) | 8 | good (wide): swings, slide, benches, lush grass, cloud sky, hazy treeline |
| 33 | School bus stop | `rooms_out.build_bus_stop('sun')` | [sun](stills/33_bus_stop_sun.png), [snow](stills/33_bus_stop_snow.png) | 8 | good (wide): school bus side-on at the curb, door open, shelter + sign, chalk + leaves, street running off |
| 34 | Halloween porch | `rooms_out.build_halloween_porch('outnight')` | [outnight](stills/34_halloween_porch_outnight.png), [dusk](stills/34_halloween_porch_dusk.png) | 8 | good (wide): lit pumpkins, orange lights, bats, whole house + street |
| 35 | Christmas living room | `rooms_out.build_christmas_living('night')` | [night](stills/35_christmas_living_night.png), [day](stills/35_christmas_living_day.png) | 10 | fire + tree + stockings; good |

## Places

Contact sheet (refs | ours): `sheets/places.jpg`

| # | Room | Call | Variants (still) | Render s | Notes |
|---|---|---|---|---|---|
| 36 | Car back seat | `rooms_places.build_car_back('sun')` | [sun](stills/36_car_back_sun.png), [outnight](stills/36_car_back_outnight.png) | 8 | good (rebuilt top): open sunroof with sky + branches, visors, grab handles, tablet + colouring book on seat backs |
| 37 | Car front seat at night | `rooms_places.build_car_front('outnight')` | [outnight](stills/37_car_front_outnight.png), [sun](stills/37_car_front_sun.png) | 9 | good: road lamps through the windshield, starry sky through the sunroof, glowing dino tablet |
| 38 | Supermarket aisle | `rooms_places.build_supermarket('store')` | [store](stills/38_supermarket_store.png) | 11 | good (rebuilt big): MAYBE MART, wide main aisle to a freezer wall, side aisles with number signs, SALE end caps, produce stands, can pyramid |
| 39 | Supermarket checkout | `rooms_places.build_checkout('store')` | [store](stills/39_checkout_store.png) | 11 | good (rebuilt): MAYBE MART front end, one-point view; 5 numbered lanes, street window wall, glowing entrance, rocket ride, gumballs |
| 40 | Diner booth | `rooms_places.build_diner('night')` | [night](stills/40_diner_night.png), [day](stills/40_diner_day.png) | 10 | teal booths, neon, counter stools; strong |
| 41 | Fast food counter | `rooms_places.build_fast_food('store')` | [store](stills/41_fast_food_store.png), [night](stills/41_fast_food_night.png) | 9 | menu boards, registers, queue rope; good |
| 42 | Doctor's exam room | `rooms_places.build_doctor('store')` | [store](stills/42_doctor_store.png), [day](stills/42_doctor_day.png) | 9 | exam table, eye chart; good |
| 43 | Hospital room | `rooms_places.build_hospital('day')` | [day](stills/43_hospital_day.png), [night](stills/43_hospital_night.png) | 10 | bed, IV, monitor, balloons; good |
| 44 | School classroom | `rooms_places.build_classroom('day')` | [day](stills/44_classroom_day.png), [golden](stills/44_classroom_golden.png) | 11 | desks, chalkboard, art line; good |
| 45 | School hallway with lockers | `rooms_places.build_school_hall('store')` | [store](stills/45_school_hall_store.png), [day](stills/45_school_hall_day.png) | 11 | lockers both sides, exit sign; good |
| 46 | School cafeteria | `rooms_places.build_cafeteria('store')` | [store](stills/46_cafeteria_store.png), [day](stills/46_cafeteria_day.png) | 12 | trays, serving line, mural; good, bright |
| 47 | Kindergarten room | `rooms_places.build_kindergarten('day')` | [day](stills/47_kindergarten_day.png), [golden](stills/47_kindergarten_golden.png) | 13 | carpet squares, small tables, cubbies; good |
| 48 | Ice cream shop | `rooms_places.build_ice_cream('day')` | [day](stills/48_ice_cream_day.png), [dusk_in](stills/48_ice_cream_dusk_in.png) | 12 | good (rebuilt): long parlour, one-point view; 24-tub case + menu boards, window booths, neon SCOOPS + giant cone, fans, bunting |
| 49 | Fair at golden hour | `rooms_places.build_fair('dusk')` | [dusk](stills/49_fair_dusk.png), [outnight](stills/49_fair_outnight.png) | 9 | ferris wheel, stalls, string lights at golden hour; strong |
| 50 | Train station platform | `rooms_places.build_station('day')` | [day](stills/50_station_day.png), [golden](stills/50_station_golden.png) | 8 | good: carriage, canopy, clock; brick station house with warm windows, luggage trolley, pigeons, PLATFORM 1 sign |
