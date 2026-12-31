#!/bin/sh
# Read-only BlackEngine consumer. Use an explicit compatible compiler for
# BlackEngine's v2 locks. OpenSpine keeps its normal v3 profile.
set -eu
export CWANG=0
[ "$#" -eq 3 ] || { echo 'sh tools/VerifyBlackEngine.sh BLACKENGINE_DIR ATELIER_DIR NEW_DIR' >&2; exit 2; }
engine=$1 src=$2 dest=$3
case "$dest" in ''|-*) exit 2 ;; esac
[ ! -e "$dest" ] && [ ! -L "$dest" ] || exit 2
: "${BE_WANG:?Set BE_WANG to the absolute path of the verified BlackEngine Wang 1.0.10 compiler}"
case "$BE_WANG" in /*) ;; *) exit 2 ;; esac
[ "$(shasum -a 256 "$BE_WANG" | cut -d ' ' -f 1)" = 62c05336bc3c1f2b1f5cc30537c24cac984b0680c5430515ab82fa3984c52752 ] || exit 2
revision=07ac032df4c8aeee8e790e3527aa58b06060ec46
mkdir -p build
tmp=$(mktemp -d build/interop.XXXXXXXX)
cleanup() { rm -r -- "$tmp"; }
trap cleanup EXIT
trap 'exit 1' INT TERM HUP
cp tools/blackengine/Probe.wang tools/blackengine/wang.toml tools/blackengine/wang.lock "$tmp/"
for name in Runtime Equipment; do
    git -C "$engine" show "$revision:src/lib/spine/$name.wang" > "$tmp/$name.wang"
done
git -C "$engine" show "$revision:packages/blackengine-pbr/src/Lib.wang" > "$tmp/Pbr.wang"
(cd "$tmp"; "$BE_WANG" build Probe.wang -o consumer)
cmp tools/blackengine/wang.lock "$tmp/wang.lock"
"${OPENSPINE_WANG:-wang}" build tools/EngineReplay.wang -o "$tmp/replay"
PATH=/nonexistent "$tmp/replay/openspine" "$src" --samples "$tmp/samples"
PATH=/nonexistent "$tmp/consumer/relay" "$src" "$tmp/samples" > "$tmp/geometry"
mkdir "$tmp/out"
PATH=/nonexistent "$tmp/replay/openspine" "$src" "$tmp/geometry" "$tmp/out"
mkdir -p -- "$(dirname "$dest")"
mkdir -- "$dest"
mv "$tmp/out/Frame801.png" "$tmp/out/Replay.gif" "$dest/"
