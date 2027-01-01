#!/bin/sh
# One independent stock editor per SPX. Keep the common working root for assets.
set -eu
export CWANG=0
[ "$#" -ge 2 ] && [ "$#" -le 33 ] || { echo 'sh tools/OpenProjects.sh EDITOR PROJECT.spx [MORE.spx ...]' >&2; exit 2; }
editor=$1
shift
command -v "$editor" >/dev/null || { echo 'Editor not found' >&2; exit 2; }
for project do
    case "$project" in -*|*'
'*) exit 2 ;; *.spx) ;; *) echo 'Expected .spx' >&2; exit 2 ;; esac
    [ -f "$project" ] && [ ! -L "$project" ] || { echo "Missing or linked SPX: $project" >&2; exit 2; }
    count=0
    for file do
        if [ "$file" -ef "$project" ]; then count=$((count+1)); fi
    done
    [ "$count" = 1 ] || { echo 'Repeated project' >&2; exit 2; }
done
pids=''
for project do
    "$editor" "$project" &
    pids="$pids $!"
done
status=0
for pid in $pids; do wait "$pid" || status=1; done
exit "$status"
