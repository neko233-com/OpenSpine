#!/bin/sh
# Run from the checkout. All image IO, rigging and rendering run in Wang.
set -eu
export CWANG=0
usage() {
    echo 'sh tools/Atelier.sh auto|animal|right|winged ART NEW_DIR FX.opfx [--space gamma|linear] [--mask PNG] [--spine|--spine-fx|--spine43|--spine43-fx] | web DIR' >&2
    exit 2
}
[ "$#" -ge 2 ] && [ -r wang.lock ] || usage
compiler=${OPENSPINE_WANG:-wang}
mkdir -p build
tmp=$(mktemp -d build/atelier.XXXXXXXX)
cleanup() { rm -r -- "$tmp"; }
trap cleanup EXIT
trap 'exit 1' INT TERM HUP
compile_tool() { "$compiler" build "tools/$1.wang" -o "$tmp/$1"; }
if [ "$1" = web ]; then
    [ "$#" -eq 2 ] && [ -f "$2/Creature.spx" ] || usage
    compile_tool AvatarWeb
    PATH=/nonexistent "$tmp/AvatarWeb/openspine" "$2"
    exit
fi
[ "$#" -ge 4 ] || usage
case "$1" in auto|animal|right|winged) ;; *) usage ;; esac
mode=$1 art=$2 dest=$3 effect=$4
shift 4
case "$dest" in ''|-*) usage ;; esac
[ -f "$art" ] && [ -f "$effect" ] || usage
[ ! -e "$dest" ] && [ ! -L "$dest" ] || { echo 'Choose a new output directory.' >&2; exit 2; }
mask='' exchange=0 space=''
while [ "$#" -gt 0 ]; do
    case "$1" in
        --space) [ "$#" -ge 2 ] && [ -z "$space" ] || usage
                 case "$2" in gamma|linear) space=$2 ;; *) usage ;; esac
                 shift 2 ;;
        --mask) [ "$#" -ge 2 ] && [ -z "$mask" ] && [ -f "$2" ] || usage
                mask=$2; shift 2 ;;
        --spine) [ "$exchange" -eq 0 ] || usage; exchange=3; shift ;;
        --spine-fx) [ "$exchange" -eq 0 ] || usage; exchange=4; shift ;;
        --spine43-fx) [ "$exchange" -eq 0 ] || usage; exchange=2; shift ;;
        --spine43) [ "$exchange" -eq 0 ] || usage; exchange=1; shift ;;
        *) usage ;;
    esac
done
compile_tool Atelier
compile_tool MobileRigAudit
if [ "$exchange" -gt 0 ] && [ "$exchange" -lt 3 ]; then compile_tool VesperExchange; fi
out=$tmp/out
mkdir "$out"
if [ -n "$mask" ]; then set -- "$mask"; fi
if [ -n "$space" ]; then set -- "$@" --space "$space"; fi
PATH=/nonexistent "$tmp/Atelier/openspine" "$mode" "$art" "$effect" "$out" "$@"
PATH=/nonexistent "$tmp/MobileRigAudit/openspine" "$out/Creature.spx" >> "$out/Audit.txt"
if [ "$exchange" -ge 3 ]; then
    set -- "$out" "$out/Spine"
    if [ "$exchange" -eq 4 ]; then set -- "$@" --bake-fx; fi
    sh tools/SpineProject.sh "$@" > "$tmp/import.log" || exit 1
    grep '^Verified Spine ' "$tmp/import.log"
elif [ "$exchange" -gt 0 ]; then
    set -- Creature "$out" "$out"
    if [ "$exchange" -eq 2 ]; then set -- "$@" --bake; fi
    PATH=/nonexistent "$tmp/VesperExchange/openspine" "$@"
fi
mkdir -p -- "$(dirname "$dest")"
mkdir -- "$dest"
mv -- "$out"/* "$dest/"
cat "$dest/Audit.txt"
if [ "$exchange" -ge 3 ]; then echo "$dest/Spine/Creature.spine"; fi
