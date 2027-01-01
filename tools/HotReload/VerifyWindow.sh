#!/bin/sh
# Every replacement has unique content. Keep both processes running
# across all generations. Only Wang touches the image contents.
set -eu
export CWANG=0 LC_ALL=C
case "$#" in 3|4) ;; *) echo 'usage: VerifyWindow.sh CLI RELAY HOT_ART_PROBE [4096|8192]' >&2; exit 2;; esac
edge=${4-4096}
case "$edge" in 4096|8192) ;; *) exit 2;; esac
root=$PWD
absolute() { case "$1" in /*) printf '%s\n' "$1";; *) printf '%s/%s\n' "$root" "$1";; esac; }
cli=$(absolute "$1"); relay=$(absolute "$2"); art=$(absolute "$3")
for f in "$cli" "$relay" "$art"; do [ -x "$f" ] && [ -f "$f" ] || exit 2; done
mkdir -p build
work=$(mktemp -d "$root/build/verify-window.XXXXXXXX")
writer='' reader=''
cleanup() {
    rc=$?
    trap - EXIT HUP INT TERM
    for pid in "$writer" "$reader"; do
        if [ -n "$pid" ]; then kill "$pid" 2>/dev/null || :; wait "$pid" 2>/dev/null || :; fi
    done
    if [ "$rc" != 0 ]; then
        tail -n 3 writer.log 2>/dev/null || :
        tail -n 3 reader.log 2>/dev/null || :
    fi
    cd "$root"
    rm -r -- "$work"
    exit "$rc"
}
trap cleanup EXIT
trap 'exit 1' HUP INT TERM
cp examples/Atelier/Fox.png examples/Atelier/Wyrm.png \
   examples/Vesper/Portrait.png examples/Vesper/Field.png "$work/"
cd "$work"
PATH=/nonexistent "$art" "$edge" seed
PATH=/nonexistent "$art" "$edge" sequence
# Watch.sh execs the native publisher in this same PID.
PATH=/nonexistent /bin/sh "$root/tools/HotReload/Watch.sh" "$cli" 50 Rig.spx > writer.log 2>&1 &
writer=$!
tries=0
until [ -s Packed.openspine-hot.json ]; do
    kill -0 "$writer"; tries=$((tries+1)); [ "$tries" -lt 900 ] || exit 1; sleep 0.05
done
PATH=/nonexistent "$relay" 864000 Packed bytes Flap >reader.log 2>&1 &
reader=$!
ls -di Rig.spx Packed.atlas Packed.bytes Packed.json > initial
shasum -a 256 Rig.spx Packed.atlas Packed.bytes Packed.json >> initial
i=0
while [ "$i" -le 16 ]; do
    if [ "$i" -gt 0 ]; then
        cp "Paint$i.png" next.tmp
        mv next.tmp Patch.png
    fi
    gen=$((i+1)); tries=0
    until grep -F "\"generation\":$gen," reader.log | grep -Fq '"error":""'; do
        kill -0 "$reader"; kill -0 "$writer"
        tries=$((tries+1)); [ "$tries" -lt 900 ] || exit 1; sleep 0.05
    done
    hash=$(shasum -a 256 Packed.page-0.png | awk '{print $1}')
    grep -F "\"generation\":$gen," reader.log | grep -F '"error":""' | grep -Fq "\"pageSha256\":[\"$hash\"]"
    printf '%s\n' "$hash" >> hashes
    ps -p "$writer,$reader" -o pid= -o rss= >> samples
    i=$((i+1))
done
[ "$(sort -u hashes | wc -l)" -eq 17 ]
# Each edit waits for the previous generation. No superseded snapshots
# or restarts are expected, even if a later retry would succeed.
awk '
    /watch-window-drained/ || /"ok":false/ {bad=1}
    /"ok":true/ && /"pageWrites":1,/ {
        written++
        if (/"packedBufferReuses":1,/) reused++
        if (written>1 && (!/"packedPagePatches":1,/ || !/"packedSourceDecodes":1,/ || /"revisionReused":true/)) bad=1
    }
    END {
        if (bad || written!=17 || reused<14) exit 1
        printf "%d unique page writes, %d reused inactive PNG buffers.\n",written,reused
    }' writer.log
[ "$(grep -c '"generation":' reader.log)" -eq 17 ]
[ "$(grep -c '"texturesOnly":true' reader.log)" -eq 16 ]
ls -di Rig.spx Packed.atlas Packed.bytes Packed.json > last
shasum -a 256 Rig.spx Packed.atlas Packed.bytes Packed.json >> last
cmp initial last
PATH=/nonexistent "$art" "$edge" verify
# Allow one-time buffer warmup. Enforce the same growth limit independently
# for the original publisher and engine, measured after each generation.
awk -v writer="$writer" -v reader="$reader" '
    BEGIN {name[writer]="writer"; name[reader]="engine"}
    {
        if(NF!=2 || !($1 in name) || $2<=0) bad=1
        if(++count[$1]==1) first[$1]=$2
        if(count[$1]==4) warm[$1]=$2
        if($2>peak[$1]) peak[$1]=$2
        last[$1]=$2
    }
    END {
        for(pid in name) {
            printf "%s PID %s, %d generations. RSS MiB first %.2f, peak sample %.2f, last %.2f.\n",name[pid],pid,count[pid],first[pid]/1024,peak[pid]/1024,last[pid]/1024
            printf "%s after warmup (generation 4 to 17) %+.2f MiB.\n",name[pid],(last[pid]-warm[pid])/1024
            if(count[pid]!=17 || peak[pid]-first[pid]>128*1024) bad=1
        }
        if(bad) exit 1
    }' samples
kill -0 "$writer"
kill -0 "$reader"
