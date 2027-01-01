#!/usr/bin/env python3
"""Pure shell manifest/version tuple and no-op admission controls.

Exercise the actual isolated helper definitions from install.sh, never source
or execute the installer as a whole. No mounting, signing, bundle traversal,
install or mutation of an actual application. The dispatch-only no-op probe
uses a mock verifier to observe the exact selected tuple and refused status.
"""
from pathlib import Path
import hashlib
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent.parent
SOURCE = (ROOT / "install.sh").read_text(encoding="utf-8")

def section(start, end):
    assert SOURCE.count(start) == SOURCE.count(end) == 1
    a = SOURCE.index(start)
    b = SOURCE.index(end)
    assert a < b
    return SOURCE[a:b]

PURE = section("bundle_manifest_header() {\n", "verify_bundle() (\n")
CURRENT = section("verify_known_current() {\n", "require_idle() {\n")

def shell(definitions, body, *args, success=True):
    result = subprocess.run(["/bin/sh", "-c", definitions + "\n" + body, "tuple-test", *map(str, args)],
                            capture_output=True, timeout=5)
    assert (result.returncode == 0) is success, (result.returncode, result.stdout, result.stderr)
    assert not result.stderr
    return result.stdout

def sha(data):
    return hashlib.sha256(data).hexdigest()

def header(version):
    expected = ("wang-pc-installer-manifest/1\nneko233-com.openspine\n" + version +
                "\nmacos-arm64\nuser\nAOT\nOpenSpine.app/Contents/MacOS/openspine\n\n\n17\n").encode()
    actual = shell(PURE, 'bundle_manifest_header "$1"', version)
    assert actual == expected
    return actual

def match(path, digest, success=True):
    return shell(PURE, 'bundle_manifest_matches "$1" "$2"', path, digest, success=success)

def main():
    prior_version, current_version = "0.2.0", "0.2.1"
    members = section("members='", "'\nbundle_manifest_header()").removeprefix("members='").splitlines()
    assert len(members) == len(set(members)) == 17
    rows = b"".join(f"OpenSpine.app/{member}\t1\t{sha(b'x')}\n".encode() for member in members)
    prior_bytes = header(prior_version) + rows
    current_bytes = header(current_version) + rows
    assert prior_bytes != current_bytes and sha(prior_bytes) != sha(current_bytes)
    with tempfile.TemporaryDirectory(prefix="openspine-manifest-tuple-") as tmp:
        old = Path(tmp) / "prior.manifest"
        new = Path(tmp) / "current.manifest"
        old.write_bytes(prior_bytes)
        new.write_bytes(current_bytes)
        match(old, sha(prior_bytes))
        match(new, sha(current_bytes))
        match(old, sha(current_bytes), success=False)
        match(new, sha(prior_bytes), success=False)
        new.write_bytes(current_bytes + b"x")
        match(new, sha(current_bytes), success=False)
        new.write_bytes(current_bytes)
        # Simulate only the selection of the current verifier and return
        # codes. The real verify_bundle remains unexecuted: no fake seal.
        dispatch = CURRENT + """
release=reviewed
sha="$1"
current_version="$2"
current="$3"
return_code="$4"
verify_bundle() {
    printf '%s\\n' "$1" "$2" "$3"
    return "$return_code"
}
verify_known_current "$5"
"""
        expect = f"synthetic.app\n{current_version}\n{sha(current_bytes)}\n".encode()
        assert shell("", dispatch, "reviewed", current_version, sha(current_bytes), 0, "synthetic.app") == expect
        assert shell("", dispatch, "reviewed", current_version, sha(current_bytes), 9, "synthetic.app", success=False) == expect
        assert shell("", dispatch, "custom", current_version, sha(current_bytes), 9, "synthetic.app") == b""
    # Verify that both real no-op/new staging paths invoke the same
    # reviewed-known tuple helper and propagate its refusal before success.
    assert SOURCE.count('verify_known_current "$dir" || exit 1\n        existing=1') == 1
    assert SOURCE.count('verify_known_current "$stage/OpenSpine.app" || exit 1') == 1
    assert SOURCE.count('verify_bundle "$dir" "$prior_version" "$prior" ||') == 1
    assert SOURCE.count('verify_bundle "$stage/previous.app" "$prior_version" "$prior"') == 1
    assert SOURCE.count('verify_bundle "$dir" "$current_version" "$current"') == 1
    print("PASS exact prior/current headers and digests, crossed and changed bytes refused, pinned no-op selects current tuple and propagates refusal; custom digest route unchanged (pure shell/mocked dispatch only)")

if __name__ == "__main__":
    main()
