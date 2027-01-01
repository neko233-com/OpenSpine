#!/bin/sh
# End-to-end verification with separately built OpenSpine and engine processes.
set -eu
export CWANG=0
if [ "$#" -ne 2 ] && ! { [ "$#" -eq 3 ] && [ "$3" = --window ]; }; then
    echo 'sh tools/HotReload/Verify.sh OPENSPINE_CLI RELAY [--window]' >&2; exit 2
fi
case "$1" in /*) cli=$1;; *) cli="$PWD/$1";; esac
case "$2" in /*) relay=$2;; *) relay="$PWD/$2";; esac
[ -x "$cli" ] && [ -x "$relay" ] || exit 2
mkdir -p build
dir=$(mktemp -d "$PWD/build/engine-probe.XXXXXXXX")
writer='' reader=''
cleanup() {
    for child in "$writer" "$reader"; do
        if [ -n "$child" ]; then kill "$child" 2>/dev/null || :; wait "$child" 2>/dev/null || :; fi
    done
    rm -r -- "$dir"
}
trap cleanup EXIT
trap 'exit 1' INT TERM HUP
mkdir "$dir/Art" "$dir/Game"
cp examples/ClockworkBirdMesh.spx "$dir/Art/A.spx"
cp examples/ClockworkBirdMesh.spx "$dir/Art/B.spx"
if [ "${3-}" = --window ]; then
    cp examples/ColorSpace/Color.png "$dir/Game/Sheet.png"
    export OPENSPINE_RELAY_CHECK=1
fi
cd "$dir"
for name in A B; do
    printf 'Sheet.png\nsize: 256,64\nArt/Triangle.png\nbounds: 0,0,256,64\n' >"Game/$name.atlas"
done
if [ "${3-}" = --window ]; then
    printf 'Missing.png\nsize: 256,64\nArt/Triangle.png\nbounds: 0,0,256,64\n' >Game/B.atlas
fi
PATH=/nonexistent "$cli" configure-export Art/A.spx both ../Game/A >/dev/null
PATH=/nonexistent "$cli" configure-export Art/B.spx binary ../Game/B >/dev/null
PATH=/nonexistent "$cli" watch-exports 100 Art/A.spx Art/B.spx >watch.log &
writer=$!
for i in 1 2 3 4 5; do
    if [ -s Game/A.openspine-hot.json ] && [ -s Game/B.openspine-hot.json ]; then break; fi
    sleep 1
done
[ -s Game/A.openspine-hot.json ] && [ -s Game/B.openspine-hot.json ] || { cat watch.log; exit 1; }
PATH=/nonexistent "$relay" 35 Game/A json Flap Game/A bytes Flap Game/B bytes Flap >engine.log &
reader=$!
sleep 1
PATH=/nonexistent "$cli" set-key Art/A.spx Art/Edit.spx Flap Wing 0.5 35 0 0 >/dev/null
mv Art/Edit.spx Art/A.spx
wait "$reader" || { reader=''; cat engine.log; exit 1; }
reader=''
cat engine.log
if [ "${3-}" = --window ]; then
    grep -q 'Game/A.json generation=2 textures=1/1' engine.log
    grep -q 'Game/A.bytes generation=2 textures=1/1' engine.log
    grep -q 'Game/B.bytes generation=1 textures=0/1' engine.log
    if grep -q 'Game/B.bytes generation=2' engine.log; then exit 1; fi
    grep -Eq 'frames=105 changed=[1-9][0-9]+ texturedTriangles=[1-9][0-9]+' engine.log
    exit
fi
sha=$(shasum -a 256 Art/A.spx | cut -d ' ' -f 1)
for type in json bytes; do
    grep '"stem":"Game/A"' engine.log | grep "\"format\":\"$type\"" | grep '"generation":2' | grep -q "$sha"
done
grep '"stem":"Game/B"' engine.log | grep -q '"generation":1'
if grep '"stem":"Game/B"' engine.log | grep -q '"generation":2'; then exit 1; fi
