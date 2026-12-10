#!/bin/sh
# Text-only check of several test stories (no render): glitch scan (JCHECK) + body overlap (CLIPCHECK) + hand misses.
# usage: sh tools/scan_all.sh test_a test_b ...   -> kit/stories/scan_summary.txt (one block per story)
# clip lines deeper than 0.15 m are counted apart: a toddler is ~0.15 m thick, so those are clip_check misfires.
cd "$(dirname "$0")/.." || exit 1
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
OUT=kit/stories/scan_summary.txt; TMP=${TMPDIR:-/tmp}/scan_$$; mkdir -p "$TMP"
: > "$OUT"
for s in "$@"; do
  S="$(cygpath -w "$PWD/kit/stories/$s/story.py")"
  JCHECK=1 "$B" -b --factory-startup -P kit/story_run.py -- "$S" "$(cygpath -w "$TMP")" > "$TMP/j.txt" 2>&1
  CLIPCHECK=1 CSTEP=2 "$B" -b --factory-startup -P kit/story_run.py -- "$S" "$(cygpath -w "$TMP")" > "$TMP/c.txt" 2>&1
  {
    echo "== $s"
    grep -E "^POPS" "$TMP/j.txt" || echo "POPS ? (scan failed)"
    grep -E "^POP " "$TMP/j.txt" | head -4
    grep -E "Traceback|Error:" -A3 "$TMP/j.txt" | head -6
    grep HANDMISS "$TMP/j.txt" | awk '{k=$2" "$3; if(!(k in m)||$4>m[k]){m[k]=$4;f[k]=$6}; n[k]++} END{for(k in m) printf "MISS %s max %.3f at f%s (%d frames)\n", k, m[k], f[k], n[k]}'
    grep -E "^CLIP f" "$TMP/c.txt" | awk '{for(i=1;i<=NF;i++) if($i=="deepest") d=$(i+1)+0; if(d>=0.15) art++; else if(d>=0.03){real++; if(d>mx){mx=d; ln=$0}}} END{printf "CLIP >=3cm: %d lines, worst %.3f | misfires (>=15cm): %d\n", real, mx, art; if(ln!="") print "  worst: " substr(ln,1,150)}'
  } >> "$OUT"
done
rm -rf "$TMP"; echo DONE >> "$OUT"
