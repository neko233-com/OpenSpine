#!/bin/sh
set -eu
export CWANG=0
usage() { echo 'sh tools/FxEditor.sh edit|check|gif INPUT.opfx NEW_FILE [--space gamma|linear] | digest INPUT.opfx | patch INPUT.opfx SHA ID FIELD VALUE NEW.opfx' >&2; exit 2; }
[ "$#" -ge 2 ] && [ -f "$2" ] || usage
op=$1 src=$2
shift 2
space=''
if [ "$#" -eq 3 ] && [ "$2" = --space ]; then
    case "$op" in edit|check|gif) ;; *) usage ;; esac
    case "$3" in gamma|linear) space=$3 ;; *) usage ;; esac
    set -- "$1"
fi
mkdir -p build
tmp=$(mktemp -d build/particles.XXXXXXXX)
cleanup() { rm -r -- "$tmp"; }
trap cleanup EXIT
trap 'exit 1' INT TERM HUP
case "$op" in
    edit|check)
        [ "$#" -eq 1 ] || usage
        font=${OPENSPINE_FONT:-"$HOME/Applications/OpenSpine.app/Contents/Resources/fonts/NotoSansSC-Regular.ttf"}
        [ -f "$font" ] || { echo 'Set OPENSPINE_FONT to the pinned NotoSansSC-Regular.ttf.' >&2; exit 2; }
        cp -- "$font" "$tmp/font.ttf"
        set -- "$op" "$tmp/font.ttf" "$1" ;;
    digest) [ "$#" -eq 0 ] || usage ;;
    gif) [ "$#" -eq 1 ] || usage; set -- gif "$@" ;;
    patch) [ "$#" -eq 5 ] || usage; set -- patch "$@" ;;
    *) usage ;;
esac
if [ -n "$space" ]; then set -- "$@" --space "$space"; fi
"${OPENSPINE_WANG:-wang}" build tools/FxEditor.wang -o "$tmp/tool" >&2
PATH=/nonexistent "$tmp/tool/openspine" "$src" "$@"
