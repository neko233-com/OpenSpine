#!/bin/sh
set -eu
export CWANG=0
skill=.agents/skills/spine-character/scripts/make.sh
mkdir -p build
tmp=$(mktemp -d build/verify-atelier.XXXXXXXX)
cleanup() { rm -r -- "$tmp"; }
trap cleanup EXIT
trap 'exit 1' HUP INT TERM
sh "$skill" animal "$tmp/fox"
cmp "$tmp/fox/Preview.gif" docs/Atelier/Fox.gif
sh tools/Atelier.sh auto examples/Atelier/Fox.png "$tmp/redo" examples/Atelier/Ember.opfx --mask "$tmp/fox/Mask.png" --spine43
for f in Creature.spx Creature.spxr Atlas.png Mask.png Depth.png Preview.gif; do
    cmp "$tmp/fox/$f" "$tmp/redo/$f"
done
sh tools/Atelier.sh auto examples/Atelier/Wyrm.png "$tmp/wyrm" examples/Atelier/Nova.opfx --spine43
cmp "$tmp/wyrm/Preview.gif" docs/Atelier/Wyrm.gif
for dir in "$tmp/redo" "$tmp/wyrm"; do
    for ext in json atlas bytes; do test -s "$dir/Creature.$ext"; done
done
if sh "$skill" monster "$tmp/fox"; then exit 1; fi
cmp "$tmp/fox/Preview.gif" docs/Atelier/Fox.gif
sh "$skill" vfx "$tmp/nova"
cmp "$tmp/nova/Preview.gif" docs/Atelier/Nova.gif
echo 'Atelier checked'
