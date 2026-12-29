"""Native versioned agent transaction: dry-run, review hash, no-replace and rollback."""
from __future__ import annotations
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import os
import subprocess
import tempfile
ROOT=Path(__file__).resolve().parent.parent
GUID="22222222222222222222222222222222"
def sha(data):return hashlib.sha256(data).hexdigest()
def run(core,*args,ok=True,report=False):
    result=subprocess.run([str(core),*map(str,args)],cwd=ROOT,capture_output=True,text=True,timeout=20)
    assert (result.returncode==0)==ok,(args,result.stdout,result.stderr)
    return json.loads(result.stdout) if report else result.stdout
def batch_request(source,ops):
    return json.dumps({"schema":"openspine-agent-batch/v1","expectedSourceSha256":sha(source),"operations":ops},separators=(",",":")).encode()
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("core",type=Path);a=p.parse_args();core=a.core.resolve(strict=True)
    (ROOT/"build").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="agent-batch-",dir=ROOT/"build") as temp:
        d=Path(temp);base=d/"Base.spx";catalog=d/"Catalog.spx";registry=d/"Registry.spx";source=d/"Source.spx"
        run(core,"create",base);run(core,"enable-asset-catalog",base,catalog)
        run(core,"register-asset",catalog,registry,GUID,"Art/Old.png",1)
        run(core,"set-region",registry,source,"Region","Region","Wing","Art/Old.png",0,0,0,20,20)
        native=source.read_bytes();art=d/"Art";art.mkdir();asset=art/"Old.png";asset.write_bytes(b"synthetic asset marker")
        revision=int(next(line.split("\t")[1] for line in native.decode().splitlines() if line.startswith("asset-catalog\t")))
        ops=[{"op":"rename-bone","bone":"Wing","name":"RigWing"},{"op":"set-key","clip":"Flap","bone":"RigWing","timeHex":"3fe0000000000000","x":35,"y":7,"rotation":90},
             {"op":"set-step","clip":"Flap","bone":"RigWing","time":.5,"mask":2},{"op":"rename-asset-reference","guid":GUID,"revision":revision,"oldPath":"Art/Old.png","newPath":"Art/New.png"}]
        request=d/"Request.json";raw=batch_request(native,ops);request.write_bytes(raw)
        before=set(d.iterdir());plan=run(core,"plan-batch",source,request,report=True)
        assert plan["ok"] and plan["operationCount"]==4 and before==set(d.iterdir())
        assert plan["sourceSha256"]==sha(native) and plan["batchSha256"]==sha(raw)
        exact=sha(("openspine-agent-batch/v1\n"+plan["sourceSha256"]+"\n"+plan["batchSha256"]+"\n"+plan["resultSha256"]).encode())
        assert plan["planSha256"]==exact
        output=d/"Applied.spx";applied=run(core,"apply-batch",source,request,output,exact,report=True);assert applied==plan
        result=output.read_bytes();assert sha(result)==plan["resultSha256"];assert b"\nasset\t"+GUID.encode()+b"\tArt/New.png\n" in result;assert b"bone\tRigWing\t0" in result;assert b"Art/New.png" in result
        run(core,"validate",output)
        run(core,"apply-batch",source,request,output,exact,ok=False,report=True);assert output.read_bytes()==result
        refused=d/"Refused.spx";request.write_bytes(raw+b" ");denied=run(core,"apply-batch",source,request,refused,exact,ok=False,report=True);assert denied["error"]=="plan SHA-256 mismatch" and not refused.exists()
        invalid=batch_request(native,ops[:1]+[{"op":"rename-bone","bone":"Wing","name":"Wrong"}]);request.write_bytes(invalid)
        denied=run(core,"plan-batch",source,request,ok=False,report=True);assert denied["failedIndex"]==1
        run(core,"apply-batch",source,request,refused,exact,ok=False,report=True);assert not refused.exists()
        request.write_bytes(raw);run(core,"plan-batch",output,request,ok=False,report=True)
        other=d/"OtherDir";other.mkdir();run(core,"apply-batch",source,request,other/"Wrong.spx",exact,ok=False,report=True);assert not list(other.iterdir())
        if os.name!="nt":
            link=d/"Link.spx";link.symlink_to(output);run(core,"apply-batch",source,request,link,exact,ok=False,report=True);assert link.is_symlink() and output.read_bytes()==result
        race=d/"Race.spx"
        with ThreadPoolExecutor(max_workers=2) as pool:
            jobs=[pool.submit(subprocess.run,[str(core),"apply-batch",str(source),str(request),str(race),exact],capture_output=True,timeout=20) for _ in range(2)]
            assert sorted(j.result().returncode==0 for j in jobs)==[False,True]
        assert race.read_bytes()==result
        assert source.read_bytes()==native and request.read_bytes()==raw and asset.read_bytes()==b"synthetic asset marker" and not (art/"New.png").exists()
        print("native atomic batch dry-run/result SHA, typed sequence/GUID path metadata, stale/invalid rollback/race, exact source/files unchanged; plan",exact)
if __name__=="__main__":main()
