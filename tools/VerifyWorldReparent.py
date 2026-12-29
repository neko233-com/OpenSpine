"""Explicit rigid GUID world reparent; actual weighted geometry and native save/Undo."""
from pathlib import Path
import argparse, json, tempfile
from VerifyDrawOrder import ROOT,run
from VerifyGlassFrames import pixels
from VerifyBatch import batch_request
def rows(core,verb,path,*args):
    return {r.split("\t")[0]:tuple(map(float,r.split("\t")[1:])) for r in run(core,verb,path,*args).splitlines()[1:]}
def same(a,b):
    assert a.keys()==b.keys()
    return max(abs(x-y) for k in a for x,y in zip(a[k],b[k]))
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("core",type=Path);p.add_argument("--ui",type=Path);a=p.parse_args();core=a.core.resolve()
    with tempfile.TemporaryDirectory(prefix="world-reparent-",dir=ROOT/"build") as temp:
        d=Path(temp).relative_to(ROOT);source=d/"Source.spx"
        run(core,"new",source,"WorldReparent","Root",10);run(core,"set-bone",source,source,"Root","Root","-",20,10,33,10)
        for name,parent,x,y,rot,length in [("Moving","Root",20,10,27,30),("Leaf","Moving",30,0,5,10),("Other","Root",-30,40,-42,25),("OtherLeaf","Other",25,0,9,5)]:
            run(core,"add-bone",source,source,name,parent,x,y,rot,length)
        run(core,"add-clip",source,source,"Move",1);run(core,"set-key",source,source,"Move","Leaf",0,30,0,0);run(core,"set-key",source,source,"Move","Leaf",1,35,5,45)
        run(core,"set-region",source,source,"Body","Body","Moving","Art/A.png",0,10,11,40,30)
        run(core,"new-mesh-triangle",source,source,"Mesh","Mesh","Art/B.png","Moving",0,0,50,0,25,45)
        run(core,"set-vertex-weights",source,source,"Mesh",0,"Moving",600000,"Other",400000)
        run(core,"enable-bone-guids",source,source);initial=source.read_bytes()
        identities={r.split("\t")[2]:r.split("\t")[0] for r in run(core,"inspect-bone-guids",source).splitlines()}
        guid,old,parent=identities["Moving"],identities["Root"],identities["Other"]
        output=d/"Reparented.spx";run(core,"reparent-bone-world",source,output,guid,old,parent);exact=output.read_bytes()
        assert run(core,"resolve-bone-guid",output,guid).strip().split("\t")==[guid,"2","Moving",parent]
        worst=0
        for t in (0,.125,.37,1):
            for verb,args in [("evaluate",("Move",t)),("evaluate-region",("Body","Move",t)),("evaluate-mesh",("Mesh","Move",t))]:
                worst=max(worst,same(rows(core,verb,source,*args),rows(core,verb,output,*args)))
        assert worst<1e-6,worst
        run(core,"reparent-bone-world",source,output,guid,parent,old,success=False);assert output.read_bytes()==exact
        run(core,"reparent-bone-world",source,output,guid,old,identities["Leaf"],success=False);assert output.read_bytes()==exact
        request=d/"Batch.json";request.write_bytes(batch_request(initial,[{"op":"reparent-bone-world","guid":guid,"oldParentGuid":old,"newParentGuid":parent}]))
        plan=json.loads(run(core,"plan-batch",source,request));assert plan["ok"]
        batch=d/"Batch.spx";run(core,"apply-batch",source,request,batch,plan["planSha256"]);assert batch.read_bytes()==exact
        wire=d/"Rig.spxr";manifest=d/"Resources.json";run(core,"export-runtime",output,wire);run(core,"export-resources",output,manifest)
        assert next(b for b in json.loads(manifest.read_bytes())["bones"] if b["guid"]==guid)["parentGuid"]==parent
        if a.ui:
            saved=d/"Saved.spx";frames=[d/n for n in ("Before.bmp","After.bmp","Undo.bmp")];print(run(a.ui.resolve(),source,saved,*frames).strip());assert saved.read_bytes()==exact
            before,after,undo=map(pixels,frames);colors={bytes.fromhex("654630"),bytes.fromhex("704659")}
            masks=[{(x,y,pixel(x,y)) for x in range(10,905) for y in range(115,690) if pixel(x,y) in colors} for pixel in (before,after,undo)]
            # Parent connectors overlay the filled geometry; raster edge quantization
            # can also differ after inverse/forward float composition. Verify exact
            # Undo, strong real geometry-mask overlap and independent world samples.
            residual=len(masks[0]^masks[1])
            assert len(masks[0])>2000 and masks[0]==masks[2] and residual*100<len(masks[0]),(len(masks[0]),residual,len(masks[0]^masks[2]))
            connectors=sum(before(x,y)!=after(x,y) for x in range(10,905) for y in range(115,690))
            assert connectors>0 and all(before(x,y)==undo(x,y) for x in range(10,905) for y in range(115,690)),connectors
            print("native region/weighted mesh baseline mask",len(masks[0]),"symmetric difference",residual,"pixels; hierarchy viewport changed",connectors,"pixels; viewport Undo exact")
        assert source.read_bytes()==initial and output.read_bytes()==exact
        print("exact native CLI/batch/runtime parent GUID; maximum sampled pose/geometry delta",worst)
if __name__=="__main__":main()
