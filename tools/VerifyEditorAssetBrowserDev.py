"""Actual installed, isolated Dev agent asset GUID browser/guarded refactor."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import tempfile
from VerifyEditorDev import Dev,install_copy,digest
from StageAgentBatch import stage

GUID="22222222222222222222222222222222"
IDENTITY="asset:"+GUID

def run(binary:Path):
    with tempfile.TemporaryDirectory(prefix="openspine-asset-dev-") as tmp:
        root=Path(tmp);installed=install_copy(binary.resolve(),root/"Installed","OpenSpineAssetDev")
        a=b=None
        try:
            a=Dev(installed,root/"A","asset-fixture-a",offscreen=True,asset_fixture=True)
            b=Dev(installed,root/"B","asset-fixture-b",offscreen=True,asset_fixture=True)
            initial=a.inspect();other=b.inspect();state=initial["state"]
            assert state["assetCount"]==2 and state["modelSha256"]==other["state"]["modelSha256"]
            revision=state["assetRevision"];initial_hash=state["modelSha256"]
            a.act(initial,"treeTab:3")
            query=a.request("query",id=IDENTITY,role="treeitem")
            assert query["ok"] and query["total"]==1 and query["controls"][0]["label"]=="Art/Atlas.png"
            y=query["controls"][0]["y"]
            assert a.act(a.inspect(),IDENTITY)["selectedAssetGuid"]==GUID
            f=a.inspect();reply=a.request("action",**a.ref(f),id="treeSearch",action="set-text",value="Atlas");assert reply["ok"]
            filtered=a.request("query",id=IDENTITY,role="treeitem");assert filtered["ok"] and filtered["controls"][0]["y"]<y
            assert "selected" in filtered["controls"][0]["states"]
            f=a.inspect();assert a.request("action",**a.ref(f),id="treeSearch",action="set-text",value="Other")["ok"]
            hidden=a.request("query",id=IDENTITY,role="treeitem");assert hidden["ok"] and hidden["total"]==0
            assert a.inspect()["state"]["selectedAssetGuid"]==GUID
            a.act(a.inspect(),"treeReveal");f=a.inspect()
            assert any(c["id"]==IDENTITY for c in f["controls"])
            assert all(any(c["id"]=="assetRef:"+ref for c in f["controls"]) for ref in ["Region","Mesh"])
            assert a.act(f,"assetRefactor")["assetMode"]==4
            f=a.inspect();bad=a.request("action",**a.ref(f),id="assetDraft",action="set-text",value="../escape.png");assert not bad["ok"]
            f=a.inspect();typed=a.request("action",**a.ref(f),id="assetDraft",action="set-text",value="Moved/Atlas.png");assert typed["ok"]
            draft=json.loads(typed["data"]);assert draft["assetDraftSha256"]==hashlib.sha256(b"Moved/Atlas.png").hexdigest()
            moved=a.act(a.inspect(),"assetCommit");assert moved["assetRevision"]==revision+1 and moved["selectedAssetGuid"]==GUID and moved["modelSha256"]!=initial_hash
            assert a.request("query",id=IDENTITY,role="treeitem")["controls"][0]["label"]=="Moved/Atlas.png"
            other_now=b.inspect()["state"];assert other_now["modelSha256"]==initial_hash and other_now["selectedAssetGuid"]==""
            # Dev capability only refactors in-memory metadata until explicit Save.
            assert digest(a.root/"data/Document.spx")==initial_hash
            assert a.act(a.inspect(),"undo")["modelSha256"]==initial_hash
            assert a.request("query",id=IDENTITY,role="treeitem")["controls"][0]["label"]=="Art/Atlas.png"
            # Separate actual installed offscreen session: GUID transaction
            # updates both references and bone/key as one Undo; B unchanged.
            request=json.dumps({"schema":"openspine-agent-batch/v1","expectedSourceSha256":initial_hash,
                                "operations":[{"op":"rename-asset-reference","guid":GUID,"revision":revision,"oldPath":"Art/Atlas.png","newPath":"Batch/Atlas.png"},
                                              {"op":"rename-bone","bone":"Wing","name":"BatchWing"}]},separators=(",",":")).encode()
            stage(a.root,request)
            reviewed=a.act(a.inspect(),"devBatchReview");assert reviewed["batchReady"] and reviewed["batchPlan"]["operationCount"]==2
            result=a.act(a.inspect(),"devBatchApply");assert result["modelSha256"]==reviewed["batchResultSha256"] and result["assetRevision"]==revision+1
            assert a.request("query",id=IDENTITY,role="treeitem")["controls"][0]["label"]=="Batch/Atlas.png"
            f=a.inspect();assert all(any(c["id"]=="assetRef:"+ref for c in f["controls"]) for ref in ["Region","Mesh"])
            assert b.inspect()["state"]["modelSha256"]==initial_hash and digest(a.root/"data/Document.spx")==initial_hash
            assert a.act(a.inspect(),"undo")["modelSha256"]==initial_hash
            assert a.act(a.inspect(),"redo")["modelSha256"]==result["modelSha256"]
            assert a.act(a.inspect(),"undo")["modelSha256"]==initial_hash
            assert a.request("query",id=IDENTITY,role="treeitem")["controls"][0]["label"]=="Art/Atlas.png"
            f=a.inspect();capture=a.request("capture",**a.ref(f),verified=True)
            assert capture["ok"],capture
            data=json.loads(capture["data"]);shot=a.root/data["capture"];assert shot.is_file() and shot.stat().st_size>1000
            receipt=capture["captureReceipt"];assert receipt["schema"]=="wang-gui-capture/v1" and receipt["frame"]==f["frame"] and receipt["fingerprint"]==f["fingerprint"]
            assert receipt["name"]==shot.name and receipt["byteLength"]==shot.stat().st_size and shot.read_bytes()[:2]==b"BM"
            assert data["context"]["modelSha256"]==initial_hash
            a.close();b.close()
            print("Installed dual isolated offscreen Dev actual stable GUID query, filter/reflow, two refs, restricted typed metadata rename/Undo, batch GUID two-ref metadata commit/Undo/Redo, capture and unchanged second session PASS")
        finally:
            if a:a.stop()
            if b:b.stop()
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("binary",type=Path);run(p.parse_args().binary)
if __name__=="__main__":main()
