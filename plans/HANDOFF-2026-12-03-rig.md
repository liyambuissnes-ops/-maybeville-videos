# HANDOFF: rigged character library for the reel look (Dec 3, 2026)

Read this, then load the skill `maybeville-video:maybeville-video` (the user wants it used for every video). Reader has ADHD: next action first, short numbered steps, restate state each turn. Model: Opus for the build.

## Goal (user decision, Dec 3)
Reach the quality of the Tiny Planet Lab / Little Nostalgia reels **in Blender** (user rejected switching to AI video).
Reference reels: "What your dad did your first night home from the hospital" https://www.instagram.com/reel/DfAYM0LRpcn/ and "Your dad had a whistle" https://www.instagram.com/reel/Dfm9-pCBygv/ .
To view a reel big: open it in the built-in browser, remove `[role=dialog]`, move the `<video>` to `position:fixed;height:100vh`, seek with `currentTime`, then `computer zoom` region (0,0,343,609).

## What the references have that we lack (studied Dec 3)
1. Bodies = one smooth **skinned mesh on an armature**: soft elbow/knee bends, fingers that grip, sitting on the floor, leaning over a crib.
2. Natural motion: walk, sit, reach, lean, hold a baby.
3. Real materials: wood grain floor, braided rug, gingham curtains, wallpaper (photo textures).
4. Light: sky light, sun shafts through windows, warm lamp glow, soft shadows.
5. **Painted 2D faces** (eyelids, closed-eye arcs, smiles) swapped per expression, flat on the head.
Text template is the same on many channels: small top-left label (TIMES HE CHECKED ON YOU / number / time / YOU'RE 1 DAY OLD) and an italic serif caption.

## Library to build (agreed with the user)
- Parts: 1 rigged base mesh -> 4 body types (adult man/woman, kid, baby, grandparent); about 6 hairstyles; 1 painted face set with about 10 expressions (neutral, smile, laugh, sad, cry, surprised, worried, sleepy, eyes closed, talk mouths); clothes = materials/textures.
- Core movements (10): idle (breath, blink, weight shift), head/eye look, walk, walk holding hands, talk mouth, reach/grab, sit chair/bed + sit floor, lean over, hold/carry baby or kid, hug, lie asleep. Extras later: wave, point, kneel, cry shake, laugh bounce.

## Steps (one at a time, the user checks each)
1. **Rigged dad + crib test** (start here): build the base mesh + armature in Python (`bpy.ops.object.parent_set(type='ARMATURE_AUTO')` for weights), painted face texture, pose dad leaning over a crib gripping the rail, like the reference at 2 s. Render ONE still, compare side by side with the reference frame, fix the biggest gap.
2. Textures + light on that shot: free CC0 Poly Haven wood floor, fabric, wallpaper, one HDRI. **Ask the user before each download** (file name, source, size).
3. 5-second animated test of that shot (dad checks the baby, leans, straightens).
Then the remaining movements, each tested as a short clip.

## Decisions made later on Dec 3 (newest, these win)
- **Use a ready-made rigged character asset + free Mixamo motions** for bodies and movement (building rigs from code is the weak point: about 30-40% chance to match vs about 75-85% with an asset). Find 2-3 options (stylized, low-poly, Blender/FBX, fingers, licence allows commercial YouTube use), show the user price + licence, and **wait for a yes before buying or downloading anything**. Mixamo needs the user's own free Adobe login.
- Quality target = the user's screen recording of a garage reel (dad in tartan kneeling by a bike, son with a toy truck, pegboard wall, painted faces with beard, soft warm light): `C:\Users\sisso\.claude\uploads\6295696c-95fd-4a28-a170-09462fb275da\abee25df-ScreenRecording_12-03-2026_17-57-28_1.mov` (extract frames with Blender VSE `new_movie`, see `tools` pattern). Step 1 still = dad kneeling by the bike OR the crib shot, side by side with a reference frame.
- **Per-video cost target: 3-7% of a weekly allowance** after the one-time setup. Build for it: (1) ONE template scene script driven by a per-video story file (set, cast, poses per beat, captions, label, sound cues); (2) a set library (kitchen, bedroom, garage, fair, car...) reused with new props/light; (3) Sonnet for routine steps, Opus only for new parts; (4) one contact sheet per section; (5) one short fresh chat per video.
- Fallback if the rigged test fails: blocky people + the reel storytelling + today's quality upgrades (sets, warm Cycles light, label/caption template, sound).
- Competitor data (Instagram likes, Dec 3): smooth "hidden act of love" reels win, e.g. tinyplanetlab (228K followers) 76K-847K likes per reel, littlenostalgiahub dad's whistle 178K; best blocky reel seen 25K (what.if.stories.jml). Story formula matters as much as the look.

## Where things are (PC: C:\Users\sisso\maybeville-videos, git repo, nothing committed today)
- Blender 5.2: `C:\Program Files\Blender Foundation\Blender 5.2\blender.exe -b -P script.py -- main START END`
- GPU: AMD Radeon RX 5500 XT, Cycles HIP works (about 6-8 s/frame at 540x960, 48 samples + OIDN denoise). EEVEE about 1-5 s/frame but looked plastic to the user.
- `kit/remake_whistle/scene.py`: last remake (peg-doll people, sticker faces via shrinkwrap, tartan material, straw particles, warm sky tint + area fill, crowd walk with bob/sway, `point_arm` hand holding, DOF). Its frames looked better but the user still found the quality far below the reels. Reuse helpers (tartan, straw, lights, sky tint), NOT the peg bodies.
- `kit/remake_whistle/sound.py`: numpy soundscape (crowd, steps, fair organ, whistle). `text.json` = captions + label spec.
- `tools/finish_clip.py`: captions + label + optional WAV -> 1080x1920 MP4 (+ `_check.png`). `tools/make_preview.py`: preview MP4 + contact sheet. Both Blender-only (no ffmpeg/Python on the PC).
- `kit/round/common.py`: older round-head kit (13 expressions, talk_weight). Retired look for this goal.
- Skill copy updated in `skill/SKILL.md` (3h, 3n, 5b); old one in `skill/SKILL.old-backup.md`. The installed plugin skill is NOT updated.

## Lessons from today (do not repeat)
- The user rejects: thin stick limbs, protruding face parts (faces must be flat stickers/textures), milky haze, orange over-grade, harsh low sun with cold sky light, sharp busy crowds competing with the main characters.
- The user wants detail everywhere, the main characters to move naturally, background people soft and secondary, and sound (crowd, steps, music, action sounds).
- Check every frame you send: notes out of focus, crowd member under the camera and caption orphan words all happened today.
- Blender 5 API: video output needs `image_settings.media_type = 'VIDEO'`; sequencer = `ed.strips`; compositor = `scene.compositing_node_group`; sky texture type names vary (try MULTIPLE_SCATTERING, NISHITA).
- Usage: keep the chat short; render in the background and wait for the notification; look at one contact sheet, not many frames.
