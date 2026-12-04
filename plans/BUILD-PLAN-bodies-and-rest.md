# Build plan: bodies, then everything else (Dec 3 2026)

Heads are approved (round low-poly head, rough faceted edges, matte washed tan skin, big angular black eyes,
thick dark brows, thin mouth, faceted cap hair, tab ears, 10% wider). Every step: one render next to the
tinyplanetlab frames in `kit/library/refs/`, I fix the biggest gap, then Liyams checks one picture.

## A. Bodies (next)
1. **Proportions check:** measure head/height, shoulder/head width and leg/height on the ref frames (cart dad + mom,
   controller kids, backpack boy, birthday kid) and set each kind in `people.KINDS` to match.
2. **Torso + shoulders:** straight, slightly boxy torso, rounded "puffy" shoulder caps (sweater / T-shirt sleeves
   in the watermelon and birthday frames), slight taper to the waist, flat back.
3. **Arms + hands:** slim tube arms with a soft elbow. Hands like the reels: 4 separate short fingers + thumb,
   slightly spread (watermelon / backpack hands), not mittens.
4. **Legs + shoes:** straight slim legs, trouser hems a little wider, chunky white sneakers (kids), simple
   brown/white shoes (adults), socks for babies.
5. **Clothes:** plain matte colours (washed), white shirt collar under sweaters, small chest emblems (planet,
   star), T-shirts with puffy short sleeves, a backpack prop, overalls, dress, pajamas, hoodie.
6. **Rough silhouette:** lower smoothing on the body so outlines match the low-poly heads.
7. **Check:** lineup of all 8 kinds next to the ref frames, then one full character per ref shot.

## B. Hair + faces
8. Restyle every hair style in the faceted cap look (bowl, side part, bob, pigtails with ties, bun, ponytail,
   curly, grandparents' white/grey, baby wisps, spiky tuft).
9. Redo the 21-expression face sheet in the approved style (smile, grin with teeth, laugh, sad, teary, cry,
   surprised, sleepy, eyes closed, talk mouths, whistle).

### B2. Remodel (Liyams, Dec 4)
- Remodel the EYES, the SMILE and the NORMAL face from the reel screenshots: eye shape, smile (open grin with the
  white teeth band, happy squint eyes), neutral (short low line / side smirk).
- Hair fixes from the hair sheet: brows must show under the fringe; long hair reads as a beard from the front;
  bald fringe looks like ear muffs; bun and pigtails need to show from the front.

## C. World
10. Re-render props and the 10 sets with the new washed colour look; tune the light presets to the refs
    (warm store light, golden living room, night hallway).

## D. Movement
11. Motions batch A (idle, look/turn, walk, walk holding hands, talk), B (reach, sit, lean, carry, hug, sleep),
    C (kneel, wave, point, jump, turn around, cry, laugh) on the new bodies: one contact sheet + MP4 per batch,
    compared with reel motion strips.

## E. Video pipeline
12. Story-file template (one script driven by a per-video story file) + a 5 s garage test with captions,
    label and sound. Then the first real video.

## Maybe (ideas from Liyams, not scheduled)
- Eye whites when a character looks to the side: a thin white sclera ring around the black eye in side/3-4 views
  (like the cart kid in profile). Only if it reads well in a test.
