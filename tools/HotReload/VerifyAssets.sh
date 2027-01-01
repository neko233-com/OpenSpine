#!/bin/sh
# Only native Wang executables process images.
set -eu
export CWANG=0
if [ "$#" -lt 2 ] || [ "$#" -gt 3 ]; then
    echo 'sh tools/HotReload/VerifyAssets.sh OPENSPINE_CLI RELAY [RELAY_WINDOW]' >&2
    exit 2
fi
absolute() {
    case "$1" in /*) printf '%s\n' "$1";; *) printf '%s/%s\n' "$PWD" "$1";; esac
}
cli=$(absolute "$1")
relay=$(absolute "$2")
viewer=''
if [ "$#" = 3 ]; then viewer=$(absolute "$3"); fi
for bin in "$cli" "$relay" "$viewer"; do
    if [ -n "$bin" ] && [ ! -x "$bin" ]; then echo "Expected executable $bin" >&2; exit 2; fi
done
root=$PWD
mkdir -p build
work=$(mktemp -d "$root/build/asset-check.XXXXXXXX")
writer='' reader='' window='' stage=setup
cleanup() {
    code=$?
    trap - EXIT INT TERM HUP
    for child in "$writer" "$reader" "$window"; do
        if [ -n "$child" ]; then kill "$child" 2>/dev/null || :; wait "$child" 2>/dev/null || :; fi
    done
    if [ "$code" != 0 ]; then
        echo "Asset verification failed during $stage" >&2
        for log in "$work"/*.log; do
            if [ -f "$log" ]; then tail -n 12 "$log" >&2; fi
        done
    fi
    cd "$root"
    rm -r -- "$work"
    exit "$code"
}
trap cleanup EXIT
trap 'exit 1' INT TERM HUP
cd "$work"
run() { PATH=/nonexistent "$cli" "$@" >/dev/null; }
digest() { shasum -a 256 "$1" | cut -d ' ' -f 1; }
# A redundant atomic replacement can change the inode even for identical data.
identity() { ls -id "$@"; shasum -a 256 "$@"; }
await_event() {
    attempts=0
    until "$@"; do
        attempts=$((attempts+1))
        if [ "$attempts" -gt 50 ]; then echo "Timeout waiting for $*" >&2; exit 1; fi
        sleep 0.1
    done
}
art="$root/examples/ColorSpace"
mkdir -p Art/Art Game Preview
cp "$root/examples/ClockworkBirdMesh.spx" Art/Hero.spx
run set-mesh-sample Art/Hero.spx Art/Pet.spx mesh-01 Pet Art/Pet.png Body Wing
cp "$art/Color.png" Art/Art/Triangle.png
cp "$art/Color.png" Art/Art/Pet.png
run configure-export Art/Hero.spx assets both ../Game/Hero json ../Preview/Hero
run configure-export Art/Pet.spx assets binary ../Game/Pet
PATH=/nonexistent "$cli" watch-exports 100 Art/Hero.spx Art/Pet.spx >watch.log 2>&1 &
writer=$!
for stem in Game/Hero Preview/Hero Game/Pet; do
    await_event test -s "$stem.openspine-hot.json"
done
[ ! -e Preview/Hero.bytes ] && [ ! -e Game/Pet.json ] || exit 1
set -- Game/Hero json Flap Game/Hero bytes Flap Game/Pet bytes Flap
PATH=/nonexistent "$relay" 120 "$@" >relay.log 2>&1 &
reader=$!
if [ -n "$viewer" ]; then
    OPENSPINE_RELAY_CHECK=1 PATH=/nonexistent "$viewer" 120 "$@" >window.log 2>&1 &
    window=$!
fi
matching() {
    grep -F "\"stem\":\"$1\"" relay.log | grep -F "\"format\":\"$2\"" |
        grep -F "\"generation\":$3," | grep -F '"error":""'
}
check_engine() {
    await_event matching "$1" "$2" "$3" >/dev/null
    pages=1
    if [ -f "$1.page-1.png" ]; then pages=2; fi
    if [ -n "$viewer" ]; then
        await_event grep -Fq "$1.$2 generation=$3 textures=$pages/$pages" window.log
    fi
    png="\"$(digest "$1.page-0.png")\""
    if [ "$pages" = 2 ]; then png="$png,\"$(digest "$1.page-1.png")\""; fi
    atlas=$(digest "$1.atlas")
    payload=$(digest "$1.$2")
    source=$(digest "Art/${1#Game/}.spx")
    record=$(matching "$1" "$2" "$3" | head -n 1)
    for field in "\"atlasSha256\":\"$atlas\"" "\"pageSha256\":[$png]" \
            "\"assetSha256\":\"$payload\"" "\"sourceSha256\":\"$source\"" \
            "\"triangles\":$pages," "\"texturesOnly\":$4"; do
        printf '%s\n' "$record" | grep -Fq "$field"
    done
    if [ "$1" = Game/Hero ]; then
        x=$(printf '%s\n' "$record" | sed -E 's/.*"vertex1X":([-0-9.e+]+).*/\1/')
        case "$3" in
            1|2) awk -v x="$x" 'BEGIN {exit !(x>50 && x<60)}';;
            *) awk -v x="$x" 'BEGIN {exit !(x>130 && x<140)}';;
        esac
    fi
}
check_hero() {
    check_engine Game/Hero json "$1" "$2"
    check_engine Game/Hero bytes "$1" "$2"
    cmp Art/Art/Triangle.png Game/Hero.page-0.png
    cmp Game/Hero.page-0.png Preview/Hero.page-0.png
    cmp Game/Hero.json Preview/Hero.json
    cmp Game/Hero.atlas Preview/Hero.atlas
}
art_change() {
    cp "$1" Art/Art/Edit.png
    # Same-size, same-mtime replacement on a coarse filesystem.
    touch -r "$2" Art/Art/Edit.png
    mv Art/Art/Edit.png "$2"
}
stage=initial
check_hero 1 false
check_engine Game/Pet bytes 1 false
cmp Art/Art/Pet.png Game/Pet.page-0.png
pet=$(identity Game/Pet.*)
fixed=$(identity Game/Hero.atlas Game/Hero.json Game/Hero.bytes Preview/Hero.atlas Preview/Hero.json)
stage=art
art_change "$art/OverBlack.png" Art/Art/Triangle.png
check_hero 2 true
[ "$fixed" = "$(identity Game/Hero.atlas Game/Hero.json Game/Hero.bytes Preview/Hero.atlas Preview/Hero.json)" ]
echo 'Artwork refreshed both formats and both targets without replacing skeletons or atlases.'
sheets=$(identity Game/Hero.atlas Game/Hero.page-0.png Preview/Hero.atlas Preview/Hero.page-0.png)
for edit in bone animation; do
    stage=$edit
    prev_json=$(digest Game/Hero.json)
    prev_binary=$(digest Game/Hero.bytes)
    if [ "$edit" = bone ]; then
        run set-bone Art/Hero.spx Art/Edit.spx Body Body - 80 0 0 80
        next=3
    else
        run set-key Art/Hero.spx Art/Edit.spx Flap Wing 0.5 35 0 0
        next=4
    fi
    mv Art/Edit.spx Art/Hero.spx
    check_hero "$next" false
    [ "$prev_json" != "$(digest Game/Hero.json)" ]
    [ "$prev_binary" != "$(digest Game/Hero.bytes)" ]
    [ "$sheets" = "$(identity Game/Hero.atlas Game/Hero.page-0.png Preview/Hero.atlas Preview/Hero.page-0.png)" ]
    [ "$pet" = "$(identity Game/Pet.*)" ]
    echo "$edit updated both skeleton formats and preserved PNG, atlas and the other project."
done
stage=corrupt-source
hero=$(identity Game/Hero.* Preview/Hero.*)
printf 'invalid PNG input\n' >Art/Art/Bad.png
mv Art/Art/Bad.png Art/Art/Triangle.png
await_event grep -Fq '"ok":false' watch.log
[ "$hero" = "$(identity Game/Hero.* Preview/Hero.*)" ]
stage=independent-project
art_change "$art/Data.png" Art/Art/Pet.png
check_engine Game/Pet bytes 2 true
cmp Art/Art/Pet.png Game/Pet.page-0.png
[ "$hero" = "$(identity Game/Hero.* Preview/Hero.*)" ]
pet=$(identity Game/Pet.*)
stage=recovery
art_change "$art/Color.png" Art/Art/Triangle.png
check_hero 5 true
[ "$pet" = "$(identity Game/Pet.*)" ]
echo 'Malformed Hero art preserved the last good outputs while Pet advanced. Hero recovered.'
stage=add-page
base=$(identity Game/Hero.page-0.png Preview/Hero.page-0.png)
cp "$art/OverBlack.png" Art/Art/Detail.png
run set-mesh-sample Art/Hero.spx Art/Edit.spx mesh-02 Detail Art/Detail.png Body Wing
mv Art/Edit.spx Art/Hero.spx
check_hero 6 false
cmp Art/Art/Detail.png Game/Hero.page-1.png
cmp Art/Art/Detail.png Preview/Hero.page-1.png
stage=change-one-page
fixed=$(identity Game/Hero.atlas Game/Hero.json Game/Hero.bytes Preview/Hero.atlas Preview/Hero.json)
art_change "$art/Data.png" Art/Art/Detail.png
check_hero 7 true
cmp Art/Art/Detail.png Game/Hero.page-1.png
cmp Art/Art/Detail.png Preview/Hero.page-1.png
[ "$fixed" = "$(identity Game/Hero.atlas Game/Hero.json Game/Hero.bytes Preview/Hero.atlas Preview/Hero.json)" ]
[ "$base" = "$(identity Game/Hero.page-0.png Preview/Hero.page-0.png)" ]
[ "$pet" = "$(identity Game/Pet.*)" ]
echo 'New atlas page loaded. Its next pixel edit preserved page 0, skeletons and both atlases.'
stage=shutdown
wait "$reader" || { reader=''; exit 1; }
reader=''
if [ -n "$viewer" ]; then
    wait "$window" || { window=''; exit 1; }
    window=''
    grep -E '^frames=360 changed=[1-9][0-9]+ texturedTriangles=[1-9][0-9]+' window.log
fi
grep -F '"stem":"Game/Hero"' relay.log | tail -n 2 | grep -Fc '"generation":7,' | grep -qx 2
grep -F '"stem":"Game/Pet"' relay.log | tail -n 1 | grep -Fq '"generation":2,'
echo 'Three live BlackEngine subscriptions reached generations 7, 7 and 2.'
