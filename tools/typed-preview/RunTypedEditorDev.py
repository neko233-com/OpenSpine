#!/usr/bin/env python3
"""Foreground isolated Mac stock0 typed-editor Dev session.

Use TypedEditorDevClient.py from another process against the printed
private root. Default synthetic fixture or explicitly pinned staged snapshot.
Exact licensed font; no public listener, process-name scan or background restart.
The native prototype has a 120-second session limit.
"""
import argparse
import json
from pathlib import Path
import tempfile

import TypedEditorDevClient as client
import VerifyTypedEditorDev as proof
import StageTypedProject as stager
import os

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compiler", required=True)
    parser.add_argument("--compiler-sha256", default=proof.COMPILER)
    parser.add_argument("--font", required=True)
    parser.add_argument("--gui-tool", required=True)
    parser.add_argument("--instance", default="typed-editor")
    parser.add_argument("--install-exact", action="store_true")
    parser.add_argument("--snapshot-root", type=Path)
    parser.add_argument("--manifest-sha")
    args = parser.parse_args()
    compiler = Path(args.compiler).resolve(strict=True)
    font = Path(args.font).resolve(strict=True)
    if not client.SHA.fullmatch(args.compiler_sha256) or proof.digest(compiler) != args.compiler_sha256 or proof.digest(font) != proof.FONT:
        raise RuntimeError("Expected exact reviewed compiler and licensed font")
    if not args.instance or len(args.instance) > 64 or any(not (c.isascii() and (c.isalnum() or c in "-_")) for c in args.instance):
        raise RuntimeError("Invalid instance")
    if bool(args.snapshot_root) != bool(args.manifest_sha):
        raise RuntimeError("Explicit snapshot root and exact manifest SHA must be supplied together")
    staged = None
    if args.snapshot_root:
        staged = lambda root: stager.materialize(args.snapshot_root, args.manifest_sha, root)
    tool = client.load_tool(args.gui_tool)
    env = proof.environment(os.environ)
    with tempfile.TemporaryDirectory(prefix="openspine-typed-dev-session-") as tmp:
        root = Path(tmp).resolve()
        executable = proof.build(root, compiler, "EditorDev", env, args.install_exact)
        active = proof.start(tool, root, executable, font, args.instance, env, staged)
        try:
            snapshot = proof.inspect(tool, active)
            print(json.dumps({"schema": "openspine-typed-dev/v1", "sessionRoot": str(active["run"]),
                              "instance": args.instance, "frame": snapshot["frame"],
                              "fingerprint": snapshot["fingerprint"], "surface": "offscreen",
                              "maxSessionSeconds": 120}, separators=(",", ":")), flush=True)
            try:
                return active["child"].wait(timeout=125)
            except KeyboardInterrupt:
                snap = proof.inspect(tool, active)
                client.call(tool, active, "close", proof.stamp(snap))
                return active["child"].wait(timeout=3)
            finally:
                proof.stop_owned(active)
        finally:
            proof.stop_owned(active)

if __name__ == "__main__":
    raise SystemExit(main())
