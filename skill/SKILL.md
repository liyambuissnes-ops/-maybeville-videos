---
name: "maybeville-video"
description: "Make a Maybeville 3D \"what if\" Short (Blender + Python), check it for bugs in 5-second sections, then publish via GitHub + Metricool."
---

# Maybeville video

Channel: **Maybeville** (@maybevilletv). Style: low-poly 3D toy town, pastel buildings, cartoon characters, big upright serif captions (see "Captions and vibe"), a counter/HUD, emotional twist ending, end card with a question. Two formats:
- **Story** (main series): one character, one strange rule, 5–6 scenes, counter changes, twist.
- **Fixed camera** (second series): one locked aerial shot of the town that changes over time jumps ("What if ___ disappeared?"), big "+10 YEARS" text, counter.

The reader has ADHD: lead with the next action, short numbered steps, restate progress each turn.

## 1. Get the kit
1. `add_repo` liyambuissnes-ops/-maybeville-videos with push access, then clone it (depth 1).
2. `pip install --break-system-packages bpy` (Blender as a Python module).
3. Kit lives in `kit/`: `scene_lie_dollar.py` (scene + characters + animation), `overlay_lie_dollar.py` (text, HUD, pops, phone UI, end card), `vfx.py` (punch zooms, edge flashes, whoosh cuts, grade, grain), `sfx_lie_dollar.py` (generated music bed + SFX). Copy and adapt them for the new topic; never edit video 001's copies.

## 2. Keep every video different (the user insists)
The town is the shared world, but no two videos may look the same. Video 002 reused 001's coffee shop and street walk and the user called it out: **never repeat a set, a building facade, a street or a shop from any earlier video**, even with new camera angles. If a story seems to need the same kind of place, invent a different one (food truck instead of cafe, canal path instead of sidewalk). Before planning, read **every** row of `LOG.md` (not just the last 3) and avoid repeating any location, lead character, music style or color mood. The plan shown to the user must include a **"Why it's different"** line naming each location, the lead, the music style and the color mood, and confirming that none of them is in LOG.md.
- **New locations every video.** Already used (never reuse): 001 main street walk, coffee shop counter, sidewalk friend chat, evening bench; 002 street POV walk, cafe counter, arcade, rooftop at sunset and night, shop-window mirror. Fresh options: school/classroom, park with a fountain, supermarket aisle, hospital room, bus or subway, beach, bedroom at night, train station, basketball court, diner booth, laundromat, bridge over a river, hilltop overlooking Maybeville.
- **New props and characters** for each story (not always cup + phone; not always the blue-shirt guy as lead). Vary hair, clothes, ages (kids, grandparents), pets.
- **Vary camera language:** drone shots, low angles, over-the-shoulder, close-ups, slow orbits, top-down.
- **Vary weather and time:** rain, snow, fog, night with streetlights, golden hour.
- **Unique music and SFX every video (user rule).** Each video gets its own genre, instruments, tempo and key. Examples:
  - solo strings
  - lo-fi Rhodes
  - music box
  - acoustic guitar
  - marimba/kalimba
  - synthwave
  - chiptune
  - ambient pads
  - jazz brushes
  - taiko

  Don't reuse 001/002's piano bed or 002's calm felt-piano bed. Write the music fresh with a new seed and new patterns. Also change the signature SFX set (whoosh, chime and boom sounds).
- **Vary color mood per video** (warm, cold blue, neon night) while keeping the same caption font and HUD style so the channel stays recognizable.
- After each video, append one line to `LOG.md` in the repo: video number, title, locations, props, lead character, time/weather, **music (genre, instruments, bpm, key)**, color mood.

## 3. Hook and Shorts safe zone (video 001: only 34% stayed to watch)
- **Flash-forward hook:** the first 1 s is the most dramatic close-up of the video (big face, counter crashing in red), then the title. Never open on a wide calm shot.
- Camera moving and music hitting on frame 1; title huge and on screen from frame 1.
- **Safe zone (1080x1920):** YouTube's UI covers the bottom ~560 px (channel name, title, Remix/Share), the right ~170 px (buttons) and the top ~230 px (status bar, search). Captions: see "Captions and vibe" (upper third, no box). Keep them inside x 120–880. Counter/clock at **x >= 60, y = 260-480**. Pops inside x 120-880.
- Check every overlay against the safe zone on the screenshot strip before rendering a section: send a sheet with one frame per section, forbidden zones tinted red, caption band outlined.
- Video 002's lower boxed italic captions (y ≈ 1255) are replaced by the reference style below.
- Hook recipe that worked: crop and push in (1.6→1.85×) on the raw frames of the twist moment, redraw its label through the crop, red edge pulse, white flash cut, boom + chime; shift all audio by the hook length; keep the title in the same spot so it carries into the story.
- Text-only fixes never need a 3D re-render: keep raw frames (`sN/`) and re-run the overlay (all sections in parallel, ~5 min).

## 3a. Clickable thumbnail (user rule: CTR was 11.8%, needs to be higher)
Every video gets a designed thumbnail. YouTube uses it in search, on the channel page, under "related" videos, and in Shorts shelves.
- **Make it frame 1 of the video too**, for the first 2-3 frames (about 0.1 s) before the hook. Then the default Shorts thumbnail is the designed one even if no custom upload sticks.
- **Also export `thumbs/NNN-thumb.png` (1080×1920) and `NNN-thumb-16x9.png` (1280×720)** from the same design.
- **Design rules:**
  - One big subject: a close-up blocky character face showing a strong emotion (shock, fear, crying, grin), filling about 40-50% of the frame.
  - **3-5 words of huge text max**, in the vertical middle (y 500-1300, so the Shorts UI doesn't cover it), bold sans or serif, white or yellow with a thick dark outline. Use the *stake*, not the full title ("2 DAYS LEFT", "-$43 BY 6PM", "0 CARS?!").
  - One bright red or yellow element: an arrow, a circle, or a glowing number. High contrast, saturated colors, darkened background, no clutter, no small text.
  - Show the twist, not the setup: the most extreme moment of the story, rendered in the MIX look at full 1080×1920.
  - Before sending the plan, render 2 thumbnail options and let the user pick.
- **Publishing:**
  - Check whether Metricool's YouTube post accepts a thumbnail or cover image. If it does, set it.
  - If it doesn't, tell the user in one line: "YouTube app → video → Edit → thumbnail icon → upload thumbs/NNN-thumb.png".
  - After posting, check the video's thumbnail in YouTube Studio matches the design.
- After 48 h, log the thumbnail click-through rate in LOG.md, and compare which design styles get clicked.

## 3b. Plan before building, and get a GO from the user
- **Never start building until the user says "go".** First send the plan, then stop and wait. The user decides whether the video gets made at all. If the answer is "not now", park the idea in LOG.md as "idea, not made" and do nothing else.
- The plan must show how the video will look:
  - a **one-frame sketch or test render of each new location**
  - a **"Why it's different"** line (locations, lead, music, colors vs LOG.md)
  - a **section table**: section (5 s each) | what's on screen | caption | **model: Opus or Sonnet** | why
- **Model rule:**
  - **Opus** handles the hard sections: new sets and characters, IK and hand/prop contact, faces, camera moves, crowds, the hook, and any section that failed a bug check.
  - **Sonnet** handles the easy sections: locked or fixed camera shots, re-rendering an approved section, text and overlay changes, music and SFX, encoding, uploading and scheduling.
  - Put the model on every row so the user can see the split before saying go.
- Write a scene table (time, action, caption, counter value) and show it to the user. Every caption must be **shown** by the action on screen (phone call = phone at ear, sip = cup at mouth).
- Hook pattern that scores best: "What if you…" + a number/stake. End with a question that invites comments.

## 4. Build in 5-second sections
For each 5 s section: render 2–3 test frames → check for bugs → send the user a screenshot strip → only render the full section after approval. Never render the whole video blind.

## 5. Proven settings and fixes (lessons from video 001)
- **Speed:** create objects with shared meshes via `bpy.data` (not `bpy.ops`), pose characters in a `frame_change_pre` handler (no keyframes), `use_persistent_data = True`, Cycles 6 samples + denoise, 450×800, 24 fps. ≈7–9 s/frame on this machine; background renders die a few minutes after a reply ends, so keep polling inside the turn.
- **House look = "MIX" (user-approved Nov 29): blocky toy style, with a subtle texture so it never reads as clay.** Reference script: `kit/scene_lie_dollar_mix.py`.
  - Keep the blocky shapes: cube heads, box limbs, flat shading (`f.smooth = False` everywhere), bevel ≤0.01 or none. No rounded or smoothed edges.
  - Every material gets Object-coord noise (scale 9, detail 6) multiplied into base color at **0.15**, the same noise driving roughness (base ≤0.6, ±0.15), and a **bump of 0.06**. Subtle: you should see faint fabric and paint texture up close, not grime.
  - Cycles **16 samples**, `denoising_input_passes = 'RGB_ALBEDO_NORMAL'`, **720×1280**, max bounces 6, sun angle **1.0°**, AgX Punchy. About 40 s/frame on 2 CPUs.
  - Add detail objects (trim, signs, window frames, sidewalk tiles) with more saturated colors. Flat empty walls look like clay.
  - Don't go further to the "CRISP" extreme (noise 0.3, bump 0.12, 28 samples): the user prefers the in-between.
- **What the data says (3 videos):** 001 story, weak hook, 34 s: 34% stayed, 1.1k views. **002 story with people, strong hook, 40 s: 54% stayed, 1.8k+ views (the winner).** 003 still camera, calm opening, 51 s: 32% stayed, stalled at 850.
  - Default to the 002 format: a story with people, a dramatic first second, **under 40 s**. Pause the still-camera format.
  - **Loop the ending:** the last frame flows back into the first so viewers rewatch.
  - Part 2s of winners are allowed, for example a follow-up to 002.
- **Stats so far:** 001 had 34% stayed-to-watch. 002 (bigger hook, new caption style) had **50.2% stayed-to-watch** and 256 engaged views in 3 h. Keep the 002 hook and caption approach.
- **Look = the user's reference videos (atlasofif, zenith.whatif), NOT Play-Doh.** Heavy rounding read as clay. Keep crisp blocky shapes with only a tiny edge bevel (≈0.01–0.02, 1–2 segments) to catch light; cube heads stay cube heads. Realism comes from detail and light, not roundness:
  - **Textures:** procedural noise/brick on walls (plaster, brick), cobblestone or paving pattern on streets, wood grain on doors/benches, subtle dirt at wall bases; roughness variation so nothing looks like smooth clay.
  - **Lighting:** warm low sun with strong shadows, soft sky fill, ambient occlusion feel (contact shadows), slight bloom on lights; golden-hour grade.
  - **Camera:** shallow depth of field on close-ups, cinematic lenses (35–50 mm for people), slight haze/fog for depth in wide shots.
  - **Density:** more small props (plants, signs, awnings, bikes, crates, street clutter) so frames feel lived-in.
  - Characters: keep the blocky toy body, add clothing details (collars, pockets, shoes with soles), bigger expressive eyes with highlights like the references.
  - Before building, put a reference frame next to a test frame and compare: edges, texture, light, depth. Fix the biggest gap first.
- **Arms/legs:** two-bone IK (shoulder→elbow→hand, hip→knee). Head rotation **+x = look DOWN**.
- **Props:** attach to the hand with `attach()`; offset props toward the camera so the hand doesn't hide them. Make phones ≥0.13×0.26.
- **Faces:** blink, smile when lying, frown/grimace, talk flaps synced to captions, worried brows (inner ends up).
- **Text overlay:** counter, clock and captions must agree (e.g. counter finishes before "By 6 PM: $43" and the clock reads 6 PM). Keep captions clear of glowing props. HUD appears after the title fades.
- **Floating labels above heads:** project each head (+0.5 up) with `world_to_camera_view` per frame into `headproj.json` (x, y, depth z). Re-export it after ANY change to the scene script. Scale each label by depth, fade it out near the screen edges, and hide it when z is small or the head is off-screen. Verify on screenshots.
- **Never let a number look like it belongs to the wrong person:** keep the viewer's character clear of strangers' heads; no number over the viewer's own head until the reveal. Space labelled characters apart in screen space (a stranger walking right behind the viewer reads as "my number"). A POV camera (eye height, behind the viewer) is the cleanest way to show strangers' numbers.
- **Alternate POV and third-person cameras:** POV for moments where you SEE a number (strangers, best friend, your own reflection); third person for time spent together (arcade, rooftop, hug) so faces and reactions show.
- **Lighting:** a cafe or shop on the shaded side of the street renders dark. Add a warm area light (≈700 W, ~3 m) near the camera, on only during that section, so it matches the sunny shots.
- **VFX:** punch zoom ≤1.045, red edge flash ≤0.35, whoosh blur ±0.12 s around cuts, gentle grade, vignette, grain.
- **Sound:** references use a continuous emotional music bed + few subtle SFX (ticks, chimes, whooshes). No cartoon sounds. Check RMS per second so nothing is silent.
- **Encode:** `-c:v libx264 -preset medium -crf 22 -maxrate 8M -bufsize 16M -pix_fmt yuv420p -c:a aac -b:a 192k` (keeps ~35 MB; 210 MB files stall on phones).

## 5b. Working method that held up in video #2
- Write all scenes in one script first (one `apply_frame(t)` branch per 5 s), then test, render and approve section by section. At 24 fps, section N = global frames (N−1)×120+1 … N×120.
- Per section: 3 test frames (pass a comma list) → overlay → look at a strip → fix → full render → overlay → encode a preview MP4 + 8-frame contact sheet → send both → wait for approval.
- Render at 540×960, 8 Cycles samples + denoise: ≈8–10 s/frame on 2 CPUs. Start renders with `nohup … &` and poll in short loops; foreground commands over 10 min are moved to the background, and background jobs stop soon after the reply ends.
- Write a `HANDOFF.md` (shot table, exact commands, bug checklist) so a different model can continue. A cheaper model handles easy sections; use the strongest model for two-body contact (hugs) and mirror/reflection shots.
- Mirror reflection: project the head mirrored across the glass plane (x → 2·x_mirror − x) for the label; make the mirror a flat metallic box with roughness ≈0.03.
- Captions: 2–4 words, one beat each, shown by the action on screen.

## 6. Final check
Contact sheet at 1 fps of the finished MP4; look for: props hidden or floating, wrong head direction, clipping, text overlaps, mismatched numbers, pedestrians walking through key shots. Fix before sending.

## 7. Publish
1. Commit the MP4 to `videos/NNN-slug.mp4`, the video's scripts to `kit/NNN/`, and its line to `LOG.md`; push (end commit messages with the session's attribution lines). The remote may have new commits (LOG.md edits from other chats): fetch and rebase before pushing.
2. Public link: pin it to the commit, `https://raw.githubusercontent.com/liyambuissnes-ops/-maybeville-videos/<commit-sha>/videos/<file>`. The `main` URL is cached for minutes and can serve an old version after an overwrite. Check it returns 200 and the right size.
3. Metricool brand **8412719**, timezone America/Costa_Rica. Get the best time with `getBestTimeToPostByNetwork`.
4. Show the user the full post (time, title, description, tags, Short, not made for kids, FILM_ANIMATION) and **wait for a yes** before `createScheduledPost`.
5. Channel name, logo, banner and description can only be changed by the user in YouTube Studio.

## 8. After every video (do this without being asked)
When a video is finished, propose an improved version of this skill with what was learned: bugs hit and their fixes, render times, what the user liked or changed, and new reusable sets, poses or captions. Keep the skill short; replace outdated lines instead of piling on. Also append the video's line to `LOG.md`. Never repeat a location. Rewrite the story so it needs a new one.

## Voiceover (ON for video 5; multi-voice cast, good voices)
- **Video 5 has voiceover ON (user, Dec 1).** Use a multi-voice cast (never a single voice) and make the voices good: natural, different ages and tones, no robotic read. Later videos: voice only when the user says so.
- Voices come from ElevenLabs in the built-in browser. If the user hasn't bought a plan or isn't signed in, stop after the plan and the cast table and ask; never buy anything and never use a cheap robotic voice as a stand-in.
- **If a video uses voices, the plan must include a "Voice cast" table before any audio is made:**
  - **How many voices** and who each one is (narrator, lead, crowd members, a kid, a grandma…), with an ElevenLabs voice name and settings for each. Use different ages, genders and tones so they're easy to tell apart.
  - **Script per voice with timestamps:** who speaks when, which lines overlap (crowd gasps, whispers, several people reacting at once), and which lines are inner thoughts vs spoken aloud. Example for "everyone hears your thoughts": one inner-thought voice, then 4-6 strangers reacting together ("wait…", "did you hear that?", "what?!"), then the lead's panicked thought.
  - **How it fits together:** the order and overlap of lines, the volume of each layer (the main line on top, crowd layers 6-10 dB lower and panned left and right), music ducked about 6 dB under speech, reverb or filter for thoughts (thoughts: dry, close and slightly filtered; spoken: room tone).
  - **How captions show it:** each speaker gets a caption color or label, and thought lines are italic.
  - Credits estimate (characters across all lines) before generating.
- Generate each voice's lines in ElevenLabs (built-in browser, where the user is signed in), one generation per voice with all of that voice's lines, so credits aren't wasted. Never buy or upgrade plans yourself; the user will buy a plan.
- Writing style for narrator lines: connected sentences of about 2.3 words/s. Make a ~12 s test first and get the user's OK on the cast before doing the full script.
- Getting audio out: fetch() on the blob URL fails. Record the audio element with captureStream() + MediaRecorder (webm/opus), base64 it into a window variable, and pull it out in ~16k-character chunks with a hash check every 1000 characters, then decode with ffmpeg.

## Music
- The music must match the video's mood. The latest target is the koncepts.studios reference (see "Captions and vibe"): an emotional, melodic solo string line over a light bed, low booms only on big beats.
- Never use bouncy piano arpeggios, kicks or arcade bleeps on emotional stories. Video 002 went out with `kit/002/music_calm.py` (66 bpm warm bed: felt piano, pad, sub bass, soft pulse that drops on sad beats).
- Normalize to about -15 LUFS (`loudnorm=I=-15:TP=-1.5`). Plan the music's arc against the scene table before writing it.

## Captions and vibe (user's reference: koncepts.studios "what if the world was ending in 24 hours?")
Match this style on every new video:
- **No voiceover.** The story is told by on-screen text plus music.
- **Captions:** 2–4 word story beats ("Everyone panicked.", "Then, slowly…"). Large bold upright serif (not italic), white, with a soft drop shadow and **no backing box**, centered in the upper third just under the HUD (≈ y 330–420 on 1080×1920). **Centre on x = 540 exactly (`anchor="ma"`, x = W/2). NEVER offset text left: the user hates captions sitting left of centre.** Keep each line ≤ 760 px, and shrink the font or break the line if it's too wide. Check every section in code: the left and right margins (`bbox[0]` vs `W - bbox[2]`) must match within 4 px, and the screenshot sheet must show a centre line at x = 540. Each beat stays up for 2–3 s. Ellipses carry the pacing.
- **Title:** "What if …?" in big white serif with the key phrase in warm yellow, stacked over 3 lines at the top for the first ~2 s.
- **HUD:** small yellow bracket tag at the top (e.g. `[MAYBEVILLE]`), a small-caps label ("IMPACT IN"), a big bold serif countdown that ticks every frame, and one small caps stats line under it ("8,231,000,000 PEOPLE · 1 LAST DAY"). Top-left, inside the safe zone.
- **Look:** one strong color mood per video (the reference uses saturated red/purple night with neon screens), dense crowds, simple smooth characters, a recurring visual motif (a street violinist playing through the chaos).
- **Music (example, video 003+ must still pick its own unique style per §2):** emotional and melodic, led by a solo string/violin line (mid-heavy, little bass, about 80 bpm, D major/B minor), with low booms only on big beats. Ideally the music comes from something in the scene, like the violinist. A synth violin sounds cheap, so use a real recorded or licensed track when possible.
