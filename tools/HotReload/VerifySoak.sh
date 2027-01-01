#!/bin/sh
# Keep all three PIDs fixed. The shell only schedules edits, compares
# file identities and digests, and samples logs and RSS. Wang handles pixels.
set -eu
export CWANG=0 LC_ALL=C OPENSPINE_PACK_TRACE=1
usage() {
    echo 'sh tools/HotReload/VerifySoak.sh OPENSPINE_CLI RELAY [ROUNDS [HOT_ART_PROBE 4096|8192 [unique]]]' >&2
    exit 2
}
absolute() {
    case "$1" in /*) printf '%s\n' "$1";; *) printf '%s/%s\n' "$PWD" "$1";; esac
}
number() {
    case "$1" in ''|0*|*[!0-9]*|?????*) usage;; esac
    [ "$1" -ge "$2" ] && [ "$1" -le "$3" ] || usage
}
case "$#" in 2|3|5|6) ;; *) usage;; esac
cli=$(absolute "$1")
relay=$(absolute "$2")
rounds=${3-60}
cap=${OPENSPINE_SOAK_RSS_MIB-2048}
pause=${OPENSPINE_SOAK_PAUSE-0.2}
number "$rounds" 6 1200
number "$cap" 8 4096
case "$pause" in 0|0.2|0.5|1|2) ;; *) usage;; esac
measure=${OPENSPINE_SOAK_HEAP-0}
case "$measure" in
    0) ;;
    1) [ "$(uname -s)" = Darwin ] && [ -x /usr/bin/heap ] && [ "$rounds" -ge 16 ] || {
        echo 'Heap sampling requires macOS heap and at least 16 rounds' >&2; exit 2; } ;;
    *) usage ;;
esac
# A heap budget is opt-in. A zero limit checks for any retained bytes.
heap_limit=${OPENSPINE_SOAK_HEAP_MAX_KIB-}
if [ "${OPENSPINE_SOAK_HEAP_MAX_KIB+x}" = x ]; then
    [ "$measure" = 1 ] || usage
    case "$heap_limit" in 0) ;; *) number "$heap_limit" 1 9999 ;; esac
fi
early=$((rounds/8))
late=$((rounds-early-2))
edge=0 probe='' unique=0
if [ "$#" = 6 ]; then
    [ "$6" = unique ] || usage
    case "$rounds" in 16|64|96|128) unique=1;; *) usage;; esac
fi
if [ "$#" -ge 5 ]; then
    probe=$(absolute "$4")
    edge=$5
    case "$edge" in 4096|8192) ;; *) usage;; esac
fi
for bin in "$cli" "$relay" "$probe"; do
    if [ -n "$bin" ] && { [ ! -f "$bin" ] || [ ! -x "$bin" ]; }; then usage; fi
done

root=$PWD
mkdir -p build
work=$(mktemp -d "$root/build/soak.XXXXXXXX")
writer='' pet='' big='' stage=setup round=0
cleanup() {
    rc=$?
    trap - EXIT HUP INT TERM
    for pid in "$writer" "$pet" "$big"; do
        if [ -n "$pid" ]; then kill "$pid" 2>/dev/null || :; wait "$pid" 2>/dev/null || :; fi
    done
    if [ "$rc" != 0 ]; then
        echo "Soak failed during $stage at round $round" >&2
        if [ "$stage" != rss ]; then
            for log in "$work"/*.log; do
                if [ -f "$log" ]; then
                    echo "${log##*/}" >&2
                    tail -n 2 "$log" | cut -c 1-320 >&2
                fi
            done
        fi
    fi
    cd "$root"
    rm -r -- "$work"
    exit "$rc"
}
trap cleanup EXIT
trap 'exit 1' HUP INT TERM
cd "$work"
run() { PATH=/nonexistent "$cli" "$@" >/dev/null; }
art() (cd Big && PATH=/nonexistent "$probe" "$edge" "$@")
digest() { shasum -a 256 "$1" | awk 'length($1)==64 {print $1; ok=1} END {if(!ok) exit 1}'; }
fixed() {
    set -- Big/Rig.spx Pet/Rig.spx Big/Packed.atlas Big/Packed.json Big/Packed.bytes \
        Game/Pet.atlas Game/Pet.json Game/Pet.bytes
    ls -di "$@"
    shasum -a 256 "$@"
}
replace() {
    cp "$1" edit.tmp
    # Alternate the stamp too, even for same-size PNGs on a coarse clock.
    touch -t "$3" edit.tmp
    mv edit.tmp "$2"
}
# Sample only our own children. Keep in-flight readings out of the
# settled-window calculation but subject them to the same memory ceiling.
sample() {
    pids=$pet${writer:+,$writer}${big:+,$big}
    ps -p "$pids" -o pid= -o rss= | awk -v ids="$pids" -v cap="$cap" -v r="$1" '
        {rss[$1]=$2}
        END {
            n=split(ids,p,",")
            for(i=1;i<=n;i++) {
                if(!(rss[p[i]]>0) || rss[p[i]]>cap*1024) {
                    printf "pid %s missing or over %d MiB, sampled RSS %d KiB\n",p[i],cap,rss[p[i]] >"/dev/stderr"
                    exit 1
                }
            }
            if(r>=0 && n==3) printf "%d %d %d %d\n",r,rss[p[2]],rss[p[1]],rss[p[3]]
        }
    ' >>rss.log
}
# Sample settled generations. heap pauses a process briefly. Only use
# our three child PIDs and keep raw reports in the private scratch root.
sample_heap() {
    /usr/bin/heap "$2" >"heap-$1.$round"
    awk -v label="$1" -v round="$round" '
        /^All zones: [0-9]+ nodes \([0-9]+ bytes\)$/ {
            sub(/^\(/,"",$5)
            print label,round,$3,$5
            hits++
        }
        END {if(hits!=1) exit 1}
    ' "heap-$1.$round" >>heap.log
}
await() {
    tries=0
    until "$@"; do
        if [ $((tries%10)) = 0 ]; then sample -1; fi
        if [ "$tries" -ge 1200 ]; then echo "Timed out waiting for $*" >&2; exit 1; fi
        tries=$((tries+1))
        sleep 0.05
    done
}
pet_seen() {
    tail -n 4 pet.log | awk -v g="$1" '
        index($0,"\"generation\":"g",") && /"error":""/ {
            if(/"format":"json"/) j=1
            if(/"format":"bytes"/) b=1
        }
        END {exit !(j && b)}'
}
both_seen() {
    tail -n 2 big.log | grep -F "\"generation\":$1," | grep -Fq '"error":""' && pet_seen "$2"
}
started() { grep -F '"project":"Big/Rig.spx"' writer.log | grep -Fq '"phase":"pack-start"'; }

colors="$root/examples/ColorSpace"
mkdir -m 700 Big Game Pet
mkdir Pet/Art
cp "$root/examples/ClockworkBirdMesh.spx" Pet/Rig.spx
cp "$colors/Color.png" Pet/Art/Triangle.png
run configure-export Pet/Rig.spx assets both ../Game/Pet
run export-now Pet/Rig.spx
if [ -n "$probe" ]; then
    cp "$root/examples/Atelier/Fox.png" "$root/examples/Atelier/Wyrm.png" \
        "$root/examples/Vesper/Portrait.png" "$root/examples/Vesper/Field.png" Big/
    art seed
    if [ "$unique" = 1 ]; then
        batch=0
        while [ $((batch*16)) -lt "$rounds" ]; do
            art sequence "$batch"
            batch=$((batch+1))
        done
        [ "$(shasum -a 256 Big/Patch.png Big/Paint*.png | awk '{print $1}' | sort -u | wc -l)" -eq $((rounds+1)) ]
    fi
    bytes=$((4*edge*edge))
else
    # Same bounded 520x544 atlas as VerifyAsync. Exercise the row codec.
    mkdir Big/Art
    cp "$root/examples/ClockworkBirdMesh.spx" Big/Rig.spx
    cp "$colors/Color.png" Big/Art/Triangle.png
    for id in 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16; do
        name=Tile$id
        if [ "$id" = 16 ]; then name=Patch; fi
        cp "$colors/Color.png" "Big/$name.png"
        run set-mesh-sample Big/Rig.spx Big/New.spx "part-$id" "$name" "$name.png" Body Wing
        mv Big/New.spx Big/Rig.spx
    done
    run configure-export Big/Rig.spx packed-1024 both Packed
    cp "$colors/OverBlack.png" Big/Replacement.png
    bytes=$((4*520*544))
fi
cp Big/Patch.png Initial.png
stage=start
echo "Soak rounds=$rounds pause=$pause capMiB=$cap rgbaBytes=$bytes"
PATH=/nonexistent "$relay" 864000 Game/Pet json Flap Game/Pet bytes Flap >pet.log 2>&1 &
pet=$!
await pet_seen 1
PATH=/nonexistent "$cli" watch-exports 50 Big/Rig.spx Pet/Rig.spx >writer.log 2>&1 &
writer=$!
await started
replace "$colors/Data.png" Pet/Art/Triangle.png 202001010102
await pet_seen 2
if [ -n "$probe" ]; then
    [ ! -e Big/Packed.openspine-hot.json ] || { echo 'Pet missed cold-pack overlap' >&2; exit 1; }
    echo "Both Pet subscriptions advanced during the $edge cold pack."
fi
await test -s Big/Packed.openspine-hot.json
PATH=/nonexistent "$relay" 864000 Big/Packed bytes Flap >big.log 2>&1 &
big=$!
await both_seen 1 2
fixed >initial.txt
initial=$(digest Big/Packed.page-0.png)
if [ "$unique" = 1 ]; then echo "$initial" >pages.sha; fi
sample 0
stage=updates
start=$(date +%s)
while [ "$round" -lt "$rounds" ]; do
    round=$((round+1))
    if [ $((round%2)) = 1 ]; then
        patch=Big/Replacement.png
        pet_image="$colors/Color.png"
        big_stamp=202001010102 pet_stamp=202001010101
    else
        patch=Initial.png
        pet_image="$colors/Data.png"
        big_stamp=202001010101 pet_stamp=202001010102
    fi
    if [ "$unique" = 1 ]; then patch="Big/Paint$round.png"; fi
    replace "$patch" Big/Patch.png "$big_stamp"
    replace "$pet_image" Pet/Art/Triangle.png "$pet_stamp"
    await both_seen $((round+1)) $((round+2))
    if [ "$unique" = 1 ]; then
        digest Big/Packed.page-0.png >>pages.sha
    fi
    if [ "$round" = 1 ]; then
        alternate=$(digest Big/Packed.page-0.png)
        [ "$initial" != "$alternate" ]
    fi
    cmp Pet/Art/Triangle.png Game/Pet.page-0.png
    sample "$round"
    if [ "$measure" = 1 ] && { [ "$round" = "$early" ] || [ "$round" = "$late" ]; }; then
        sample_heap writer "$writer"
        sample_heap Pet "$pet"
        sample_heap Big "$big"
        sample -1
    fi
    if [ $((round%10)) = 0 ] || [ "$round" = "$rounds" ]; then
        echo "Elapsed $(($(date +%s)-start)) s. Round and RSS KiB (writer, Pet, Big) $(tail -n 1 rss.log)"
    fi
    if [ "$pause" != 0 ] && [ "$round" != "$rounds" ]; then sleep "$pause"; fi
done

stage=integrity
fixed >last.txt
cmp initial.txt last.txt
if [ "$unique" = 1 ]; then
    [ "$(sort -u pages.sha | wc -l)" -eq "$((rounds+1))" ]
    expected=$(tail -n 1 pages.sha)
elif [ $((round%2)) = 1 ]; then expected=$alternate; else expected=$initial; fi
[ "$(digest Big/Packed.page-0.png)" = "$expected" ]
# Validate each accepted generation, not just the last frame. Reports are
# Wang canonical JSON. The three streams are sequential within each format.
check_stream() {
    awk -v unique="$unique" -v stem="$1" -v fmt="$2" -v n="$3" -v a="$4" -v b="$5" -v size="$6" \
        -v source="$(digest "$7")" -v atlas="$(digest "$1.atlas")" -v asset="$(digest "$1.$2")" '
        function text(k,v) {return index($0,"\"" k "\":\"" v "\"")}
        function number(k,v) {return index($0,"\"" k "\":" v ",")}
        text("format",fmt) {
            g++
            page=(g%2?a:b)
            if(unique && stem=="Big/Packed" && (getline page <"pages.sha")!=1) {bad=1; exit}
            if(!text("stem",stem) || !text("error","") || !number("generation",g) ||
                !text("sourceSha256",source) || !text("atlasSha256",atlas) ||
                !text("assetSha256",asset) || !number("decodedBytes",size) ||
                !index($0,"\"pageSha256\":[\"" page "\"]") ||
                !number("atlasPages",1) || !number("drawRuns",1) ||
                !number("textureSwitches",0) || !number("texturesOnly",g>1?"true":"false")) {
                printf "Bad generation %s %s %d\n",stem,fmt,g >"/dev/stderr"
                bad=1
                exit
            }
            if(!index($0,"\"pollUs\":")) {bad=1; exit}
            split($0,fields,"\"pollUs\":")
            elapsed=fields[2]+0
            if(g>1) {total+=elapsed; if(elapsed>peak) peak=elapsed}
        }
        END {
            if(bad || g!=n) exit 1
            printf "%s %s verified %d generations. Read and pose mean %.2f ms, max %.2f ms.\n",stem,fmt,g,total/(g-1)/1000,peak/1000
        }' "$8"
}
check_stream Big/Packed bytes $((rounds+1)) "$initial" "$alternate" "$bytes" Big/Rig.spx big.log
for fmt in json bytes; do
    check_stream Game/Pet "$fmt" $((rounds+2)) "$(digest "$colors/Color.png")" \
        "$(digest "$colors/Data.png")" 65536 Pet/Rig.spx pet.log
done
awk -v unique="$unique" -v rounds="$rounds" '
    /"ok":false/ {bad=1}
    /"project":"Big\/Rig.spx"/ && /"phase":"pack-start"/ {split($0,t,"\"timeUs\":"); start=t[2]+0}
    /"project":"Big\/Rig.spx"/ && /"ok":true/ && /"pageWrites":1,/ {
        split($0,t,"\"timeUs\":"); us=t[2]-start
        if(us<=0) bad=1
        if(changes++) {
            if(!/"atlasWrites":0,/ || !/"skeletonWrites":0,/) bad=1
            if(unique && (!/"packedPagePatches":1,/ || !/"packedSourceDecodes":1,/ || !/"revisionReused":false/)) bad=1
            if(/"packedBufferReuses":1,/) reused++
            total+=us; if(us>peak) peak=us
        }
    }
    END {
        if(unique) printf "%d distinct pages, %d reused inactive PNG buffers.\n",changes,reused
        if(bad || changes!=rounds+1 || (unique && reused<rounds-2)) exit 1
        printf "Big publishes mean %.2f ms, max %.2f ms across %d page replacements.\n",total/rounds/1000,peak/1000,rounds
    }' writer.log
if [ -n "$probe" ]; then art verify; fi

stage=heap
heap_status=0
if [ "$measure" = 1 ]; then
    awk -v first="$early" -v last="$late" -v limit="$heap_limit" '
        $2==first {objects[$1]=$3; bytes[$1]=$4; next}
        $2==last && ($1 in bytes) {
            printf "%s heap rounds %d..%d, %.0f -> %.0f bytes, %+.0f allocations, %+.2f KiB/round.\n",$1,first,last,bytes[$1],$4,$3-objects[$1],($4-bytes[$1])/(last-first)/1024
            if(length(limit) && $4-bytes[$1] > (last-first)*1024*limit) {
                printf "%s exceeds live heap budget of %d KiB/round.\n",$1,limit >"/dev/stderr"
                bad=1
            }
            delete bytes[$1]
            count++
        }
        END {if(count!=3 || bad) exit 1}
    ' heap.log || heap_status=1
fi
stage=rss
awk -v rounds="$rounds" '
    BEGIN {w=int(rounds/3); name[2]="writer"; name[3]="Pet"; name[4]="Big"}
    {
        if($1!=NR-1 || NF!=4) bad=1
        for(i=2;i<=4;i++){
            if($1==0) first[i]=$i
            # Keep allocator churn visible even if the OS reclaims a large
            # cold canvas between windows. Exclude only the first two swaps.
            if($1>2 && $i>previous[i]) growth[i]+=$i-previous[i]
            previous[i]=$i
            if($i>peak[i]) peak[i]=$i
            if($1>rounds-w) late[i]+=$i
            else if($1>rounds-2*w) middle[i]+=$i
        }
    }
    END {
        for(i=2;i<=4;i++){
            drift=(late[i]-middle[i])/w/1024
            printf "%s RSS MiB first %.2f, peak sample %.2f, last %.2f, mean delta over two %d-round windows %+.2f.\n",name[i],first[i]/1024,peak[i]/1024,$i/1024,w,drift
            if(rounds>2) printf "%s positive RSS deltas after warmup %.2f KiB/round.\n",name[i],growth[i]/(rounds-2)
            if(drift>16) bad=1
        }
        if(NR!=rounds+1 || bad) exit 1
    }' rss.log
echo "All streams passed the sampled RSS gate (16 MiB per stream)."
if [ "$heap_status" != 0 ]; then
    stage=heap
    exit 1
fi
