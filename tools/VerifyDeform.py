"""Original sparse weighted and rigid deform, exact native CLI and GPU authoring."""
from __future__ import annotations
import argparse
from pathlib import Path
import tempfile
from VerifyDrawOrder import ROOT,run
from VerifyGlassFrames import pixels
from VerifySourceMesh import SOURCE

SECTION='"attachments":{"default":{"Body":{"Weighted":{"deform":[{"time":0.25},{"time":0.75,"offset":0,"vertices":[40,0]}]},"Rigid":{"deform":[{"time":0.25,"curve":"stepped"},{"time":0.75,"vertices":[60,0]}]}}}},"bones":{"Three"'
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("core",type=Path);p.add_argument("--ui",type=Path)
    args=p.parse_args();core=args.core.resolve()
    with tempfile.TemporaryDirectory(prefix="deform-",dir=ROOT/"build") as temp:
        f=Path(temp).relative_to(ROOT);source,output,copy,rejected,bad=[f/n for n in ("Source.spx","Native.spx","Copy.spx","Reject.spx","Bad.spx")]
        text=SOURCE.replace('"bones":{"Three"',SECTION);source.write_text(text)
        run(core,"import-editor-project",source,output);exact=output.read_bytes();assert exact.startswith(b"SPX\t15\n")
        keys=[r.split("\t") for r in run(core,"inspect-deform-keys",output).splitlines()]
        assert len(keys)==4 and keys[0][3]=="2" and keys[1][3]=="2" and keys[2][3]=="1"
        assert float(keys[1][5+6])==40 and float(keys[1][5])==0
        mesh=keys[0][1];run(core,"roundtrip",output,copy);assert copy.read_bytes()==exact
        for invalid in [text.replace('"offset":0','"offset":12'),text.replace('"curve":"stepped"','"curve":[0.25,0,0.75,1]')]:
            bad.write_text(invalid);run(core,"import-editor-project",bad,rejected,success=False);assert not rejected.exists()
        run(core,"set-deform-key",output,rejected,"Move",mesh,.5,2,"linear",0,0,0,0,0,0,success=False)
        assert not rejected.exists()
        run(core,"set-deform-key",output,copy,"Move",mesh,.5,2,"linear",5,0,0,0,0,0,20,0,0,0,0,0)
        assert len(run(core,"inspect-deform-keys",copy).splitlines())==5
        run(core,"remove-deform-key",copy,copy,"Move",mesh,.5);assert copy.read_bytes()==exact
        assert source.read_text()==text and output.read_bytes()==exact
        print("CLI original weighted sparse canonical remap, absolute rigid stepped keys, invalid shape/curve refusal, exact authored key roundtrip")
        if args.ui:
            frames=[f/n for n in ("Before.bmp","After.bmp","Undo.bmp")]
            print(run(args.ui.resolve(),output,*frames).strip())
            a,b,c=map(pixels,frames);color=bytes.fromhex("9b5e76")
            changed=0;mismatch=0
            for y in range(150,550):
                for x in range(250,940):
                    if (a(x,y)==color)!=(b(x,y)==color):changed+=1
                    if (a(x,y)==color)!=(c(x,y)==color):mismatch+=1
            assert changed>20 and mismatch==0,(changed,mismatch)
            assert source.read_text()==text and output.read_bytes()==exact
            print("Actual same-time deform authoring mask changed",changed,"pixels; exact Undo restored")
if __name__=="__main__":main()
