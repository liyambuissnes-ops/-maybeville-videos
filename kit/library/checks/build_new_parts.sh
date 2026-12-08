#!/bin/sh
# Dec 8: build only the new kit parts (batch H moves, props_hand, faces) into out/kitparts, then re-join kit.blend
cd "$(dirname "$0")/.." || exit 1
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; P="$PWD/out/kitparts"
one() { n=$1; shift; SAVEBLEND="$P/$n.blend" SCENENAME="$n" "$B" -b --factory-startup "$@" > "$P/$n.log" 2>&1; grep -q SAVED_BLEND "$P/$n.log" && echo "ok $n" || { echo "FAIL $n"; grep -E "Error|line [0-9]+" "$P/$n.log" | tail -3; }; }
grp() { for c in $1; do one $c -P checks/motion_clip.py -- $c 0; done; }
grp "phone eat read laptop brush" & grp "stir boxcarry catch dance cheer" & { grp "facepalm think sneak slip"; one props_hand -P checks/props3_sheet.py -- x.png; one faces -P checks/faces_scene.py -- x.png; }; wait
CLIPS=$(grep '^CLIPS=' checks/build_kit.sh | cut -d'"' -f2); ROOMS=$(grep '^ROOMS=' checks/build_kit.sh | cut -d'"' -f2); PROPS=$(grep '^PROPS=' checks/build_kit.sh | cut -d'"' -f2)
N=""; for c in $CLIPS; do N="$N $c"; done; for r in $ROOMS; do for t in day night; do N="$N room_${r}_$t"; done; done; for g in $PROPS; do N="$N props_$g"; done; N="$N holding twist controller_5s props_hand faces"
"$B" -b --factory-startup -P checks/join_kit.py -- "${1:-D:/Maybevillevideos/kit_new.blend}" "$P" $N 2>&1 | grep -E "^KIT|Error|Traceback" | cut -c1-200
