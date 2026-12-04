# Maybeville library checklist (Dec 4 2026) - what is done, what we are waiting for
Legend: [x] done + checked vs reels, [~] built, needs a fix/review, [ ] not built yet

## 1. Bodies (shared skeleton, same bone names for all)
- [x] 8 kinds: man, woman, teen, kid, toddler, baby, grandpa, grandma
- [x] heads + faces (approved), 21 expressions, eyes look around, blinks
- [x] joints: bone-heat skinning + volume-preserving bends (no stiff folds)
- [x] kid proportions matched to the reel sister / controller boy
- [~] adult + teen + grandparent proportions vs the hallway / cart frames (next check)
- [x] limbs (Dec 4): thinner even arms, smaller hands, fingers 50% smaller, sloped shoulders, slimmer elbows
- [~] hands: fists + pointing work; finger poses for holding cups / phones still to test

## 2. Hair
- [x] 12 styles: short, bob, bowl, pigtails, grandpa white, long, buzz, curly, ponytail, bald, bun, baby
- [ ] 6 new: side-swept, spiky tuft, grandma perm, braids, afro, afro puffs
- [ ] beards: stubble, short, full
- [ ] hair bounce after moves (pigtails, ponytail)

## 3. Clothes + shoes + palette
- [x] palette.py (6 skins, 7 hair, 13 clothing colours)
- [x] tartan shirt, T-shirt + prints, sweater + white collar, turtleneck, cardigan, hoodie, pajamas, dress, overalls, shorts, skirt, jacket, backpack
- [~] T-shirt sleeve tears when the arm is raised (fix in clothes pass)
- [x] shoes: sneakers, kid shoes, dark shoes, slippers, socks, baby booties

## 4. Movements (functions in motions.py; each needs a test clip + contact sheet)
- [~] A: idle, look/turn, walk, walk holding hands, talk
- [~] B: reach + grab, sit chair/bed, sit floor, stand up, lean over, carry baby/kid, hug, lie asleep
- [x] C: kneel + stand, wave, point, jump (rebuilt), turn around, cry shake (rebuilt), laugh bounce - head axis bug fixed for all moves
- [ ] re-render A, B, D, E, F on the new arms + code checks (feet on floor, hand-to-target < 1 cm)
- [~] D: tuck blanket, pat head, kiss forehead, take photo, pick up / put down, hold controller, eat/drink
- [~] E (coded: crouch, crawl, run, sit cross-legged, rock baby, give, high five, shrug, nod, shake head, clap, stretch, peek; F: hold hands, kneel hug, hand on shoulder, hug from behind, group hug, sit side by side, lean on shoulder). Still to add: crouch, crawl (baby/toddler), run, climb onto couch, sit cross-legged, lie on floor, rock baby, push cart/stroller, open door, hand an object to someone, high five, shrug, nod/shake head, clap, stretch/yawn, sleep-toss in bed, peek around a corner, piggyback, swing a kid round
- [ ] secondary motion: head lag, hair bounce, weight shift, ease in/out everywhere

## 5. Props - NO-CLAY v2 in props2.py (Dec 4), see INDEX.md
- [x] v2 no clay: couch, armchair, tables, chairs, beds, bunk, desk, wardrobe, dresser, kitchen run, fridge, stove, bathroom set, hutch, CRT TV, car, car seat, booth, shelves + products, checkout, exam table, garage door, workbench, pegboard, porch, door, windows, trees, fence, streetlight, xmas tree, stockings, pumpkins
- [~] lights: floor/table/wall/ceiling lamp, string lights, fluorescent tube, window light
- [~] furniture: couch, armchair, bed, kid bed, crib, rocking chair, table + chairs, shelves, TV stand, workbench
- [~] decor: frames, clock, plants, rugs, curtains, books, door, window
- [~] objects: phone (screen), TV, controller + cable, plates, cups, food, cake, toys, cart, groceries, bike, tools
- [ ] wearable props: beanie with pom-pom, scarf, puffer jacket, glasses, apron, cap, mittens, rain boots

## 6. Sets + light
- [x] Rooms v2, day + night (checks/match_*.py): living, kitchen+dining, kid bedroom, hallway, porch, bunk, parents, bathroom, grandma, garage, driveway+sidewalk, backyard, backyard snow, car back seat, diner, supermarket+checkout, doctor, christmas, halloween
- [ ] rooms round 2 polish: car body shape, hallway stairs readability, nursery/crib, fair; side-by-side vs reel frames for each
- [~] light presets: window sun, golden hour, night, garage fluorescent, store

## 7. Video pipeline
- [ ] story-file template (one scene script driven by a per-video story file)
- [ ] 5 s test: brother hands sister a controller, couch, she laughs - captions, label, sound
