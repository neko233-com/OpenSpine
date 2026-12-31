#!/bin/sh
# Publish exactly one skeleton, a text atlas and its pages from an Atelier rig.
set -eu
export CWANG=0
usage() {
    echo 'sh tools/Spine43.sh ATELIER_DIR NEW_DIR json|bytes|skel [--bake-fx]' >&2
    exit 2
}
[ "$#" -eq 3 ] || [ "$#" -eq 4 ] || usage
src=$1 dest=$2 fmt=$3
case "$fmt" in json|bytes|skel) ;; *) usage ;; esac
case "$dest" in ''|-*) usage ;; esac
case "$src" in ''|-*) usage ;; esac
if [ "$#" -eq 4 ]; then [ "$4" = --bake-fx ] || usage; fi
[ ! -e "$dest" ] && [ ! -L "$dest" ] || { echo 'Choose a new output directory.' >&2; exit 2; }
mkdir -p build
tmp=$(mktemp -d build/exchange.XXXXXXXX)
cleanup() { rm -r -- "$tmp"; }
trap cleanup EXIT
trap 'exit 1' INT TERM HUP
mkdir "$tmp/source" "$tmp/out"
for file in Creature.spx Atlas.png Particles.opfx; do
    if [ "$file" = Particles.opfx ] && [ "$#" = 3 ]; then continue; fi
    input=$src/$file
    [ -f "$input" ] && [ ! -L "$input" ] || usage
    case "$file" in Creature.spx) limit=1048576 ;; Atlas.png) limit=8388608 ;; *) limit=8192 ;; esac
    [ "$(wc -c < "$input")" -le "$limit" ] || usage
    cp -- "$input" "$tmp/source/$file"
done
"${OPENSPINE_WANG:-wang}" build tools/VesperExchange.wang -o "$tmp/tool"
if [ "$#" -eq 4 ]; then set -- --bake; else set --; fi
PATH=/nonexistent "$tmp/tool/openspine" Creature "$tmp/out" "$tmp/source" "$@"
[ "$fmt" != skel ] || mv "$tmp/out/Creature.bytes" "$tmp/out/Creature.skel"
mkdir -p -- "$(dirname "$dest")"
mkdir -- "$dest"
mv "$tmp/out/Creature.$fmt" "$tmp/out/Creature.atlas" "$tmp/source/Atlas.png" "$dest/"
if [ -f "$tmp/out/Fx.png" ]; then mv "$tmp/out/Fx.png" "$dest/"; fi
