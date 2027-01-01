#!/usr/bin/env python3
"""One isolated stock Source/native scene APNG CLI gate, no dependency fetch."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
PROFILE = ROOT / "tools/typed-preview"
LOCK = "44c15e43010d03d08d1125fc49c8d162d40269e1ad5cc335100cece56a0f5f59"
COMPILER = "dc88d44c4058109838ec7199960cabbd9400c867af90cddc46ca29cb2a273070"
SOURCE = "a4af3d64659df50a33f6f2f222a257a67ba1df85b06986280567551171664b71"
PNG = "ef72435971adf56b2cac9758121b47df84552741825b1a51c529fabd90fa0fb7"
APNG = "5e2c26fbbefc1aa923419688a0bb324cc74c67ab8f377d13ad2b58996871caa1"

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("compiler", type=Path)
    args = parser.parse_args()
    compiler = args.compiler.resolve()
    assert digest(compiler) == COMPILER
    assert digest(PROFILE / "profiles/Media/wang.lock") == LOCK
    env = {**os.environ, "CWANG": "0"}
    build = ROOT / "build"
    assert build.is_dir() and not build.is_symlink()
    with tempfile.TemporaryDirectory(prefix="scene-apng-cli-", dir=build) as owned:
        stage = Path(owned)
        (stage / "src").mkdir()
        (stage / "fixture/Art").mkdir(parents=True)
        for name in ("wang.toml", "wang.lock", "wang-toolchain.toml"):
            shutil.copy2(PROFILE / "profiles/Media" / name, stage / name)
        manifest = stage / "wang.toml"
        text = manifest.read_text()
        old_entry = 'entry = "src/MediaExportProbe.wang"'
        assert text.count(old_entry) == 1
        manifest.write_text(text.replace(old_entry, 'entry = "src/SceneApngMain.wang"'))
        for name in ("Preview", "EditorAssets", "SceneExport", "MediaExport", "SceneApngMain"):
            shutil.copy2(PROFILE / "src" / (name + ".wang"), stage / "src")
        for name in ("Scene.spx", "Art/Scene.png"):
            shutil.copy2(PROFILE / "fixture" / name, stage / "fixture" / name)
        assert digest(stage / "fixture/Scene.spx") == SOURCE and digest(stage / "fixture/Art/Scene.png") == PNG
        request = {"schema": "openspine-scene-apng-request/v1", "sourceSha256": SOURCE, "clip": "Move", "skin": "",
                   "width": 7, "height": 5, "originX": 1, "originY": 4, "scale": 1, "matte": 0x204060,
                   "sampler": 0, "geometryBudget": 32, "fpsNumerator": 30000, "fpsDenominator": 1001,
                   "first": 0, "count": 3, "loop": 2,
                   "resources": [{"guid": "1234567890abcdef1234567890abcdef", "path": "Art/Scene.png", "encodedSha256": PNG}]}
        req = stage / "fixture/Request.json"
        req.write_text(json.dumps(request, separators=(",", ":")))
        pin = digest(req)
        def run(*cmd, success=True):
            p = subprocess.run(list(map(str, cmd)), cwd=stage, env=env, capture_output=True, timeout=120)
            assert (p.returncode == 0) == success, (cmd, p.returncode, p.stdout[-8192:], p.stderr[-8192:])
            return p.stdout
        print(run(compiler, "check", ".", "--ownership").decode(), end="")
        source_out = "fixture/Source.apng"
        native_out = "fixture/Native.apng"
        source = json.loads(run(compiler, "run", ".", "--", "fixture/Scene.spx", "fixture/Request.json", source_out))
        print(run(compiler, "build", ".", "--target", "native", "--no-plugins", "-o", "Out").decode(), end="")
        exe = stage / "Out/openspine-typed-preview"
        native = json.loads(run(exe, "fixture/Scene.spx", "fixture/Request.json", native_out))
        assert source == native and source["outputSha256"] == APNG and source["bytes"] == 691
        assert source["sourceSha256"] == SOURCE and source["requestSha256"] == pin
        assert digest(stage / source_out) == digest(stage / native_out) == APNG
        assert (stage / source_out).read_bytes() == (stage / native_out).read_bytes()
        # Both real routes refuse existing/new path and stale identities.
        for command, output in (((compiler, "run", ".", "--"), source_out), ((exe,), native_out)):
            run(*command, "fixture/Scene.spx", "fixture/Request.json", output, success=False)
            assert digest(stage / output) == APNG
            run(*command, "fixture/Scene.spx", "fixture/Request.json", "fixture/Art/Foreign.apng", success=False)
            assert not (stage / "fixture/Art/Foreign.apng").exists()
            for name, value in (("bad-source", {**request, "sourceSha256": "0" * 64}),
                                ("bad-pin", {**request, "resources": [{**request["resources"][0], "encodedSha256": "0" * 64}]}),
                                ("bad-schema", {**request, "width": 7.5})):
                refused = stage / f"fixture/{name}.json"
                refused.write_text(json.dumps(value, separators=(",", ":")))
                run(*command, "fixture/Scene.spx", f"fixture/{name}.json", "fixture/Rejected.apng", success=False)
                assert not (stage / "fixture/Rejected.apng").exists()
        assert digest(req) == pin and digest(stage / "fixture/Scene.spx") == SOURCE
        assert digest(stage / "fixture/Art/Scene.png") == PNG and digest(stage / "wang.lock") == LOCK
        print("PASS Source/native identical 691B published APNG, existing output/sibling/source/pin/schema refusal in both, exact source/request/asset and lock unchanged")
        print(json.dumps(native, sort_keys=True))
    print("Owned scratch cleaned:", not stage.exists())

if __name__ == "__main__":
    main()
