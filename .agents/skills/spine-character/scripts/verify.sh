#!/bin/sh
# Deterministic fixture review, including changed input and publication refusals.
set -eu
export CWANG=0
compiler=${OPENSPINE_WANG:-wang}
make_spine=.agents/skills/spine-character/scripts/make.sh
mkdir -p build
tmp=$(mktemp -d build/verify-motion.XXXXXXXX)
cleanup() { rm -r -- "$tmp"; }
trap cleanup EXIT
trap 'exit 1' HUP INT TERM
sh "$make_spine" gallery "$tmp/gallery"
for id in animal monster ui vfx scene; do
    cmp "docs/Motion/$id.gif" "$tmp/gallery/$id/Preview.gif"
    cmp "examples/Motion/$id.motion" "$tmp/gallery/$id/Source.motion"
done
"$compiler" build tools/Motion.wang -o "$tmp/motion"
"$compiler" build tools/FixturePng.wang -o "$tmp/fixture"
s=$tmp/motion/openspine
src=examples/Motion/animal.motion
digest=$("$s" "$src")
"$s" "$src" patch "$digest" Tail 'key 500 0 0 22' "$tmp/tail.motion"
mkdir "$tmp/changed" "$tmp/paint"
PATH=/nonexistent "$s" "$tmp/tail.motion" "$tmp/changed"
cmp "$tmp/gallery/animal/Atlas.png" "$tmp/changed/Atlas.png"
if cmp -s "$tmp/gallery/animal/Preview.gif" "$tmp/changed/Preview.gif"; then exit 1; fi
if "$s" "$tmp/tail.motion" patch "$digest" Tail 'key 500 0 0 5' "$tmp/stale.motion" 2>"$tmp/refusal"; then exit 1; fi
[ ! -e "$tmp/stale.motion" ]
if sh "$make_spine" animal "$tmp/changed" 2>"$tmp/refusal"; then exit 1; fi
cat > "$tmp/fin.motion" <<'MOTION'
motion 1 Coral 191524
part Fin - 240 108
box d040a0 -8 -8 16 16
key 0 0 0 0
key 1000 38 0 50
key 2000 0 0 0
MOTION
PATH=/nonexistent "$tmp/fixture/openspine" texture "$tmp/paint/Fin.png"
PATH=/nonexistent "$s" "$tmp/fin.motion" frame 800 "$tmp/before.png"
PATH=/nonexistent "$s" "$tmp/fin.motion" frame 800 "$tmp/after.png" --art "$tmp/paint"
if cmp -s "$tmp/before.png" "$tmp/after.png"; then exit 1; fi
cp "$tmp/paint/Fin.png" "$tmp/paint/Head.png"
if "$s" "$src" frame 0 "$tmp/wrong.png" --art "$tmp/paint" 2>"$tmp/refusal"; then exit 1; fi
[ ! -e "$tmp/wrong.png" ]
echo 'Motion gallery, edit isolation, custom art and refusals passed.'
