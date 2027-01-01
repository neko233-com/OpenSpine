#!/bin/sh
# Build outside either source checkout. No network or mutable dependency resolution.
set -eu
export CWANG=0
if [ "$#" -ne 2 ] && ! { [ "$#" -eq 3 ] && [ "$3" = --window ] && [ "$2" != --verify ]; }; then
    echo 'sh tools/HotReload/Build.sh BLACKENGINE_SPINE2D NEW_DIR [--window] | --verify' >&2; exit 2
fi
engine=$1 dest=$2
pin=c7a615770033ba399fb0d237142d44730ad70a6d
compiler=${OPENSPINE_WANG:-wang}
if [ "$dest" != --verify ]; then
    case "$dest" in ''|-*) exit 2 ;; esac
    [ ! -e "$dest" ] && [ ! -L "$dest" ] || exit 2
fi
mkdir -p build
stage=$(mktemp -d "$PWD/build/engine-hot.XXXXXXXX")
trap 'rm -r -- "$stage"' EXIT
trap 'exit 1' HUP INT TERM
mkdir -p "$stage/engine/spine2d" "$stage/engine/vendor" "$stage/src" "$stage/runtime/src"
# Only module alias spellings differ between the two Wang compiler versions.
# Never modify the input checkout. Preserve local variables such as data.Push.
for unit in Spine spine2d/Atlas spine2d/Data spine2d/Document spine2d/Export spine2d/Pose spine2d/Skel vendor/Bmath vendor/Deflate vendor/Image vendor/Png vendor/Spine43; do
    git -C "$engine" show "$pin:src/$unit.wang" >"$stage/input"
    cp "$stage/input" "$stage/engine/$unit.wang"
    for alias in $(sed -nE 's/^import "[^"]+" as ([a-z]+);$/\1/p' "$stage/input"); do
        LC_ALL=C sed -E "
            s/ as $alias;/ as Engine$alias;/
            s/(^|[^[:alnum:]_.])$alias\\.([A-Z])/\\1Engine$alias.\\2/g
            s/Enginedata\\.Push\\(/data.Push(/g
        " "$stage/engine/$unit.wang" >"$stage/part"
        mv "$stage/part" "$stage/engine/$unit.wang"
    done
    LC_ALL=C sed -E '
        s/^import binary;/import Binary;/
        s/^import jsonwire;/import JsonWire;/
        s/binary\.read_be/Binary.read_be/g
        s/jsonwire\./JsonWire./g
    ' "$stage/engine/$unit.wang" >"$stage/part"
    mv "$stage/part" "$stage/engine/$unit.wang"
done
cp tools/HotReload/Args.wang tools/HotReload/Main.wang tools/HotReload/Watcher.wang tools/HotReload/wang.toml "$stage/"
cp wang.lock "$stage/"
sed -n '/^\[dependencies\]/,$p' wang.toml >>"$stage/wang.toml"
for f in ArtPng HotSheet HotFiles HotPageFile JsonFields SpineJson SpineBinaryCore EditorImport; do cp "src/$f.wang" "$stage/src/"; done
for f in Project ColorSpace IkSolver TextureLimits ClipGeometry; do cp "runtime/src/$f.wang" "$stage/runtime/src/"; done
if [ "$dest" = --verify ]; then
    for f in HotConfig HotPublish HotAtlas HotPack HotPatch HotInputs Interchange SpineBinary Raster CanvasTexture; do cp "src/$f.wang" "$stage/src/"; done
    cp tools/HotReload/Probe.wang examples/ClockworkBirdMesh.spx "$stage/"
    (cd "$stage"; "$compiler" check Probe.wang; "$compiler" build Probe.wang -o runner; PATH=/nonexistent runner/relay)
elif [ "${3-}" = --window ]; then
    cp tools/HotReload/Preview.wang "$stage/"
    for f in NativeWindow Raster CanvasTexture; do cp "src/$f.wang" "$stage/src/"; done
    (cd "$stage"; "$compiler" check Preview.wang; "$compiler" build Preview.wang -o runner)
    mkdir "$dest"
    cp "$stage/runner/relay" "$dest/relay-window"
else
    (cd "$stage"; "$compiler" check Main.wang; "$compiler" build Main.wang -o runner)
    mkdir "$dest"
    cp "$stage/runner/relay" "$dest/relay"
fi
