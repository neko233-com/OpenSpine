"""Actual installed app-mode Dev: stable GUID target survives typed rename/reorder/Undo."""
from pathlib import Path
import argparse
import json
import tempfile
from VerifyEditorDev import Dev,install_copy,digest
from VerifyEditorSupervisor import flags,json_command,sha,ROOT
from StageAgentBatch import stage

def run(binary:Path):
    with tempfile.TemporaryDirectory(dir=ROOT/"build",prefix="bone-guid-dev-") as temp:
        d=Path(temp);installed=install_copy(binary.resolve(),d/"Installed","OpenSpineBoneGuidDev");session=None
        try:
            session=Dev(installed,d/"Session","bone-guid-fixture",offscreen=True);initial=session.inspect()["state"]["modelSha256"]
            session.act(session.inspect(),"bone:0");session.act(session.inspect(),"boneAddChild")
            session.act(session.inspect(),"bone:1");enabled=session.act(session.inspect(),"enableBoneGuids");assert enabled["boneGuidsEnabled"] and len(enabled["selectedBoneGuid"])==32
            guid=enabled["selectedBoneGuid"];identity="boneGuid:"+guid;frame=session.inspect();assert all(c["id"]!="bone:1" for c in frame["controls"])
            matches=session.request("query",id=identity,role="treeitem");assert matches["total"]==1 and matches["controls"][0]["label"]=="Wing"
            session.act(frame,"boneRename");f=session.inspect();reply=session.request("action",**session.ref(f),id="assetDraft",action="set-text",value="RenamedWing");assert reply["ok"],reply
            renamed=session.act(session.inspect(),"assetCommit");assert renamed["selectedBoneGuid"]==guid and renamed["selectedBone"]=="RenamedWing"
            session.act(session.inspect(),"boneSiblingLater");moved=session.inspect()["state"];assert moved["selectedBoneGuid"]==guid and moved["selectedBoneIndex"]>enabled["selectedBoneIndex"]
            same=session.request("query",id=identity,role="treeitem");assert same["total"]==1 and same["controls"][0]["label"]=="RenamedWing" and "selected" in same["controls"][0]["states"]
            f=session.inspect();capture=session.request("capture",**session.ref(f),verified=True);assert capture["ok"] and capture["captureReceipt"]["fingerprint"]==f["fingerprint"];data=json.loads(capture["data"]);shot=session.root/data["capture"];assert shot.is_file() and shot.read_bytes()[:2]==b"BM" and shot.stat().st_size==capture["captureReceipt"]["byteLength"];image_sha=digest(shot)
            assert session.act(session.inspect(),"undo")["modelSha256"]==renamed["modelSha256"]
            assert session.act(session.inspect(),"undo")["modelSha256"]==enabled["modelSha256"]
            assert session.act(session.inspect(),"redo")["modelSha256"]==renamed["modelSha256"]
            assert session.act(session.inspect(),"redo")["modelSha256"]==moved["modelSha256"]
            raw=json.dumps({"schema":"openspine-agent-batch/v1","expectedSourceSha256":moved["modelSha256"],"operations":[{"op":"rename-bone-guid","guid":guid,"oldName":"RenamedWing","name":"AgentWing"}]},separators=(",",":")).encode()
            stage(session.root,raw);review=session.act(session.inspect(),"devBatchReview");assert review["batchReady"]
            applied=session.act(session.inspect(),"devBatchApply");assert applied["selectedBoneGuid"]==guid and applied["selectedBone"]=="AgentWing" and applied["modelSha256"]==review["batchResultSha256"]
            assert session.act(session.inspect(),"undo")["modelSha256"]==moved["modelSha256"]
            assert digest(session.root/"data/Document.spx")==initial
            session.close();print("Actual installed typed Dev stable GUID rename/reorder/batch/Undo/Redo, exact capture and disk unchanged PASS",digest(binary),image_sha)
        finally:
            if session:session.stop()

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("binary",type=Path,nargs="?");p.add_argument("--wang",type=Path);p.add_argument("--gui-tool",type=Path);a=p.parse_args()
    if a.binary:run(a.binary);return
    if not a.wang or not a.gui_tool:p.error("provide packaged Dev binary or compiler+GUI tool")
    compiler=a.wang.resolve();tool=a.gui_tool.resolve();assert sha(tool)==json.loads((ROOT/"profiles/GuiDevTool.json").read_text())["sha256"]
    with tempfile.TemporaryDirectory(dir=ROOT/"build",prefix="bone-guid-dev-build-") as temp:
        package=json_command(tool,"build",*flags(compiler,Path(temp)/"Dev","dev"),timeout=180);assert package["inspector"] and package["mode"]=="app";run(Path(package["artifact"]))
if __name__=="__main__":main()
