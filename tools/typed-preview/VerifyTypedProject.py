#!/usr/bin/env python3
"""Explicit staged project snapshot acceptance in the same native Dev/Release."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import struct
import tempfile
import VerifyTypedEditorDev as proof
import TypedEditorDevClient as client
from VerifyEditorAssets import PNG
import StageTypedProject as stager

HERE = Path(__file__).resolve().parent
REGION_GUID = "a7f1d92a82c848fe834d98558ce2b347"
MESH_GUID = "171198542f114d0598f56bd688079992"
RAW = (HERE / "profiles/Editor/fixtures/TypedAnimation.spx").read_bytes().replace(
    b"asset-catalog\t", b"atlas-rect\tRegion\t1\t1\t4\t2\nasset-catalog\t")
def digest(data):
    return hashlib.sha256(data).hexdigest()

def stage(root, variant="good"):
    data = root / "data"
    (data / "Assets/Art").mkdir(mode=0o700, parents=True)
    pngs = dict(PNG)
    raw = RAW
    if variant == "crop":
        raw = raw.replace(b"atlas-rect\tRegion\t1\t1\t4\t2", b"atlas-rect\tRegion\t6\t1\t4\t2")
    if variant == "bad-png":
        pngs["Region.png"] = PNG["Region.png"][:-1] + bytes([PNG["Region.png"][-1] ^ 1])
    for name, image in pngs.items():
        target = data / "Assets/Art" / name
        if name == "Region.png" and variant == "missing":
            continue
        target.write_bytes(bytes(1048577) if name == "Region.png" and variant == "oversize" else image)
        target.chmod(0o600)
    (data / "Document.spx").write_bytes(raw)
    (data / "Document.spx").chmod(0o600)
    manifest = ("OPENSPINE-TYPED-PROJECT/1\nsource\t" + digest(raw) + "\n" +
                "asset\t" + MESH_GUID + "\tArt/Mesh.png\t" + digest(pngs["Mesh.png"]) + "\n" +
                "asset\t" + REGION_GUID + "\t" +
                ("Art/Foreign.png" if variant == "path" else "Art/Region.png") + "\t" +
                (digest(PNG["Mesh.png"]) if variant == "digest" else digest(pngs["Region.png"])) + "\n").encode()
    (data / "ProjectManifest.tsv").write_bytes(manifest)
    (data / "ProjectManifest.tsv").chmod(0o600)
    return ("0"*64 if variant == "manifest" else digest(manifest))

def root_with_data(tool, base, name, font=None):
    root = base / name
    tool.private_dir(root, create=True)
    for d in ("data", "cache", "tmp"):
        (root / d).mkdir(mode=0o700)
    if font:
        shutil.copyfile(font, root / "data/Font.ttf")
        (root / "data/Font.ttf").chmod(0o600)
    return root

def report_relocations(base, mode, executable):
    path = base / (mode + "Build") / "Out" / (executable.name + ".o")
    assert 32 < path.stat().st_size <= 16 * 1024 * 1024
    raw = path.read_bytes()
    assert raw[:4] == b"\xcf\xfa\xed\xfe" and struct.unpack_from("<I", raw, 12)[0] == 1
    count = struct.unpack_from("<I", raw, 16)[0]
    p = 32
    text = None
    for _ in range(count):
        command, size = struct.unpack_from("<II", raw, p)
        if command == 0x19:
            for i in range(struct.unpack_from("<I", raw, p + 64)[0]):
                name, seg, va, length, off, align, rel, nrel = struct.unpack_from("<16s16sQQIIII", raw, p + 72 + i * 80)
                if name.rstrip(b"\0") == b"__text" and seg.rstrip(b"\0") == b"__TEXT":
                    text = (length, nrel)
        p += size
    assert text is not None
    print(mode, "actual emitted Mach-O object", len(raw), digest(raw), "text_bytes", text[0], "relocations", text[1])
    return text

def _refusal(variant, output):
    prefix = {"manifest": "manifest_read_or_digest", "path": "resource_path_identity_mismatch",
              "digest": "resource_digest_mismatch", "crop": "invalid_atlas_crop",
              "missing": "resource_read:", "oversize": "resource_read:", "bad-png": "png:"}[variant]
    return ("Project snapshot refused: " + prefix).encode() in output

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--compiler", type=Path, required=True)
    p.add_argument("--font", type=Path, required=True)
    p.add_argument("--gui-tool", required=True)
    p.add_argument("--release-only", action="store_true")
    p.add_argument("--staging-only", action="store_true")
    p.add_argument("--compiler-sha256", default=proof.COMPILER)
    ap = p.parse_args()
    compiler, font = ap.compiler.resolve(strict=True), ap.font.resolve(strict=True)
    assert proof.digest(compiler) == ap.compiler_sha256 and proof.digest(font) == proof.FONT
    tool = client.load_tool(ap.gui_tool)
    env = proof.environment(os.environ)
    with tempfile.TemporaryDirectory(prefix="openspine-typed-project-") as tmp:
        base = Path(tmp).resolve()
        # Normal Release: explicit fixed snapshot, no inspector or listener.
        rr = root_with_data(tool, base, "release-real", None if ap.staging_only else font)
        # Explicit source snapshot held by the maintainer and copied through
        # the same nofollow, bounded, exact digest materializer as launcher.
        selected = root_with_data(tool, base, "selected-source")
        pin = stage(selected)
        assert stager.materialize(selected / "data", pin, rr) == pin
        try:
            stager.materialize(selected / "data", pin, rr)
            raise AssertionError("Expected new-only materialization refusal")
        except FileExistsError:
            pass
        for variant in ("manifest", "path", "digest", "missing", "oversize"):
            src = root_with_data(tool, base, "stage-source-" + variant)
            pin_bad = stage(src, variant)
            dest = root_with_data(tool, base, "stage-dest-" + variant)
            try:
                stager.materialize(src / "data", pin_bad, dest)
                raise AssertionError("Expected source refusal")
            except (ValueError, OSError):
                assert not (dest / "data/Document.spx").exists()
        for alias in ("symlink", "hardlink"):
            src = root_with_data(tool, base, "stage-source-" + alias)
            pin_alias = stage(src)
            f = src / "data/Assets/Art/Region.png"
            f.unlink()
            target = selected / "data/Assets/Art/Region.png"
            if alias == "symlink":
                f.symlink_to(target)
            else:
                os.link(target, f)
            dest = root_with_data(tool, base, "stage-dest-" + alias)
            try:
                stager.materialize(src / "data", pin_alias, dest)
                raise AssertionError("Expected source alias refusal")
            except (ValueError, OSError):
                assert not (dest / "data/Document.spx").exists()
            finally:
                f.unlink()
        print("Explicit bounded nofollow new-only materialization and seven negative sources PASS")
        if ap.staging_only:
            return
        release = proof.build(base, compiler, "Editor", env, False)
        dev = None if ap.release_only else proof.build(base, compiler, "EditorDev", env, False)
        report_relocations(base, "Release", release)
        if dev:
            report_relocations(base, "Dev", dev)
        def invoke(exe, root, args):
            return subprocess.run([str(exe), *args], cwd=root,
                                  env={**env, "WANG_SANDBOX": str(root), "TMPDIR": str(root / "tmp")},
                                  capture_output=True, timeout=20, umask=0o077)
        neg = invoke(release, rr, ["--agent"])
        assert neg.returncode == 2 and not (rr / "data/Preview.rgba").exists()
        done = invoke(release, rr, ["--project-manifest-sha", pin])
        if done.returncode:
            raise RuntimeError(done.stdout.decode(errors="replace") + done.stderr.decode(errors="replace"))
        pixels = rr / "data/Preview.rgba"
        assert proof.digest(pixels) == "67ab935cd3822f946200647e64a438fc070394c4aaf6accb88dfd32fd2655909"
        assert invoke(release, rr, ["--project-manifest-sha", pin]).returncode == 2
        assert proof.digest(pixels) == "67ab935cd3822f946200647e64a438fc070394c4aaf6accb88dfd32fd2655909"
        assert not (rr / "ready.json").exists() and proof.digest(rr / "data/Document.spx") == digest(RAW)
        # Apply the same admission failures to Dev and Release before listener
        # or output. No link to any external resource; all sources synthetic.
        for variant in ("manifest", "path", "digest", "crop", "missing", "oversize", "bad-png"):
            root = root_with_data(tool, base, "reject-" + variant)
            # Negative admission must fail before any font read: dummy regular
            # marker satisfies Dev private-path validation without copying font.
            (root / "data/Font.ttf").touch(mode=0o600)
            pin_bad = stage(root, variant)
            before = proof.digest(root / "data/Document.spx")
            tool.private_secret(root / "token")
            retry = invoke(release, root, ["--project-manifest-sha", pin_bad])
            assert retry.returncode == 2 and b"Project snapshot refused:" in retry.stdout and not (root / "data/Preview.rgba").exists(), (variant, retry.returncode, retry.stdout)
            assert _refusal(variant, retry.stdout)
            if dev:
                retry = invoke(dev, root, ["--session-root", str(root), "--instance", "reject-" + variant,
                                           "--address", "127.0.0.1:0", "--offscreen", "--project-manifest-sha", pin_bad])
                assert retry.returncode == 2 and b"Project snapshot refused:" in retry.stdout and not (root / "ready.json").exists(), (variant, retry.returncode, retry.stdout)
                assert _refusal(variant, retry.stdout)
            assert proof.digest(root / "data/Document.spx") == before
        # Previous normal Release fixture still works from its original
        # default inputs; same compiled executable, no extra build.
        previous = base / "legacy-release"
        tool.private_dir(previous, create=True)
        (previous / "Fixtures").mkdir(mode=0o700)
        (previous / "Fonts").mkdir(mode=0o700)
        (previous / "tmp").mkdir(mode=0o700)
        shutil.copyfile(HERE / "profiles/Editor/fixtures/TypedEditor.spx", previous / "Fixtures/TypedEditor.spx")
        shutil.copyfile(font, previous / "Fonts/NotoSansSC-Regular.ttf")
        old = invoke(release, previous, [])
        assert old.returncode == 0 and proof.digest(previous / "Renamed.spx") == "c23b134d1858ba15113e94cbff1f3279b09dc18d5c9bc96d3902952092cd9c2f"
        assert proof.digest(previous / "After.rgba") == "96b33dd6d8cd04f7ac3889f4fc7ac22e817631be667a3617530ca9a5bc199948"
        print("Actual Release explicit real-project snapshot and 7 negative admission gates PASS; manifest", pin, "source", digest(RAW), "RGBA", proof.digest(pixels))
        if ap.release_only:
            return
        # Two genuinely separate native Dev sessions; each real asset set is
        # copied into its own sandbox and immutable for this session.
        live = []
        try:
            materialize = lambda root: stager.materialize(selected / "data", pin, root)
            a = proof.start(tool, base, dev, font, "project-a", env, materialize); live.append(a)
            b = proof.start(tool, base, dev, font, "project-b", env, materialize); live.append(b)
            first, second = proof.inspect(tool, a), proof.inspect(tool, b)
            initial = proof.context(first)
            assert initial["assetManifestSha256"] == pin and initial["sourceSha256"] == digest(RAW)
            assert proof.context(second) == initial and a["token"] != b["token"]
            assert initial["rgbaSha256"] == proof.digest(pixels)
            assert tool.rpc(a["address"], {"instance": b["instance"], "token": b["token"], "op": "inspect"}, 2) == {"ok": False, "code": "unauthorized"}
            bmp0, rgba0 = proof.capture(tool, a, first)
            assert rgba0 == proof.digest(pixels)
            snap = first
            for control in ("asset:" + REGION_GUID, "boneGuid:" + proof.BONE, "rename:" + proof.BONE):
                assert proof.act(tool, a, snap, control)["ok"]
                snap = proof.inspect(tool, a)
            assert not proof.act(tool, a, first, "boneGuid:" + proof.BONE)["ok"]
            assert proof.act(tool, a, snap, "rename:" + proof.BONE, action="set-text", value="网格")["ok"]
            snap = proof.inspect(tool, a)
            assert proof.act(tool, a, snap, "agent:review-rename")["ok"]
            snap = proof.inspect(tool, a)
            reviewed = proof.context(snap)
            renamed = RAW.replace("bone\t骨骼\t".encode(), "bone\t网格\t".encode())
            assert reviewed["reviewed"] and reviewed["resultSha256"] == digest(renamed)
            assert proof.act(tool, a, snap, "agent:apply-rename")["ok"]
            snap = proof.inspect(tool, a)
            assert proof.context(snap)["sourceSha256"] == digest(renamed)
            assert proof.act(tool, a, snap, "agent:save-copy")["ok"]
            snap = proof.inspect(tool, a)
            assert (a["run"] / "data/Reviewed.spx").read_bytes() == renamed
            assert not proof.act(tool, a, snap, "agent:save-copy")["ok"]
            snap = proof.inspect(tool, a)
            assert proof.act(tool, a, snap, "undo")["ok"]
            snap = proof.inspect(tool, a)
            assert proof.context(snap)["sourceSha256"] == digest(RAW)
            assert proof.act(tool, a, snap, "redo")["ok"]
            snap = proof.inspect(tool, a)
            assert proof.act(tool, a, snap, "stage:Animation")["ok"]
            snap = proof.inspect(tool, a)
            assert proof.act(tool, a, snap, "timeline:" + proof.context(snap)["clipId"], action="set-value", value=500000)["ok"]
            snap = proof.inspect(tool, a)
            bmp1, rgba1 = proof.capture(tool, a, snap)
            assert rgba0 != rgba1 and bmp0 != bmp1
            untouched = proof.inspect(tool, b)
            assert proof.context(untouched) == initial and untouched["fingerprint"] == second["fingerprint"]
            for x in live:
                assert proof.digest(x["run"] / "data/Document.spx") == digest(RAW)
                assert proof.digest(x["run"] / "data/ProjectManifest.tsv") == pin
                for name, image in PNG.items():
                    assert (x["run"] / "data/Assets/Art" / name).read_bytes() == image
                snap = proof.inspect(tool, x)
                assert client.call(tool, x, "close", proof.stamp(snap))["ok"]
                assert x["child"].wait(timeout=3) == 0
            prior = proof.start(tool, base, dev, font, "prior-synthetic", env); live.append(prior)
            previous_frame = proof.inspect(tool, prior)
            assert proof.context(previous_frame)["sourceSha256"] == proof.FIXTURE and "assetManifestSha256" not in proof.context(previous_frame)
            assert client.call(tool, prior, "close", proof.stamp(previous_frame))["ok"]
            assert prior["child"].wait(timeout=3) == 0
            print("Actual two real-project Dev instances + Release PASS; previous synthetic default intact; manifest", pin, "source", digest(RAW))
            print("Plan", reviewed["planSha256"], "result", digest(renamed), "BMP/RGBA", bmp0, rgba0, bmp1, rgba1)
        finally:
            for x in live:
                proof.stop_owned(x)

if __name__ == "__main__":
    main()
