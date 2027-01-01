#!/bin/sh
# Keep one native process for the whole session, including signal handling.
set -eu
export CWANG=0
if [ "$#" -lt 3 ]; then
    echo 'usage: sh tools/HotReload/Watch.sh OPENSPINE INTERVAL_MS PROJECT.spx [...]' >&2
    exit 2
fi
cli=$1
shift
case "$cli" in
    /*) ;;
    *) cli=$PWD/$cli ;;
esac
[ -f "$cli" ] && [ -x "$cli" ] || { echo 'expected an executable file' >&2; exit 2; }
exec "$cli" watch-exports "$@"
