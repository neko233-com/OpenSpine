"""Exercise the pinned reusable GUI packaging/supervisor with the actual editor."""
from __future__ import annotations
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import tomllib
import time
from StageAgentBatch import stage


ROOT = Path(__file__).resolve().parent.parent


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def json_command(tool: Path, *args: str, timeout=8, expect=True):
    run = subprocess.run([sys.executable, str(tool), *map(str, args)], cwd=ROOT,
                         text=True, capture_output=True, timeout=timeout, check=False)
    try:
        result = json.loads(run.stdout)
    except ValueError as exc:
        raise RuntimeError(f"Invalid supervisor JSON: {run.stdout[-1000:]} {run.stderr[-1000:]}") from exc
    if expect and (run.returncode != 0 or not result.get("ok")):
        raise AssertionError(f"Supervisor command failed: {args!r} {result!r}")
    return result


def flags(compiler: Path, folder: Path, profile: str) -> list[str]:
    dev = profile == "dev"
    return [
        "--project", str(ROOT), "--compiler", str(compiler), "--compiler-sha256", sha(compiler),
        "--profile", profile, "--manifest", "profiles/Dev/wang.toml" if dev else "profiles/Release/wang.toml",
        "--lock", "profiles/Dev/wang.lock" if dev else "wang.lock",
        "--entry", "src/EditorDevMain.wang" if dev else "src/EditorMain.wang",
        "--source", "src", "--source", "runtime/src", "--output-root", str(folder), "--mode", "app",
    ]


def ref(frame):
    return ["--generation", frame["generation"], "--frame", str(frame["frame"]),
            "--fingerprint", frame["fingerprint"]]


def control(tool: Path, root: Path, op: str, *args: str, expect=True):
    return json_command(tool, op, "--output-root", str(root), *args, expect=expect)


def action(tool: Path, root: Path, frame, identity: str):
    candidates = [item for item in frame["controls"] if item["id"] == identity]
    assert candidates, f"Missing registered semantic ID: {identity}"
    for item in sorted(candidates, key=lambda c: c["x"], reverse=True):
        response = control(tool, root, "action", *ref(frame), "--id", identity,
                           "--ordinal", str(item["ordinal"]), expect=False)
        if response.get("ok"):
            return json.loads(response["data"])
        if response.get("code") not in {"occluded-control", "control-occluded", "outside-control"}:
            raise AssertionError(response)
    raise AssertionError(f"No interactable occurrence: {identity}")


def verify_batch(tool, root, status, batch_output):
    frame=control(tool,root,"inspect");before=json.loads(frame["context"])["modelSha256"]
    run=Path(status["run"]).resolve(strict=True);document=run/"data/Document.spx"
    original=sha(document);assert original==before
    raw=json.dumps({"schema":"openspine-agent-batch/v1","expectedSourceSha256":before,
                    "operations":[{"op":"rename-bone","bone":"Wing","name":"AgentWing"},
                                  {"op":"set-key","clip":"Flap","bone":"AgentWing","timeHex":"3fe0000000000000","x":35,"y":7,"rotation":93}]},separators=(",",":")).encode()
    staged=stage(run,raw);assert staged["ok"]
    review=action(tool,root,frame,"devBatchReview");assert review["batchActive"] and review["batchReady"] and review["modelSha256"]==before and not review["dirty"]
    plan=review["batchPlan"];assert plan["ok"] and plan["operationCount"]==2 and plan["batchSha256"]==staged["sha256"]
    exact=hashlib.sha256(("openspine-agent-batch/v1\n"+before+"\n"+plan["batchSha256"]+"\n"+plan["resultSha256"]).encode()).hexdigest()
    assert exact==plan["planSha256"]==review["batchPlanSha256"]
    modal=control(tool,root,"inspect");assert not control(tool,root,"action",*ref(modal),"--id","animate",expect=False).get("ok")
    modal=control(tool,root,"inspect");shot=control(tool,root,"capture","--verified",*ref(modal));assert shot["captureVerified"] is True
    data=json.loads(shot["data"]);name=Path(data["capture"]);assert name.name==str(name)
    preview=(run/name).resolve(strict=True);assert preview.parent==run and preview.read_bytes()[:2]==b"BM"
    receipt=shot["captureReceipt"];assert receipt["sha256"]==sha(preview) and receipt["frame"]==modal["frame"]
    batch_image=receipt["sha256"]
    if batch_output is not None:
        with batch_output.open("xb") as out:out.write(preview.read_bytes())
    cancelled=action(tool,root,control(tool,root,"inspect"),"devBatchCancel")
    assert not cancelled["batchActive"] and cancelled["modelSha256"]==before
    review=action(tool,root,control(tool,root,"inspect"),"devBatchReview");assert review["batchPlanSha256"]==exact
    replacement=stage(run,raw+b" ",staged["sha256"]);assert replacement["ok"]
    denied=control(tool,root,"action",*ref(control(tool,root,"inspect")),"--id","devBatchApply",expect=False)
    assert not denied["ok"] and denied["code"]=="batch-refused"
    failed=json.loads(denied["data"]);assert failed["modelSha256"]==before and not failed["batchReady"] and sha(document)==original
    revised=action(tool,root,control(tool,root,"inspect"),"devBatchReview")
    assert revised["batchReady"] and revised["batchPlanSha256"]!=exact and revised["batchResultSha256"]==plan["resultSha256"]
    after=action(tool,root,control(tool,root,"inspect"),"devBatchApply")
    assert after["modelSha256"]==plan["resultSha256"] and after["dirty"] and not after["batchActive"] and sha(document)==original
    row=control(tool,root,"query","--id","bone:1","--role","treeitem");assert row["controls"][0]["label"]=="AgentWing"
    undone=action(tool,root,control(tool,root,"inspect"),"undo");assert undone["modelSha256"]==before and not undone["dirty"]
    redone=action(tool,root,control(tool,root,"inspect"),"redo");assert redone["modelSha256"]==plan["resultSha256"]
    undone=action(tool,root,control(tool,root,"inspect"),"undo");assert undone["modelSha256"]==before and sha(document)==original
    print("Installed supervisor batch: modal verified capture, cancel, stale request refusal, reviewed commit, exact one Undo/Redo and unchanged disk")
    return {"batchPlanSha256":revised["batchPlanSha256"],"batchResultSha256":plan["resultSha256"],"batchCaptureSha256":batch_image,"batchUndoRedo":True}


def verify(tool: Path, compiler: Path, output: Path | None, installed_release: Path | None, offscreen=False, batch_output=None):
    # The generic tool owns all candidate generations and per-instance process
    # handles. This verifier chooses only fresh roots and calls stop in finally.
    tool_pin = json.loads((ROOT / "profiles/GuiDevTool.json").read_text())
    assert sha(tool) == tool_pin["sha256"], "GUI tool does not match project-pinned content"
    root_lock = tomllib.loads((ROOT / "wang.lock").read_text())
    dev_lock = tomllib.loads((ROOT / "profiles/Dev/wang.lock").read_text())
    shared = {p['name']: p['commit'] for p in root_lock['packages']}
    dev_pins = {p['name']: p['commit'] for p in dev_lock['packages']}
    assert shared == {k: dev_pins[k] for k in shared} and dev_pins['gui_dev'] == shared['gui']
    (ROOT / "build").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="openspine-supervisor-", dir=ROOT / "build") as scratch:
        base = Path(scratch).resolve()
        release_root, dev_root = base / "Release", base / "Dev"
        release = json_command(tool, "build", *flags(compiler, release_root, "release"), timeout=180)
        assert release["profile"] == "release" and release["inspector"] is False and release["mode"] == "app"
        release_exe = Path(release["artifact"]).resolve(strict=True)
        release_bytes=release_exe.read_bytes()
        assert sha(release_exe)==release["sha256"] and all(marker not in release_bytes for marker in (b"openspine-dev/v1",b"devBatchReview",b"data/BatchRequest.json",b"AGENT BATCH REVIEW"))
        subprocess.run([sys.executable, str(ROOT / "tools/VerifyReleaseBoundary.py"), str(release_exe)], check=True, timeout=15)
        if installed_release is not None:
            with installed_release.open("xb") as out:
                out.write(release_exe.read_bytes())
            installed_release.chmod(release_exe.stat().st_mode)
        log_path = base / "Supervisor.log"
        kwargs = {"start_new_session": True} if os.name != "nt" else {}
        with log_path.open("xb") as log:
            proc = subprocess.Popen(
                [sys.executable, str(tool), "dev", *flags(compiler, dev_root, "dev"), "--instance", "openspine-supervisor"] + (["--offscreen"] if offscreen else []),
                cwd=ROOT, stdout=log, stderr=subprocess.STDOUT, **kwargs,
            )
        try:
            until = time.monotonic() + 120
            status = None
            while time.monotonic() < until:
                if proc.poll() is not None:
                    raise RuntimeError(f"Supervisor exited before readiness: {log_path.read_text(errors='replace')}")
                status = control(tool, dev_root, "status", expect=False)
                if status.get("ok") and status.get("running"):
                    break
                time.sleep(0.15)
            assert status and status.get("running"), "Supervisor not ready"
            if offscreen:
                assert status.get("surface") == "offscreen"
            dev_exe = Path(status["artifact"]).resolve(strict=True)
            dev_receipt = json.loads((dev_exe.parent / "receipt.json").read_text())
            assert dev_receipt["inspector"] is True and dev_receipt["mode"] == "app"
            assert release["compilerSha256"] == dev_receipt["compilerSha256"] == sha(compiler)
            assert release["sourceSha256"] == dev_receipt["sourceSha256"]
            assert sha(dev_exe) == status["sha256"] and b"openspine-dev/v1" in dev_exe.read_bytes()
            initial = control(tool, dev_root, "inspect")
            before = json.loads(initial["context"])["modelSha256"]
            selected = action(tool, dev_root, initial, "bone:1")
            assert selected["selectedBone"] == "Wing" and selected["modelSha256"] == before
            frame = control(tool, dev_root, "inspect")
            stale_args = ref(frame)
            stale_args[1] = "invalid-generation"
            stale = control(tool, dev_root, "action", *stale_args, "--id", "animate", expect=False)
            assert not stale.get("ok"), stale
            action(tool, dev_root, frame, "animate")
            key = action(tool, dev_root, control(tool, dev_root, "inspect"), "timelineKey:1")
            assert key["currentKey"] and key["time"] == 0.5
            changed = action(tool, dev_root, control(tool, dev_root, "inspect"), "rotation+")
            assert changed["dirty"] and changed["modelSha256"] != before
            undo = action(tool, dev_root, control(tool, dev_root, "inspect"), "undo")
            assert not undo["dirty"] and undo["modelSha256"] == before
            created = action(tool, dev_root, control(tool, dev_root, "inspect"), "eventDefine")
            assert created["eventDefinitions"] == 1 and created["dirty"]
            occurrence = action(tool, dev_root, control(tool, dev_root, "inspect"), "eventAdd")
            assert occurrence["selectedEvent"] == "EventKey1" and occurrence["eventCount"] == 1
            event_control = control(tool, dev_root, "query", "--id", "eventKey:EventKey1")
            assert event_control["controls"][0]["role"] == "listitem"
            assert "selected" in event_control["controls"][0]["states"]
            edited = action(tool, dev_root, control(tool, dev_root, "inspect"), "eventInteger+")
            assert edited["modelSha256"] != occurrence["modelSha256"]
            action(tool, dev_root, control(tool, dev_root, "inspect"), "undo")
            undone = action(tool, dev_root, control(tool, dev_root, "inspect"), "undo")
            assert undone["eventCount"] == 0
            undone = action(tool, dev_root, control(tool, dev_root, "inspect"), "undo")
            assert undone["eventDefinitions"] == 0 and undone["modelSha256"] == before
            batch_receipt=verify_batch(tool,dev_root,status,batch_output) if os.name=="posix" else {}
            tabs = control(tool, dev_root, "query", "--role", "tab", "--limit", "2")
            assert tabs["total"] >= 6 and len(tabs["controls"]) == 2
            slider = control(tool, dev_root, "query", "--id", "timeline")
            assert slider["controls"][0]["numeric"]["value"] == 500000
            capture = control(tool, dev_root, "capture", "--verified", *ref(control(tool, dev_root, "inspect")))
            assert capture["captureVerified"] is True
            data = json.loads(capture["data"])
            run = Path(capture["run"]).resolve(strict=True)
            name = Path(data["capture"])
            assert name.name == str(name)
            frame = (run / name).resolve(strict=True)
            assert frame.parent == run and frame.read_bytes()[:2] == b"BM"
            image_sha = sha(frame)
            assert capture["captureReceipt"]["sha256"] == image_sha
            if output is not None:
                with output.open("xb") as copy:
                    copy.write(frame.read_bytes())
            control(tool, dev_root, "stop")
            assert proc.wait(timeout=15) == 0 and not run.exists()
            # Second validation uses the exact app-mode packaged executable in
            # two truly independent external sessions, including wrong token,
            # ambiguity, stale frame, edit/Undo, capture and close.
            spec = importlib.util.spec_from_file_location("openspine_dev_verify", ROOT / "tools/VerifyEditorDev.py")
            module = importlib.util.module_from_spec(spec)
            assert spec.loader is not None
            sys.dont_write_bytecode = True
            spec.loader.exec_module(module)
            module.run(dev_exe, offscreen=offscreen)
            if sys.platform == "darwin":
                subprocess.run([sys.executable, str(ROOT / "tools/VerifyEditorAssetBrowserDev.py"), str(dev_exe)], check=True, timeout=75)
                subprocess.run([sys.executable, str(ROOT / "tools/VerifyTargetIkDev.py"), str(dev_exe)], check=True, timeout=30)
                subprocess.run([sys.executable, str(ROOT / "tools/VerifyBoneGuidDev.py"), str(dev_exe)], check=True, timeout=45)
            result = {"releaseSha256": release["sha256"], "devSha256": status["sha256"],
                      "sharedSourceSha256": release["sourceSha256"], "compilerSha256": sha(compiler),
                      "releaseInspector": False, "devInspector": True, "appMode": True,
                      "supervisorGenerationRejected": True, "supervisorCaptureSha256": image_sha,
                      "supervisorStopped": True, "independentDevInstances": "passed", "offscreen": offscreen, **batch_receipt}
            print(json.dumps(result, indent=2))
        finally:
            if proc.poll() is None:
                try:
                    control(tool, dev_root, "stop", expect=False)
                except (OSError, ValueError, subprocess.SubprocessError, RuntimeError):
                    pass
                try:
                    proc.wait(timeout=8)
                except subprocess.TimeoutExpired:
                    # SIGTERM lets the supervisor close its exact child handles.
                    proc.terminate()
                    proc.wait(timeout=15)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gui-tool", type=Path, required=True)
    parser.add_argument("--wang", type=Path, required=True)
    parser.add_argument("--capture-out", type=Path)
    parser.add_argument("--batch-capture", type=Path)
    parser.add_argument("--offscreen", action="store_true")
    parser.add_argument("--release-out", type=Path, help="optional new executable copy for ordinary UI acceptance")
    args = parser.parse_args()
    capture = args.capture_out.resolve() if args.capture_out else None
    release = args.release_out.resolve() if args.release_out else None
    batch_capture=args.batch_capture.resolve() if args.batch_capture else None
    for path in (capture, release, batch_capture):
        if path and path.exists():
            parser.error("explicit output already exists")
    verify(args.gui_tool.resolve(strict=True), args.wang.resolve(strict=True), capture, release, args.offscreen, batch_capture)


if __name__ == "__main__":
    main()
