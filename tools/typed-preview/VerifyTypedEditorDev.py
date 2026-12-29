#!/usr/bin/env python3
"""Actual bounded Mac stock0 paired Dev/Release and external agent proof."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile
import time
import sys

import TypedEditorDevClient as client

ROOT = Path(__file__).resolve().parent
GUI = "4db1dab82b0002c307ce73fc48542eb6dc5fd077"
RIG = "27c8cab671beb798fdf6a8b4e0ab937b9172baa3"
COMPILER = "09803fa81da7b752a2cfe614bfb803eafa09d39b3b8a08ba068ea1d35592686e"
FONT = "d45f67f0a7c0ca3f256950777ce6a61cc7ce5f9696d02900cbbaac25f8aa7d16"
FIXTURE = "177585530ef5f614d6a5ca480e85fa88ca18bc7b44eeb744e4a9ec74fe124eb8"
RELEASE_FIXTURE = "aed6044da58cb487dbacd32b3365a2fb94c152289676d70cd685861850e31e96"
BONE = "bff3d4f7cb78290dfdf4ed067b751140"
ROOT_BONE = "f574161900465b266581f58dbc2dd1b3"
ASSET = "a7f1d92a82c848fe834d98558ce2b347"

def digest(path):
    hasher = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            hasher.update(chunk)
    return hasher.hexdigest()

def run(cmd, cwd, env, timeout=60):
    r = subprocess.run([str(x) for x in cmd], cwd=cwd, env=env, capture_output=True, text=True, timeout=timeout)
    if r.returncode:
        raise RuntimeError(f"bounded candidate command failed {r.returncode}: {r.stdout[-3000:]} {r.stderr[-3000:]}")
    return r.stdout

def build(base, compiler, profile, env, install):
    mode = "Dev" if profile == "EditorDev" else "Release"
    work = base / (mode + "Build")
    work.mkdir(mode=0o700); (work / "src").mkdir()
    source = ROOT / "profiles" / profile
    for name in ("wang.toml", "wang.lock"):
        shutil.copyfile(source / name, work / name)
    names = ["Preview.wang", "EditorSession.wang", "KeyTimeline.wang", "EditorRender.wang", "EditorProof.wang", "EditorAssets.wang", "EditorProject.wang",
             "EditorAgentMain.wang" if mode == "Dev" else "EditorMain.wang"]
    for name in names:
        shutil.copyfile(ROOT / "src" / name, work / "src" / name)
    lock = (work / "wang.lock").read_bytes()
    if install:
        args = [compiler, "get", ".", "--install", "rig", "--commit", RIG]
        for alias in ["paint", "input", "presentation", "font", "atlas"] + (["gui_dev"] if mode == "Dev" else []):
            args += ["--install", alias, "--commit", GUI]
        run(args + ["--reachable"], work, env)
        assert (work / "wang.lock").read_bytes() == lock
    print(mode, run([compiler, "check", "."], work, env).strip())
    run([compiler, "build", ".", "--target", "native", "--mode", "app", "--no-plugins", "-o", "Out"], work, env)
    assert (work / "wang.lock").read_bytes() == lock
    report = json.loads((work / "Out/wang.pack.json").read_text())
    assert report["target"] == "bin-aot" and report["mode"] == "app"
    retention = report["retention"]
    inspector = any(not m.get("excluded") and any(p[0] == "gui_dev" for p in m.get("packages", [])) for m in retention["modules"])
    assert inspector == (mode == "Dev")
    name = retention["image"]["file"]
    assert Path(name).name == name
    installed = base / (mode + "Installed")
    installed.mkdir(mode=0o700)
    src = work / "Out" / name
    target = installed / name
    shutil.copyfile(src, target); target.chmod(0o700)
    assert digest(src) == digest(target)
    print(mode, "installed SHA256", digest(target), "inspector", inspector)
    return target

def environment(base):
    return {**base, "CWANG": "0"}

def start(tool, base, executable, font_path, instance, env, project_fixture=None):
    root = base / ("run-" + instance)
    tool.private_dir(root, create=True)
    for d in ("data", "cache", "tmp"):
        (root / d).mkdir(mode=0o700)
    token = tool.private_secret(root / "token")
    fixture = ROOT / "profiles/Editor/fixtures/TypedAnimation.spx"
    assert digest(fixture) == FIXTURE
    files = [(font_path, root / "data/Font.ttf")]
    if not project_fixture:
        files.append((fixture, root / "data/Document.spx"))
    for src, dest in files:
        shutil.copyfile(src, dest); dest.chmod(0o600)
    args = [str(executable), "--session-root", str(root), "--instance", instance,
            "--address", "127.0.0.1:0", "--offscreen"]
    if project_fixture:
        args += ["--project-manifest-sha", project_fixture(root)]
    child = subprocess.Popen(args, cwd=root,
                             env={**env, "WANG_SANDBOX": str(root), "TMPDIR": str(root / "tmp")},
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT, start_new_session=True, umask=0o077)
    active = {"child": child, "run": root, "token": token, "instance": instance}
    try:
        until = time.monotonic() + 15
        while time.monotonic() < until:
            if child.poll() is not None:
                tail = child.communicate()[0].decode(errors="replace").replace(token, "[redacted]")[-1000:]
                raise RuntimeError("Dev exited before readiness: " + tail)
            if (root / "ready.json").exists():
                checked = client.active_session(tool, root)
                assert checked["token"] == token and checked["instance"] == instance
                active.update(checked)
                return active
            time.sleep(.04)
        raise RuntimeError("Dev readiness timeout")
    except BaseException:
        stop_owned(active)
        raise

def stop_owned(active):
    child = active["child"]
    if child.poll() is None:
        child.terminate()
        try:
            child.wait(timeout=2)
        except subprocess.TimeoutExpired:
            child.kill(); child.wait(timeout=2)
    if child.stdout:
        child.stdout.close()

def inspect(tool, active):
    answer = client.call(tool, active, "inspect")
    assert answer["ok"] and answer["instance"] == active["instance"] and answer["verifiedCapture"]
    return answer

def context(answer):
    return json.loads(answer["context"])

def stamp(answer):
    return {"frame": answer["frame"], "fingerprint": answer["fingerprint"]}

def act(tool, active, snap, id, ordinal=0, action=None, value=None):
    fields = {**stamp(snap), "id": id}
    if ordinal is not None:
        fields["ordinal"] = ordinal
    if action is not None:
        fields["action"] = action
    if value is not None:
        fields["value"] = value
    return client.call(tool, active, "action", fields)

def rgba_from_bmp(path):
    data = client.private_read(path, 54 + 800 * 480 * 4)
    assert len(data) == 54 + 800 * 480 * 4
    raw = bytearray(800 * 480 * 4)
    for y in range(480):
        src = 54 + (479 - y) * 800 * 4
        dst = y * 800 * 4
        row = data[src:src+800*4]
        raw[dst:dst+800*4:4] = row[2::4]
        raw[dst+1:dst+800*4:4] = row[1::4]
        raw[dst+2:dst+800*4:4] = row[0::4]
        raw[dst+3:dst+800*4:4] = row[3::4]
    return hashlib.sha256(raw).hexdigest()

def capture(tool, active, snap):
    result = client.call(tool, active, "capture", {**stamp(snap), "verified": True})
    assert result["ok"] and result["captureVerified"]
    receipt = result["captureReceipt"]
    rgba = rgba_from_bmp(active["run"] / receipt["name"])
    assert rgba == context(snap)["rgbaSha256"]
    return receipt["sha256"], rgba

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compiler", required=True)
    parser.add_argument("--font", required=True)
    parser.add_argument("--gui-tool", required=True)
    parser.add_argument("--install-exact", action="store_true")
    args = parser.parse_args()
    compiler = Path(args.compiler).resolve(strict=True)
    font_path = Path(args.font).resolve(strict=True)
    assert digest(compiler) == COMPILER and digest(font_path) == FONT
    tool = client.load_tool(args.gui_tool)
    env = environment(os.environ)
    with tempfile.TemporaryDirectory(prefix="openspine-typed-dev-proof-") as tmp:
        base = Path(tmp).resolve()
        dev = build(base, compiler, "EditorDev", env, args.install_exact)
        release = build(base, compiler, "Editor", env, args.install_exact)
        # Actual ordinary release fixture remains separate from the Dev
        # entry and rejects all debug command-line flags before any IO.
        rr = base / "ReleaseRun"; tool.private_dir(rr, create=True)
        (rr / "Fixtures").mkdir(); (rr / "Fonts").mkdir()
        shutil.copyfile(ROOT / "profiles/Editor/fixtures/TypedEditor.spx", rr / "Fixtures/TypedEditor.spx")
        shutil.copyfile(font_path, rr / "Fonts/NotoSansSC-Regular.ttf")
        neg = subprocess.run([str(release), "--agent"], cwd=rr, env=env, capture_output=True, timeout=5)
        assert neg.returncode == 2 and not (rr / "ready.json").exists() and not (rr / "Renamed.spx").exists()
        run([release], rr, env)
        assert digest(rr / "Renamed.spx") == "c23b134d1858ba15113e94cbff1f3279b09dc18d5c9bc96d3902952092cd9c2f"
        assert digest(rr / "After.rgba") == "96b33dd6d8cd04f7ac3889f4fc7ac22e817631be667a3617530ca9a5bc199948"
        assert digest(rr / "Fixtures/TypedEditor.spx") == RELEASE_FIXTURE and not (rr / "ready.json").exists()
        active = []
        try:
            a = start(tool, base, dev, font_path, "editor-a", env); active.append(a)
            b = start(tool, base, dev, font_path, "editor-b", env); active.append(b)
            one, two = inspect(tool, a), inspect(tool, b)
            original = context(one)
            assert original["sourceSha256"] == FIXTURE and context(two) == original and a["token"] != b["token"]
            bad = tool.rpc(a["address"], {"instance": a["instance"], "token": "0"*64, "op": "inspect"}, 2)
            cross = tool.rpc(a["address"], {"instance": b["instance"], "token": b["token"], "op": "inspect"}, 2)
            assert bad == cross == {"ok": False, "code": "unauthorized"}
            tree = client.call(tool, a, "query", {"role": "treeitem", "limit": 16})
            assert tree["ok"] and tree["total"] == 3
            children = client.call(tool, a, "children", {"id": "boneGuid:" + ROOT_BONE, "ordinal": 0, "limit": 8})
            assert children["ok"] and [row["id"] for row in children["controls"]] == ["boneGuid:" + BONE]
            ambiguous = act(tool, a, one, "boneGuid:" + BONE, ordinal=None)
            assert not ambiguous["ok"] and ambiguous["code"] == "ambiguous-control"
            assert act(tool, a, one, "asset:" + ASSET)["ok"]
            current = inspect(tool, a)
            assert context(current)["selectedAssetGuid"] == ASSET
            stale = act(tool, a, one, "boneGuid:" + BONE)
            assert not stale["ok"] and stale["code"] == "stale-frame"
            assert act(tool, a, current, "boneGuid:" + BONE)["ok"]
            current = inspect(tool, a); assert context(current)["selectedBoneGuid"] == BONE
            assert act(tool, a, current, "rename:" + BONE)["ok"]
            current = inspect(tool, a); assert context(current)["editingGuid"] == BONE
            assert not act(tool, a, current, "agent:apply-rename")["ok"]
            assert act(tool, a, current, "rename:" + BONE, action="set-text", value="网格")["ok"]
            current = inspect(tool, a); assert context(current)["sourceSha256"] == FIXTURE and context(current)["draft"] == "网格"
            before_review = current
            assert act(tool, a, current, "agent:review-rename")["ok"]
            current = inspect(tool, a); reviewed = context(current)
            expected = (a["run"] / "data/Document.spx").read_bytes().replace("bone\t骨骼\t".encode(), "bone\t网格\t".encode())
            expected_sha = hashlib.sha256(expected).hexdigest()
            plan = hashlib.sha256(("openspine-typed-rename/1\n" + FIXTURE + "\n1\n" + BONE + "\n" +
                hashlib.sha256("骨骼".encode()).hexdigest() + "\n" + hashlib.sha256("网格".encode()).hexdigest() + "\n" + expected_sha).encode()).hexdigest()
            assert reviewed["reviewed"] and reviewed["planSha256"] == plan and reviewed["resultSha256"] == expected_sha and reviewed["sourceSha256"] == FIXTURE
            assert act(tool, a, before_review, "agent:apply-rename")["code"] == "stale-frame"
            assert act(tool, a, current, "agent:apply-rename")["ok"]
            current = inspect(tool, a); renamed = context(current)
            assert renamed["sourceSha256"] == expected_sha and renamed["undo"] == 1 and renamed["selectedBoneGuid"] == BONE and renamed["selectedAssetGuid"] == ASSET
            bmp, rgba = capture(tool, a, current)
            assert act(tool, a, current, "agent:save-copy")["ok"]
            current = inspect(tool, a)
            assert (a["run"] / "data/Reviewed.spx").read_bytes() == expected
            assert not act(tool, a, current, "agent:save-copy")["ok"]
            current = inspect(tool, a); assert digest(a["run"] / "data/Document.spx") == FIXTURE
            assert act(tool, a, current, "undo")["ok"]
            current = inspect(tool, a); assert context(current)["sourceSha256"] == FIXTURE
            assert act(tool, a, current, "redo")["ok"]
            current = inspect(tool, a); assert context(current)["sourceSha256"] == expected_sha
            assert act(tool, a, current, "stage:Animation")["ok"]
            current = inspect(tool, a); animation = context(current); timeline = "timeline:" + animation["clipId"]
            assert animation["clip"] == "Move" and animation["time"] == 0
            assert not act(tool, a, current, timeline, action="set-value", value=1000001)["ok"]
            # Invoke the actual separate CLI process, not only its helper.
            cli = [sys.executable, ROOT / "TypedEditorDevClient.py", "--gui-tool", args.gui_tool, "--session-root", a["run"]]
            assert json.loads(run(cli + ["inspect"], ROOT, env))["fingerprint"] == current["fingerprint"]
            changed = json.loads(run(cli + ["action", "--frame", str(current["frame"]), "--fingerprint", current["fingerprint"],
                                            "--id", timeline, "--ordinal", "0", "--action", "set-value", "--value", "500000"], ROOT, env))
            assert changed["ok"]
            current = inspect(tool, a); assert context(current)["time"] == 0.5 and context(current)["sourceSha256"] == expected_sha
            captured = json.loads(run(cli + ["capture", "--frame", str(current["frame"]), "--fingerprint", current["fingerprint"]], ROOT, env))
            assert captured["ok"] and captured["captureVerified"]
            bmp2 = captured["captureReceipt"]["sha256"]; rgba2 = rgba_from_bmp(a["run"] / captured["captureReceipt"]["name"])
            assert rgba2 == context(current)["rgbaSha256"] and bmp2 != bmp and rgba2 != rgba
            still = inspect(tool, b); assert context(still) == original and still["fingerprint"] == two["fingerprint"] and not (b["run"] / "data/Reviewed.spx").exists()
            for x in active:
                snap = inspect(tool, x); assert client.call(tool, x, "close", stamp(snap))["ok"]
                assert x["child"].wait(timeout=3) == 0
            print("Actual typed Dev two isolated native sessions, private auth/ambiguous/stale/review/rename/save/undo/redo/external CLI scrub+verified capture/close PASS")
            print("review plan", plan, "result", expected_sha, "capture BMP/RGBA", bmp, rgba, "animation BMP/RGBA", bmp2, rgba2)
            print("Paired native Release inspector absent, debug args refused, ordinary rename golden exact. All owned processes reaped.")
        finally:
            for x in active:
                stop_owned(x)

if __name__ == "__main__":
    main()
