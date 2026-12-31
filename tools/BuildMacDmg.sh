#!/bin/sh
# Run at repository root. Stage only the already reviewed ARM64 editor.
set -eu
export CWANG=0
umask 077
[ "$#" -eq 3 ] || { echo 'usage: BuildMacDmg.sh editor EXPECTED_SHA256 NEW_DIRECTORY' >&2; exit 2; }
: "${OPENSPINE_WANG:?set OPENSPINE_WANG to the reviewed Apple ARM64 compiler}"
[ "$(uname -sm)" = 'Darwin arm64' ] || exit 2
[ "$(shasum -a 256 "$OPENSPINE_WANG" | cut -d' ' -f1)" = fff5431c06c1477766a6b2aba485f7a571c215c5ebc6a3440730a7df621a4091 ] || {
    echo 'Unexpected Apple compiler digest' >&2; exit 1;
}
case "$3" in /*|*/../*|../*|./*|*/./*|*/|*//*) echo 'Use a new repository-relative output directory' >&2; exit 2;; esac
version=$(sed -n 's/^version = "\([0-9.]*\)"$/\1/p' wang.toml)
mkdir -p build
stage=$(mktemp -d "$PWD/build/dmg-tool.XXXXXX")
cleanup() {
    for f in openspine-package openspine-package.o openspine-package.whm wang.pack.json; do
        if [ -f "$stage/$f" ]; then rm "$stage/$f"; fi
    done
    rmdir "$stage"
}
trap cleanup EXIT
trap 'exit 1' INT TERM HUP
lock=$(shasum -a 256 tools/installer/wang.lock)
if [ "${INSTALL_EXACT:-0}" = 1 ]; then
    rev=cb9a424e23835731bbcb5dc4d5a13f923e4a146a
    "$OPENSPINE_WANG" get tools/installer --reachable --install Installer --commit "$rev" --install Dmg --commit "$rev"
fi
[ "$(shasum -a 256 tools/installer/wang.lock)" = "$lock" ]
"$OPENSPINE_WANG" build-bin tools/installer --mode server --no-plugins -o "$stage"
[ "$(shasum -a 256 tools/installer/wang.lock)" = "$lock" ]
"$stage/openspine-package" macos-arm64 "$version" "$1" "$2" "$(dirname "$1")" "$3"
tools/VerifyMacDmg.sh "$3/OpenSpine-$version-macos-arm64.dmg" "$3/OpenSpine.manifest"
