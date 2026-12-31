#!/bin/sh
# One-shot capture. Compile once and call the Wang tool directly for repeated edits.
set -eu
export CWANG=0
if [ "$#" -ne 3 ] && [ "$#" -ne 5 ] || [ ! -r tools/Stage.wang ] || [ ! -r wang.lock ]; then
    echo 'From the checkout root: sh tools/Stage.sh SCENE.json ASSET_DIR NEW_FILE.gif [--space gamma|linear]' >&2
    exit 2
fi
font=${OPENSPINE_FONT:-"$HOME/Applications/OpenSpine.app/Contents/Resources/fonts/NotoSansSC-Regular.ttf"}
[ -f "$font" ] || { echo 'Set OPENSPINE_FONT to the pinned NotoSansSC-Regular.ttf.' >&2; exit 2; }
[ -f "$1" ] && [ -d "$2" ] && [ ! -e "$3" ] && [ ! -L "$3" ] || {
    echo 'Check the scene and asset directory. Choose a new output file.' >&2
    exit 2
}
mkdir -p build
tmp=$(mktemp -d build/stage.XXXXXXXX)
cleanup() { rm -r -- "$tmp"; }
trap cleanup EXIT
trap 'exit 1' INT TERM HUP
cp -- "$font" "$tmp/font.ttf"
"${OPENSPINE_WANG:-wang}" build tools/Stage.wang -o "$tmp/tool"
if [ "$#" -eq 5 ]; then
    [ "$4" = --space ] && { [ "$5" = linear ] || [ "$5" = gamma ]; } || exit 2
    set -- "$1" "$2" "$3" "$5"
fi
"$tmp/tool/openspine" "$1" "$2" "$tmp/font.ttf" "$3" "${3##*.}" ${4:+"$4"}
