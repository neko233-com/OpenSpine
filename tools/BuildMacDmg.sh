#!/bin/sh
# Run at repository root. Stage only the already reviewed ARM64 editor.
set -eu
export CWANG=0
umask 077
[ "$#" -eq 3 ] || { echo 'usage: BuildMacDmg.sh editor EXPECTED_SHA256 NEW_DIRECTORY' >&2; exit 2; }
: "${OPENSPINE_WANG:?set OPENSPINE_WANG to the reviewed Apple ARM64 compiler}"
[ "$(uname -sm)" = 'Darwin arm64' ] || exit 2
[ "$(shasum -a 256 "$OPENSPINE_WANG" | cut -d' ' -f1)" = ca41ba1eb1fe3cc8b04c8240282ee427337e309c260c6ab537004e9f00b279c8 ] || {
    echo 'Unexpected Apple compiler digest' >&2; exit 1;
}
case "$3" in /*|*/../*|../*|./*|*/./*|*/|*//*) echo 'Use a new repository-relative output directory' >&2; exit 2;; esac
version=$(sed -n 's/^version = "\([0-9.]*\)"$/\1/p' wang.toml)
mkdir -p build
stage=$(mktemp -d "$PWD/build/dmg-tool.XXXXXX")
cleanup() {
    for f in OpenSpine.icns openspine openspine.o openspine.whm openspine-package openspine-package.o openspine-package.whm wang.pack.json; do
        if [ -f "$stage/$f" ]; then rm "$stage/$f"; fi
    done
    if [ -d "$stage/fonts" ]; then
        for f in NotoSansSC-Regular.ttf OFL-NotoSansSC.txt; do
            if [ -f "$stage/fonts/$f" ]; then rm "$stage/fonts/$f"; fi
        done
        rmdir "$stage/fonts"
    fi
    rmdir "$stage"
}
trap cleanup EXIT
trap 'exit 1' INT TERM HUP
# Resolve only the application lock. Copy the two pinned resources to
# private staging because the Wang author never reads outside this project.
root_lock=$(shasum -a 256 wang.lock)
packages=$("$OPENSPINE_WANG" get .)
[ "$root_lock" = "$(shasum -a 256 wang.lock)" ]
mkdir "$stage/fonts"
while IFS= read -r line; do
    pkg=$(printf '%s' "$line" | sed 's/^ *//')
    [ -f "$pkg/fonts/NotoSansSC-Regular.ttf" ] || continue
    [ ! -f "$stage/fonts/NotoSansSC-Regular.ttf" ] || exit 1
    cp "$pkg/fonts/NotoSansSC-Regular.ttf" "$pkg/fonts/OFL-NotoSansSC.txt" "$stage/fonts/"
done <<PACKAGES
$packages
PACKAGES
[ -f "$stage/fonts/NotoSansSC-Regular.ttf" ]
"$OPENSPINE_WANG" build-bin tools/AppIcon.wang --no-plugins -o "$stage"
"$stage/openspine" "${stage#"$PWD/"}"/OpenSpine.icns
[ "$root_lock" = "$(shasum -a 256 wang.lock)" ]
lock=$(shasum -a 256 tools/installer/wang.lock)
if [ "${INSTALL_EXACT:-0}" = 1 ]; then
    rev=cb9a424e23835731bbcb5dc4d5a13f923e4a146a
    "$OPENSPINE_WANG" get tools/installer --reachable --install Installer --commit "$rev" --install Dmg --commit "$rev"
fi
[ "$(shasum -a 256 tools/installer/wang.lock)" = "$lock" ]
"$OPENSPINE_WANG" build-bin tools/installer --mode server --no-plugins -o "$stage"
[ "$(shasum -a 256 tools/installer/wang.lock)" = "$lock" ]
"$stage/openspine-package" macos-arm64 "$version" "$1" "$2" "${stage#"$PWD/"}" "$3"
tools/VerifyMacDmg.sh "$3/OpenSpine-$version-macos-arm64.dmg" "$3/OpenSpine.manifest"
# Remove only staging files the author created in the new destination.
rm "$3/openspine" "$3/Info.plist" "$3/CodeResources" "$3/empty-target.plan.json"
