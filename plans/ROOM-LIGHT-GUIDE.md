# Room + light guide (tinyplanetlab look) — Dec 8, 2026

Every Maybeville room and light setup follows this. The video-making session designs the room per video (Liyams' rule, Dec 8),
starting from the matching recipe below, then compares one still side by side with the listed reel frame and fixes the biggest gap.

## 1. Global look (all rooms)
- **Colour:** warm and rich. Walls in warm mid tones (terracotta, peach, mustard-cream, olive/sage, teal-green). Deep accent furniture (forest green, navy, rust). Warm mid wood. Cream trims. Never white walls, never pastel candy, never grey.
- **Contrast:** medium-high. Darker warm corners and ceilings, bright pools of light where the story is.
- **Colour management:** AgX, look Medium High Contrast, exposure about -0.35. Skin must stay natural peach.
- **Render:** Cycles on the GPU, 48-64 samples + OpenImageDenoise (albedo + normal), 540x960, upscale at the end.
- **Glow:** subtle compositor bloom on lamp shades, bulbs, bright windows only.
- **Depth:** depth of field on the main character (f/2-2.8 equivalent); background soft.
- **Materials:** flat matte (roughness 0.7-0.9, low specular), real procedural texture on every surface: wood grain + plank gaps, tile + grout, fabric weave/corduroy, wallpaper pattern, rug weave. Crisp edges, small bevels. No clay, no shine, no noses on people.
- **Detail rule:** every wall gets something (frames, clock, shelf, switch, outlet, baseboard, window trim). Every surface the camera sees gets 2-4 small props.
- **Not AI-looking:** consistent geometry, straight lines stay straight, no warping, hands really touch objects, natural easing, no jitter, no random clutter that makes no sense.

## 2. Light recipes (build these as reusable presets)
| Preset | Key | Fill | Practicals | Window | Mood |
|---|---|---|---|---|---|
| **day_warm** (afternoon) | warm sun (about 3500-4000 K look) through a window or doorway, long soft shadows | big soft warm area light from camera side, low | lamps off or faint | bright warm-white | cosy afternoon (controller reel) |
| **golden** | low orange sun, strong rim light on hair and shoulders | soft warm bounce | optional | orange glow | nostalgic, end-of-day |
| **night_lamp** | warm lamp / pendant / wall sconce = the main light (pool of light) | very low warm fill | lamp shade glows, bloom | deep blue night, faint moon light | intimate night (first-night-home, mom said I love you) |
| **dawn** | cool blue-grey window light | warm lamp still on | one lamp | pale blue to peach sky | tired, after a long night |
| **store** | even warm-white overhead panels | bright bounce from floor | ceiling panels glow | none | busy, bright but warm (snack cart) |
| **garage** | cool-warm fluorescent tube above | warm work lamp | tube + lamp | daylight door | working dad (garage reel) |

Rule: one clear MAIN light per shot (where the eye should go), never flat even light everywhere.

## 3. Room recipes (from the reels)
| Room | Reel to match | Walls / floor | Must-have details | Default light |
|---|---|---|---|---|
| **Living room** | controller reel https://www.instagram.com/reel/Df5yNXqubgi/ | terracotta/peach wall, dark wainscot band, warm wood floor | deep green corduroy couch, doorway to a bright hall, framed kid drawings, wall shelf, bowl, rug, TV off-frame | day_warm |
| **Nursery / kid bedroom** | first night home https://www.instagram.com/reel/DfAYM0LRpcn/ | olive/sage wall with a printed border, wood floor | crib with turned rails, braided round rug, gingham curtains, wall clock, wall sconce, dresser, rocking chair, toys | night_lamp / dawn |
| **Kitchen / dining** | watermelon https://www.instagram.com/reel/DfIt7aax2aF/ , ketchup https://www.instagram.com/reel/DfqTsRdug3L/ | warm cream or mustard wall, tile backsplash with grout, wood or checker floor | pendant lamp over table, fridge with drawings + magnets, cabinets with handles, dishes, wall clock, window with curtain, plants | night_lamp or day_warm |
| **Birthday / dining (day)** | birthday cake frames (kitchen table, yellow wall) | butter-yellow wall, white wainscot, gingham tablecloth | framed landscape print, cups, plates, cake | day_warm |
| **Hallway / front door** | one more picture https://www.instagram.com/reel/Df0nrvruhO7/ , dad carried you https://www.instagram.com/reel/Derp_ZHx3yT/ | teal panel door, cream wainscot, wood floor | patterned runner rug, light switch, kid drawing, coat hook, doorframe height marks, night light | day_warm / night_lamp |
| **Supermarket** | snack cart https://www.instagram.com/reel/De7QNYMRUrt/ | cream tiles with warm accents | dense colourful shelves (repeating boxes with simple labels), freezer doors at the end, ceiling panels, cart | store |
| **Garage** | user's garage recording (frames in `%TEMP%\rec\`) | pegboard wall, concrete floor | tools on pegboard, workbench, paint cans, boxes, bike, fluorescent tube | garage |
| **Parents' / bunk bedroom** | sibling room, mom sat in bed reels | warm wallpaper, wood floor | bed with patterned quilt, nightstand + lamp, window with blinds, posters/drawings | night_lamp |
| **Outdoor porch / backyard** | watermelon porch, snowball reel | warm wood porch, green trees, fence | railings, plants, porch light (night) | golden / day_warm |

## 4. Camera defaults
- Eye height of the main character or slightly above; 35-50 mm; slow push or still.
- Main character at about 35-60% of frame height; face readable; nothing big blocking them.
- Safe zone for text: caption about y=1255 px centred at x=540, label top-left x=64, nothing important in the bottom 560 px or right 170 px.

## 5. Check before showing Liyams
1. One still next to the matching reel frame (same angle and size): colour, light direction, contrast, detail density.
2. Fix the single biggest gap, re-render, repeat max 3 times.
3. Glitch scan (JCHECK) and contact sheet before any clip goes out.
