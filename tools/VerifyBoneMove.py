"""Actual frozen setup bone drag, native frame readback and CLI/batch equivalence."""
from pathlib import Path
import argparse,json,tempfile
from VerifyDrawOrder import ROOT,run
from VerifyGlassFrames import pixels
from VerifyBatch import batch_request
from VerifyWorldReparent import rows
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("core",type=Path);p.add_argument("--ui",type=Path,required=True);a=p.parse_args();core=a.core.resolve()
    with tempfile.TemporaryDirectory(prefix="bone-move-",dir=ROOT/"build") as temp:
        d=Path(temp).relative_to(ROOT);source=d/"Source.spx"
        run(core,"new",source,"WorldMove","Root",10);run(core,"set-bone",source,source,"Root","Root","-",20,10,33,10)
        for name,parent,x,y,rot,length in [("Moving","Root",20,10,27,30),("Leaf","Moving",30,0,5,10),("Other","Root",-30,40,-42,25)]:
            run(core,"add-bone",source,source,name,parent,x,y,rot,length)
        run(core,"add-clip",source,source,"Move",1);run(core,"set-key",source,source,"Move","Leaf",0,30,0,0);run(core,"set-key",source,source,"Move","Leaf",1,35,5,45)
        run(core,"set-region",source,source,"Body","Body","Moving","Art/A.png",0,10,11,40,30)
        run(core,"new-mesh-triangle",source,source,"Mesh","Mesh","Art/B.png","Moving",0,0,50,0,25,45)
        run(core,"set-vertex-weights",source,source,"Mesh",0,"Moving",600000,"Other",400000)
        run(core,"enable-bone-guids",source,source);initial=source.read_bytes()
        saved=d/"Saved.spx";frames=[d/n for n in ("Before.bmp","Preview.bmp","Commit.bmp","Undo.bmp")]
        result=run(a.ui.resolve(),source,saved,*frames);print(result.strip())
        marker=next(line for line in result.splitlines() if line.startswith("world-move-hex "));_,guid,parent,hx,hy=marker.split()
        output=d/"Moved.spx";run(core,"move-bone-world",source,output,guid,parent,"hex:"+hx,"hex:"+hy);exact=output.read_bytes();assert saved.read_bytes()==exact
        request=d/"Batch.json";request.write_bytes(batch_request(initial,[{"op":"move-bone-world","guid":guid,"parentGuid":parent,"xHex":hx,"yHex":hy}]))
        plan=json.loads(run(core,"plan-batch",source,request));assert plan["ok"]
        batch=d/"Batch.spx";run(core,"apply-batch",source,request,batch,plan["planSha256"]);assert batch.read_bytes()==exact
        run(core,"move-bone-world",source,output,guid,"-","hex:"+hx,"hex:"+hy,success=False);assert output.read_bytes()==exact
        wire=d/"Rig.spxr";run(core,"export-runtime",output,wire)
        before,preview,commit,undo=map(pixels,frames)
        region=(range(10,905),range(115,690));coords=[(x,y) for x in region[0] for y in region[1]]
        changed=sum(before(x,y)!=preview(x,y) for x,y in coords);assert changed>1000,changed
        assert all(preview(x,y)==commit(x,y) and before(x,y)==undo(x,y) for x,y in coords)
        colors={bytes.fromhex("654630"),bytes.fromhex("704659")}
        masks=[{(x,y,pixel(x,y)) for x,y in coords if pixel(x,y) in colors} for pixel in (before,preview,commit,undo)]
        assert len(masks[0])>2000 and len(masks[0]^masks[1])>1000 and masks[1]==masks[2] and masks[0]==masks[3]
        assert source.read_bytes()==initial
        print("native geometry changed",len(masks[0]^masks[1]),"mask pixels;",changed,"viewport pixels; preview=commit and Undo exact; CLI=batch=Save")
if __name__=="__main__":main()
