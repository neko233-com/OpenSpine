"""Actual isolated app-mode Dev stable target-binding controls and one Undo."""
from pathlib import Path
import argparse
import json
import tempfile
from VerifyEditorDev import Dev,install_copy,digest
from VerifyEditorSupervisor import flags,json_command,sha,ROOT

def run(binary:Path):
    with tempfile.TemporaryDirectory(dir=ROOT/"build",prefix="target-dev-") as temp:
        d=Path(temp)
        installed=install_copy(binary.resolve(),d/"Installed","OpenSpineIKDev");session=None
        try:
            session=Dev(installed,d/"Session","ik-target-fixture",offscreen=True);initial=session.inspect()["state"]["modelSha256"]
            session.act(session.inspect(),"bone:2");session.act(session.inspect(),"ikAdd");static=session.inspect()["state"];assert static["ikId"]=="Ik1" and static["ikTargetBone"]==-1 and static["ikTargetCandidate"]>=0
            f=session.inspect();controls=[c["id"] for c in f["controls"] if c["id"].startswith("ikTarget")];print("registered target binding controls",controls)
            bound=session.act(f,"ikTargetBind");assert bound["ikTargetBone"]==static["ikTargetCandidate"] and bound["modelSha256"]!=static["modelSha256"]
            f=session.inspect();assert all(c["id"] not in ("ikX+","ikY+") for c in f["controls"]);assert session.request("capture",**session.ref(f),verified=True)["ok"]
            assert session.act(session.inspect(),"undo")["modelSha256"]==static["modelSha256"]
            assert session.act(session.inspect(),"redo")["modelSha256"]==bound["modelSha256"]
            assert session.act(session.inspect(),"ikTargetUnbind")["ikTargetBone"]==-1
            assert session.act(session.inspect(),"undo")["modelSha256"]==bound["modelSha256"]
            assert digest(session.root/"data/Document.spx")==initial
            session.close()
            print("Installed actual offscreen Dev target bind/unbind, verified capture, Undo/Redo and disk unchanged PASS",digest(binary))
        finally:
            if session:session.stop()
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("binary",type=Path,nargs="?");p.add_argument("--wang",type=Path);p.add_argument("--gui-tool",type=Path);a=p.parse_args()
    if a.binary:
        run(a.binary);return
    if not a.wang or not a.gui_tool:p.error("provide packaged Dev binary or compiler+GUI tool")
    compiler=a.wang.resolve();tool=a.gui_tool.resolve();assert sha(tool)==json.loads((ROOT/"profiles/GuiDevTool.json").read_text())["sha256"]
    with tempfile.TemporaryDirectory(dir=ROOT/"build",prefix="target-dev-build-") as temp:
        package=json_command(tool,"build",*flags(compiler,Path(temp)/"Dev","dev"),timeout=180);assert package["inspector"] and package["mode"]=="app"
        run(Path(package["artifact"]))
if __name__=="__main__":main()
