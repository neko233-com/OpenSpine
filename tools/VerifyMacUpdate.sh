#!/bin/sh
# From repo root, before updating the actual machine. Use only a temporary
# copy of the previous, sealed application. No old image or backup required.
set -eu
export CWANG=0
umask 077
[ "$#" -eq 2 ] || { echo 'usage: VerifyMacUpdate.sh PRIOR.app NEW.dmg' >&2; exit 2; }
[ "$(uname -sm)" = 'Darwin arm64' ] || exit 2
previous=$1
package=$2
[ -f "$package" ] && [ ! -L "$package" ] || exit 2
[ -d "$previous" ] && [ ! -L "$previous" ] || exit 2
codesign --verify --strict "$previous"
[ -z "$(find "$previous" ! -type d ! -type f -print -quit)" ] || exit 2
[ "$(find "$previous" -print | wc -l)" -eq 25 ] || exit 2
[ "$(shasum -a 256 < "$previous/Contents/MacOS/openspine" | cut -c1-64)" = a828b9da686013dc1cc7171396e1b3d28bc9318cf96dc60dc00cb05696c63f9f ] || exit 2
root=$(mktemp -d "${TMPDIR%/}/OpenSpineUpdate.XXXXXXXX")
trap 'rm -rf "$root"' EXIT
trap 'exit 1' INT TERM HUP
export HOME="$root"
app="$root/Applications/OpenSpine.app"
link="$root/.local/bin/openspine"
mkdir -p "$root/Applications" "$root/.local/bin" "$root/fault"
cp -R "$previous" "$app"
ln -s "$app/Contents/MacOS/openspine" "$link"
update() { sh ./install.sh --package "$package"; }
identity() { stat -f '%i' "$app" "$app/Contents/MacOS/openspine" "$link"; }
original=$(identity)
printf 'untouched' > "$app/Original.spx"
if update; then exit 1; fi
[ "$(cat "$app/Original.spx")" = untouched ] && [ "$(identity)" = "$original" ] || exit 1
rm "$app/Original.spx"
# An open handle prevents retirement even without an active GUI window.
( exec 6< "$app/Contents/MacOS/openspine"; if update; then exit 1; fi )
[ "$(identity)" = "$original" ]
# Fail only the replacement rename. The restore move must still succeed.
cat > "$root/fault/mv" <<'FAIL'
#!/bin/sh
case "$2" in */.openspine.*/OpenSpine.app) exit 73;; esac
exec /bin/mv "$@"
FAIL
chmod 700 "$root/fault/mv"
if ( export PATH="$root/fault:$PATH"; update ); then exit 1; else result=$?; fi
[ "$result" -eq 73 ] && [ "$(identity)" = "$original" ] || exit 1
diff -qr "$previous" "$app"
codesign --verify --strict "$app"
update
replacement=$(identity)
[ "$replacement" != "$original" ]
update | grep 'already current'
[ "$(identity)" = "$replacement" ]
[ "$(find "$root/Applications" -mindepth 1 -maxdepth 1 | wc -l)" -eq 1 ]
[ "$(readlink "$link")" = "$app/Contents/MacOS/openspine" ]
codesign --verify --strict "$app"
echo 'PASS extra file, busy executable, failed switch recovery, update and repeat'
