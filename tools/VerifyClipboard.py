"""Portable compatible selected-key clipboard, exact native/CLI/Agent batch and new-only publication."""
from pathlib import Path
import argparse, json, tempfile
from VerifyDrawOrder import ROOT,run,source_text
from VerifyGlassFrames import pixels
from VerifyBatch import batch_request
def order(core,path,time):
    return [line.split("\t")[1] for line in run(core,"inspect-draw-at",path,"Target",time).splitlines()]
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("core",type=Path);p.add_argument("--ui",type=Path);a=p.parse_args();core=a.core.resolve()
    with tempfile.TemporaryDirectory(prefix="clipboard-",dir=ROOT/"build") as temp:
        d=Path(temp).relative_to(ROOT);source=d/"Source.spx";source.write_bytes(source_text().encode("utf-8"))
        run(core,"add-clip",source,source,"Source",1);run(core,"add-clip",source,source,"Target",1)
        run(core,"set-key",source,source,"Source","Root",.25,0,0,0);run(core,"set-key",source,source,"Source","Root",.5,0,0,0)
        run(core,"set-curve",source,source,"Source","Root",.25,"x",.25,0,.75,0)
        run(core,"set-draw-key",source,source,"Source",.25,"Mesh","Region");run(core,"set-draw-key",source,source,"Source",.5,"Region","Mesh")
        run(core,"set-event-definition",source,source,"Hit",17,0,"");run(core,"set-event-key",source,source,"First","Source",.25,"Hit",0,0,0,"")
        run(core,"enable-bone-guids",source,source)
        initial=source.read_bytes();keys=[r.split("\t")[0] for r in run(core,"inspect-track-keys",source).splitlines()];assert len(keys)==5
        packet=d/"Clipboard.json";run(core,"copy-track-keys",source,packet,*keys);raw=packet.read_bytes();data=json.loads(raw)
        assert data["schema"]=="openspine-key-clipboard/v1" and data["sourceClip"]=="Source" and data["anchorHex"]=="3fd0000000000000" and len(data["keys"])==5 and len(data["curves"])==1
        assert len(raw)<32768 and b"Art/" not in raw and b"SPX\\t" not in raw
        run(core,"copy-track-keys",source,packet,*keys,success=False);assert packet.read_bytes()==raw
        replay=d/"Replay.json";run(core,"copy-track-keys",source,replay,*reversed(keys));assert replay.read_bytes()==raw
        pasted=d/"Pasted.spx";run(core,"paste-track-keys",source,pasted,"Target","hex:3fd0000000000000",packet);exact=pasted.read_bytes()
        assert order(core,source,.375)==["Region","Mesh"] and order(core,pasted,.375)==["Mesh","Region"] and order(core,pasted,.5)==["Region","Mesh"]
        assert "Clipboard" in run(core,"events-between",pasted,"Target",0,.25,0)
        run(core,"paste-track-keys",source,pasted,"Target",.25,packet,success=False);assert pasted.read_bytes()==exact
        refused=d/"Refused.spx";run(core,"paste-track-keys",pasted,refused,"Target",.25,packet,success=False);assert not refused.exists()
        run(core,"paste-track-keys",source,source,"Target",.25,packet,success=False);assert source.read_bytes()==initial
        request=d/"Batch.json";request.write_bytes(batch_request(initial,[{"op":"paste-track-keys","clip":"Target","anchorHex":"3fd0000000000000","packet":raw.decode()}]))
        plan=json.loads(run(core,"plan-batch",source,request));assert plan["ok"]
        result=d/"Batch.spx";run(core,"apply-batch",source,request,result,plan["planSha256"]);assert result.read_bytes()==exact
        wire=d/"Rig.spxr";run(core,"export-runtime",pasted,wire);assert wire.read_bytes().startswith(b"SPXRBIN1")
        if a.ui:
            saved=d/"Saved.spx";frames=[d/n for n in ("Before.bmp","After.bmp","Undo.bmp")]
            print(run(a.ui.resolve(),source,saved,*frames).strip());assert saved.read_bytes()==exact
            before,after,undo=map(pixels,frames);lower=bytes.fromhex("704659");upper=bytes.fromhex("654630")
            changed=[(x,y) for y in range(140,550) for x in range(10,780) if before(x,y)==lower and after(x,y)==upper]
            assert len(changed)>1000 and all(undo(x,y)==lower for x,y in changed),len(changed)
            print("native compatible clipboard five mixed keys; overlap changed",len(changed),"exact Undo; saved CLI=batch bytes; packet",len(raw),"bytes")
        assert source.read_bytes()==initial and packet.read_bytes()==raw and result.read_bytes()==exact
if __name__=="__main__":main()
