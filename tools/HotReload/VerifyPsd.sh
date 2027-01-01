#!/bin/sh
# Native Wang processes perform all PSD, SPX, atlas, PNG and runtime I/O.
set -eu
export CWANG=0
if [ "$#" != 3 ]; then
    echo 'sh tools/HotReload/VerifyPsd.sh OPENSPINE_CLI RELAY PSD_FIXTURE' >&2
    exit 2
fi
absolute() {
    case "$1" in /*) printf '%s\n' "$1";; *) printf '%s/%s\n' "$PWD" "$1";; esac
}
cli=$(absolute "$1")
relay=$(absolute "$2")
fixture=$(absolute "$3")
for bin in "$cli" "$relay" "$fixture"; do
    if [ ! -x "$bin" ]; then echo "Expected executable $bin" >&2; exit 2; fi
done
root=$PWD
mkdir -p build
work=$(mktemp -d "$root/build/psd-check.XXXXXXXX")
writer='' reader='' stage=setup
cleanup() {
    code=$?
    trap - EXIT INT TERM HUP
    for child in "$writer" "$reader"; do
        if [ -n "$child" ]; then kill "$child" 2>/dev/null || :; wait "$child" 2>/dev/null || :; fi
    done
    if [ "$code" != 0 ]; then
        echo "PSD verification failed during $stage" >&2
        for log in cli watch relay; do
            if [ -f "$work/$log.log" ]; then tail -n 10 "$work/$log.log" >&2; fi
        done
    fi
    cd "$root"
    rm -r -- "$work"
    exit "$code"
}
trap cleanup EXIT
trap 'exit 1' INT TERM HUP
cd "$work"
run() { PATH=/nonexistent "$cli" "$@" >>cli.log 2>&1; }
sample() { PATH=/nonexistent "$fixture" "$@"; }
digest() { shasum -a 256 "$1" | cut -d ' ' -f 1; }
identity() { ls -id "$@"; shasum -a 256 "$@"; }
await_event() {
    attempts=0
    until "$@"; do
        attempts=$((attempts+1))
        if [ "$attempts" -gt 50 ]; then echo "Timeout waiting for $*" >&2; exit 1; fi
        sleep 0.1
    done
}
# Replace the PSD as a drawing app would, preserving its timestamp.
replace() {
    cp "$1" pending.psd
    touch -r "$2" pending.psd
    mv pending.psd "$2"
}
matching() {
    grep -F "\"stem\":\"Game/$1\"" relay.log | grep -F "\"format\":\"$2\"" |
        grep -F "\"generation\":$3," | grep -F '"error":""'
}
engine() {
    await_event matching "$1" "$2" "$3" >/dev/null
    row="$1-$2.log"
    matching "$1" "$2" "$3" | head -n 1 >"$row"
    regions=2 triangles=36
    if [ "$1" = Hero ] && [ "$3" -ge 4 ]; then regions=3 triangles=38; fi
    for field in "\"texturesOnly\":$4" '"atlasPages":1,' "\"regions\":$regions," "\"surfaces\":$regions," \
            "\"triangles\":$triangles," '"drawRuns":1,' '"textureSwitches":0,' \
            "\"sourceSha256\":\"$(digest "$1/Project.spx")\"" \
            "\"atlasSha256\":\"$(digest "Game/$1.atlas")\"" \
            "\"assetSha256\":\"$(digest "Game/$1.$2")\"" \
            "\"pageSha256\":[\"$(digest "Game/$1.page-0.png")\"]"; do
        grep -Fq "$field" "$row" || { echo "Expected $field in $row" >&2; exit 1; }
    done
}
check() {
    if [ "$1" = Hero ]; then engine Hero json "$2" "$4"; fi
    engine "$1" bytes "$2" "$4"
    [ ! -e "Game/$1.page-1.png" ]
    [ ! -e Game/Pet.json ]
    grep -Fq "\"sourceSha256\":\"$(digest "$1.psd")\"" "$1/Project.spx.psd.json"
    sample verify "$1" "$3"
}
stable() {
    identity Hero/Project.spx Pet/Project.spx Hero/layer_101.png Pet/layer_101.png \
        Game/Hero.atlas Game/Hero.json Game/Hero.bytes Game/Pet.atlas Game/Pet.bytes
}
snapshot() {
    identity "$1/Project.spx" "$1/Project.spx.psd.json" "$1"/layer_*.png "Game/$1".*
}
# $1 version, $2 generation, $3 event, $4 layer, $5 rigChanged, $6 PNG writes.
# The structural operation may change only bind coordinates and the new slot.
structure() {
    stage=$3
    old_spx=$(digest Hero/Project.spx)
    replace "Hero-$1.psd" Hero.psd
    textures=false
    if [ "$5" = false ]; then textures=true; fi
    check Hero "$2" "$1" "$textures"
    [ "$pet" = "$(snapshot Pet)" ]
    [ "$arm" = "$(identity Hero/layer_101.png)" ]
    new_spx=$(digest Hero/Project.spx)
    if [ "$5" = true ]; then [ "$old_spx" != "$new_spx" ]; else [ "$old_spx" = "$new_spx" ]; fi
    grep -F '"project":"Hero/Project.spx"' watch.log | grep -F '"ok":true' |
        grep -F "\"$3\":[\"$4\"]" | tail -n 1 >structure.log
    for field in "\"rigChanged\":$5" '"structureChanged":true' "\"beforeSpxSha256\":\"$old_spx\"" \
            "\"afterSpxSha256\":\"$new_spx\"" "\"pageWrites\":$6" \
            "\"sourceSha256\":\"$(digest Hero.psd)\""; do
        grep -Fq "$field" structure.log || { echo "Missing $3 receipt field $field" >&2; exit 1; }
    done
}
mkdir Game
sample seed
run import-psd-linked Hero.psd Hero 16
run import-psd-layers Pet.psd Pet 16
for actor in Hero Pet; do
    sample rig "$actor"
    mv "$actor/Edited.spx" "$actor/Project.spx"
done
authored=$(identity Hero/Project.spx Pet/Project.spx Hero/layer_101.png Pet/layer_101.png)
run link-psd Pet/Project.spx Pet.psd
for actor in Hero Pet; do
    manifest="$actor/Project.spx.psd.json"
    grep -Fq "\"source\":\"../$actor.psd\"" "$manifest"
    before=$(identity "$actor/Project.spx" "$manifest" "$actor"/layer_*.png)
    run psd-status "$actor/Project.spx"
    run sync-psd "$actor/Project.spx"
    [ "$before" = "$(identity "$actor/Project.spx" "$manifest" "$actor"/layer_*.png)" ]
done
run configure-export Hero/Project.spx packed both ../Game/Hero
run configure-export Pet/Project.spx packed binary ../Game/Pet
stage=initial
PATH=/nonexistent "$cli" watch-exports 100 Hero/Project.spx Pet/Project.spx >watch.log 2>&1 &
writer=$!
for stem in Game/Hero Game/Pet; do await_event test -s "$stem.openspine-hot.json"; done
PATH=/nonexistent "$relay" 140 Game/Hero json Wave Game/Hero bytes Wave Game/Pet bytes Wave >relay.log 2>&1 &
reader=$!
check Hero 1 A false
check Pet 1 A false
[ "$authored" = "$(identity Hero/Project.spx Pet/Project.spx Hero/layer_101.png Pet/layer_101.png)" ]
fixed=$(stable)
pet=$(snapshot Pet)
old=$(digest Hero/layer_202.png)
echo 'Loaded two PSD projects. Two layers share one page per project, with no texture switches.'
stage=single-layer
[ "$(wc -c <Hero-B.psd)" = "$(wc -c <Hero.psd)" ]
replace Hero-B.psd Hero.psd
check Hero 2 B true
[ "$old" != "$(digest Hero/layer_202.png)" ]
[ "$fixed" = "$(stable)" ]
[ "$pet" = "$(snapshot Pet)" ]
echo 'Changed Hero layer 202 only. Preserved both SPX files, skin variants, weights, deforms and keyframes.'
stage=broken-source
hero=$(snapshot Hero)
replace Truncated.psd Hero.psd
hero_error() { grep -F '"project":"Hero/Project.spx"' watch.log | grep -Fq '"ok":false'; }
await_event hero_error
[ "$hero" = "$(snapshot Hero)" ]
stage=independent-project
replace Pet-B.psd Pet.psd
check Pet 2 B true
[ "$hero" = "$(snapshot Hero)" ]
[ "$fixed" = "$(stable)" ]
pet=$(snapshot Pet)
echo 'Truncated Hero source retained the last good generation while Pet advanced.'
stage=recovery
replace Hero-C.psd Hero.psd
check Hero 3 C true
[ "$pet" = "$(snapshot Pet)" ]
[ "$fixed" = "$(stable)" ]
arm=$(identity Hero/layer_101.png)
gem=$(identity Hero/layer_202.png)
structure D 4 added 303 true 1
[ "$gem" = "$(identity Hero/layer_202.png)" ]
orb=$(identity Hero/layer_303.png)
fixed=$(identity Hero/layer_202.png Game/Hero.atlas Game/Hero.page-0.png)
structure E 5 moved 202 true 0
grep -Fq '"extracted":0' structure.log
grep -Fq '"packedSourceDecodes":0' structure.log
grep -Fq '"packedPageEncodes":0' structure.log
[ "$fixed" = "$(identity Hero/layer_202.png Game/Hero.atlas Game/Hero.page-0.png)" ]
[ "$orb" = "$(identity Hero/layer_303.png)" ]
structure F 6 resized 202 true 1
echo 'Added region 303, moved Gem with zero PNG writes and resized its weighted mesh on both skins.'
fixed=$(identity Hero/Project.spx Game/Hero.json Game/Hero.bytes Game/Hero.atlas Hero/layer_303.png)
restored=$(shasum -a 256 Hero/layer_202.png Game/Hero.page-0.png)
structure G 7 removed 202 false 1
grep -Fq '"disabled":["202"]' structure.log
[ "$fixed" = "$(identity Hero/Project.spx Game/Hero.json Game/Hero.bytes Game/Hero.atlas Hero/layer_303.png)" ]
structure H 8 restored 202 false 1
grep -Fq '"revisionReused":true' structure.log
grep -Fq '"packedSourceDecodes":0' structure.log
grep -Fq '"packedPageEncodes":0' structure.log
grep -Fq '"disabled":[]' structure.log
[ "$fixed" = "$(identity Hero/Project.spx Game/Hero.json Game/Hero.bytes Game/Hero.atlas Hero/layer_303.png)" ]
[ "$restored" = "$(shasum -a 256 Hero/layer_202.png Game/Hero.page-0.png)" ]
[ "$orb" = "$(identity Hero/layer_303.png)" ]
echo 'Deleted Gem became transparent. Restoring its ID restored both PNGs without rewriting the rig.'
stage=shutdown
wait "$reader" || { reader=''; exit 1; }
reader=''
for format in json bytes; do
    grep -F '"stem":"Game/Hero"' relay.log | grep -F "\"format\":\"$format\"" | tail -n 1 | grep -Fq '"generation":8,'
done
grep -F '"stem":"Game/Pet"' relay.log | tail -n 1 | grep -Fq '"generation":2,'
echo 'Recovered without restart. BlackEngine generations reached Hero 8/8 and Pet 2.'
