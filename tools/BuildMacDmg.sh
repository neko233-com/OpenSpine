#!/bin/sh
# Run at repository root. Stage only the already reviewed ARM64 CLI.
set -eu
export CWANG=0
umask 077
[ "$#" -eq 3 ] || { echo 'usage: BuildMacDmg.sh CLI EXPECTED_SHA256 NEW_DIRECTORY' >&2; exit 2; }
: "${OPENSPINE_WANG:?set OPENSPINE_WANG to the reviewed Apple ARM64 compiler}"
[ "$(uname -sm)" = 'Darwin arm64' ] || exit 2
[ "$(shasum -a 256 "$OPENSPINE_WANG" | cut -d' ' -f1)" = db5a34ab0aa618bc527ecfe40d10f727587dd6604391057acf1cf01c233f5995 ] || {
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
    rev=2a8a66465a1f706ecc8fd654d2326489ab5f979c
    "$OPENSPINE_WANG" get tools/installer --reachable --install Installer --commit "$rev" --install Dmg --commit "$rev"
fi
[ "$(shasum -a 256 tools/installer/wang.lock)" = "$lock" ]
"$OPENSPINE_WANG" build-bin tools/installer --mode server --no-plugins -o "$stage"
[ "$(shasum -a 256 tools/installer/wang.lock)" = "$lock" ]
"$stage/openspine-package" macos-arm64 "$version" "$1" "$2" - "$3"
tools/VerifyMacDmg.sh "$3/OpenSpine-$version-macos-arm64-cli.dmg" "$3/OpenSpine.manifest"
