#!/bin/sh
# From the repository root. Only the compiler and file staging run in sh.
set -eu
export CWANG=0
if [ "$#" -lt 2 ]; then
    echo 'usage: sh tools/BuildBattle.sh IMAGE NEW_DIRECTORY [--weapon frost|none|PNG] [--ragdoll] | [--auto [--guides FILE] | --flat | --vesper]' >&2
    exit 2
fi
src=$1
dest=$2
[ -r tools/BattleRig.wang ] && [ -r wang.lock ] && [ -f "$src" ] || {
    echo 'Run from the OpenSpine checkout with a readable still image.' >&2
    exit 2
}
if [ -z "$dest" ] || [ -e "$dest" ] || [ -L "$dest" ]; then
    echo 'Choose a new output directory.' >&2
    exit 2
fi
compiler=${OPENSPINE_WANG:-wang}
mkdir -p build
tmp=$(mktemp -d build/battle.XXXXXXXX)
cleanup() { rm -r -- "$tmp"; }
trap cleanup EXIT
trap 'exit 1' INT TERM HUP
out=$tmp/rig
mkdir "$out"
for tool in BuildBattle MobileRigAudit VesperExchange VesperShowcase
do
    "$compiler" build "tools/$tool.wang" -o "$tmp/$tool"
done
shift 2
"$tmp/BuildBattle/openspine" "$src" "$out" "$@" > "$out/Audit.txt"
"$tmp/MobileRigAudit/openspine" "$out/Field.spx" --battle >> "$out/Audit.txt" || {
    cat "$out/Audit.txt" >&2
    exit 1
}
"$tmp/VesperExchange/openspine" Field "$out" "$out"
"$tmp/VesperShowcase/openspine" "$out" "$out"
mkdir -- "$dest"
mv -- "$out"/* "$dest/"
cat "$dest/Audit.txt"
