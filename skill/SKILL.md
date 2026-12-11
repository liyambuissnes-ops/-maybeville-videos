---
name: "maybeville-video"
description: "Make a Maybeville 3D \"what if\" Short (Blender + Python), check it for bugs in 5-second sections, then publish via GitHub + Metricool."
---

# Maybeville video

Channel: **Maybeville** (@maybevilletv). Style: ONE locked look called Reel style or Round (see 3m): simple round-headed people with expressive faces, one warm-lit room, mostly still camera, serif italic subtitle line, a small top-left label, emotional twist or reveal, end card with a send/tag action. "What if" is one voice, not the only one (see 3l). Two formats:
- **Story** (main series): one person the viewer knows, one situation or rule, 5–6 scenes, a visible build (counter optional), twist or reveal.
- **Fixed camera** (a common choice, not mandatory; the user wants the STYLE locked, not the camera, Dec 3): one locked shot that changes over time jumps. 003 got 1.2K views and the best US share (33%) but only 40% stayed at 51 s. Every video: 30-35 s, one visible character to follow, a premise in any voice from 3l, and the end-card action from 3k.

The reader has ADHD: lead with the next action, short numbered steps, restate progress each turn.

## 1. Get the kit
1. `add_repo` liyambuissnes-ops/-maybeville-videos with push access, then clone it (depth 1).
2. `pip install --break-system-packages bpy` (Blender as a Python module).
3. Kit lives in `kit/`: `scene_lie_dollar.py` (scene + characters + animation), `overlay_lie_dollar.py` (text, HUD, pops, phone UI, end card), `vfx.py` (punch zooms, edge flashes, whoosh cuts, grade, grain), `sfx_lie_dollar.py` (generated music bed + SFX). Copy and adapt them for the new topic; never edit video 001's copies.

## 2. Keep every video different
The LOOK is locked (3m); the story, people, places and music change every video so no two videos feel the same. **The user hated it when video 002 reused ALL of 001's places (coffee shop and street walk). Reusing some places is fine; reusing all of them is not.**

Hard rules:
- **Read EVERY row of `LOG.md`, not just the last 3.** Before planning, list every location already used.
- **Reuse some places, never all of them (user, Dec 2).** A video does not need all-new places. It may bring back an earlier place, but at least half of its places must be new, and the hook set and the twist set must not both be copies of the previous video's. A reused place gets a new camera angle, light, time of day and props so it reads as a different scene. A returning place (like the coffee shop) helps people recognise the channel, so use it as a side set, never as the main set of the video.
- **Pick a NEW lead character** each video. The blue-shirt guy is retired as lead.
- **Change the color mood and time of day** from the previous video.
- In the plan you show the user, add a **"Why it's different" line** that names each location, marks it NEW or REUSED (with what changed), and confirms not all of them are reused.
- Before rendering, compare a frame from each section against a contact sheet of the last 2 videos. If the whole video looks like the same places as before, redesign the extras.
- **Mix of old and new places.** Used so far (see LOG.md): reuse a few with a new look, and fill the rest with fresh options: school/classroom, park with a fountain, arcade, rooftop at sunset, supermarket aisle, hospital room, bus or subway, beach, bedroom at night, train station, basketball court, diner booth, laundromat, bridge over a river, hilltop overlooking Maybeville.
- **New props and characters** for each story (not always cup + phone; not always the blue-shirt guy as lead). Vary hair, clothes, ages (kids, grandparents), pets.
- **Camera:** still by default (the reels mostly do this), medium-wide with the whole body visible (3j). A slow push, drift or cut is fine when the story needs it: the style is locked (3m), the camera is not. Close-ups only for the hook and the twist.
- **Vary weather and time:** rain, snow, fog, night with streetlights, golden hour.
- **Colour mood:** the same family every video (a warm practical light against a cool window fill, 3m). Time of day and weather may change; the palette family, caption font and label style do not.
- **Unique music and sound every video (user rule).** Never reuse the piano + kick bed from 001/002, or any earlier track.
  - Each video gets its own genre, instrument set, tempo, key and mood. Examples:
    - lo-fi Rhodes at 80 bpm
    - music-box pluck
    - synthwave arpeggio
    - acoustic guitar
    - orchestral strings swell
    - marimba / kalimba
    - 8-bit chiptune
    - ambient pads + soft clicks
    - jazz brush drums
    - taiko percussion
  - Change the signature SFX set too (whoosh, chime and boom sounds).
  - Synthesize it fresh in numpy with a new seed and new patterns. Don't copy an old sfx script without rewriting the music section.
  - Name the music style in the plan, and check it isn't in LOG.md.
- After each video, append one line to `LOG.md` in the repo: video number, title, locations, props, lead character, time/weather, **music (genre, instruments, bpm, key)**, color mood.

## 3. Hook and Shorts safe zone (video 001: only 34% stayed to watch)
- **Flash-forward hook:** the first 1 s shows the person already in the emotional moment, moving (a gesture, a breath, a glow), with the stake in the subtitle. Never open on an empty wide shot or a text poster.
- A sound cue or music on frame 1; the small MAYBEVILLE label within the first 3 s (3k). No huge title.
- **Safe zone (1080x1920):** YouTube's UI covers the bottom ~560 px (channel name, title, Remix/Share), the right ~170 px (buttons) and the top ~230 px (status bar, search). Captions at **y = 1050-1250**, **dead centre on x = 540 (W/2)**, max width **760 px** (so x 160–920; that clears the right buttons without shifting anything left), 64-72 px with a soft dark backing. Counter/clock at **x >= 60, y = 260-480**. Pops inside x 120-880.
- **Centering check (every section):** on the screenshot sheet, draw a thin vertical line at x = 540. Measure each caption's left and right margins from the frame edge in code (`bbox[0]` vs `W - bbox[2]`). They must match within 4 px, or fix the overlay before going on.
- Check every overlay against the safe zone on the screenshot strip before rendering a section: send a sheet with one frame per section, forbidden zones tinted red, caption band outlined.
- User preference (video 002): captions sit a bit lower, centred on **y ≈ 1255** (two lines still end above y 1360). **Always centre every caption, title and end-card line on x = 540 exactly (`anchor="ma"`/`"mm"`, x = W/2). NEVER offset centred text left to dodge the buttons: the user hates captions sitting left of centre. If a line is too wide, shrink the font or break the line instead.** Measure with `textbbox` (it includes the stroke/shadow), keep each line ≤ 760 px, and make the backing box symmetric around x = 540. Break lines by hand at natural points (`|` in the caption string). In close shots, nudge a floating number right if it collides with the counter.
- Hook recipe (Reel style, Dec 3): the old crop-push, red pulse, white flash and boom recipe is retired. Open on the person already moving in the warm room, with one small glow or light change, a soft sound cue and the subtitle line; keep the subtitle in the same position into the story.
- Text-only fixes never need a 3D re-render: keep raw frames (`sN/`) and re-run the overlay (all sections in parallel, ~5 min).

## 3a. Clickable thumbnail (click-through rate was 11.8%; needs to go up)
- **A thumbnail is a designed poster, never just a frame with a caption** (user, Dec 1: frame-style thumbnails look generic). Research (Dec 1, YouTube Shorts search for "what if" animation): the one that stood out was a poster, not a frame. Most others, including the zenith.whatif and atlasofif reference channels (tiny, 2-22 subs), were plain frames. Recipe:
  1. **Headline block:** 2-4 huge words in a heavy sans, white with ONE keyword in yellow, thick dark outline or shadow (e.g. "WHERE IS **EVERYONE**?"). Up to ~5 words total.
  2. **Stakes pill:** a small red rounded tag under the headline with the number or stake ("DAY 30. ALONE.", "0 TAPS", "-$43").
  3. **One hero character, centred and front-facing**, big, with a readable emotion (shock, sadness, fear). Symmetrical composition.
  4. **Show the rule as a graphic device**, so the "what if" is understood without reading: dotted ghost outlines of missing people, a glowing counter over a head, gold hands, a red DECLINED stamp, a number on a forehead.
  5. **Simple background:** a dusk or night gradient or a blurred, darkened set. No clutter, no small text, 2-3 colours plus one pop colour.
  6. Optional: a HUD element (counter or timer) in the same style as the video, so the thumbnail and video feel like one brand.
- Keep the hero and the headline inside the middle area (y ~400-1400) so it still reads when cropped; the headline can sit higher on the thumbnail than captions in the video because the feed UI does not cover thumbnails.
- Render it in Blender in the Round look (the hero posed for the poster, not a frame grabbed from the video), then add text in Pillow. Two options per video: one showing the setup's tension, one showing the twist.
- **NEVER put the poster in the video as frame 1** (user, Dec 2: 004 opened on the text-filled thought-bubble poster and kept only 25.4% stayed-to-watch, the worst of all videos; the user hated it). Frame 1 is always the moving hook: a face, motion and the counter. The thumbnail is set separately (Metricool `videoThumbnailUrl`, or the user uploads it in Studio). Export `thumbs/NNN-thumb.png` (1080×1920) and a 1280×720 version.
- Show the user 2 options in the plan.
- At publish: set the thumbnail through Metricool if it supports one. If not, tell the user: YouTube app → Edit → thumbnail → upload. Then check that Studio shows it.
- Log the click-through rate after 48 h.

## 3c. YouTube Shorts compatibility check (MANDATORY: in the plan, and again before publishing)
Everything is made for YouTube Shorts. Check it with tools, not by eye, and write "Shorts check: passed" (with the numbers) in the message to the user. Any failure is fixed before the user sees the video.
- **Format (check with ffprobe on the final MP4):** 1080x1920, exactly 9:16, H.264 + yuv420p, AAC audio, constant 24-30 fps, duration under 40 s (channel rule; Shorts' own limit is 3 min), file ideally under ~50 MB. No black bars, no letterboxing. Audio loudness about -15 LUFS, no clipping, no silent second.
- **Captions and HUD (check on every section strip):** inside the Shorts safe zone so the YouTube UI never covers them. Horizontally centred at x=540, never wider than ~760 px; nothing in the right-side button column (x > ~940) or the bottom area with the title, channel name and music (y > ~1500); nothing in the top ~220 px. Big enough to read on a phone (body captions >= 56 px, hook text >= 80 px), high contrast, 2-4 words, on screen >= 1 s. Draw the safe-zone box on one test frame and look at it.
- **First second:** the hook is visible in frame 1 (no fade from black, no logo intro), because the feed autoplays and decides in about 1 s.
- **Thumbnail:** design it at 1080x1920 with the subject and 3-5 words of text in the middle area (y ~500-1300) so it still reads when YouTube shows it smaller or cropped (search, channel page, homepage). In the Shorts feed itself the thumbnail is not shown, so the hook frame matters more.
  - Custom thumbnail upload for Shorts is only for YouTube Partner Program channels, verified, and only in YouTube Studio on a computer (as of 2026). Check if Maybeville has it; if not, pick the strongest real frame of the video (a face with the counter, never a text poster) with the frame selector in the YouTube app or Metricool's `videoCoverMilliseconds`.
  - Tell the user exactly which method applies and the steps, in one line.
- **Post settings:** title under ~60 characters with the hook, #Shorts and 2-3 topic hashtags, not made for kids, category Film & Animation, no copyrighted music.

## 3e. Emphasis and emotion (user, Dec 1: our lines read flat and bland)
The target is the feeling of the user's reference videos: a line is performed, not stated. Write every title, hook, caption, thumbnail and voice line in fresh wording made for that video; never reuse example phrasings, including the user's.
- **Stress, don't shout.** Each line has one or two words that carry the weight (the stake, the twist, the number, the feeling). Only those get emphasis. A line with every word stressed reads as noise.
- **Titles and hooks:** the opener and the stake word are capitalised, so the eye lands on them first. The question should sound like a dare or a worry, not a quiz.
- **Captions:** the stressed word is larger, in the accent colour, and lands on its own beat with a quick pop. Everything else stays white and calm, so the contrast does the work.
- **Rhythm:** short beats; a pause ("…") right before the turn; the heaviest moment gets one word alone on screen. Prefer words with weight over neutral ones.
- **Voice:** mark stressed words in the script in CAPS and put line breaks where the breath goes. Choose a voice and settings that sound like someone telling a story they care about (warmth, small rises and drops), not someone reading. Before writing, re-listen to the user's reference clips if they are in the repo (`refs/`) and match their pacing and energy, not their words. If a stressed word comes out flat, regenerate that line.
- **Check before the user sees it:** say each line in your head in a monotone. If it still works flat, it isn't written with feeling yet; rewrite it.

## 3f. Agree on the choices with the user BEFORE writing the plan (user, Dec 1)
When this skill starts a new video, first ask the user a short round of questions (AskUserQuestion, 2-4 at a time, recommended option first) so you agree on things instead of guessing. Cover at least:
1. **Idea:** pick from 3 ideas written in different voices (3l), or their own. Ask for reel premises they like.
2. **Voiceover:** captions only, or add a voiced test? Ask it every video, never assume, never push.
3. **Mood/colours and music style** (2-3 options each).
4. **Hook style and ending** (which twist feels right).
5. **Anything to change from the last video.**
Write the answers at the top of `plans/NNN-plan.md` under "Agreed with the user". Do not ask what the skill already answers.

## 3g. It must be a real ANIMATED video, and the numbers must make sense (user, Dec 1: "it just ran only pictures", "the numbers don't make sense")
- **Animation gate before showing anything:** every section is rendered as real frame sequences with characters, props, crowd, rain, lights and camera moving. A still image with text over it is a FAIL. Check with code: diff 5 evenly spaced frames per section; if consecutive frames are near-identical or the poses are the same, it is a slideshow: fix it. Send a short **preview MP4**, not only stills, and say how many seconds it plays and what moves.
- Every character has idle motion (breathing, blinks, head turns, weight shift) and every action has movement (walk, reach, react). Backgrounds have life (rain, traffic, crowd, flickering light). The camera moves slowly on every shot (push, drift, orbit) unless the plan says fixed.
- **Numbers (counters, clocks, ages, money) must be consistent:** write a number table in the plan (time → value) and check every frame against it. Counters change only when the story says, never jump backwards, and the number in the caption, the HUD and the thumbnail match. Totals add up and ages match the visible character. Before the final cut, list every number on screen with its timestamp and check each one.

## 3h. Character style = Round people, NOT blocky 006 and NOT soft clay (user, Dec 3, replaces the Dec 2 blocky rule; earlier note: "drop the Play-Doh look, I hate it, it's eerie")
The approved people are Round people built by **`make_round_char` in `kit/round/common.py` (built Dec 3, reuse it, never rebuild it per video).** Body = solid toy shape measured on tinyplanetlab frames (D = head diameter): wide rounded-box sweater torso (~1.2D), big puffed shoulders, thick tube arms (~0.33D) and legs (~0.42D), hands with 4 fingers + thumb, short thick neck, small ears, chunky rounded shoes. **Never thin stick limbs** (user, Dec 3: "the bodies are the issue"). Face: flat dark oval eyes (no shine), thick short brows, simple mouth. **Expressions in the kit:** neutral, happy, smile, softsmile, sad, surprised, worried, sleepy, laugh (open mouth + teeth), joy (^ ^ closed eyes), cry (tears), talk (`talk_weight(f, ranges)` mouth flaps), whistle. Options: `hair_style` short/bun/long, `head_scale` (kids 1.25-1.35), `top_pattern='plaid'|'stripes'`, `collar`. **Retired looks:** blocky 006 people, soft clay 002/004. Per video change only colours, hair, clothes, height, age details. Add a new part to the kit once (dog, curly hair, glasses) when a story needs it. `kit/round/test_bodies.py` renders a lineup to check bodies.

## 3j. Reference look: slimmer people, wider shots, quieter text (user, Dec 2: "our characters are too thick or the POV is just too zoomed in")
The user's favourite reels (tinyplanetlab, badger.animation, noregretanimations, blockwhatif_, weirdsecrett_) share these traits. Build to them; they apply on top of 3h (the Round people).
- **Shot size:** default is a medium-wide or wide shot. The whole body and a good part of the room, street or hallway are in frame. Characters fill about 25-40% of the frame height, with feet, floor and background depth visible. A close-up (face filling the frame) is allowed only for the 1 s hook and the twist, never for the main story. Never push the camera into a face or chest for a whole section.
- **Camera:** eye or chest height, slightly high for crowds, with leading lines (hallway, sidewalk, rows of people) and a slow drift or push. Prefer one clear subject plus layered depth: foreground object, subject, background figures.
- **Proportions:** OUTDATED (Dec 2 "slimmer" note). Use the solid toy body in 3h; the user rejected thin limbs on Dec 3.
- **Light and set:** warm practical lights (lamp, window, street light) against a cooler fill, soft long shadows, a fake haze for depth (a gradient or glow, never a volume). Fill sets with small props, rugs, curtains, wood floors, signs, crowds layered at different distances.
- **Text:** smaller than ours. A serif caption in one or two lines, one accent-coloured power word, placed in the safe zone. HUD counters are small labels in the left margin with a tiny unit line (for example a count with its caption underneath), not a big number. One caption line at a time, written as short spoken sentences.
- **Limit of this note:** it comes from still frames of seven reels, not their motion or timing. Match pacing from the reels' running times when the user shares them.
## 3i. Usage estimate at the start (user, Dec 2)
Before asking for the GO, tell the user roughly how much of their weekly Claude usage this video will use, so they can choose to run it now or later.
- **What costs usage:** model turns (more on Opus than Sonnet), images looked at (test frames, strips, contact sheets), long tool outputs, and re-reading the long conversation on every turn. Blender renders run on the cloud machine's CPU and cost almost no usage; they only cost time (about 11 s per frame, 840 frames, 2.5 h).
- **How to estimate:** count the planned steps by model, the image checks (about 3 test frames + 1 strip per section + the final contact sheets) and expected fix rounds (assume 1-2 per hard section). Compare with the last finished video in `LOG.md`, where the measured usage was logged (use the explain-usage figures: requests, share by group), and scale.
- **Say it in one line with a range and the biggest cost,** with 2 options when there is a real trade-off, for example: "Estimate: about X-Y% of your weekly usage, most of it the Opus sections; renders are free. Cheaper: all Sonnet, about A-B%, more bug risk."
- **Be honest about the limit:** Claude cannot see the exact weekly allowance or what is left, so call it a rough range and point the user to their usage screen in Settings. Never present it as exact.
- After the video, log the measured usage (requests, tokens, model split) in `LOG.md` next to the estimate so the next estimate improves.

## 3k. Make viewers act: likes, comments, shares, follows (user, Dec 2, from YouTube Studio data)
Studio data (Dec 2): 4 Shorts, 3.9K views in 28 days, 7 subscribers. Stayed-to-watch: 001 42%, 002 62%, 003 40%. Views come from the Shorts feed in one burst of a few hours, then stop. Likes are about 1.3% of views, comments 1-3 per video, shares 0, subs +1 to +4. 93-98% of viewers are new. People stay but do not act, so the fix is in how each video asks and who it is about. These are hypotheses: measure each new video against 002 and log the result.
- **End card = one easy action tied to a person.** Not an abstract question ("Would you want this world?"). Use a send or tag prompt that fits the story, written fresh each video (for example, send it to someone it fits, tag who it reminds you of, answer with one name).
- **Channel name on screen early:** a small MAYBEVILLE label in the first 3 seconds and on the end card, so new viewers know who made it.
- **One person to follow, with a human angle** (family, loneliness, small acts of care). A lead with a visible feeling beat spectacle: 002 (lead) kept 62%, 003 (no lead) kept 40%. The user's favourite reels got their numbers by pointing at someone the viewer knows (a dad, a mom, a counter of love or time).
- **Hook promises the emotion:** frame 1 shows the person already in the moment, with the stake in caps (and the counter, if the video has one).
- **First comment:** set `firstCommentText` in Metricool with an easy one-line question (a single name, a single word), different each video. Tell the user to reply to every comment in the first hour.
- **Measure after 48 h, log in LOG.md:** likes per view, comments, shares, subs, stayed-to-watch. Compare with 002 (62% stayed, 1.3% likes). With so few videos, treat one result as a hint, not proof.
- **Not promised:** none of this makes YouTube show a video to more people by itself; it improves how viewers react once they see it.

## 3m. ONE channel style: "Reel style", also written "Round" elsewhere in this skill (user, Dec 3). The name stands for the whole look below, not only round heads. The style is locked; the camera is not. This replaces every older look rule in this skill.
Why: the user fears that switching looks between videos hurts the account, and the simple reels get the likes and views (monetisation) while our heavy renders cost too much. People connect to the emotion, not the visuals. So: one look, cheap to render, with care for the details people notice.
1. **Never switch looks.** Retired: blocky 006, soft clay 002/004, the low-poly toy town. Every new video is Round. Old videos are only re-rendered if the user asks.
2. **Reference reels (the target):** tinyplanetlab "How your mom said I love you without saying it", "When your mom said just one more picture", "What your little sister does after you move out (part 2)", and the big-brother controller that was not plugged in (named by the user; not studied by Claude yet). Frames studied Dec 3: simple people with no face detail, a warm lamp against a cool night window, wood-and-colour room, one set, still camera, a sentence subtitle at the bottom and a small top-left label with a list number and an age.
3. **People:** Round (3h): simple round heads, simple bodies, expressive faces. Not as bare as the cheapest channels: quality comes from the details below.
4. **Details people notice (spend the effort here):** warm practical light (lamp, window, screen glow) against a cool fill; one meaningful prop per beat; a believable phone camera or phone screen whenever a phone is on screen; one small VFX at the emotional beat (glow, sparkle, dust, screen light); clean, readable lettering.
5. **Cheap by design:** one set per video, usually a still camera (a slow push or drift is fine), flat matte materials, no volumes, no second passes, EEVEE test first (5b). The plan states the measured seconds per frame.
6. **Text:** one bottom subtitle line (serif italic, one short spoken sentence at a time, one accent word) and one small top-left label (list title, number, age), all inside the safe zone (section 3). No big HUD numbers.
7. **Story:** the 3l formula, a person everyone has and a hidden act of love; the caption ends with a question plus "Send this to..." or "Tag..." and the first comment is set via Metricool.
8. **Check before the user sees it:** put one frame next to a reference-reel frame and fix the biggest gap in light or detail first.
9. **Models (cheap by design):** an Opus worker builds the character kit once (3h); after that Sonnet builds everything (scenes, overlays, music, encodes). Opus returns only for a new character's face, or a two-body contact shot that Sonnet fails twice.
10. **Cost:** the plan states the measured seconds per frame and an honest usage range before the user says go (3i). A video that cannot be built cheaply in this look is simplified, not built heavy.

## 3n. Quality bar: "detail in everything" (user, Dec 3, from the littlenostalgiahub dad's-whistle reel and tinyplanetlab)
The user: "it doesn't have to be 4K but the detail is there". Every frame must look rich and finished. Reference demo: `kit/demo_whistle/scene.py` (night fair, 5 s) — copy its helpers (`shared_sphere`/`inst` bulbs, `sag` wires, `text` signs, `mat_pattern` stripes/plaid, haze cards, bloom + grade).
1. **Layers of detail in every set:** foreground props, subject, mid-ground set pieces, background crowd, sky/backdrop. Never a flat empty wall or empty sky.
2. **Set dressing checklist (pick 6+ per set):** string lights or practical lamps, signs with real words (Georgia Bold text objects), striped or patterned fabric (awnings, rugs, curtains, plaid shirts), shelves of small colourful props (plushies, bottles, balls, cups), bunting/flags, plants, hay bales/barrels/bins, picture frames, a balloon or one moving accent object.
3. **Sky and light (the biggest quality jump):** a real gradient sky (gold at the horizon -> peach -> rose -> soft blue at the top), a low sun disk, soft low clouds near the horizon, distant hills or skyline, 1-2 faint haze cards for depth (alpha <= 0.2, never milky). Golden hour = sun BEHIND the scene for rim light plus a warm soft key from the front and a cool soft fill. Night = warm practicals against cool blue.
4. **Glow:** compositor Bloom (Glare node) on bulbs, lamps, sky; emissive bulbs that twinkle slightly.
5. **Colour grade:** saturation about 1.08 and contrast about +5 in the compositor; AgX Punchy. Too much turns skin orange (seen Dec 3): check skin stays natural peach.
6. **Depth of field:** camera DOF on the subject (f/2-2.8) so the background crowd and lights go soft, like the reels.
7. **Life:** crowd walking at different distances, bulbs twinkling, balloon bob, ferris wheel turning, slow camera push. Never a frozen background.
8. **Ground:** a textured surface (noise colour variation + small bump) in a light warm tone, not dark brown.
9. **Check:** before rendering in full, render ONE frame and compare it with a reference frame for sky, light, colour and density; fix the biggest gap first. EEVEE does all of this at about 3-5 s per frame on the user's PC.

## 3l. Idea method: a loose guide built on the reel formula (user, Dec 2)
The user's favourite reels (tinyplanetlab, key.to_hope, littleworlddxx and others; links and premises are in the Obsidian note "Maybeville Brain" and the Notion page "Reference Reels and Accounts") share one formula. The channel is Maybeville, so it can speak in many voices; "what if" is one of them. None of these steps is a must: break any if the idea is better.
1. **A person everyone has** (mom, dad, sibling, grandparent, pet).
2. **A small thing you did or took for granted.**
3. **A hidden act of love you only see now** (what they did that night, every night).
4. **One tiny specific detail** (every snack paid for, until Thanksgiving).
5. **A voice:** what if / pov "you" / told by an object (hallway, wall) / what they did while you were gone / Part 2 of a series.
6. **A visible build** scene by scene. A counter is optional (the reels have none).
7. **End with a line that sends the viewer to their own memory,** with a tag/send prompt, then loop to frame 1.
8. Big universal hypotheticals are allowed too when the feeling is big (a long snowfall, a last day), still ending with a prompt.
- **Ask for reel premises** at the start of an idea round; present 3 ideas in different voices.
- **Kill an idea that is only a small mechanic** (a number that runs out, taps, words left) with no person and no hidden act of love behind it.
- Variety rules (section 2) still apply: new lead, new places, new music, new mood.

## 3b. Plan before building, and get a GO from the user
- **Never start building until the user says "go".** Send the plan first, then stop and wait. If the answer is "not now", log the idea in LOG.md as "idea, not made" and stop.
- The plan shows how the video will look:
  - a "Why it's different" line
  - a section table: section (5 s) | on screen | caption | **Opus or Sonnet** | why
- **Plan the WHOLE video before anything is built**, in `plans/NNN-plan.md`, committed to the repo so any chat can pick it up: the idea and why it should perform; the first-second hook (exact frame); the style (sets, lead and cast, color mood per section, camera per section, music, SFX, thumbnail options); the counter/HUD; every caption; the loop ending; the voiceover decision (below); render time; and the model for every section.
- **Voiceover:** decided per video in the 3f question round. Do not make voice audio unless the user says yes.
- **Model split, based on what each has proven it can do:**
  - **Opus builds:** the idea and the full plan; every NEW set and NEW character (proportions, faces, clothing details); the hook section; camera moves and composition; two-body contact (hugs, bumps, hand on shoulder), IK with props; crowds; mirrors/reflections; the twist section; any section that failed the bug gate; the independent bug review of high-stakes sections.
  - **Sonnet builds:** sections that reuse an approved set and character with simple poses; locked/fixed cameras; re-renders after a fix Opus specified; Pillow overlays (captions, counter, title, end card); music and SFX synthesis; the voice test, mix and loudness; ffmpeg encodes and contact sheets; thumbnails from an approved frame; LOG.md, commits, Metricool scheduling (after the user's yes).
  - If Sonnet hits the same visual bug twice, stop and hand the section to Opus.
- Put the model on every row of the section table so the user can see the split before saying go.
- **Render settings (Round look, 3m):**
  - Render size and samples: see section 5b (one rule). Use albedo and normal denoise passes.
  - Smooth shading only on the round heads; hard edges elsewhere. Bevel ≤0.01 or none.
  - Materials are flat and matte with one subtle colour variation; no noise textures or bump maps (they cost render time and read as dirt or clay).
  - Sun angle 0.4°, AgX Punchy colour transform; the light is the style (3m).
  - Saturated colors plus detail objects (trim, signs, tiles).
- Write a scene table (time, action, caption, counter value) and show it to the user. Every caption must be **shown** by the action on screen (phone call = phone at ear, sip = cup at mouth).
- Hook: the premise in one of the 3l voices, with the stake or the recognisable moment on screen. End with a send/tag prompt that invites comments.

## 3d. Which model to run, step by step (the user switches models; tell them when)
| Step | Model |
|---|---|
| Idea + full plan | **Opus** |
| 2 s animated clip of each new set or character + bug gate | **Opus** |
| Voiceover test (12 s) | **Sonnet** |
| Hook, twist, new sets, new characters, camera moves, contact shots, crowds | **Opus** |
| Sections that reuse an approved set/character with simple poses | **Sonnet** |
| Overlays, music/SFX, voice mix, encode, thumbnail, LOG.md, commits, scheduling | **Sonnet** |
| Any section where Sonnet hits the same bug twice | **Opus** |

Flow: start on Opus until the plan and test frames are approved → user switches to Sonnet ("do the Sonnet sections, music and overlays") → back to Opus only for Opus rows or repeat bugs. If the user prefers not to switch, Opus can run everything (costs more, fewer bugs). At the end of each step, tell the user in one line which model the next step needs.

## 3o. Build every video from a STORY FILE (user, Dec 9: target 3-7% of the week per video)
Do not write a scene script from scratch. Write `kit/stories/<name>/story.py` (room, props, cast, beats, camera, light, text) and run `tools\make_video.ps1 -Story ...` (scan, render, captions, MP4, contact sheet in one command, 0% usage). Read `kit/stories/README.md` first; it lists every key. Claude makes the sound (`sound.wav` in the story folder) per video. Custom code only in the story's `extra()` / `per_frame()` hooks, and anything reusable goes back into `kit/library`. One `-Still` look check, one contact-sheet check, max 2 fix rounds.

## 4. Build in 5-second sections
**No still-image test renders (user, Dec 2).** Never send or wait on single test pictures. Render the real animation right away: each 5 s section is rendered straight to its full frame sequence (120 frames) at the final settings, then encoded to a short preview MP4 plus a contact sheet. Review that (visual bug gate 4b, animation check 3g), send the user the preview MP4, and re-render only the frame ranges that failed. For a brand-new set or character, the first render is a 2 s animated clip (48 frames) of it moving, never a still. Stills are only for internal debugging by Claude, never shown to the user as the test. Do not wait for approval before rendering the next section when the previous one passed the gate; send each preview as it finishes and keep going unless the user asks to stop.

## 4b. Visual bug gate (MANDATORY before the user sees anything)
**Bug guard first (Dec 11):** every story must scan clean before any render: `tools\bug_check.ps1 kit\stories\<name>\story.py` must print OK (pops=0 clips=0 room=0 poses=0). `make_video.ps1` and `join_shots.ps1 -Render` run the same scan and refuse to render on any finding; never pass `-AllowClips` or `-SkipScan` without telling the user which finding and why. A new or changed move goes through `tools\kit_audit.ps1 -Only <stories>` and must be OK in `plans/AUDIT.md`.

The user must never be the one who finds a visual bug. Nothing goes to the user (test frames, strips, previews, final) until every check below has been done by looking at the actual images, and the result is stated in one line ("Bug check: passed, 12 frames looked at").

1. **Look at every frame yourself.** Open each test frame, and for a finished section a contact sheet of at least 1 frame per second PLUS the first and last frame of every camera move and cut. Do not judge from the script; judge from pixels. If you cannot open the image, do not send it.
2. **Checklist, tick each one per section:**
   - Camera: not inside a wall or prop, no object blocking the subject, subject framed (head not cut off, not too small), nothing sliding through the camera.
   - Characters: head direction right (+x = down), eyes and mouth visible, no limbs through the body, hands touching held props, feet on the ground, no two bodies overlapping, wrong-scale or floating pieces.
   - Props: phones, cups etc. visible, in the hand, facing the camera, not floating or clipped. Doors, lids and anything that opens swing the correct way (check the hinge side).
   - Surfaces: no noise blotches on big flat surfaces, no black or fully dark areas, no blown-out white, no flicker or popping between neighbouring frames.
   - Text: captions centred at x=540, inside the safe zone, not over glowing props or faces, readable, spelled right, numbers and clocks agree with the action.
   - Continuity: the same character looks the same in every section (clothes, hair, size); set objects do not appear or vanish unexpectedly.
3. **Motion check:** render or view frames at least 4 apart across any fast move (fall, door, camera push, age change) and compare consecutive ones for popping, jitter, snapping or teleporting.
4. **Reference compare:** put one frame next to the last approved section and next to a reference video frame; fix the biggest gap first.
5. **Fix, then re-look.** Any failed item is fixed and re-rendered, and the fixed frame is looked at again. Repeat until every item passes. Never send a frame with a known bug and say "I'll fix it later".
6. **Independent check for high-stakes sections** (new set, new character, hook, anything with two-body contact, the final cut): have a second agent that has not seen the build look at the contact sheet with this checklist and list bugs. Fix what it finds before sending.
7. **Report honestly.** In the message with the strip say what you checked and anything you are still unsure about. If a limit remains (e.g. slight clipping at one frame), name the exact frame; do not claim it is perfect.
8. **Final cut:** before publishing, watch the finished MP4 sampled at 2 fps (contact sheets), listen/measure the audio per second (no silence, no clipping, voice not buried), and check the first second shows the hook.

## 5. Proven settings and fixes (lessons from video 001)
- **Speed:** create objects with shared meshes via `bpy.data` (not `bpy.ops`), pose characters in a `frame_change_pre` handler (no keyframes), `use_persistent_data = True`, render size and samples: see section 5b (one rule), 24 fps; background renders die a few minutes after a reply ends, so keep polling inside the turn.
- **Look = the user's reference videos (atlasofif, zenith.whatif), NOT Play-Doh.** Heavy rounding reads as clay. Characters follow 3h (Round, simple, no bevels). The appeal comes from detail and light, not from complex models:
  - **Textures:** flat colours with one simple pattern only where it is seen (wood floor, window frame, rug). No procedural noise on big surfaces (slow, and it reads as dirt).
  - **Lighting:** warm low sun with strong shadows, soft sky fill, ambient occlusion feel (contact shadows), slight bloom on lights; golden-hour grade.
  - **Camera:** shallow depth of field on close-ups, cinematic lenses (35–50 mm for people), no volumetric haze (a gradient or glow fakes depth).
  - **Density:** more small props (plants, signs, awnings, bikes, crates, street clutter) so frames feel lived-in.
  - Characters: the Round builder (3h), plus clothing details (collars, pockets, shoes with soles) and an expressive face.
  - Before building, put a reference frame next to a test frame and compare: edges, texture, light, depth. Fix the biggest gap first.
- **Arms/legs:** two-bone IK (shoulder→elbow→hand, hip→knee). Head rotation **+x = look DOWN**.
- **Props:** attach to the hand with `attach()`; offset props toward the camera so the hand doesn't hide them. Make phones ≥0.13×0.26.
- **Faces:** blink, smile when lying, frown/grimace, talk flaps synced to captions, worried brows (inner ends up).
- **Text overlay:** counter, clock and captions must agree (e.g. counter finishes before "By 6 PM: $43" and the clock reads 6 PM). Keep captions clear of glowing props. HUD appears after the title fades.



- **Lighting:** a cafe or shop on the shaded side of the street renders dark. Add a warm area light (≈700 W, ~3 m) near the camera, on only during that section, so it matches the sunny shots.
- **VFX look from the user's favourite reels (Dec 2; seen in single frames only, so cuts, flashes and shakes are unverified):** every shot gets atmosphere: a fake haze for depth (never a volume), soft glow around lamps and windows, soft shadows, small moving particles (dust, rain, snow). No red flash, punch zoom or whoosh cuts.
- **VFX limits:** gentle grade, soft vignette, light grain, and one small VFX per emotional beat (3m).
- **Sound (Dec 2 note):** the favourite reels were studied silently, so their real sound design is unknown. Before copying it, ask the user for a screen recording with sound. Until then keep one music bed plus a few quiet SFX placed on on-screen actions (counter tick, door, step).
- **Sound:** references use a continuous emotional music bed + few subtle SFX (ticks, chimes, whooshes). No cartoon sounds. Check RMS per second so nothing is silent.
- **Encode:** `-c:v libx264 -preset medium -crf 22 -maxrate 8M -bufsize 16M -pix_fmt yuv420p -c:a aac -b:a 192k` (keeps ~35 MB; 210 MB files stall on phones).

## 5b. Working method that held up in video #2
- Write all scenes in one script first (one `apply_frame(t)` branch per 5 s), then test, render and approve section by section. At 24 fps, section N = global frames (N−1)×120+1 … N×120.
- Per section: render the full animated section right away (no stills) → overlay → encode a preview MP4 + 8-frame contact sheet → run the bug gate → send both → fix and re-render only the failed frame ranges.
- **Render on the user's PC, not the cloud (user, Dec 3).** Claude writes the scene script and runs Blender 5.2 on the PC (`C:\Program Files\Blender Foundation\Blender 5.2\blender.exe -b -P scene.py -- main START END`). Measured: EEVEE 1-5 s per frame (cloud Cycles was 18-33 s). Tools, all Blender-only (no ffmpeg or Python install needed): `tools/make_preview.py` (preview MP4 + contact sheet), `tools/finish_clip.py` (captions + top-left label from a `text.json`, 1080×1920 MP4, plus a `_check.png`). Blender 5 notes: video output needs `image_settings.media_type = 'VIDEO'`; the sequencer uses `ed.strips`; the compositor uses `scene.compositing_node_group`.
- **ONE render setting for every video (user, Dec 2; engine updated Dec 3): 540×960, 24 fps. EEVEE first (measured Dec 3: 1-5 s per frame on the PC, 64 TAA samples). If EEVEE fails the look test (3m), use Cycles at 12 samples + denoise (about 17 s per frame on 2 CPUs).** 12 is the MAXIMUM, not a target: use fewer (8-10) when a scene is bright and clean and looks fine, and go up to 12 only for dark or noisy scenes. Never go above 12 samples or 540×960, because 720×1280 at 16 samples is about 40 s per frame and the user does not want the wait. Encode up to 1080×1920 at the end. Any other number in this skill is outdated. Start renders with `nohup … &` and poll in short loops; foreground commands over 10 min are moved to the background, and background jobs stop soon after the reply ends.
- **RENDER-TIME GATE (user, Dec 3: video 008 ran at 26-33 s per frame instead of 17 s and a single chat used about 40% of the weekly usage).** Before ANY section is rendered in full:
  1. Render ONE real frame of each set at the final settings and write its seconds per frame in the plan. The budget is 17 s per frame or less on Cycles, and the EEVEE target is about 5 s or less. If a frame is over 20 s, STOP, find the cause and fix it before the full render. Do not start a long render and then watch it.
  2. **Never use** volumetric haze, volume scatter or volume absorption in a scene. Use a cheap fake instead (a mist pass, a flat translucent plane, a fog colour in the world, or a darker background).
  3. **One render pass per frame.** No second render for a mirror, reflection or any detail. Draw it inside the main frame, or composite it with Pillow afterwards.
  4. No more than 12 samples, no 720x1280, no extra lights with large soft shadows, no glass with many bounces.
  5. If the real number is higher than planned after the first section, tell the user in one line and fix the cause. Do not keep rendering at the slow speed.
- **Cost guard for every chat and worker (user, Dec 3):** poll a render at most once every 5 minutes (use one long sleep per check, not many short checks), never print whole logs or whole files, do not re-read this skill or the plan repeatedly, and keep manager and review chats short. Start a fresh chat for each video or major task and carry the state in HANDOFF.md. Say how much of the session is used when a task is large.
- Write a `HANDOFF.md` (shot table, exact commands, bug checklist) so a different model can continue. A cheaper model handles easy sections; use the strongest model for two-body contact (hugs) and mirror/reflection shots.
- Mirror reflection: project the head mirrored across the glass plane (x → 2·x_mirror − x) for the label; make the mirror a flat metallic box with roughness ≈0.03.
- Captions: 2-4 words, one idea each, shown by the action on screen.

## 6. Final check
Run the visual bug gate (4b) on the finished MP4 at 2 fps, not 1 fps. Props hidden or floating, wrong head direction, clipping, text overlaps, mismatched numbers, pedestrians walking through key shots: fix before sending, then look at the fixed frames again.

## 7. Publish
1. Commit the MP4 to `videos/NNN-slug.mp4`, the video's scripts to `kit/NNN/`, and its line to `LOG.md`; push (end commit messages with the session's attribution lines). The remote may have new commits (LOG.md edits from other chats): fetch and rebase before pushing.
2. Public link: pin it to the commit, `https://raw.githubusercontent.com/liyambuissnes-ops/-maybeville-videos/<commit-sha>/videos/<file>`. The `main` URL is cached for minutes and can serve an old version after an overwrite. Check it returns 200 and the right size.
3. Metricool brand **8412719**, timezone America/Costa_Rica. Get the best time with `getBestTimeToPostByNetwork`.
4. Show the user the full post (time, title, description, tags, first comment, Short, not made for kids, FILM_ANIMATION) and **wait for a yes** before `createScheduledPost`. Set `firstCommentText` (see 3k).
5. Channel name, logo, banner and description can only be changed by the user in YouTube Studio.

## 8. After every video (do this without being asked)
When a video is finished, propose an improved version of this skill with what was learned: bugs hit and their fixes, render times, what the user liked or changed, and new reusable sets, poses or captions. Keep the skill short; replace outdated lines instead of piling on. Also append the video's line to `LOG.md`. If the topic forces a repeat of a used location (video 002 needed a barista and a street), say so in the plan and vary camera, lighting and props.

## Voiceover
**Order (user, Dec 1): the voice is done LAST.** Build and finish the whole video first with captions + music + SFX (that cut is always ready to post). Only after the user approves that cut: write the voice script to match the final timing, run the ~12 s voice test over the finished video, and let the user pick voice vs no voice. The plan may include the voice cast and script draft, but no voice audio is made before the video is finished. This overrides any earlier line that puts the voice test before the build.

**Voice is decided per video with the user (3f), never assumed.** If a voice is used: ElevenLabs only (the user has ~10k credits), a multi-voice cast of different ages and tones for complex stories, never buy anything and never use a robotic stand-in. The voice is always done last (see Order above).

**If a video uses voices, the plan must include a "Voice cast" table before any audio is made:**
- **How many voices** and who each is (narrator, lead, crowd, kid, grandma…), with an ElevenLabs voice name and settings for each. Make them clearly different.
- **Script per voice with timestamps:** who speaks when, which lines overlap (crowd gasps and reactions at once), and which lines are thoughts vs spoken. Example for "everyone hears your thoughts": one inner-thought voice, then 4-6 strangers reacting together, then the lead's panicked thought.
- **How it fits together:** layer volumes (main line on top; crowd 6-10 dB lower, panned), music ducked about 6 dB, thoughts dry, close and filtered, spoken lines with room tone.
- **Captions:** a color or label per speaker, thoughts in italics.
- A credits estimate, then (after the captions-only video is approved) a ~12 s cast test over the finished video for the user's OK before the full script. Use one generation per voice.
- Voice is decided per video with the user (3f). For 006 and 007 it is YES, added last, after the captions-and-music cut is approved.
- If a voice is approved, use the settings below.

Voice (approved by the user):
- ElevenLabs "Arthur - Chill Gen Z American Male", a free voice. Generate it in the built-in browser, where the user is already signed in.
- The user asked for it smoother than the default, so start with:
  - Stability about 0.45-0.55 (lower = more expressive; 0.65 sounded flat)
  - Similarity about 0.75
  - Style about 0.2-0.35
  - Speaker boost on
  - Speed about 0.95
- Use the Multilingual v2 model.

How to write the script (match the LECUDEN "What If You Could Pause Time?" reference):
- Conversational, in second person, with real feeling (see 3e): calm on the setup, leaning in on the stressed words, softer and slower on the twist. Not deadpan, not hype.
- Short sentences, with pauses between beats. No hype words; exclamation marks only if the moment truly earns one.
- About 2.3 words per second. Line up each sentence with the shot it describes.

Credits:
- Paste the whole script in one go, and clear the text box first (Ctrl+A, then Delete), because old text adds to the cost.
- Do not buy or upgrade ElevenLabs plans. The paid "Arthur - Casual Conversational" voice is off limits unless the user asks for it.

Getting the audio into the workspace:
- The workspace can't reach elevenlabs.io, and Downloads folder access was denied.
- Record the page's audio element in the page with `audio.captureStream()` and MediaRecorder (webm/opus), then base64 it into a window variable.
- Pull it out in chunks of about 16k characters. Check each 1000-character chunk with a hash, then decode it and convert it with ffmpeg.

Mixing:
- Put the voice over the music, with the music ducked about 6 dB under speech.
- Add 0.15 s of pre-roll before the first word.