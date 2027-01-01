#!/bin/sh
set -eu
export CWANG=0
umask 077
base=$(CDPATH='' cd -P "$(dirname "$0")" && pwd)
dir='' package='' sha='' plan=0
while [ "$#" -gt 0 ]; do
    case "$1" in
        --dir) dir=${2:?expected install directory}; shift 2;;
        --package) package=${2:?expected installer path}; shift 2;;
        --sha256) sha=${2:?expected independent digest}; shift 2;;
        --plan) plan=1; shift;;
        *) echo 'usage: sh install.sh [--dir ABSOLUTE_PATH] [--package INSTALLER] [--sha256 HASH] [--plan]' >&2; exit 2;;
    esac
done
convert=''
case "$(uname -s)" in
    MINGW*|MSYS*|CYGWIN*) convert=cygpath;;
    Linux) if grep -qi microsoft /proc/sys/kernel/osrelease 2>/dev/null; then convert=wslpath; fi;;
esac
if [ -n "$convert" ]; then
    set -- -NoProfile -File "$("$convert" -w "$base/install.ps1")"
    if [ -n "$dir" ]; then
        case "$dir" in /*) dir=$("$convert" -w "$dir");; esac
        set -- "$@" -Dir "$dir"
    fi
    if [ -n "$package" ]; then
        case "$package" in [a-zA-Z]:*) ;; *) package=$("$convert" -aw "$package");; esac
        set -- "$@" -Msi "$package"
    fi
    if [ -n "$sha" ]; then set -- "$@" -Sha256 "$sha"; fi
    if [ "$plan" = 1 ]; then set -- "$@" -Plan; fi
    if command -v pwsh.exe >/dev/null 2>&1; then exec pwsh.exe "$@"; fi
    exec powershell.exe "$@"
fi
[ "$(uname -sm)" = 'Darwin arm64' ] || { echo 'Supported installers: Windows x64 MSI and Apple ARM64 DMG.' >&2; exit 2; }
link=''
if [ -z "$dir" ]; then dir="$HOME/Applications/OpenSpine.app"; link="$HOME/.local/bin/openspine"; fi
case "$dir" in */../*|*/./*|*//*) exit 2;; /*.app) ;; *) echo 'Expected an absolute .app destination' >&2; exit 2;; esac
if [ "$plan" = 1 ]; then printf '%s\n' "$dir"; exit 0; fi
if [ -z "$package" ]; then
    name=OpenSpine-0.2.0-macos-arm64.dmg
    package="$base/$name"
    if [ ! -f "$package" ]; then package="$base/build/stock-mac/macos-arm64/$name"; fi
fi
case "$package" in /*) ;; *) package="$PWD/$package";; esac
case "$package" in *.dmg) ;; *) exit 2;; esac
release=9b649101f93a079277448854cb49c5bfb86e20c35814d401b559afe0ea817ebb
if [ -z "$sha" ]; then sha=$release; fi
[ -f "$package" ] && [ ! -L "$package" ] && [ "$(shasum -a 256 < "$package" | cut -d' ' -f1)" = "$sha" ] ||
    { echo 'Missing DMG or unexpected SHA256.' >&2; exit 1; }
if [ -n "$link" ]; then
    if [ -e /Applications/OpenSpine.app ] || [ -L /Applications/OpenSpine.app ]; then
        echo 'Existing /Applications/OpenSpine.app left untouched. Avoiding a second installation.' >&2
        exit 1
    fi
    if [ -e "$link" ] || [ -L "$link" ]; then
        [ -L "$link" ] && [ "$(readlink "$link")" = "$dir/Contents/MacOS/openspine" ] ||
            { echo "Existing command left untouched: $link" >&2; exit 1; }
    fi
fi
[ ! -L "$dir" ] || exit 1
parent=$(dirname "$dir")
mkdir -p "$parent"
lock="$dir.installing"
mkdir "$lock" || { echo 'Another installation or existing lock. Nothing replaced.' >&2; exit 1; }
stage=$(mktemp -d "$parent/.openspine.XXXXXXXX") || { rmdir "$lock"; exit 1; }
# Only the preceding reviewed 17-member application at our default location
# can be retired. A matching bundle id or ad hoc signature alone is insufficient.
# Each digest commits to the canonical header version and the exact sealed
# members. Predecessor and current version are separate fixed records.
prior_version=0.2.0
prior=a9c07926e9e4613206fbe146d4374e2dd57efd47dd54f8058d3340a05f105d81
current_version=0.2.0
current=d57f2b17edb98036b7cd6ac83db423fa7e2bd9f65e6fb32b122327f2fe58b6e4
members='Contents/_CodeSignature/CodeResources
Contents/Info.plist
Contents/MacOS/openspine
Contents/Resources/docs/AgentGuide.md
Contents/Resources/docs/SPX.md
Contents/Resources/docs/StockDesktop.md
Contents/Resources/docs/WindowsDistribution.md
Contents/Resources/examples/ClockworkBird.spx
Contents/Resources/examples/ClockworkBirdMesh.spx
Contents/Resources/examples/ClockworkBirdMeshPreview.spx
Contents/Resources/examples/ClockworkBirdRegions.spx
Contents/Resources/fonts/NotoSansSC-Regular.ttf
Contents/Resources/fonts/OFL-NotoSansSC.txt
Contents/Resources/LICENSE
Contents/Resources/OpenSpine.icns
Contents/Resources/README-CN.md
Contents/Resources/README.md'
bundle_manifest_header() {
    [ "$#" -eq 1 ] || return 1
    printf '%s\n' wang-pc-installer-manifest/1 neko233-com.openspine "$1" macos-arm64 user AOT \
        OpenSpine.app/Contents/MacOS/openspine '' '' 17
}
bundle_manifest_matches() {
    [ "$#" -eq 2 ] || return 1
    sum=$(shasum -a 256 < "$1") || return 1
    [ "${sum%% *}" = "$2" ]
}
verify_bundle() (
    [ "$#" -eq 3 ] || exit 1
    cd -P "$1" || exit 1
    [ -x Contents/MacOS/openspine ] && [ -O . ] || exit 1
    # 17 regular files and eight required directories including the root.
    tree=$(find . -print) || exit 1
    [ "$(printf '%s\n' "$tree" | wc -l)" -eq 25 ] || exit 1
    invalid=$(find . \( ! -type d ! -type f \) -o \( -type f ! -links 1 \)) || exit 1
    [ -z "$invalid" ] || exit 1
    codesign --verify --strict "$1" || exit 1
    bundle_manifest_header "$2" > "$stage/check" || exit 1
    for member in $members; do
        [ -f "$member" ] && [ -O "$member" ] || exit 1
        size=$(stat -f %z "$member") || exit 1
        [ "$size" -gt 0 ] && [ "$size" -le 16777216 ] || exit 1
        sum=$(shasum -a 256 < "$member") || exit 1
        printf 'OpenSpine.app/%s\t%s\t%s\n' "$member" "$size" "${sum%% *}" >> "$stage/check"
    done
    bundle_manifest_matches "$stage/check" "$3"
)
verify_known_current() {
    [ "$#" -eq 1 ] || return 1
    # For the pinned release, equality with the mounted tree is not a
    # substitute for checking its canonical manifest. Explicit custom
    # digest installs retain their separate, unchanged verification path.
    if [ "$sha" = "$release" ]; then
        verify_bundle "$1" "$current_version" "$current"
    else
        return 0
    fi
}
require_idle() {
    if /usr/sbin/lsof -t -- "$1/Contents/MacOS/openspine" > "$stage/users" 2>&1; then
        echo 'Close OpenSpine before updating. The existing application was kept.' >&2
        return 1
    else
        [ "$?" = 1 ] && [ ! -s "$stage/users" ] || return 1
    fi
}
published=0
mounted=0
cleanup() {
    if [ "$published" = 0 ] && [ -d "$stage/previous.app" ]; then
        if [ -d "$dir" ] && [ ! -L "$dir" ] && [ ! -e "$stage/OpenSpine.app" ] &&
            [ "$(stat -f %i "$dir")" = "$replacement" ]; then
            mv -nh "$dir" "$stage/OpenSpine.app" || return 1
        fi
        if [ ! -e "$dir" ] && [ ! -L "$dir" ]; then mv -nh "$stage/previous.app" "$dir" || return 1; fi
    fi
    rm -f "$stage/check" "$stage/users"
    if [ "$mounted" = 1 ]; then hdiutil detach "$stage/volume" || return 1; fi
    if [ -d "$stage/volume" ]; then rmdir "$stage/volume"; fi
    if [ -d "$stage/OpenSpine.app" ]; then rm -r "$stage/OpenSpine.app"; fi
    rmdir "$stage"
    rmdir "$lock"
}
trap cleanup EXIT
trap 'exit 1' INT TERM HUP
mkdir "$stage/volume"
hdiutil attach -readonly -nobrowse -noautoopen -mountpoint "$stage/volume" "$package" >/dev/null
mounted=1
app="$stage/volume/OpenSpine.app"
[ "$(plutil -extract CFBundleIdentifier raw "$app/Contents/Info.plist")" = neko233-com.openspine ]
[ "$(plutil -extract CFBundleIconFile raw "$app/Contents/Info.plist")" = OpenSpine.icns ]
[ -s "$app/Contents/Resources/OpenSpine.icns" ]
[ -x "$app/Contents/MacOS/openspine" ] && [ -z "$(find "$app" -type l -print -quit)" ] || exit 1
codesign --verify --strict "$app"
existing=0
if [ -e "$dir" ] || [ -L "$dir" ]; then
    [ -d "$dir" ] && [ ! -L "$dir" ] && [ -x "$dir/Contents/MacOS/openspine" ] &&
        [ -z "$(find "$dir" ! -type d ! -type f -print -quit)" ] &&
        codesign --verify --strict "$dir" || exit 1
    if diff -qr "$app" "$dir" >/dev/null; then
        verify_known_current "$dir" || exit 1
        existing=1
    else
        [ -n "$link" ] && [ -L "$link" ] && [ "$sha" = "$release" ] &&
            verify_bundle "$dir" "$prior_version" "$prior" ||
            { echo "Unknown or modified application left untouched: $dir" >&2; exit 1; }
        require_idle "$dir"
        existing=2
    fi
fi
if [ "$existing" != 1 ]; then
    cp -R "$app" "$stage/OpenSpine.app"
    diff -qr "$app" "$stage/OpenSpine.app"
    codesign --verify --strict "$stage/OpenSpine.app"
    [ -x "$stage/OpenSpine.app/Contents/MacOS/openspine" ]
    verify_known_current "$stage/OpenSpine.app" || exit 1
fi
hdiutil detach "$stage/volume" >/dev/null
mounted=0
if [ "$existing" = 2 ]; then
    replacement=$(stat -f %i "$stage/OpenSpine.app")
    # Short same-volume switch. The exit trap restores the previous path if
    # publishing or verifying the replacement fails. Never stop a process.
    require_idle "$dir"
    mv -nh "$dir" "$stage/previous.app"
    verify_bundle "$stage/previous.app" "$prior_version" "$prior"
    require_idle "$stage/previous.app"
fi
if [ "$existing" != 1 ]; then
    [ ! -e "$dir" ] && [ ! -L "$dir" ] || exit 1
    mv -nh "$stage/OpenSpine.app" "$dir"
fi
[ ! -e "$stage/OpenSpine.app" ] && [ -x "$dir/Contents/MacOS/openspine" ] || exit 1
if [ -n "$link" ] && [ ! -L "$link" ]; then
    mkdir -p "$(dirname "$link")"
    ln -s "$dir/Contents/MacOS/openspine" "$link"
fi
if [ "$existing" = 2 ]; then
    verify_bundle "$dir" "$current_version" "$current"
    [ "$(readlink "$link")" = "$dir/Contents/MacOS/openspine" ]
    require_idle "$stage/previous.app"
    published=1
    # Delete only the exact checked members, never an unknown tree.
    for member in $members; do rm "$stage/previous.app/$member"; done
    for folder in Resources/docs Resources/examples Resources/fonts Resources MacOS _CodeSignature; do
        rmdir "$stage/previous.app/Contents/$folder"
    done
    rmdir "$stage/previous.app/Contents" "$stage/previous.app"
    echo "Updated OpenSpine at $dir"
elif [ "$existing" = 1 ]; then
    echo "OpenSpine already current at $dir"
else
    echo "Installed OpenSpine editor at $dir/Contents/MacOS/openspine"
fi
