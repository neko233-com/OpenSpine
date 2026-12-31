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
cmp "$tmp/wyrm/GammaLinear.png" docs/Atelier/GammaLinear.png
sh tools/Atelier.sh auto examples/Atelier/Wyrm.png "$tmp/linear" examples/Atelier/Nova.opfx --space linear --spine43
for f in Atlas.png Mask.png Depth.png Particles.opfx GammaLinear.png Creature.json Creature.bytes Creature.atlas; do
    cmp "$tmp/wyrm/$f" "$tmp/linear/$f"
done
for f in Preview.gif Frame800.png Creature.spx Creature.spxr Resources.json; do
    if cmp -s "$tmp/wyrm/$f" "$tmp/linear/$f"; then exit 1; fi
done
grep -q '"workingSpace":"linear"' "$tmp/linear/Resources.json"
grep -q '"workingSpace":"gamma"' "$tmp/wyrm/Resources.json"
if sh tools/Atelier.sh auto examples/Atelier/Fox.png "$tmp/bad" examples/Atelier/Ember.opfx --space hdr; then exit 1; fi
test ! -e "$tmp/bad"
for dir in "$tmp/redo" "$tmp/wyrm"; do
    for ext in json atlas bytes; do test -s "$dir/Creature.$ext"; done
done
if sh "$skill" monster "$tmp/fox"; then exit 1; fi
cmp "$tmp/fox/Preview.gif" docs/Atelier/Fox.gif
sh "$skill" vfx "$tmp/nova"
cmp "$tmp/nova/Preview.gif" docs/Atelier/Nova.gif
echo 'Atelier checked'
sh tools/Spine43.sh "$tmp/redo" "$tmp/plain" bytes
test ! -e "$tmp/plain/Fx.png"
cmp "$tmp/redo/Creature.bytes" "$tmp/plain/Creature.bytes"
if sh tools/Spine43.sh "$tmp/redo" "$tmp/plain" json; then exit 1; fi
if sh tools/Spine43.sh "$tmp/redo" "$tmp/not-spine" spine; then exit 1; fi
test ! -e "$tmp/not-spine"
sh tools/Atelier.sh auto examples/Atelier/Wyrm.png "$tmp/bake" examples/Atelier/Nova.opfx --spine43-fx
for f in Creature.spx Creature.spxr Atlas.png Preview.gif; do cmp "$tmp/wyrm/$f" "$tmp/bake/$f"; done
sh tools/Spine43.sh "$tmp/wyrm" "$tmp/game" skel --bake-fx
cmp "$tmp/bake/Creature.bytes" "$tmp/game/Creature.skel"
cmp "$tmp/bake/Fx.png" "$tmp/game/Fx.png"
cmp "$tmp/bake/Creature.atlas" "$tmp/game/Creature.atlas"
test ! -e "$tmp/game/Depth.png"
grep -q '"FxBehind"' "$tmp/bake/Creature.json"
grep -q '"FxFront"' "$tmp/bake/Creature.json"
if grep -q 'Fx.png' "$tmp/wyrm/Creature.atlas"; then exit 1; fi
echo 'Spine 4.3 publication checked'
