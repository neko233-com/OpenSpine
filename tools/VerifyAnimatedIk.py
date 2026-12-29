"""Native animated world IK target/mix tracks, exact timeline edit/Undo and actual solved scene pixels."""
from pathlib import Path
import argparse
import tempfile
from VerifyDrawOrder import ROOT, run
from VerifyGlassFrames import pixels

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("core",type=Path);p.add_argument("--ui",type=Path,required=True);a=p.parse_args();core=a.core.resolve()
    with tempfile.TemporaryDirectory(dir=ROOT/"build",prefix="animated-ik-") as temp:
        d=Path(temp).relative_to(ROOT);source=d/"Source.spx";run(core,"new",source,"AnimatedIK","Root",50)
        run(core,"add-bone",source,source,"Child","Root",50,0,0,50);run(core,"add-bone",source,source,"Tip","Child",50,0,0,5);run(core,"add-clip",source,source,"Move",1)
        run(core,"set-ik",source,source,"Aim","Root","Child",50,50,1)
        run(core,"set-ik-mix",source,source,"Aim",0.7)
        for channel,values in [("x",(50,20)),("y",(40,55)),("mix",(0.0,1.0))]:
            run(core,"set-ik-key",source,source,"Move","Aim",channel,0,"stepped" if channel=="y" else "linear",values[0]);run(core,"set-ik-key",source,source,"Move","Aim",channel,1,"linear",values[1])
        exact=source.read_bytes();assert exact.startswith(b"SPX\t25\n");assert len(run(core,"inspect-ik-keys",source).strip().splitlines())==6
        run(core,"set-ik-key",source,source,"Move","Aim","mix",0.5,"linear",2,success=False);assert source.read_bytes()==exact
        wire=d/"Rig.spxr";run(core,"export-runtime",source,wire);assert wire.read_bytes()[76:].startswith(b"SPX\t25\n")
        roundtrip=d/"Round.spx";run(core,"roundtrip",source,roundtrip);assert roundtrip.read_bytes()==exact
        out=d/"Saved.spx";frames=[d/x for x in ("Before.bmp","After.bmp","Undo.bmp")]
        print(run(a.ui.resolve(),source,out,*frames).strip());assert source.read_bytes()==exact and out.read_bytes()!=exact
        assert len(run(core,"inspect-ik-keys",out).strip().splitlines())==7
        old,new,undo=map(pixels,frames);diff=[(x,y) for y in range(100,490) for x in range(10,650) if old(x,y)!=new(x,y)]
        assert len(diff)>100 and all(old(x,y)==undo(x,y) for x,y in diff)
        print("actual solved preview changed",len(diff),"viewport pixels; exact Undo")
if __name__=="__main__":main()
