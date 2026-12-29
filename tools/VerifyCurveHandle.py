"""Native Graph registered handles: immutable preview, exact model/CLI/Undo."""
from pathlib import Path
import argparse, tempfile
from VerifyDrawOrder import ROOT,run
from VerifyGlassFrames import pixels
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("core",type=Path);p.add_argument("--ui",type=Path,required=True);a=p.parse_args();core=a.core.resolve()
    sample=Path("examples/ClockworkBird.spx");original=sample.read_bytes()
    with tempfile.TemporaryDirectory(prefix="curve-handle-",dir=ROOT/"build") as temp:
        d=Path(temp).relative_to(ROOT);out=d/"Output.spx";frames=[d/n for n in ("Before.bmp","Preview.bmp","Commit.bmp","Undo.bmp")]
        print(run(a.ui.resolve(),sample,out,*frames).strip())
        before,preview,commit,undo=map(pixels,frames)
        colors={bytes.fromhex("ffd383"),bytes.fromhex("bad763"),bytes.fromhex("63bdf2")}
        masks=[{(x,y,at(x,y)) for y in range(550,780) for x in range(220,1260) if at(x,y) in colors} for at in (before,preview,commit,undo)]
        changed=len(masks[0]^masks[1]);assert changed>200 and masks[1]==masks[2] and masks[0]==masks[3],(changed,len(masks[1]^masks[2]),len(masks[0]^masks[3]))
        row=run(core,"inspect-curves",out).strip().split("\t");assert len(row)==9,row
        expected=d/"Expected.spx";run(core,"set-curve",sample,expected,row[0],row[1],row[2],row[4],*row[5:]);assert expected.read_bytes()==out.read_bytes()
        wire=d/"Rig.spxr";run(core,"export-runtime",out,wire);assert wire.read_bytes().startswith(b"SPXRBIN1")
        assert sample.read_bytes()==original
        print("actual native graph/handle mask changed",changed,"preview=commit, Undo exact, CLI save bytes equal")
if __name__=="__main__":main()
