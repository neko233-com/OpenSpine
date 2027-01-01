#!/bin/sh
# Run from the repository root in a graphical session. The Wang probes
# edit only two synthetic copies and exit by themselves after the barrier.
set -eu
export CWANG=0
[ "$#" = 3 ] || { echo 'VerifyEditors.sh EDITOR_CLI PARALLEL_PROBE RELAY' >&2; exit 2; }
absolute() {
    case "$1" in /*) printf '%s\n' "$1";; *) printf '%s/%s\n' "$PWD" "$1";; esac
}
root=$PWD
cli=$(absolute "$1")
probe=$(absolute "$2")
relay=$(absolute "$3")
[ -x "$cli" ] && [ -x "$probe" ] && [ -x "$relay" ] || exit 2
mkdir -p build
work=$(mktemp -d "$root/build/edit-art.XXXXXXXX")
reader='' windows=''
cleanup() {
    code=$?
    trap - EXIT INT TERM HUP
    if [ -n "$reader" ]; then kill "$reader" 2>/dev/null || :; wait "$reader" 2>/dev/null || :; fi
    if [ -n "$windows" ]; then wait "$windows" 2>/dev/null || :; fi
    if [ "$code" -ne 0 ]; then
        for log in "$work"/*.log; do if [ -f "$log" ]; then tail -n 12 "$log" >&2; fi; done
    fi
    cd "$root"
    rm -r -- "$work"
    exit "$code"
}
trap cleanup EXIT
trap 'exit 1' INT TERM HUP
cd "$work"
mkdir -p Art/Art Engine Preview
touch parallel-probe-only shared-art-probe
cp "$root/examples/ColorSpace/Color.png" Art/Art/Triangle.png
for name in Hero Pet; do cp "$root/examples/ClockworkBirdMesh.spx" "Art/$name.spx"; done
run() { PATH=/nonexistent "$cli" "$@" >/dev/null; }
run configure-export Art/Hero.spx assets both ../Engine/Hero json ../Preview/Hero
run configure-export Art/Pet.spx assets binary ../Engine/Pet
run export-now Art/Hero.spx
run export-now Art/Pet.spx
PATH=/nonexistent "$relay" 90 Engine/Hero json Flap Engine/Hero bytes Flap Engine/Pet bytes Flap >reader.log 2>&1 &
reader=$!
sleep 0.4
PATH=/nonexistent /bin/sh "$root/tools/OpenProjects.sh" "$probe" Art/Hero.spx Art/Pet.spx >desktop.log 2>&1 &
windows=$!
attempts=0
until [ -f Hero.draft ] && [ -f Pet.draft ]; do
    attempts=$((attempts+1))
    if [ "$attempts" -gt 70 ]; then exit 1; fi
    sleep 0.1
done
sleep 0.3
cp "$root/examples/ColorSpace/Data.png" Art/Art/Next.png
touch -r Art/Art/Triangle.png Art/Art/Next.png
mv Art/Art/Next.png Art/Art/Triangle.png
touch repaint.ready
wait "$windows" || { windows=''; exit 1; }
windows=''
wait "$reader" || { reader=''; exit 1; }
reader=''
cmp Engine/Hero.json Preview/Hero.json
cmp Art/Art/Triangle.png Preview/Hero.page-0.png
[ ! -e Engine/Pet.json ]
for generation in 1 2 3 4; do
    for view in Hero.json Hero.bytes Pet.bytes; do
        grep -F "\"stem\":\"Engine/${view%.*}\"" reader.log | grep -F "\"format\":\"${view#*.}\"" |
            grep -F '"error":""' | grep -Fq "\"generation\":$generation,"
    done
done
test "$(grep -F '"generation":3,' reader.log | grep -c '"texturesOnly":true')" = 3
cat desktop.log
echo 'Two editor windows, shared artwork, three subscriptions and four generations verified.'
