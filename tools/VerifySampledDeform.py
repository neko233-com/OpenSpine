"""Original sampled cubic deform progress and explicit native conversion."""
from __future__ import annotations
import argparse
from pathlib import Path
import tempfile
from VerifyDrawOrder import ROOT,run
from VerifyGlassFrames import pixels
from VerifySourceMesh import SOURCE

SECTION='"attachments":{"default":{"Body":{"Weighted":{"deform":[{"time":0.25,"curve":[0.3,0,0.4,0.1]},{"time":0.75,"vertices":[40,0]}]}}}},"bones":{"Three"'
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("core",type=Path);p.add_argument("--ui",type=Path)
    args=p.parse_args();core=args.core.resolve()
    with tempfile.TemporaryDirectory(prefix="sampled-deform-",dir=ROOT/"build") as temp:
        f=Path(temp).relative_to(ROOT);source,output,copy,rejected,bad=[f/n for n in ("Source.spx","Native.spx","Copy.spx","Reject.spx","Bad.spx")]
        text=SOURCE.replace('"bones":{"Three"',SECTION);source.write_text(text)
        run(core,"import-editor-project",source,output);exact=output.read_bytes();assert exact.startswith(b"SPX\t16\n")
        curve=run(core,"inspect-deform-curves",output).strip().split("\t");assert curve[-1]=="spine43-sampled";mesh=curve[1]
        run(core,"roundtrip",output,copy);assert copy.read_bytes()==exact
        run(core,"set-deform-key",output,rejected,"Move",mesh,.5,2,"linear",0,0,0,0,0,0,20,0,0,0,0,0,success=False)
        run(core,"remove-deform-key",output,rejected,"Move",mesh,.75,success=False);assert not rejected.exists()
        run(core,"remove-deform-curve",output,copy,"Move",mesh,.25);assert copy.read_bytes().startswith(b"SPX\t15\n")
        run(core,"set-deform-curve",copy,copy,"Move",mesh,.25,.75,.3,0,.4,.1);assert copy.read_bytes()==exact
        for malformed in [text.replace("[0.3,0,0.4,0.1]","[0.4,0,0.3,0.1]"),text.replace("[0.3,0,0.4,0.1]","[0.3,-1,0.4,0.1]")]:
            bad.write_text(malformed);run(core,"import-editor-project",bad,rejected,success=False);assert not rejected.exists()
        assert source.read_text()==text and output.read_bytes()==exact
        print("Native sampled deform raw controls/endpoint roundtrip, exact adjacency refusal, explicit linearize/restore")
        if args.ui:
            frames=[f/n for n in ("Before.bmp","Linear.bmp","Undo.bmp")]
            print(run(args.ui.resolve(),output,*frames).strip())
            a,b,c=map(pixels,frames);color=bytes.fromhex("9b5e76");changed=0;mismatch=0
            for y in range(150,550):
                for x in range(250,940):
                    if (a(x,y)==color)!=(b(x,y)==color):changed+=1
                    if (a(x,y)==color)!=(c(x,y)==color):mismatch+=1
            assert changed>20 and mismatch==0,(changed,mismatch)
            assert source.read_text()==text and output.read_bytes()==exact
            print("Actual sampled→linear deform mask changed",changed,"pixels, exact Undo restored")
if __name__=="__main__":main()
