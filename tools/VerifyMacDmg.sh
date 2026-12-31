#!/bin/sh
# Independent OS verification of our Wang-generated editor image and ad hoc bundle seal.
# No install, copy, app launch, system registration or writable mount.
set -eu
export CWANG=0
[ "$#" -eq 2 ] || { echo 'usage: VerifyMacDmg.sh IMAGE.dmg MANIFEST' >&2; exit 2; }
image=$1
manifest=$2
[ -f "$image" ] && [ -f "$manifest" ] || exit 2
digest() { shasum -a 256 "$1" | cut -d' ' -f1; }
before=$(digest "$image")
hdiutil verify "$image"
mountpoint=$(mktemp -d "$PWD/build/openspine-mount.XXXXXX")
attached=0
cleanup() {
    if [ "$attached" = 1 ]; then hdiutil detach "$mountpoint" || return 1; fi
    rmdir "$mountpoint"
}
trap cleanup EXIT
trap 'exit 1' INT TERM HUP
hdiutil attach -readonly -nobrowse -noautoopen -mountpoint "$mountpoint" "$image"
attached=1
[ "$(diskutil info -plist "$mountpoint" | plutil -extract Writable raw -)" = false ]
[ "$(sed -n '1p' "$manifest")" = wang-pc-installer-manifest/1 ]
[ "$(sed -n '2p' "$manifest")" = neko233-com.openspine ]
[ "$(sed -n '4p' "$manifest")" = macos-arm64 ]
entry=OpenSpine.app/Contents/MacOS/openspine
[ "$(sed -n '7p' "$manifest")" = "$entry" ]
plist="$mountpoint/OpenSpine.app/Contents/Info.plist"
[ "$(plutil -extract CFBundleIdentifier raw "$plist")" = neko233-com.openspine ]
[ "$(plutil -extract CFBundleExecutable raw "$plist")" = openspine ]
[ "$(plutil -extract CFBundleVersion raw "$plist")" = "$(sed -n '3p' "$manifest")" ]
[ "$(plutil -extract CFBundleIconFile raw "$plist")" = OpenSpine.icns ]
[ "$(digest "$mountpoint/OpenSpine.app/Contents/Resources/OpenSpine.icns")" = b7daef1e9ee926226a0d43f352a89519edbb3fb49ddfa15c9a1c3a73ff2aa927 ]
count=0
while IFS="$(printf '\t')" read -r file size sha; do
    case "$file" in *..*|*\\*) exit 1;; OpenSpine.app/Contents/*) ;; *) exit 1;; esac
    path="$mountpoint/$file"
    [ -f "$path" ] && [ ! -L "$path" ] || exit 1
    [ "$(stat -f %z "$path")" = "$size" ]
    [ "$(digest "$path")" = "$sha" ]
    mode=644
    if [ "$file" = "$entry" ]; then mode=755; fi
    [ "$(stat -f %Lp "$path")" = "$mode" ]
    count=$((count+1))
done <<ROWS
$(tail -n +11 "$manifest")
ROWS
[ -f "$mountpoint/OpenSpine.app/Contents/Resources/fonts/NotoSansSC-Regular.ttf" ]
[ -f "$mountpoint/OpenSpine.app/Contents/Resources/fonts/OFL-NotoSansSC.txt" ]
codesign --verify --strict "$mountpoint/OpenSpine.app"
[ "$count" -eq 17 ] && [ "$count" = "$(sed -n '10p' "$manifest")" ] || exit 1
[ "$(find "$mountpoint/OpenSpine.app" ! -type d | wc -l | tr -d ' ')" = "$count" ]
hdiutil detach "$mountpoint"
attached=0
[ "$(digest "$image")" = "$before" ]
echo "$count files checked, read-only mount detached, SHA256 $before"
