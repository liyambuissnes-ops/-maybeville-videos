# BUILD BRIEF: Maybeville character + motion library (written Dec 3, 2026)

Read all of this before doing anything. Also read `skill/SKILL.md` and follow it, and `plans/HANDOFF-2026-12-03-rig.md` for history.
The user (Liyams) has ADHD: give the next action first, short numbered steps, restate where we are every message, give specific time estimates, no preamble.
**Nothing gets bought.** Free downloads only, and **ask before each download** (file name, source, size, licence).

---

## 1. What we are making
Maybeville: emotional 3D animated YouTube Shorts / Instagram Reels (30-35 s, 1080x1920), made in **Blender 5.2 with Python** and rendered on the user's PC.
Formula that wins (data below): **a person everyone has (dad, mom, sibling, grandparent) + a small hidden act of love you only see now + one tiny specific detail + a counter label**, ending with a line that sends the viewer to their own memory ("Send this to...").

Goal of THIS build: a reusable **character + motion library** so every future video reaches the quality of the reference reels at low cost (target 3-7% of a weekly allowance per video after setup).

## 2. Reference videos (study these, they are the quality bar)
Open a reel big in the built-in browser: load the URL, remove `[role=dialog]`, move the `<video>` element to `position:fixed;left:0;top:0;height:100vh`, seek with `currentTime`, then `computer zoom` region (0,0,343,609).

**The two main references:**
- Little Nostalgia, "Your dad had a whistle only you knew" (178K likes): https://www.instagram.com/reel/Dfm9-pCBygv/
- Tiny Planet Lab, "What your dad did your first night home from the hospital" (155K likes): https://www.instagram.com/reel/DfAYM0LRpcn/
- **User's screen recording (garage reel, the exact quality target):** `C:\Users\sisso\.claude\uploads\6295696c-95fd-4a28-a170-09462fb275da\abee25df-ScreenRecording_12-03-2026_17-57-28_1.mov` (1180x2556, 60 fps, 13 s). Dad in green tartan shirt kneels by a bike in a garage, son in a blue T-shirt holds a red toy truck, pegboard wall with tools, workbench, fluorescent light, painted faces (dad has a painted beard). Extract frames with Blender: sequencer `new_movie(...)`, render chosen frames to JPG (no ffmpeg on this PC).

**Same style, more references (Tiny Planet Lab, 228K followers):**
- The last time your dad carried you (847K likes): https://www.instagram.com/reel/Derp_ZHx3yT/
- Every snack you snuck into your mom's cart (673K): https://www.instagram.com/reel/De7QNYMRUrt/
- When your mom shows you a video that isn't funny (302K): https://www.instagram.com/reel/DfQpT-DxbMV/
- What your little sister does after you move out, part 2 (235K): https://www.instagram.com/reel/DepRBQ3u3hz/
- When your mom said "just one more picture" (91K): https://www.instagram.com/reel/Df0nrvruhO7/
- The controller that wasn't plugged in (76K): https://www.instagram.com/reel/Df5yNXqubgi/
- How your mom said I love you without saying it (69K): https://www.instagram.com/reel/DfIt7aax2aF/

**Same formula, smaller channels:**
- Key to Hope, "She texted love you anyway" (26K): https://www.instagram.com/reel/De-hqfaks4F/
- Key to Hope, "You dented his car at 17" (9.3K): https://www.instagram.com/reel/DfENXcFDYN9/
- littleworld, "He never told you about that night" (8.3K): https://www.instagram.com/reel/Df2g39gJIBM/

**Other styles (for comparison only):**
- What if Stories (blocky people, 15K followers), "One wish. Just for you" (25K): https://www.instagram.com/reel/De9_bHNPBEr/
- NoRegretAnimations, "148 people came to your funeral" (68K): https://www.instagram.com/reel/DfDPrfEhBM-/
- weirdsecrett_, "Jesus knocks at 3 AM, part 2" (37K): https://www.instagram.com/reel/DgdgIiMAvfj/
- weirdsecrett_, "What if heaven was real?" (7.3K): https://www.instagram.com/reel/DfO7hv0gjMF/
- blockwhatif_, "What if Jesus returned" (1.4K): https://www.instagram.com/reel/DgcMU7dpP92/
- badger.animation, "What if it snowed for 1,000 years" (350): https://www.instagram.com/reel/DgdemM7BLjq/
- Blocky channels to know: https://www.instagram.com/zenith.whatif/ (87K followers), https://www.instagram.com/atlasofif/

**What the numbers say:** smooth toy-figure "hidden act of love" reels win by about 10x (tinyplanetlab 70K-850K likes per reel). Best blocky reel seen: 25K. The story formula matters as much as the look (littlenostalgiahub has 2.6K followers and got 178K likes).

## 3. The look to match (studied frame by frame)
- **People:** stylized toy figures. Big round head, simple smooth body that is ONE skinned mesh on a skeleton (rig): soft elbow and knee bends, real fingers that grip, can kneel, sit on the floor and lean over a crib. Medium-thick limbs (NOT thin sticks).
- **Faces:** PAINTED, flat on the head like a sticker or texture: dot or oval eyes, eyelids, closed-eye arcs, short brows, simple mouths, painted beard. Nothing sticks out of the face.
- **Clothes:** fine tartan/plaid shirts, knit sweaters, T-shirts with small prints, striped swaddles. Colour + texture on the same body.
- **Sets:** a full lived-in room every video: wood floor with grain, braided rug, gingham curtains, wallpaper, wall clock, lamp, pegboard with tools, workbench, crib, rocking chair, bike with spokes. Detail everywhere.
- **Light:** soft and warm. Sky light through windows, sun shafts at dawn, warm lamp glow, gentle soft shadows, rich natural colour (skin stays peach). Never cold, harsh, milky or over-orange.
- **Camera:** medium and close shots, shallow depth of field, background people soft and secondary. The main characters get all the attention.
- **Text template (same on several channels):** small top-left label (e.g. "TIMES HE CHECKED ON YOU" / big serif number / time "9:13 PM" / "YOU'RE 1 DAY OLD"), italic serif caption centred lower-middle, one accent word in gold.
- **Sound:** soft music bed plus scene sounds (crowd, steps, actions).

## 4. How to build it (free, no purchases)
1. **Base bodies:** propose the free CC0 **Quaternius Universal Base Characters** (https://quaternius.com/packs/universalbasecharacters.html , https://quaternius.itch.io/universal-base-characters). FBX only if the .blend costs money. Ask the user before downloading (file, size, licence). If the user declines downloads, build the rigged base mesh in Python (mesh + armature + `parent_set(type='ARMATURE_AUTO')`) and warn that this is the riskiest part.
2. **Adapt them to the reel look:** bigger round head, toy proportions, check the fingers are rigged (add finger bones if not). Make: adult man, adult woman, kid (scale + head ratio), baby (simple swaddled baby is fine), grandparent.
3. **Faces:** a painted face texture set on the head (eyes, lids, brows, mouth, optional beard), about 10 expressions: neutral, smile, laugh, sad, cry, surprised, worried, sleepy, eyes closed, talk mouths (2-3 shapes). Swap per frame.
4. **Hair:** about 6 styles (short, bowl, bun, long, curly, bald/gray), as simple smooth caps.
5. **Clothes:** materials/textures on the body (tartan, knit, plain, print, pajamas, dress). Procedural tartan already exists in `kit/remake_whistle/scene.py` (`tartan()`).
6. **Motions, built by Claude in code** on the rig (bone keyframes + Blender IK constraints so hands reach targets and feet stay planted). No Mixamo. The 10 core motions:
   1. idle: breathing, blinking, small weight shifts
   2. head and eye look (at someone, around)
   3. walk
   4. walk holding hands (adult + kid)
   5. talking mouth synced to caption timing
   6. reach and grab (hand lands on a target)
   7. sit on a chair/bed, and sit on the floor
   8. lean over (crib, table, bed)
   9. hold or carry a baby or kid
   10. hug
   Plus lie asleep. Extras later: wave, point, kneel, cry shake, laugh bounce.
   Each motion = a Python function `motion_name(character, start_frame, ...)` in a library file so a video only calls functions.
7. **Template for cheap videos:** ONE scene template script driven by a per-video story file (set, cast, poses per beat, captions, label, sound cues). Set library: kitchen, bedroom/nursery, garage, fair, car... built once, reused with new props and light.

## 5. Order of work (stop after each and show the user)
1. **Step 1:** one character (dad) on a rig with a painted face, posed **kneeling by a bike in a garage**. Render ONE still, show it side by side with a frame from the user's recording. Fix the biggest gap.
2. **Step 2:** the kid + baby bodies and the face set (a lineup still with 6 expressions).
3. **Step 3:** motions 1-5, each as a 2-3 s clip, one contact sheet for all.
4. **Step 4:** motions 6-10.
5. **Step 5:** the story-file template + one 5 s test video in the garage (dad fixes the bike chain, kid watches), with captions, label and sound.

## 6. Tools that already work on this PC (reuse them)
- Blender: `"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b -P script.py -- main START END`
- GPU: AMD Radeon RX 5500 XT, Cycles HIP (about 6-8 s per frame at 540x960, 48 samples + OpenImageDenoise). Render 540x960, upscale at encode.
- `tools/finish_clip.py`: captions + top-left label (+ date line, gold) + optional WAV -> 1080x1920 MP4 and a `_check.png`. Spec in a `text.json` (see `kit/remake_whistle/text.json`).
- `tools/make_preview.py`: preview MP4 + contact sheet from `frames/f_NNNN.png`.
- `kit/remake_whistle/sound.py`: numpy soundscape (crowd murmur, footsteps, organ waltz, whistle). Pattern for new sounds.
- `kit/remake_whistle/scene.py`: last remake; reuse helpers (tartan, straw particles, string lights, warm sky tint + area fill, DOF, sticker faces via shrinkwrap, `point_arm`).
- No ffmpeg or system Python on the PC: do audio, frames and encoding inside Blender.

## 7. Rules and lessons (the user rejected these)
- No thin stick limbs. No face parts sticking out. No milky haze. No over-orange grade. No harsh low sun with cold blue sky light. No sharp busy crowds competing with the main characters.
- Captions centred on x = 540, never left of centre, inside the Shorts safe zone (see skill section 3).
- Check every frame before the user sees it: things out of focus, a person blocking the camera, caption words alone on a line, text off centre, hands not touching what they hold.
- Blender 5 API: video output needs `image_settings.media_type = 'VIDEO'`; sequencer = `ed.strips`; compositor = `scene.compositing_node_group`; sky texture type names vary.
- Usage: renders in the background (wait for the notification, never poll), look at ONE contact sheet per check, no long outputs, keep the chat short. Use Opus for new characters and motions, Sonnet for routine renders, captions and sound.
- Ask the user before saving or reading anything in Obsidian.
