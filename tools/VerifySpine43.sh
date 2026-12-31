#!/bin/sh
# Run from the repository root. Build in isolation and keep no fixture outputs.
set -eu
export CWANG=0
compiler=${OPENSPINE_WANG:-wang}
umask 077
mkdir -p build
tmp=$(mktemp -d "$PWD/build/check43.XXXXXXXX")
trap 'rm -r -- "$tmp"' EXIT
trap 'exit 1' INT TERM HUP
"$compiler" build src/Main.wang -o "$tmp/cli"
"$compiler" build tools/FixturePng.wang -o "$tmp/art"
"$compiler" build tools/VerifySpine43.wang -o "$tmp/check"
cli() { PATH=/nonexistent "$tmp/cli/openspine" "$@"; }
PATH=/nonexistent "$tmp/art/openspine" texture "$tmp/Art.png"
cp examples/Atelier/Nova.opfx "$tmp/Particles.opfx"
cli import-spine-json tests/fixtures/Exchange43.json "$tmp/model.spx"
cli export-spine-binary "$tmp/model.spx" "$tmp/rig.bytes"
cli import-spine-binary "$tmp/rig.bytes" "$tmp/binary.spx"
sh tools/SpineProject.sh --prepare "$tmp/model.spx" "$tmp/out" --bake-fx
cli import-spine-json "$tmp/out/Project.json" "$tmp/loose.spx"
cli export-spine-binary "$tmp/loose.spx" "$tmp/baked.bytes"
cli import-spine-binary "$tmp/baked.bytes" "$tmp/baked.spx"
PATH=/nonexistent "$tmp/check/openspine" "$tmp"
if sh tools/SpineProject.sh --prepare "$tmp/model.spx" "$tmp/out" 2>/dev/null; then exit 1; fi
if cli export-spine-binary "$tmp/model.spx" "$tmp/rig.spine" 2>/dev/null; then exit 1; fi
test ! -e "$tmp/rig.spine"
