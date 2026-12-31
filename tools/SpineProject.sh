#!/bin/sh
# Keep native project writes and creation of 4.3 import data explicit.
set -eu
export CWANG=0
usage() {
    echo 'sh tools/SpineProject.sh INPUT.spine [NEW.spine PAYLOAD_SHA256 OLD_CLIP NEW_CLIP]
sh tools/SpineProject.sh --mesh INPUT.spine [SLOT | NEW.spine PATCH.json]
sh tools/SpineProject.sh --prepare ATELIER_DIR|INPUT.spx NEW_DIR [--bake-fx | --vector ART.svg SCALE]' >&2
    exit 2
}
[ "$#" -ge 1 ] && [ -r wang.lock ] || usage
compiler=${OPENSPINE_WANG:-wang}
umask 077
mkdir -p build
tmp=$(mktemp -d "$PWD/build/project.XXXXXXXX")
trap 'rm -r -- "$tmp"' EXIT
trap 'exit 1' INT TERM HUP
case "$1" in
    --mesh|*.spine)
        if [ "$1" = --mesh ]; then
            shift
            case "$#" in 1|2) verb=inspect-spine-mesh ;; 3) verb=edit-spine-mesh ;; *) usage ;; esac
        else
            case "$#" in 1) verb=inspect-spine-project ;; 5) verb=export-spine-project ;; *) usage ;; esac
        fi
        "$compiler" build src/Main.wang -o "$tmp/tool" >&2
        PATH=/nonexistent "$tmp/tool/openspine" "$verb" "$@"
        exit ;;
    --prepare) shift ;;
    *) echo 'Native .spine output needs a source .spine. For 4.3 JSON and images use --prepare.' >&2; exit 2 ;;
esac
[ "$#" -ge 2 ] || usage
src=$1 dest=$2
case "$src" in ''|-*) usage ;; esac
case "$dest" in ''|-*) usage ;; esac
[ ! -e "$dest" ] && [ ! -L "$dest" ] || { echo 'Choose a new output directory.' >&2; exit 2; }
out=$tmp/project
mkdir "$tmp/source" "$out" "$out/images"
copy_input() {
    [ -f "$1" ] && [ ! -L "$1" ] && [ "$(wc -c < "$1")" -le "$3" ] || usage
    cp -- "$1" "$tmp/source/$2"
}
case "$src" in
    *.spx) root=$(dirname "$src") ;;
    *) root=$src; src=$root/Creature.spx ;;
esac
[ ! -L "$root" ] || usage
copy_input "$src" Rig.spx 1048576
rig=$tmp/source/Rig.spx
if [ "$#" -eq 5 ] && [ "$3" = --vector ]; then
    copy_input "$4" Art.svg 131072
    "$compiler" build tools/VectorProject.wang -o "$tmp/author"
    PATH=/nonexistent "$tmp/author/openspine" "$rig" "$out" "$tmp/source/Art.svg" "$5"
else
    if [ "$#" -eq 3 ] && [ "$3" = --bake-fx ]; then
        copy_input "$root/Particles.opfx" Particles.opfx 8192
        set -- --bake
    elif [ "$#" -eq 2 ]; then set --
    else usage; fi
    "$compiler" build tools/PrepareSpine43.wang -o "$tmp/author"
    PATH=/nonexistent "$tmp/author/openspine" "$rig" --list > "$tmp/files"
    total=0
    while IFS= read -r file; do
        case "$file" in *.png) ;; *) usage ;; esac
        dir=$(dirname "./$file")
        while [ "$dir" != . ]; do
            [ ! -L "$root/$dir" ] || usage
            dir=$(dirname "$dir")
        done
        [ -f "$root/$file" ] && [ ! -L "$root/$file" ] || usage
        total=$((total+$(wc -c < "$root/$file")))
        [ "$total" -le 33554432 ] || usage
        mkdir -p "$tmp/source/$(dirname "./$file")"
        copy_input "$root/$file" "$file" 8388608
    done < "$tmp/files"
    PATH=/nonexistent "$tmp/author/openspine" "$rig" "$out" "$@"
fi
mkdir -p -- "$(dirname "$dest")"
mkdir -- "$dest"
mv -- "$out/images" "$dest/"
mv -- "$out/Project.json" "$dest/"
echo "$dest/Project.json"
