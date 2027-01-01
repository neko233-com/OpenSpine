#!/bin/sh
# Exercise one OpenSpine watcher and three live BlackEngine subscriptions.
# Image synthesis, packing, pixel verification and decoding stay in Wang.
set -eu
export CWANG=0
usage() {
    echo 'sh tools/HotReload/VerifyAsync.sh OPENSPINE_CLI RELAY [HOT_ART_PROBE 4096|8192]' >&2
    exit 2
}
absolute() {
    case "$1" in /*) printf '%s\n' "$1";; *) printf '%s/%s\n' "$PWD" "$1";; esac
}
[ "$#" = 2 ] || [ "$#" = 4 ] || usage
cli=$(absolute "$1")
relay=$(absolute "$2")
probe='' edge=0
if [ "$#" = 4 ]; then
    probe=$(absolute "$3")
    edge=$4
    case "$edge" in 4096|8192) :;; *) usage;; esac
fi
for bin in "$cli" "$relay" "$probe"; do
    if [ -n "$bin" ] && [ ! -x "$bin" ]; then echo "Expected executable $bin" >&2; exit 2; fi
done
root=$PWD
mkdir -p build
work=$(mktemp -d "$root/build/async-check.XXXXXXXX")
writer='' small='' large='' stage=setup
cleanup() {
    code=$?
    trap - EXIT HUP INT TERM
    for child in "$writer" "$small" "$large"; do
        if [ -n "$child" ]; then kill "$child" 2>/dev/null || :; wait "$child" 2>/dev/null || :; fi
    done
    if [ "$code" != 0 ]; then
        echo "Async verification failed during $stage" >&2
        for log in "$work"/*.log "$work"/*/*.log; do
            if [ -f "$log" ]; then tail -n 6 "$log" >&2; fi
        done
    fi
    cd "$root"
    rm -r -- "$work"
    exit "$code"
}
trap cleanup EXIT
trap 'exit 1' HUP INT TERM
cd "$work"
run() { PATH=/nonexistent "$cli" "$@" >/dev/null; }
art_probe() (cd Big && PATH=/nonexistent "$probe" "$edge" "$1")
digest() { shasum -a 256 "$1" | cut -d ' ' -f 1; }
identity() { ls -id "$@"; shasum -a 256 "$@"; }
replace() {
    cp "$1" Edit.tmp
    # Exercise the ordinary timestamp path even on coarse filesystems.
    touch -t 202001010101 Edit.tmp
    mv Edit.tmp "$2"
}
await_event() {
    attempts=0
    until "$@"; do
        attempts=$((attempts+1))
        if [ "$attempts" -gt 800 ]; then echo "Timeout waiting for $*" >&2; exit 1; fi
        for child in "$writer" "$small" "$large"; do
            if [ -n "$child" ] && ! kill -0 "$child" 2>/dev/null; then
                echo "Process $child exited while waiting for $*" >&2; exit 1
            fi
        done
        sleep 0.05
    done
}
# Match the accepted generation, never just an attempted poll.
observed() {
    grep -F "\"format\":\"$2\"" "$1.log" | grep -F "\"generation\":$3," | grep -F '"error":""'
}
verify_frame() {
    stem=$1 format=$2 generation=$3 texture=$4 source=$5
    await_event observed "$stem" "$format" "$generation" >/dev/null
    record=$(observed "$stem" "$format" "$generation" | head -n 1)
    for field in "\"stem\":\"$stem\"" "\"assetSha256\":\"$(digest "$stem.$format")\"" \
            "\"sourceSha256\":\"$(digest "$source")\"" "\"atlasSha256\":\"$(digest "$stem.atlas")\"" \
            "\"pageSha256\":[\"$(digest "$stem.page-0.png")\"]" "\"texturesOnly\":$texture" \
            '"atlasPages":1,' '"drawRuns":1,' '"textureSwitches":0,'; do
        printf '%s\n' "$record" | grep -Fq "$field" || { echo "Missing $field" >&2; exit 1; }
    done
}
pet() {
    verify_frame Game/Pet json "$1" "$2" Pet/Rig.spx
    verify_frame Game/Pet bytes "$1" "$2" Pet/Rig.spx
    cmp Pet/Art/Triangle.png Game/Pet.page-0.png
}
big() {
    verify_frame Big/Packed bytes "$1" "$2" Big/Rig.spx
    printf '%s\n' "$record" | grep -Fq "\"decodedBytes\":$bytes,"
    printf '%s\n' "$record" | grep -Fq '"pageDecodes":1,'
    grep -Fq "\"jsonSha256\":\"$(digest Big/Packed.json)\"" Big/Packed.openspine-hot.json
}
pack_started() {
    grep -F '"project":"Big/Rig.spx"' watch.log | grep -Fq '"phase":"pack-start"'
}
failed_input() {
    grep -F '"project":"Big/Rig.spx"' watch.log | grep -Fq '"ok":false'
}
sample_time() {
    observed "$1" "$2" "$3" | awk -F '"pollUs":' '
        NR==1 && NF>1 {
            split($1,age,"\"markerAgeMs\":")
            printf "BlackEngine %s %s generation %s read and pose %.2f ms", stem, format, gen, $2/1000
            if (length(age[2])) printf ", marker age %d ms", age[2]+0
            print "."
            found=1
        }
        END { if(!found) exit 1 }
    ' stem="$1" format="$2" gen="$3"
}
patch_report() {
    grep -F '"project":"Big/Rig.spx"' watch.log | grep -F '"ok":true' | grep -F '"packedPagePatches":1,'
}
art="$root/examples/ColorSpace"
mkdir -m 700 Big Game Pet
mkdir Pet/Art
cp "$root/examples/ClockworkBirdMesh.spx" Pet/Rig.spx
cp "$art/Color.png" Pet/Art/Triangle.png
run configure-export Pet/Rig.spx assets both ../Game/Pet
run export-now Pet/Rig.spx
if [ -n "$probe" ]; then
    cp "$root/examples/Atelier/Fox.png" "$root/examples/Atelier/Wyrm.png" \
        "$root/examples/Vesper/Portrait.png" "$root/examples/Vesper/Field.png" Big/
    art_probe seed
    height=$edge
    bytes=$((edge*edge*4))
else
    # Sixteen distinct paths, one decoded source, 520 x 544 after extrusion.
    mkdir Big/Art
    cp "$root/examples/ClockworkBirdMesh.spx" Big/Rig.spx
    cp "$art/Color.png" Big/Art/Triangle.png
    for id in 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16; do
        image="Tile$id"
        if [ "$id" = 16 ]; then image=Patch; fi
        cp "$art/Color.png" "Big/$image.png"
        run set-mesh-sample Big/Rig.spx Big/Edit.spx "part-$id" "$image" "$image.png" Body Wing
        mv Big/Edit.spx Big/Rig.spx
    done
    run configure-export Big/Rig.spx packed-1024 both Packed
    height=544
    bytes=$((520*544*4))
fi
cp Big/Patch.png Initial.png
stage=pet-start
# The 8192 sheet needs the entire decoded-pixel budget of a separate reader.
OPENSPINE_PACK_TRACE=1 PATH=/nonexistent "$relay" 1200 Game/Pet json Flap Game/Pet bytes Flap >Game/Pet.log 2>&1 &
small=$!
pet 1 false
stage=overlap
OPENSPINE_PACK_TRACE=1 PATH=/nonexistent "$cli" watch-exports 50 Big/Rig.spx Pet/Rig.spx >watch.log 2>&1 &
writer=$!
await_event pack_started
replace "$art/Data.png" Pet/Art/Triangle.png
await_event observed Game/Pet json 2 >/dev/null
await_event observed Game/Pet bytes 2 >/dev/null
if [ -n "$probe" ]; then
    if [ -e Big/Packed.openspine-hot.json ]; then echo 'Big commit preceded the Pet update' >&2; exit 1; fi
    echo "Both Pet subscriptions advanced during the $edge cold pack."
fi
pet 2 true
stage=big-start
await_event test -s Big/Packed.openspine-hot.json
OPENSPINE_PACK_TRACE=1 PATH=/nonexistent "$relay" 1200 Big/Packed bytes Flap >Big/Packed.log 2>&1 &
large=$!
big 1 false
fixed=$(identity Big/Packed.atlas Big/Packed.json Big/Packed.bytes)
first=$(digest Big/Packed.page-0.png)
stage=local-edit
if [ -n "$probe" ]; then art_probe change; else replace "$art/OverBlack.png" Big/Patch.png; fi
big 2 true
read_rows=$(printf '%s\n' "$record" | sed -E 's/.*"decodedRows":([0-9]+).*/\1/')
read_hits=$(printf '%s\n' "$record" | sed -E 's/.*"reusedRows":([0-9]+).*/\1/')
[ "$read_rows" -gt 0 ] && [ "$read_hits" -gt 0 ] && [ $((read_rows+read_hits)) = "$height" ] || exit 1
echo "BlackEngine decoded $read_rows rows and reused $read_hits."
[ "$first" != "$(digest Big/Packed.page-0.png)" ]
[ "$fixed" = "$(identity Big/Packed.atlas Big/Packed.json Big/Packed.bytes)" ]
await_event patch_report >/dev/null
report=$(patch_report | head -n 1)
for field in '"packedSourceDecodes":1,' '"packedTileBlits":1,' '"pageWrites":1,' '"atlasWrites":0,' '"skeletonWrites":0,'; do
    printf '%s\n' "$report" | grep -Fq "$field" || { echo "Missing $field" >&2; exit 1; }
done
rows=$(printf '%s\n' "$report" | sed -E 's/.*"packedRowEncodes":([0-9]+).*/\1/')
reuse=$(printf '%s\n' "$report" | sed -E 's/.*"packedRowReuses":([0-9]+).*/\1/')
[ "$rows" -gt 0 ] && [ "$reuse" -gt 0 ] && [ $((rows+reuse)) = "$height" ] || exit 1
echo "Patched one source and one tile. Encoded $rows rows and reused $reuse."
# Only include time inside each watcher's pack start/completion interval.
# Observation order above also checks BOTH engine subscriptions independently.
awk -F '"timeUs":' '
    NF > 1 && /"project":"Big\/Rig.spx"/ {
        if (/"phase":"pack-start"/) start=$2+0
        if (/"ok":true/ && /"pageWrites":1,/) {
            if (/"packedPagePatches":1,/) patch=$2-start
            else {origin=start; cold=$2-start}
        }
    }
    NF > 1 && /"project":"Pet\/Rig.spx"/ && /"ok":true/ && /"pageWrites":1,/ {pet=$2+0}
    END {
        if (!origin || !pet || cold<=0 || patch<=0) exit 1
        printf "Worker timing in ms. Big cold %.2f, Big patch %.2f, Pet commit relative to Big start %.2f.\n", cold/1000, patch/1000, (pet-origin)/1000
    }
' watch.log
sample_time Game/Pet json 2
sample_time Game/Pet bytes 2
sample_time Big/Packed bytes 2
if [ -n "$probe" ]; then art_probe verify; fi
stage=invalid-source
if failed_input; then echo 'Unexpected failure before malformed input' >&2; exit 1; fi
stable=$(identity Big/Packed.openspine-hot.json Big/Packed.page-0.png)
printf 'invalid source\n' >Malformed.tmp
mv Malformed.tmp Big/Patch.png
await_event failed_input
replace "$art/OverBlack.png" Pet/Art/Triangle.png
pet 3 true
[ "$stable" = "$(identity Big/Packed.openspine-hot.json Big/Packed.page-0.png)" ]
stage=recovery
replace Initial.png Big/Patch.png
big 3 true
[ "$fixed" = "$(identity Big/Packed.atlas Big/Packed.json Big/Packed.bytes)" ]
[ "$first" = "$(digest Big/Packed.page-0.png)" ]
echo 'Malformed input preserved the committed page while Pet advanced. All three BlackEngine subscriptions reached generation 3.'
