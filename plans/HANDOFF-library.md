# HANDOFF library (Dec 4 2026, usage limit hit)

## Done this stretch (not yet committed)
- motions.py: fixed the head/neck axis bug (y = turn, z = tilt) in look_at, idle, walk, shake_head, shrug, peek, lean_on_shoulder and the carry/hug lines. Rewrote jump (dip, arms back, spring, V arms, knee tuck, soft land) and cry_shake (head bows, fists to the eyes with elbows down, sobs). New helpers: _crouch, _arms_to. Backup: kit/library/out/motions_bak.py
- people.py: thinner even arms (ARM_K 0.86), hands 0.86, fingers 50% smaller (FING_K 0.71), sloped shoulder caps, slimmer elbows. Backup: out/people_bak.py
- mats.py: painted_wall(mottle=). props2.py: hall light 90; kitchen set added: counter2, upper_cab2, fridge2, stove2, dining_table2, chair2, pendant2, window2, pot2, kettle2, fruit_bowl2
- checks/match_living.py round 3: muted wall #a85c3a with mottling, grey controllers, cables to the floor, camera pulled back
- checks/match_kitchen.py written, NOT run yet
- run_batch.sh has a temporary batch "F" (wave, point, jump, cry). Rename it before the real F (together) batch.
- memory: similar-not-copy (Liyams wants the same feel, with our own twist)

## Running when stopped
A background render: living room day, then the wave/point/jump/cry clips → out/living_vs.png, out/motions_F.mp4, out/motions_F_sheet.png

## Next exact steps
1. View out/motions_F_sheet.png and out/living_vs.png. Check the hands, arms, jump and cry. Send both to Liyams.
2. Ask Liyams for the photo-jump reel link or screenshots, then match the jump (keep our own twist).
3. Run checks/match_kitchen.py (day and night) and fix errors. Its sit_chair seat z is a guess.
4. Re-render batches A-E on the new arms. Then commit (no push).
5. Continue: kid bedroom, hallway, porch, then props, per the FULL LIBRARY INSTRUCTIONS.
