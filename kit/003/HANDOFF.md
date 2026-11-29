# Video 003 handoff - "What if every car on Earth disappeared?" (fixed camera)
Work dir used: /home/claude/w3 (renders: rend/, overlays: ov/).
## Shot table (one locked drone shot over the avenue + parking lot, warm low sun)
| t (s) | era | on screen | caption |
|---|---|---|---|
| 0-1 | hook | +100 yrs park town (copies of renders 553-576), huge title | - |
| 1.0-2.2 | NOW | rush hour, packed lot, cross traffic | Rush hour. Everywhere on Earth. |
| 2.2 | vanish | cars pop + white puffs, flash, counter crashes to 0 | Then every car vanishes. Instantly. |
| 2.35-4.5 | +1 SECOND | drivers left standing in the road, looking around | (same) |
| 4.5-8.5 | +1 DAY | crowds walking in the streets | Everyone walks. The streets fill up. |
| 8.5-12.5 | +1 MONTH | 40 bikes, packed buses, bus-stop crowd | Bikes sell out. Buses overflow. |
| 12.5-16.5 | +1 YEAR | faded lines, cracks, grass through asphalt | Nobody fixes roads. Grass breaks through. |
| 16.5-21.5 | +10 YEARS | tram median, bike lanes, garden beds on the lot, roof gardens | Parking lots become gardens. / Trams and bikes own the streets. |
| 21.5-27 | +100 YEARS | grass + winding path, pond on the lot, trees, ivy | The roads turn into parks. / Quiet. Clean air. Birdsong. |
| 27-30 | end card | blurred last frame + title + "Would you want this world?" | - |
## Commands
- Render frames: `python3 scene_cars.py -- OUT START END` (or `f1,f2 0`). 540x960, 8 samples: ~14 s/frame on 2 CPUs. Only frames 25..648 are rendered.
- Overlay: `python3 overlay_cars.py OUT OV [frames]` -> OV/o_0001..0720 (hook + end card built from renders).
- Audio: `python3 sfx_cars.py` -> sfx_cars.wav (30 s).
- Encode: `ffmpeg -framerate 24 -i OV/o_%04d.png -i sfx_cars.wav -c:v libx264 -preset medium -crf 22 -maxrate 8M -bufsize 16M -pix_fmt yuv420p -c:a aac -b:a 192k -shortest out.mp4`
## Speed lesson
Static scenery is merged into one mesh per era group (`finalize_static`), movers are single compound meshes. 26k objects -> 1.7k objects took a test frame from ~60 s to ~14 s.
Coplanar overlapping faces inside one merged mesh render BLACK in Cycles: always give overlapping slabs a few mm of z offset.
## Bug checklist
Counter/title/captions inside safe zone (centre x 480, captions y 1100-1212, counter x 60 y 268-460); no cars after 2.3 s; bus not driving through people; no black patches; hook frames exist (553-576).
