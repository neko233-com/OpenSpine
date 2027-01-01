#!/usr/bin/env python3
"""Build and exercise one current stock unified Apple ARM64 binary, without a window or install.

The fixture is an existing original Wang-generated PNG; Python only copies
bytes, sends CLI/MCP requests and compares output. Retain exactly the reviewed
native executable and receipt after success, never overwrite an existing
candidate. Run from a clean tracked source checkout with its locked cache.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent.parent
COMPILER_SHA = "dc88d44c4058109838ec7199960cabbd9400c867af90cddc46ca29cb2a273070"
PNG_SHA = "ef72435971adf56b2cac9758121b47df84552741825b1a51c529fabd90fa0fb7"
PNG = ROOT / "tools/typed-preview/fixture/Art/Scene.png"

def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()

def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, timeout=15).decode().strip()

def source_guard(commit, lock):
    assert git("rev-parse", "HEAD") == commit
    assert git("diff", "--name-only", "HEAD", "--") == ""
    assert digest(ROOT / "wang.lock") == lock

def run(exe, *args, success=True, input_bytes=None):
    proc = subprocess.run([str(exe), *map(str, args)], cwd=ROOT,
                          env={**os.environ, "CWANG": "0", "PATH": ""},
                          input=input_bytes, capture_output=True, timeout=30)
    assert len(proc.stdout) <= 262144 and len(proc.stderr) <= 262144
    assert (proc.returncode == 0) == success, (args, proc.returncode, proc.stdout[-4096:], proc.stderr[-4096:])
    return proc.stdout

def mcp(exe, name, args, success=True):
    request = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                          "params": {"name": name, "arguments": args}}, separators=(",", ":")).encode() + b"\n"
    reply = json.loads(run(exe, "mcp", input_bytes=request))
    assert reply["id"] == 1 and reply["result"]["isError"] is (not success), reply
    text = reply["result"]["content"][0]["text"]
    return json.loads(text) if success else text

def smoke(exe, scratch):
    fixture = scratch.relative_to(ROOT)
    art = fixture / "Art"
    art.mkdir()
    target = art / "Found.png"
    assert PNG.stat().st_size == 117 and digest(PNG) == PNG_SHA
    target.write_bytes(PNG.read_bytes())
    source = fixture / "Legacy.spx"
    catalog = fixture / "Catalog.spx"
    repaired = fixture / "Repaired.spx"
    rejected = fixture / "Rejected.spx"
    index = fixture / "Rig.spxstore"
    run(exe, "new", source, "SyntheticRelease", "Root", 12)
    run(exe, "set-region", source, source, "A", "A", "Root", "Missing.png", 0, 0, 0, 4, 3)
    run(exe, "set-region", source, source, "B", "B", "Root", "Missing.png", 1, 2, 0, 4, 3)
    run(exe, "enable-bone-guids", source, source)
    run(exe, "enable-asset-catalog", source, catalog)
    raw = catalog.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    rows = [line.split("\t") for line in run(exe, "inspect-assets", catalog).decode().splitlines()]
    rev = int(rows[0][1])
    guid = rows[1][1]
    assert rows[1][2] == "Missing.png" and len(guid) == 32
    asset_args = {"path": str(catalog), "sourceSha256": sha, "revision": rev, "offset": 0, "limit": 1, "mode": "digest"}
    audit = json.loads(run(exe, "audit-asset-page", catalog, sha, rev, 0, 1, "digest"))
    assert audit == mcp(exe, "openspine_audit_asset_page", asset_args)
    assert audit["rows"][0]["status"] == "missing" and len(audit["rows"][0]["bindings"]) == 2
    assert audit["bytesCharged"] == 0 and audit["nextOffset"] is None
    relink = {"path": str(catalog), "sourceSha256": sha, "revision": rev, "guid": guid,
              "oldPath": "Missing.png", "targetPath": "Art/Found.png", "targetSha256": PNG_SHA}
    plan = json.loads(run(exe, "plan-missing-asset-relink", catalog, sha, rev, guid, "Missing.png", "Art/Found.png", PNG_SHA))
    assert plan == mcp(exe, "openspine_plan_missing_asset_relink", relink)
    assert plan["width"] == 4 and plan["height"] == 3 and plan["resultRevision"] == rev + 1
    assert not repaired.exists()
    run(exe, "apply-missing-asset-relink", catalog, sha, rev, guid, "Missing.png", "Art/Found.png", PNG_SHA,
        rejected, sha, success=False)
    assert not rejected.exists()
    applied = mcp(exe, "openspine_apply_missing_asset_relink",
                  {**relink, "output": str(repaired), "planSha256": plan["planSha256"]})
    assert applied == plan and digest(repaired) == plan["resultSha256"]
    assert catalog.read_bytes() == raw and digest(target) == PNG_SHA and not (fixture / "Missing.png").exists()
    after = json.loads(run(exe, "audit-asset-page", repaired, plan["resultSha256"], rev + 1, 0, 1, "digest"))
    assert after["rows"][0]["sha256"] == PNG_SHA and after["bytesObserved"] == 117
    assert after["rows"][0]["status"] == "observed"
    run(exe, "apply-missing-asset-relink", catalog, sha, rev, guid, "Missing.png", "Art/Found.png", PNG_SHA,
        repaired, plan["planSha256"], success=False)
    assert digest(repaired) == plan["resultSha256"]
    created = json.loads(run(exe, "index-project", repaired, index))
    generation, root = created["generation"], created["rootSha256"]
    index_args = {"path": str(index), "generation": generation, "rootSha256": root, "offset": 0, "limit": 1}
    before = (index / "HEAD").read_bytes()
    page = json.loads(run(exe, "inspect-index-page", index, generation, root, 0, 1))
    assert page == mcp(exe, "openspine_inspect_index_page", index_args)
    assert page["total"] == 1 and page["nextOffset"] is None
    row = page["rows"][0]
    assert hashlib.sha256(row["row"].encode()).hexdigest() == row["tokenSha256"]
    run(exe, "inspect-index-page", index, generation + 1, root, 0, 1, success=False)
    assert (index / "HEAD").read_bytes() == before
    return {"assetAuditCliMcp": True, "relinkPlanCliMcp": True, "relinkApplyMcp": True,
            "wrongPlanAndExistingOutputRefused": True, "sourceAndPngUnchanged": True,
            "postRelinkDigest": True, "indexedPageCliMcp": True, "staleGenerationRefused": True,
            "fixturePngSha256": PNG_SHA}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("compiler", type=Path)
    parser.add_argument("commit")
    args = parser.parse_args()
    compiler = args.compiler.resolve()
    assert platform.system() == "Darwin" and platform.machine() == "arm64"
    assert digest(compiler) == COMPILER_SHA
    lock = digest(ROOT / "wang.lock")
    source_guard(args.commit, lock)
    tree = git("rev-parse", "HEAD^{tree}")
    build = ROOT / "build"
    assert build.is_dir() and not build.is_symlink()
    result = build / ("verified-stock-editor-" + args.commit[:12])
    assert not result.exists() and not result.is_symlink()
    with tempfile.TemporaryDirectory(prefix="stock-editor-qualification-", dir=build) as owned:
        scratch = Path(owned)
        out = scratch / "native"
        out.mkdir()
        completed = subprocess.run([str(compiler), "build-bin", "src/EditorMain.wang", "--no-plugins",
                                    "-o", str(out)], cwd=ROOT, env={**os.environ, "CWANG": "0"},
                                   capture_output=True, timeout=240)
        assert completed.returncode == 0, (completed.stdout[-8192:], completed.stderr[-8192:])
        exe = out / "openspine"
        assert exe.is_file() and not exe.is_symlink() and 0 < exe.stat().st_size <= 16777216
        exe_sha = digest(exe)
        # Exact native ARM64 Mach-O header (not a signature or loader proof).
        with exe.open("rb") as stream:
            assert stream.read(8) == bytes.fromhex("cffaedfe0c000001")
        fixture = scratch / "fixture"
        fixture.mkdir()
        evidence = smoke(exe, fixture)
        assert digest(exe) == exe_sha
        source_guard(args.commit, lock)
        receipt = {"schema": "openspine-stock-editor-qualification/1", "commit": args.commit, "tree": tree,
                   "lockSha256": lock, "compilerSha256": COMPILER_SHA, "CWANG": 0,
                   "nativeBinary": {"bytes": exe.stat().st_size, "sha256": exe_sha},
                   "scope": "macOS ARM64 unified binary CLI/MCP; no window, installer or release",
                   "checks": evidence}
        result.mkdir(mode=0o700)
        try:
            (result / "receipt.json").write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n")
            shutil.copy2(exe, result / "openspine")
            assert digest(result / "openspine") == exe_sha
        except BaseException:
            for path in (result / "receipt.json", result / "openspine"):
                if path.is_file() and not path.is_symlink():
                    path.unlink()
            result.rmdir()
            raise
        print(json.dumps(receipt, sort_keys=True))
        print(result.relative_to(ROOT))
if __name__ == "__main__":
    main()
