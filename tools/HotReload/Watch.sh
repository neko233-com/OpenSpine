#!/bin/sh
# The native worker owns the complete session and all scheduling decisions.
# Restart only after a successful drain, never after a crash or CLI error.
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
budget=${OPENSPINE_WATCH_MIB:-384}
child=''
stop() {
    trap - HUP INT TERM
    if [ -n "$child" ]; then
        kill "$child" 2>/dev/null || :
        wait "$child" 2>/dev/null || :
    fi
    exit 130
}
trap stop HUP INT TERM
while :; do
    rc=0
    "$cli" watch-exports-window "$budget" "$@" &
    child=$!
    wait "$child" || rc=$?
    child=''
    [ "$rc" = 75 ] || exit "$rc"
done
