"""SPX/14 original mesh metadata provenance, validation and real overlay Undo."""
from __future__ import annotations
import argparse
from pathlib import Path
import tempfile
from VerifyDrawOrder import ROOT,run
from VerifyGlassFrames import pixels
from VerifySourceMesh import SOURCE

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("core",type=Path);p.add_argument("--ui",type=Path)
    args=p.parse_args();core=args.core.resolve()
    with tempfile.TemporaryDirectory(prefix="mesh-metadata-",dir=ROOT/"build") as temp:
        f=Path(temp).relative_to(ROOT);source,output,copy,changed,rejected=[f/n for n in ("Source.spx","Native.spx","Copy.spx","Changed.spx","Reject.spx")]
        text=SOURCE.replace('"path":"Art/Mesh.png"','"path":"Art/Mesh.png","hull":3,"edges":[0,2,2,4,4,0],"width":128,"height":64').replace('"path":"Art/Rigid.png"','"path":"Art/Rigid.png","edges":null,"width":0')
        source.write_text(text);run(core,"import-editor-project",source,output);exact=output.read_bytes();assert exact.startswith(b"SPX\t14\n")
        meta=[line.split("\t") for line in run(core,"inspect-mesh-metadata",output).splitlines()]
        assert meta[0][1:4]==["15","3","2"] and meta[0][6:]==["0","2","2","4","4","0"]
        assert meta[1][1:4]==["6","0","0"]
        run(core,"roundtrip",output,copy);assert copy.read_bytes()==exact
        run(core,"append-mesh-vertex",output,rejected,meta[0][0],5,5,.5,.5,"Root",success=False);assert not rejected.exists()
        run(core,"set-mesh-metadata",output,rejected,meta[0][0],15,3,2,128,64,0,2,2,0,success=False);assert not rejected.exists()
        run(core,"set-mesh-metadata",output,changed,meta[0][0],15,3,1,128,64,0,1,1,2,2,0)
        assert run(core,"inspect-mesh-metadata",changed).splitlines()[0].split("\t")[3]=="1"
        run(core,"clear-mesh-metadata",changed,changed,meta[0][0]);run(core,"clear-mesh-metadata",changed,changed,meta[1][0]);assert changed.read_bytes().startswith(b"SPX\t13\n")
        assert source.read_text()==text and output.read_bytes()==exact
        print("CLI exact SPX/14 metadata presence/edge convention, invalid duplicate and unsafe topology refused, explicit clear restores SPX/13")
        if args.ui:
            frames=[f/n for n in ("Before.bmp","Clear.bmp","Undo.bmp")]
            print(run(args.ui.resolve(),output,*frames).strip())
            a,b,c=map(pixels,frames);cyan=bytes.fromhex("f1e16c")
            count=0;mismatch=0
            for y in range(150,550):
                for x in range(250,940):
                    if a(x,y)==cyan and b(x,y)!=cyan:count+=1
                    if (a(x,y)==cyan)!=(c(x,y)==cyan):mismatch+=1
            assert count>100 and mismatch==0,(count,mismatch)
            assert source.read_text()==text and output.read_bytes()==exact
            print("Actual source metadata overlay",count,"edge pixels disappear on Clear; exact Undo restored")
if __name__=="__main__":main()
