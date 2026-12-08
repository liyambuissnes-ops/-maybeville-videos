#!/bin/sh
# side-by-side: sh cmp.sh <still.png> <ref1> [ref2] -> logs/cmp.jpg  (refs by stem in refs/ or %TEMP%/rec)
cd "$(dirname "$0")"
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
s=$1; shift; files=""
for r in "$@"; do
  if [ -f "refs/$r.jpg" ]; then files="$files $PWD/refs/$r.jpg"; elif [ -f "../refs/$r.png" ]; then files="$files $(cd ../refs; pwd)/$r.png"; elif [ -f "$TEMP/rec/$r.jpg" ]; then files="$files $TEMP/rec/$r.jpg"; fi
done
"$B" -b --factory-startup -P tools/sheet.py -- "$PWD/logs/cmp.jpg" 3 300 $files "$PWD/$s" 2>&1 | grep SHEET
