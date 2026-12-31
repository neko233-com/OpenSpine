"""Frozen end-of-wave verification. Run only after the planned feature wave is complete."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import signal
import shutil
import subprocess
import sys
import tempfile
import time
from NativeProbeCommand import dispatch_source


ROOT = Path(__file__).resolve().parent.parent
SAMPLE = "examples/ClockworkBirdMeshPreview.spx"
REGIONS = "examples/ClockworkBirdRegions.spx"


class Verifier:
    def __init__(self, wang: Path, gui_tool: Path, timeout: int, work: Path):
        self.wang = str(wang)
        self.gui_tool = gui_tool
        self.timeout = timeout
        self.work = work
        self.results: list[dict] = []

    def run(self, name: str, args: list[str], timeout: int | None = None, probe: str | None = None) -> tuple[bool, str]:
        start = time.monotonic()
        command = [str(a) for a in args]
        # Only this invocation's process group is killed on timeout.
        kwargs = {"start_new_session": True} if os.name != "nt" else {}
        env = dict(os.environ, CWANG="0", OPENSPINE_WANG=self.wang)
        env.pop("OPENSPINE_NATIVE_DISPATCH_PATH", None)
        env.pop("OPENSPINE_NATIVE_DISPATCH_PROBE", None)
        if probe is not None:
            env["OPENSPINE_NATIVE_DISPATCH_PATH"] = str(self.dispatch_binary)
            env["OPENSPINE_NATIVE_DISPATCH_PROBE"] = probe
        proc = subprocess.Popen(
            command, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, env=env, **kwargs
        )
        timed_out = False
        try:
            output, _ = proc.communicate(timeout=timeout or self.timeout)
        except subprocess.TimeoutExpired:
            timed_out = True
            if os.name != "nt":
                try:
                    os.killpg(proc.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
            else:
                proc.kill()
            output, _ = proc.communicate()
        passed = proc.returncode == 0 and not timed_out
        record = {"name": name, "passed": passed, "seconds": round(time.monotonic() - start, 2),
                  "exit": proc.returncode, "timedOut": timed_out, "summary": output[-2500:].strip()}
        self.results.append(record)
        print(f"{'PASS' if passed else 'FAIL'} {name} ({record['seconds']}s)", flush=True)
        if not passed:
            print(output[-8000:], flush=True)
        return passed, output

    def build(self, entry: str, name: str) -> Path | None:
        output = self.work / name
        passed, _ = self.run("build:" + name, [self.wang, "build", entry, "-o", str(output)])
        if not passed:
            return None
        binary = ROOT / output / ("openspine.exe" if os.name == "nt" else "openspine")
        if not binary.is_file():
            self.results.append({"name": "artifact:" + name, "passed": False, "reason": "native executable missing"})
            return None
        return binary

    def verify_cli(self):
        binary = self.build("src/Main.wang", "Core")
        if binary is None:
            return
        for script in (
            "VerifyVisualCli.py", "VerifyEditorImport.py", "VerifyEditorInventory.py", "VerifyEditorMember.py",
            "VerifyEditorSelection.py", "VerifyEditorSnapshot.py", "VerifyPersistedIk.py",
            "VerifySourceProfile.py", "VerifyDrawOrder.py", "VerifyAtlasRect.py", "VerifyAtlasImport.py", "VerifyLargeAtlas.py", "VerifyCubicCurve.py", "VerifySampledCurve.py", "VerifyEventTimeline.py", "VerifyAnimatedOrder.py", "VerifyTrackRetime.py", "VerifyMultiRetime.py", "VerifyClipboard.py", "VerifyWorldReparent.py", "VerifyLocalImage.py", "VerifySlotGroup.py", "VerifySourceSlotGroup.py", "VerifyMeshAuthor.py", "VerifySourceMesh.py", "VerifyMeshMetadata.py", "VerifyDeform.py", "VerifySampledDeform.py", "VerifyAssetCatalog.py", "VerifyMultiSkin.py", "VerifySkinAuthor.py", "VerifyTint.py", "VerifySampledTint.py", "VerifyAffineScale.py", "VerifySceneTextures.py", "VerifyAffineShear.py", "VerifyClipping.py", "VerifyBatch.py", "VerifyVersionFixtures.py",
        ):
            self.run("CLI:" + script, [sys.executable, f"tools/{script}", str(binary)])

        self.run("CLI:runtime-export-and-independent-consumer",
                 [sys.executable, "tools/VerifyRuntimeExport.py", str(binary), "--wang", self.wang])

    def verify_profiles(self):
        if os.name=="posix":self.run("Profiles:private-agent-batch-staging-guard",[sys.executable,"tools/VerifyStageAgentBatch.py"])
        # A typed installed dependency requires an ordinary filesystem source
        # package, not the direct single-file scope. Check the exact Dev
        # profile in an owned bounded source stage, then use the reusable
        # packaging supervisor for both actual app-mode artifact profiles.
        stage = self.work / "DevStatic"
        local = ROOT / stage
        local.mkdir()
        shutil.copytree(ROOT / "src", local / "src")
        shutil.copytree(ROOT / "runtime/src", local / "runtime/src")
        shutil.copy2(ROOT / "profiles/Dev/wang.toml", local / "wang.toml")
        shutil.copy2(ROOT / "profiles/Dev/wang.lock", local / "wang.lock")
        self.run("strict:Dev-ordinary-profile", [self.wang, "check", str(stage)])
        self.run("Profiles:packaged-Release-Dev-supervisor-and-dual-instances",
                 [sys.executable, "tools/VerifyEditorSupervisor.py", "--gui-tool",
                  str(self.gui_tool), "--wang", self.wang], timeout=max(300, self.timeout))

    def verify_ui(self):
        # One compiled entry, one fresh bounded process per original probe.
        # Canonical wrappers remain independently runnable and their exact forwarding
        # assertions determine the generated entry. New wrappers require a scheduled gate.
        source, available = dispatch_source((ROOT / "tests").glob("Editor*Probe.wang"))
        generated = ROOT / self.work / "EditorProbeDispatch.wang"
        generated.write_text(source, encoding="utf-8")
        self.dispatch_binary = self.build(str(generated), "EditorProbeDispatch")
        if self.dispatch_binary is None:
            return
        selected = set()
        def select(stem):
            if stem not in available:
                raise RuntimeError(f"unknown registered native probe: {stem}")
            selected.add(stem)
            (ROOT/self.work/stem).mkdir(exist_ok=True)
            return self.dispatch_binary
        # Actual registered-target/native frame probes, not physical OS input.
        for stem, param in (
            ("EditorWindowProbe", ["New.spx", "Editor.bmp"]),
            ("EditorRegionWindowProbe", [REGIONS, "Region.spx", "Region.bmp"]),
            ("EditorMeshWindowProbe", [SAMPLE, "Setup.bmp", "Motion.bmp"]),
            ("EditorIkWindowProbe", ["Ik.spx", "Setup.bmp", "Motion.bmp"]),
            ("EditorWorkspaceWindowProbe", [SAMPLE, "Modeling.bmp", "Animation.bmp", "Graph.bmp"]),
            ("EditorTimelineWorkspaceProbe", [SAMPLE, "Timeline.bmp"]),
            ("EditorCameraWorkspaceProbe", [SAMPLE, "Fit.bmp", "Moved.bmp"]),
            ("EditorKeyDragWorkspaceProbe", [SAMPLE, "Drag.bmp"]),
            ("EditorDockWorkspaceProbe", [SAMPLE, "Standard.bmp", "Resized.bmp"]),
            ("EditorInspectorWorkspaceProbe", [SAMPLE, "Scrolled.bmp"]),
            ("EditorTreeWorkspaceProbe", [SAMPLE, "Filtered.bmp"]),
            ("EditorStyleWorkspaceProbe", [SAMPLE, "Dark.bmp", "Light.bmp", "Animation.bmp"]),
            ("EditorGlassWorkspaceProbe", [SAMPLE, "Glass.bmp", "Solid.bmp", "Animation.bmp", "Light.bmp"]),
        ):
            binary = select(stem)
            if binary is None:
                continue
            folder = self.work / stem
            args = [p if p.startswith("examples/") else str(folder / p) for p in param]
            ok, output = self.run("UI:" + stem, [str(binary), stem, *args], timeout=30)
            if ok and stem == "EditorGlassWorkspaceProbe" and ("glass cgl sampled=" in output or "glass metal sampled=" in output):
                self.run("UI:glass-pixels", [sys.executable, "tools/VerifyGlassFrames.py",
                                            str(folder / "Glass.bmp"), str(folder / "Solid.bmp")])
        binary = select("EditorDrawOrderWindowProbe")
        core = ROOT / self.work / "Core" / ("openspine.exe" if os.name == "nt" else "openspine")
        if binary is not None and core.is_file():
            self.run("UI:DrawOrder", [sys.executable, "tools/VerifyDrawOrder.py", str(core), "--ui", str(binary)], timeout=60, probe="EditorDrawOrderWindowProbe")
        binary = select("EditorAtlasRectWindowProbe")
        if binary is not None and core.is_file():
            self.run("UI:AtlasRect", [sys.executable, "tools/VerifyAtlasRect.py", str(core), "--ui", str(binary)], timeout=60, probe="EditorAtlasRectWindowProbe")
            self.run("UI:ImportedAtlasRect", [sys.executable, "tools/VerifyAtlasImport.py", str(core), "--ui", str(binary)], timeout=60, probe="EditorAtlasRectWindowProbe")
        binary = select("EditorVerifiedImageWindowProbe")
        if binary is not None and core.is_file():
            self.run("UI:VerifiedImage", [sys.executable, "tools/VerifyLocalImage.py", str(core), "--ui", str(binary)], timeout=60, probe="EditorVerifiedImageWindowProbe")
        binary = select("EditorBoneRotationWindowProbe")
        if binary is not None and core.is_file():
            self.run("UI:BoneRotation", [sys.executable, "tools/VerifyBoneRotation.py", str(core), "--ui", str(binary)], timeout=60, probe="EditorBoneRotationWindowProbe")
        binary = select("EditorBoneMoveWindowProbe")
        if binary is not None and core.is_file():
            self.run("UI:BoneMove", [sys.executable, "tools/VerifyBoneMove.py", str(core), "--ui", str(binary)], timeout=60, probe="EditorBoneMoveWindowProbe")
        binary = select("EditorWorldReparentWindowProbe")
        if binary is not None and core.is_file():
            self.run("UI:WorldReparent", [sys.executable, "tools/VerifyWorldReparent.py", str(core), "--ui", str(binary)], timeout=60, probe="EditorWorldReparentWindowProbe")
        binary = select("EditorBoneGuidWindowProbe")
        if binary is not None and core.is_file():
            self.run("UI:BoneGuids", [sys.executable, "tools/VerifyBoneGuids.py", str(core), "--ui", str(binary)], timeout=60, probe="EditorBoneGuidWindowProbe")
        binary = select("EditorTargetIkWindowProbe")
        if binary is not None and core.is_file():
            self.run("UI:TargetIk", [sys.executable, "tools/VerifyTargetIk.py", str(core), "--ui", str(binary)], timeout=60, probe="EditorTargetIkWindowProbe")
        binary = select("EditorAnimatedIkWindowProbe")
        if binary is not None and core.is_file():
            self.run("UI:AnimatedIk", [sys.executable, "tools/VerifyAnimatedIk.py", str(core), "--ui", str(binary)], timeout=60, probe="EditorAnimatedIkWindowProbe")
        binary = select("EditorMultiIkWindowProbe")
        if binary is not None and core.is_file():
            self.run("UI:MultiIk", [sys.executable, "tools/VerifyMultiIk.py", str(core), "--ui", str(binary)], timeout=60, probe="EditorMultiIkWindowProbe")
        binary = select("EditorAtlasFrameWindowProbe")
        if binary is not None and core.is_file():
            self.run("UI:AtlasFrame", [sys.executable, "tools/VerifyAtlasFrame.py", str(core), "--ui", str(binary)], timeout=60, probe="EditorAtlasFrameWindowProbe")
        binary = select("EditorLargeAtlasWindowProbe")
        if binary is not None and core.is_file():
            self.run("UI:LargeAtlas", [sys.executable, "tools/VerifyLargeAtlas.py", str(core), "--ui", str(binary)], timeout=60, probe="EditorLargeAtlasWindowProbe")
            self.run("UI:EncodedLargeAtlas", [sys.executable, "tools/VerifyLargeAtlas.py", str(core), "--ui", str(binary), "--encoded-large"], timeout=60, probe="EditorLargeAtlasWindowProbe")
        binary = select("EditorClipboardWindowProbe")
        if binary is not None and core.is_file():
            self.run("UI:Clipboard", [sys.executable, "tools/VerifyClipboard.py", str(core), "--ui", str(binary)], timeout=60, probe="EditorClipboardWindowProbe")
        binary = select("EditorMultiRetimeWindowProbe")
        if binary is not None and core.is_file():
            self.run("UI:MultiRetime", [sys.executable, "tools/VerifyMultiRetime.py", str(core), "--ui", str(binary)], timeout=60, probe="EditorMultiRetimeWindowProbe")
        binary = select("EditorTrackRetimeWindowProbe")
        if binary is not None and core.is_file():
            self.run("UI:TrackRetime", [sys.executable, "tools/VerifyTrackRetime.py", str(core), "--ui", str(binary)], timeout=60, probe="EditorTrackRetimeWindowProbe")
        binary = select("EditorCurveHandleWindowProbe")
        if binary is not None and core.is_file():
            self.run("UI:CurveHandle", [sys.executable, "tools/VerifyCurveHandle.py", str(core), "--ui", str(binary)], timeout=60, probe="EditorCurveHandleWindowProbe")
        binary = select("EditorCubicGraphWindowProbe")
        if binary is not None and core.is_file():
            self.run("UI:CubicGraph", [sys.executable, "tools/VerifyCubicCurve.py", str(core), "--ui", str(binary)], timeout=60, probe="EditorCubicGraphWindowProbe")
        binary = select("EditorSampledGraphWindowProbe")
        if binary is not None and core.is_file():
            self.run("UI:SampledGraph", [sys.executable, "tools/VerifySampledCurve.py", str(core), "--ui", str(binary)], timeout=60, probe="EditorSampledGraphWindowProbe")
        binary = select("EditorEventWorkspaceProbe")
        if binary is not None and core.is_file():
            self.run("UI:EventTimeline", [sys.executable, "tools/VerifyEventTimeline.py", str(core), "--ui", str(binary)], timeout=60, probe="EditorEventWorkspaceProbe")
        binary = select("EditorAnimatedOrderWindowProbe")
        if binary is not None and core.is_file():
            self.run("UI:AnimatedDrawOrder", [sys.executable, "tools/VerifyAnimatedOrder.py", str(core), "--ui", str(binary)], timeout=60, probe="EditorAnimatedOrderWindowProbe")
        binary = select("EditorSlotGroupWindowProbe")
        if binary is not None and core.is_file():
            self.run("UI:SlotGroup", [sys.executable, "tools/VerifySlotGroup.py", str(core), "--ui", str(binary)], timeout=60, probe="EditorSlotGroupWindowProbe")
        binary = select("EditorSourceSlotWindowProbe")
        if binary is not None and core.is_file():
            self.run("UI:SourceSlotGroup", [sys.executable, "tools/VerifySourceSlotGroup.py", str(core), "--ui", str(binary)], timeout=60, probe="EditorSourceSlotWindowProbe")
        binary = select("EditorMeshAuthorWindowProbe")
        if binary is not None and core.is_file():
            self.run("UI:MeshAuthor", [sys.executable, "tools/VerifyMeshAuthor.py", str(core), "--ui", str(binary)], timeout=60, probe="EditorMeshAuthorWindowProbe")
        binary = select("EditorSourceMeshWindowProbe")
        if binary is not None and core.is_file():
            self.run("UI:SourceMesh", [sys.executable, "tools/VerifySourceMesh.py", str(core), "--ui", str(binary)], timeout=60, probe="EditorSourceMeshWindowProbe")
        binary = select("EditorMeshVertexDragWindowProbe")
        if core.is_file():
            self.run("UI:MeshVertexDrag", [sys.executable, "tools/VerifyMeshVertexDrag.py", str(core), "--ui", str(binary)], timeout=60, probe="EditorMeshVertexDragWindowProbe")
        binary = select("EditorMeshWeightPaintWindowProbe")
        if binary is not None and core.is_file():
            self.run("UI:MeshWeightPaint", [sys.executable, "tools/VerifyMeshWeightPaint.py", str(core), "--ui", str(binary)], timeout=60, probe="EditorMeshWeightPaintWindowProbe")
        binary = select("EditorMeshMetadataWindowProbe")
        if binary is not None and core.is_file():
            self.run("UI:MeshMetadata", [sys.executable, "tools/VerifyMeshMetadata.py", str(core), "--ui", str(binary)], timeout=60, probe="EditorMeshMetadataWindowProbe")
        binary = select("EditorDeformWindowProbe")
        if binary is not None and core.is_file():
            self.run("UI:Deform", [sys.executable, "tools/VerifyDeform.py", str(core), "--ui", str(binary)], timeout=60, probe="EditorDeformWindowProbe")
        binary = select("EditorSampledDeformWindowProbe")
        if binary is not None and core.is_file():
            self.run("UI:SampledDeform", [sys.executable, "tools/VerifySampledDeform.py", str(core), "--ui", str(binary)], timeout=60, probe="EditorSampledDeformWindowProbe")
        binary = select("EditorAssetCatalogWindowProbe")
        if binary is not None and core.is_file():
            self.run("UI:AssetCatalog", [sys.executable, "tools/VerifyAssetCatalog.py", str(core), "--ui", str(binary)], timeout=60, probe="EditorAssetCatalogWindowProbe")
        binary = select("EditorMultiSkinWindowProbe")
        if binary is not None and core.is_file():
            self.run("UI:MultiSkin", [sys.executable, "tools/VerifyMultiSkin.py", str(core), "--ui", str(binary)], timeout=60, probe="EditorMultiSkinWindowProbe")
        binary = select("EditorSkinAuthorWindowProbe")
        if binary is not None and core.is_file():
            self.run("UI:SkinAuthor", [sys.executable, "tools/VerifySkinAuthor.py", str(core), "--ui", str(binary)], timeout=60, probe="EditorSkinAuthorWindowProbe")
        binary = select("EditorTintWindowProbe")
        if binary is not None and core.is_file():
            self.run("UI:Tint", [sys.executable, "tools/VerifyTint.py", str(core), "--ui", str(binary)], timeout=60, probe="EditorTintWindowProbe")
        binary = select("EditorSampledTintWindowProbe")
        if binary is not None and core.is_file():
            self.run("UI:SampledTint", [sys.executable, "tools/VerifySampledTint.py", str(core), "--ui", str(binary)], timeout=60, probe="EditorSampledTintWindowProbe")
        binary = select("EditorAffineScaleWindowProbe")
        if binary is not None and core.is_file():
            self.run("UI:AffineScale", [sys.executable, "tools/VerifyAffineScale.py", str(core), "--ui", str(binary)], timeout=60, probe="EditorAffineScaleWindowProbe")
        binary = select("EditorSceneTextureWindowProbe")
        if binary is not None and core.is_file():
            self.run("UI:SceneTextures", [sys.executable, "tools/VerifySceneTextures.py", str(core), "--ui", str(binary)], timeout=60, probe="EditorSceneTextureWindowProbe")
        binary = select("EditorAffineShearWindowProbe")
        if binary is not None and core.is_file():
            self.run("UI:AffineShear", [sys.executable, "tools/VerifyAffineShear.py", str(core), "--ui", str(binary)], timeout=60, probe="EditorAffineShearWindowProbe")
        binary = select("EditorClippingWindowProbe")
        if binary is not None and core.is_file():
            self.run("UI:Clipping", [sys.executable, "tools/VerifyClipping.py", str(core), "--ui", str(binary)], timeout=60, probe="EditorClippingWindowProbe")
        for stem, extra in (("EditorTextureWindowProbe", []), ("EditorMeshTextureWindowProbe", ["--mesh"])):
            binary = select(stem)
            if binary is not None:
                self.run("UI:PNG:" + stem, [sys.executable, "tools/VerifyTexturePreview.py", str(binary), *extra], probe=stem)
        if selected != available:
            self.results.append({"name": "UI:dispatch-coverage", "passed": False,
                                 "missing": sorted(available-selected), "unexpected": sorted(selected-available)})
        else:
            self.results.append({"name": "UI:dispatch-coverage", "passed": True,
                                 "scheduledProbeEntries": len(selected)})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wang", type=Path, required=True, help="exact canonical Wang compiler")
    parser.add_argument("--gui-tool", type=Path, required=True, help="exact pinned reusable GUI Dev wrapper")
    parser.add_argument("--timeout", type=int, default=180, help="per-command seconds (30..900)")
    parser.add_argument("--report", type=Path, help="create a new report JSON, never overwrite")
    args = parser.parse_args()
    if os.environ.get("CWANG", "0") != "0":
        parser.error("normal comprehensive verification requires CWANG=0; external bridge is a separate explicit experiment")
    os.environ["CWANG"] = "0"
    if not 30 <= args.timeout <= 900:
        parser.error("--timeout must be 30..900 seconds")
    wang = args.wang.resolve(strict=True)
    gui_tool = args.gui_tool.resolve(strict=True)
    tool_pin = json.loads((ROOT / "profiles/GuiDevTool.json").read_text())
    if hashlib.sha256(gui_tool.read_bytes()).hexdigest() != tool_pin["sha256"]:
        parser.error("GUI tool differs from project pin")
    if args.report is not None and args.report.exists():
        parser.error("--report already exists")
    source_sha = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    if subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True).strip():
        parser.error("final verification requires a clean committed source checkout")
    lock_hashes = {name: hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in ("wang.lock", "profiles/Dev/wang.lock")}
    (ROOT / "build").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="openspine-final-", dir=ROOT / "build") as scratch:
        compiler_sha = hashlib.sha256(wang.read_bytes()).hexdigest()
        frozen = Path(scratch) / ("wang-frozen.exe" if os.name == "nt" else "wang-frozen")
        shutil.copy2(wang, frozen)
        if hashlib.sha256(frozen.read_bytes()).hexdigest() != compiler_sha or hashlib.sha256(wang.read_bytes()).hexdigest() != compiler_sha:
            raise RuntimeError("Compiler changed during freeze; refuse mixed candidates")
        verifier = Verifier(frozen, gui_tool, args.timeout, Path(scratch).relative_to(ROOT))
        for entry in ("src/Main.wang", "src/EditorMain.wang"):
            if (ROOT / entry).is_file():
                verifier.run("strict:" + entry, [str(frozen), "check", entry])
        verifier.run("tests:all-VM", [str(frozen), "test", "tests", "--strict", "-j", "1"])
        verifier.run("tests:all-native", [str(frozen), "test", "tests", "--strict", "--native", "-j", "1"], timeout=max(300, args.timeout))
        verifier.verify_cli()
        verifier.verify_profiles()
        verifier.verify_ui()
        if subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip() != source_sha or subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True).strip():
            verifier.results.append({"name":"frozen-source", "passed":False, "reason":"source changed during verification"})
        report = {"sourceCommit": source_sha, "lockSha256": lock_hashes, "compilerSha256": compiler_sha, "guiToolCommit": tool_pin["commit"], "guiToolSha256": tool_pin["sha256"], "passed": sum(r["passed"] for r in verifier.results),
                  "total": len(verifier.results), "results": verifier.results}
        serialized = json.dumps(report, ensure_ascii=False, indent=2)
        if args.report is not None:
            with args.report.open("x", encoding="utf-8") as file:
                file.write(serialized + "\n")
        print(serialized)
        if report["passed"] != report["total"]:
            raise SystemExit(1)


if __name__ == "__main__":
    main()
