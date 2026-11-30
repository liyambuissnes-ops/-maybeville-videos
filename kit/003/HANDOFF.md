# Video 003 - "What if every car on Earth disappeared?" (fixed camera, 50 s, big-city intersection at dusk)
Final: videos/003-cars-disappear.mp4. (scene_cars.py / overlay_cars.py / sfx_cars.py are the abandoned first Maybeville-avenue version.)
## Files
- scene_city.py  - Blender scene (towers with procedural windows, made-up billboards from ads.py, IDM traffic sim with lights, crowds, eras). Uses common.py helpers.
- ads.py         - generates the fake ads into ads/ (no real brands).
- overlay_city.py- grade, haze, HUD ([MAYBEVILLE], ticking counter), centred bold captions (x = 540 check), jump text, hook + end card.
- music_city.py  - analog-synth score + SFX -> music_city_raw.wav; then `ffmpeg -i music_city_raw.wav -af loudnorm=I=-15:TP=-1.5 audio_city.wav`.
## Timeline (s)
0-2 hook (copies renders 985-1032, +100 years) | 2-11 rush hour (avenue green until 6.6, cross street green from 7.6) | 11.0 vanish |
14 +1 HOUR | 20 +1 WEEK | 26 +1 YEAR | 32 +10 YEARS | 40 +100 YEARS | 47-50 end card (blurred render 1128).
## Commands
- Render: `SAMPLES=8 python3 scene_city.py -- OUT START END` (or `f1,f2 0`; a single frame needs a comma: `830,830 0`). ~24 s/frame at 540x960 on 2 CPUs.
- Overlay: `python3 overlay_city.py OUT OV f1,f2,...` (~0.7 s/frame). Encode with the skill's x264 settings + audio_city.wav.
## Lessons
- Billboards on side facades are invisible from a street-axis camera: hinge them as angled blade screens facing up the street.
- Merge static geometry (finalize_static); coplanar overlaps inside a merged mesh render black -> offset by a few mm.
- Keep separate random streams (random.Random(n), getstate/setstate) when adding things late, so approved frames don't change.
- Babysit background renders inside the turn; they die when the turn ends.
