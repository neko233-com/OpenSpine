"""Exact non-bone retiming across CLI, reviewed batch and actual native Dopesheet."""
from pathlib import Path
import argparse, json, tempfile
from VerifyDrawOrder import ROOT,run,source_text
from VerifyGlassFrames import pixels
from VerifyBatch import batch_request
def order(core,path,time):
    return [line.split("\t")[1] for line in run(core,"inspect-draw-at",path,"Move",time).splitlines()]
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("core",type=Path);p.add_argument("--ui",type=Path);a=p.parse_args();core=a.core.resolve()
    with tempfile.TemporaryDirectory(prefix="track-retime-",dir=ROOT/"build") as temp:
        d=Path(temp).relative_to(ROOT);source=d/"Source.spx";source.write_bytes(source_text().encode("utf-8"))
        run(core,"add-clip",source,source,"Move",1)
        run(core,"set-draw-key",source,source,"Move",.5,"Mesh","Region")
        run(core,"set-event-definition",source,source,"Hit",17,0,"")
        run(core,"set-event-key",source,source,"First","Move",.25,"Hit",0,0,0,"")
        initial=source.read_bytes()
        keys=[r.split("\t") for r in run(core,"inspect-track-keys",source).splitlines()]
        draw=next(k[0] for k in keys if k[0].startswith("drawKey:"));event=next(k[0] for k in keys if k[0].startswith("eventKey:"))
        moved=d/"Moved.spx";run(core,"move-track-key",source,moved,draw,.75);run(core,"move-track-key",moved,moved,event,.4)
        exact=moved.read_bytes();assert order(core,source,.6)==["Mesh","Region"] and order(core,moved,.6)==["Region","Mesh"] and order(core,moved,.75)==["Mesh","Region"]
        assert not run(core,"events-between",moved,"Move",0,.39,0).strip()
        assert "First" in run(core,"events-between",moved,"Move",0,.4,0)
        request=d/"Batch.json";request.write_bytes(batch_request(initial,[{"op":"move-track-key","id":draw,"to":.75},{"op":"move-track-key","id":event,"to":.4}]))
        plan=json.loads(run(core,"plan-batch",source,request));assert plan["ok"]
        result=d/"Batch.spx";run(core,"apply-batch",source,request,result,plan["planSha256"]);assert result.read_bytes()==exact
        run(core,"move-track-key",moved,moved,draw,.8,success=False);assert moved.read_bytes()==exact
        wire=d/"Rig.spxr";run(core,"export-runtime",moved,wire);assert wire.read_bytes().startswith(b"SPXRBIN1")
        if a.ui:
            output=d/"Saved.spx";frames=[d/n for n in ("Before.bmp","Preview.bmp","After.bmp","Undo.bmp")]
            print(run(a.ui.resolve(),source,output,*frames).strip());assert output.read_bytes()==exact
            before,preview,after,undo=map(pixels,frames)
            lower=bytes.fromhex("704659");upper=bytes.fromhex("654630")
            switched=[(x,y) for y in range(140,550) for x in range(10,780) if before(x,y)==upper and after(x,y)==lower]
            assert len(switched)>1000 and all(undo(x,y)==upper for x,y in switched),len(switched)
            ghost=bytes.fromhex("bad763");ghost_pixels=sum(preview(x,y)==ghost and before(x,y)!=ghost for y in range(550,780) for x in range(200,1260))
            assert ghost_pixels>30,ghost_pixels
            print("actual native draw overlap changed",len(switched),"exact Undo; ghost",ghost_pixels,"pixels, native Save=CLI=batch")
        assert source.read_bytes()==initial and result.read_bytes()==exact
if __name__=="__main__":main()
