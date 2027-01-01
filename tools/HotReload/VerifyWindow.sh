#!/bin/sh
# Every replacement has unique content. Keep the consumer running across
# producer boundaries. Only Wang touches the image contents.
set -eu
export CWANG=0 LC_ALL=C
[ "$#" -eq 3 ] || { echo 'usage: VerifyWindow.sh CLI RELAY HOT_ART_PROBE' >&2; exit 2; }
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
PATH=/nonexistent "$art" 4096 seed
PATH=/nonexistent "$art" 4096 sequence
# About three unique 4096 paints per window. Never run the caller's editor.
OPENSPINE_WATCH_MIB=224 PATH=/nonexistent /bin/sh "$root/tools/HotReload/Watch.sh" "$cli" 50 Rig.spx > writer.log 2>&1 &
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
    grep -F "\"generation\":$gen," reader.log | grep -Fq "\"pageSha256\":[\"$hash\"]"
    printf '%s\n' "$hash" >> hashes
    pid=$(pgrep -P "$writer" | head -n 1)
    if [ -n "$pid" ]; then ps -p "$pid" -o pid= -o rss= >> samples || :; fi
    ps -p "$reader" -o rss= >> engine
    i=$((i+1))
done
[ "$(sort -u hashes | wc -l)" -eq 17 ]
[ "$(grep -c 'watch-window-drained' writer.log)" -ge 2 ]
# A new edit can arrive while the fresh process checks the current
# generation. A stale snapshot must be refused, then successfully retried.
awk '
    /"ok":false/ {
        if (!/"error":"(export inputs changed during packing|source PNG changed during snapshot|export inputs changed before marker)"/) bad=1
        stale++; pending=1
    }
    /"ok":true/ && /"pageWrites":1,/ {pending=0; written++}
    END {
        printf "%d unique page writes, %d superseded snapshots.\n",written,stale
        if (bad || pending || written!=17) exit 1
    }' writer.log
[ "$(grep -c '"texturesOnly":true' reader.log)" -eq 16 ]
ls -di Rig.spx Packed.atlas Packed.bytes Packed.json > last
shasum -a 256 Rig.spx Packed.atlas Packed.bytes Packed.json >> last
cmp initial last
PATH=/nonexistent "$art" 4096 verify
awk '{if($2>m)m=$2; w[$1]=1} END {for(i in w)n++; if(n<3)exit 1;printf "%d sampled writer processes, peak sample %.2f MiB.\n",n,m/1024}' samples
# The first alternate revision needs a second wire buffer. Allow that
# warmup but reject retaining another full buffer for every new input.
awk '
    NR==1 {s=$1}
    {if($1>peak)peak=$1; if($1<=0) bad=1}
    END {
        printf "One engine, %d distinct generations. RSS %.2f to %.2f MiB, peak sample %.2f MiB.\n",NR,s/1024,$1/1024,peak/1024
        if(bad || NR!=17 || peak-s>128*1024) exit 1
    }' engine
