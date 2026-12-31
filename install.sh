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
if [ -z "$sha" ]; then sha=78a962a211677ba20f0e946bd1d28ceb4ce33c3f7b6726f4faf9e50f9c18fe05; fi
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
mounted=0
cleanup() {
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
        codesign --verify --strict "$dir" && diff -qr "$app" "$dir" ||
        { echo "Different application or contents left untouched: $dir" >&2; exit 1; }
    existing=1
else
    cp -R "$app" "$stage/OpenSpine.app"
    diff -qr "$app" "$stage/OpenSpine.app"
    codesign --verify --strict "$stage/OpenSpine.app"
    [ -x "$stage/OpenSpine.app/Contents/MacOS/openspine" ]
fi
hdiutil detach "$stage/volume" >/dev/null
mounted=0
if [ "$existing" = 0 ]; then
    [ ! -e "$dir" ] && [ ! -L "$dir" ] || exit 1
    mv -nh "$stage/OpenSpine.app" "$dir"
fi
[ ! -e "$stage/OpenSpine.app" ] && [ -x "$dir/Contents/MacOS/openspine" ] || exit 1
if [ -n "$link" ] && [ ! -L "$link" ]; then
    mkdir -p "$(dirname "$link")"
    ln -s "$dir/Contents/MacOS/openspine" "$link"
fi
if [ "$existing" = 1 ]; then
    echo "OpenSpine already current at $dir"
else
    echo "Installed OpenSpine editor at $dir/Contents/MacOS/openspine"
fi
