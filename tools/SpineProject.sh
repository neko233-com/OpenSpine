#!/bin/sh
# Prepare with stock Wang. Only the licensed editor serializes a .spine project.
set -eu
export CWANG=0
usage() {
    echo 'sh tools/SpineProject.sh [--prepare] ATELIER_DIR NEW_DIR [--bake-fx]
sh tools/SpineProject.sh [--prepare] RIG.spx NEW_DIR [--vector ART.svg SCALE]' >&2
    exit 2
}
prepare=0
if [ "${1-}" = --prepare ]; then prepare=1; shift; fi
[ "$#" -ge 2 ] && [ -r wang.lock ] || usage
src=$1 dest=$2
case "$src" in ''|-*) usage ;; esac
case "$dest" in ''|-*) usage ;; esac
[ ! -e "$dest" ] && [ ! -L "$dest" ] || { echo 'Choose a new output directory.' >&2; exit 2; }
compiler=${OPENSPINE_WANG:-wang}
editor=${SPINE_EDITOR:-/Applications/Spine.app/Contents/MacOS/Spine}
if [ "$prepare" -eq 0 ] && [ ! -x "$editor" ]; then
    echo 'Set SPINE_EDITOR to your licensed Spine executable with 4.2.43 available or use --prepare for JSON and images only.' >&2
    exit 2
fi
umask 077
mkdir -p build
tmp=$(mktemp -d "$PWD/build/project.XXXXXXXX")
trap 'rm -r -- "$tmp"' EXIT
trap 'exit 1' INT TERM HUP
out=$tmp/project
mkdir "$tmp/source" "$out" "$out/images" "$tmp/review"
copy_input() {
    [ -f "$1" ] && [ ! -L "$1" ] && [ "$(wc -c < "$1")" -le "$3" ] || usage
    cp -- "$1" "$tmp/source/$2"
}
case "$src" in
    *.spx)
        name=Project
        copy_input "$src" Rig.spx 1048576
        if [ "$#" -eq 5 ] && [ "$3" = --vector ]; then
            copy_input "$4" Art.svg 131072
            set -- "$tmp/source/Art.svg" "$5"
        elif [ "$#" -eq 2 ]; then set --
        else usage; fi
        "$compiler" build tools/VectorProject.wang -o "$tmp/author"
        PATH=/nonexistent "$tmp/author/openspine" "$tmp/source/Rig.spx" "$out" "$@"
        ;;
    *)
        name=Creature
        copy_input "$src/Creature.spx" Creature.spx 1048576
        copy_input "$src/Atlas.png" Atlas.png 8388608
        if [ "$#" -eq 3 ] && [ "$3" = --bake-fx ]; then
            copy_input "$src/Particles.opfx" Particles.opfx 8192
            set -- --bake
        elif [ "$#" -eq 2 ]; then set --
        else usage; fi
        "$compiler" build tools/VesperExchange.wang -o "$tmp/author"
        PATH=/nonexistent "$tmp/author/openspine" Creature "$out" "$tmp/source" --project "$@"
        if [ -f "$out/Fx.png" ]; then rm "$out/Fx.png"; fi
        ;;
esac
ext=json
if [ "$prepare" -eq 0 ]; then
    "$compiler" build tools/CheckSpineProject.wang -o "$tmp/check"
    # Do not print the launcher's license identity or keep its logs.
    run_editor() {
        if ! "$editor" -u 4.2.43 "$@" >"$tmp/editor.log" 2>&1 ||
           grep -Eq 'WARNING:|ERROR:|Exception' "$tmp/editor.log"; then
            grep -E 'WARNING:|ERROR:|Exception' "$tmp/editor.log" | head -8 >&2
            echo 'Spine 4.2.43 import or verification failed. No project published.' >&2
            exit 1
        fi
    }
    run_editor -i "$out/$name.json" -o "$out/$name.spine" -r "$name"
    [ -s "$out/$name.spine" ] && [ ! -L "$out/$name.spine" ] || exit 1
    run_editor -i "$out/$name.spine" -o "$tmp/review" -e json
    PATH=/nonexistent "$tmp/check/openspine" "$out/$name.json" "$tmp/review/$name.json"
    ext=spine
fi
mkdir -p -- "$(dirname "$dest")"
mkdir -- "$dest"
mv -- "$out/images" "$dest/"
mv -- "$out/$name.$ext" "$dest/"
echo "$dest/$name.$ext"
