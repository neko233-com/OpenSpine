"""Simultaneous exact mixed track selection translation; actual native Dopesheet and agent batch."""
from pathlib import Path
import argparse, json, tempfile
from VerifyDrawOrder import ROOT,run,source_text
from VerifyGlassFrames import pixels
from VerifyBatch import batch_request

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("core",type=Path);p.add_argument("--ui",type=Path);a=p.parse_args();core=a.core.resolve()
    with tempfile.TemporaryDirectory(prefix="multi-retime-",dir=ROOT/"build") as temp:
        d=Path(temp).relative_to(ROOT);source=d/"Source.spx";source.write_bytes(source_text().encode("utf-8"))
        run(core,"add-clip",source,source,"Move",1)
        run(core,"set-key",source,source,"Move","Root",.25,0,0,0)
        run(core,"set-key",source,source,"Move","Root",.5,0,0,0)
        run(core,"set-curve",source,source,"Move","Root",.25,"x",.25,0,.75,0)
        run(core,"set-draw-key",source,source,"Move",.25,"Mesh","Region")
        run(core,"set-draw-key",source,source,"Move",.5,"Region","Mesh")
        run(core,"set-event-definition",source,source,"Hit",17,0,"")
        run(core,"set-event-key",source,source,"First","Move",.25,"Hit",0,0,0,"")
        run(core,"enable-bone-guids",source,source)
        initial=source.read_bytes();keys=[r.split("\t")[0] for r in run(core,"inspect-track-keys",source).splitlines()]
        assert len(keys)==5 and sum(k.startswith("boneTrack:") for k in keys)==2
        first=next(k for k in keys if k.startswith("drawKey:"))
        refused=d/"Refused.spx";run(core,"move-track-key",source,refused,first,.5,success=False);assert not refused.exists()
        moved=d/"Moved.spx";run(core,"translate-track-keys",source,moved,"hex:3fd0000000000000",*keys)
        exact=moved.read_bytes();assert exact!=initial
        reversed_path=d/"Reversed.spx";run(core,"translate-track-keys",source,reversed_path,.25,*reversed(keys));assert reversed_path.read_bytes()==exact
        request=d/"Batch.json";request.write_bytes(batch_request(initial,[{"op":"translate-track-keys","ids":keys,"deltaHex":"3fd0000000000000"}]))
        plan=json.loads(run(core,"plan-batch",source,request));assert plan["ok"]
        result=d/"Batch.spx";run(core,"apply-batch",source,request,result,plan["planSha256"]);assert result.read_bytes()==exact
        assert not run(core,"events-between",moved,"Move",0,.49,0).strip()
        assert "First" in run(core,"events-between",moved,"Move",0,.5,0)
        wire=d/"Rig.spxr";run(core,"export-runtime",moved,wire);assert wire.read_bytes().startswith(b"SPXRBIN1")
        if a.ui:
            out=d/"Saved.spx";frames=[d/n for n in ("Before.bmp","Selected.bmp","Preview.bmp","After.bmp","Undo.bmp")]
            print(run(a.ui.resolve(),source,out,*frames).strip());assert out.read_bytes()==exact
            before,selected,preview,after,undo=map(pixels,frames)
            lower=bytes.fromhex("704659");upper=bytes.fromhex("654630")
            switched=[(x,y) for y in range(140,550) for x in range(10,780) if before(x,y)==upper and after(x,y)==lower]
            assert len(switched)>1000 and all(undo(x,y)==upper for x,y in switched),len(switched)
            ghost=bytes.fromhex("bad763");amber=bytes.fromhex("63bdf2")
            ghost_pixels=sum(preview(x,y)==ghost and selected(x,y)!=ghost for y in range(550,780) for x in range(200,1260))
            selected_pixels=sum(selected(x,y)==amber and before(x,y)!=amber for y in range(550,780) for x in range(200,1260))
            assert ghost_pixels>80 and selected_pixels>100,(ghost_pixels,selected_pixels)
            print("actual 5-key native Multi selection",selected_pixels,"selected and",ghost_pixels,"ghost pixels; overlap",len(switched),"Undo exact; native Save=CLI=batch")
        assert source.read_bytes()==initial and result.read_bytes()==exact
if __name__=="__main__":main()
