#!/bin/sh
# builds ONE Blender file with everything: People (all bodies), every move, every room (day + night), prop sheets
# usage: sh checks/build_kit.sh OUT.blend      (parts go to out/kitparts/<scene>.blend, then joined)
cd "$(dirname "$0")/.." || exit 1
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
CLIPS="idle look_turn walk walkside walkfront hand_in_hand talk reach sit lean carry hug asleep kneel wave point jump turn cry laugh tuck kiss pat photo pickup controller drink crouch crawl run crossleg rock give highfive shrug clap stretch peek cart door climb liefloor toss piggy swing phone eat read laptop brush stir boxcarry catch dance cheer facepalm think sneak slip"
ROOMS="living kitchen bedroom nursery bathroom hallway parents bunk grandma garage driveway porch backyard backyard_snow carseat backpack diner supermarket doctor fair christmas halloween"
PROPS="lights furniture decor small"
EXTRA="props_hand faces"
P="$PWD/out/kitparts"; rm -rf "$P"; mkdir -p "$P"; NAMES=""
save() {  # $1 scene name, rest = blender args
  n=$1; shift
  SAVEBLEND="$P/$n.blend" SCENENAME="$n" "$B" -b --factory-startup "$@" > "$P/$n.log" 2>&1
  if grep -q SAVED_BLEND "$P/$n.log"; then echo "ok $n"; NAMES="$NAMES $n"; else echo "FAIL $n"; grep -E "Error|line [0-9]+" "$P/$n.log" | head -3; fi
}
save _people -P checks/lineup.py
for c in $CLIPS; do save "$c" -P checks/motion_clip.py -- $c 0; done
for r in $ROOMS; do for t in day night; do save "room_${r}_$t" -P checks/match_$r.py -- $t; done; done
for g in $PROPS; do save "props_$g" -P checks/props_sheet.py -- $g; done
save holding -P checks/hold_twist.py -- x.png hold      # Dec 6: props in hands (hand_prop sockets + grips)
save twist -P checks/hold_twist.py -- x.png twist       # Dec 6: palm down / in / up with the twist bones
save controller_5s -P ../scene_controller_5s.py
save props_hand -P checks/props3_sheet.py -- x.png        # Dec 8: hand-held items (props3)
save faces -P checks/faces_scene.py -- x.png            # Dec 8: every expression in turn (markers = names)
NAMES=$(echo $NAMES | sed 's/_people//')
"$B" -b --factory-startup -P checks/join_kit.py -- "$1" "$P" $NAMES 2>&1 | grep -E "^KIT|Error|Traceback"
