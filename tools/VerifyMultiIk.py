"""Native independent limb IK, stable tree controls and captured preview pixels."""
from pathlib import Path
import argparse
import tempfile
from VerifyDrawOrder import ROOT, run
from VerifyGlassFrames import pixels

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("core",type=Path);p.add_argument("--ui",type=Path,required=True);a=p.parse_args();core=a.core.resolve()
    with tempfile.TemporaryDirectory(dir=ROOT/"build",prefix="multi-ik-") as temp:
        d=Path(temp).relative_to(ROOT);source=d/"Source.spx";run(core,"new",source,"Limbs","Pelvis",5)
        for b,parent,x,length in [("Left","Pelvis",-50,40),("Right","Pelvis",50,40),("LeftChild","Left",40,40),("RightChild","Right",40,40),("LeftTip","LeftChild",40,5),("RightTip","RightChild",40,5)]:run(core,"add-bone",source,source,b,parent,x,0,0,length)
        run(core,"add-clip",source,source,"Idle",1)
        run(core,"set-ik",source,source,"LeftAim","Left","LeftChild",-10,40,1);run(core,"set-ik",source,source,"RightAim","Right","RightChild",90,-40,-1)
        exact=source.read_bytes();assert exact.startswith(b"SPX\t24\n")
        rows=[line.split("\t") for line in run(core,"inspect-ik",source).strip().splitlines()]
        assert [row[:3] for row in rows]==[["LeftAim","Left","LeftChild"],["RightAim","Right","RightChild"]],rows
        assert [[float(v) for v in row[3:]] for row in rows]==[[-10,40,1],[90,-40,-1]],rows
        run(core,"set-ik",source,source,"Coupled","LeftChild","LeftTip",0,0,1,success=False);assert source.read_bytes()==exact
        wire=d/"Rig.spxr";run(core,"export-runtime",source,wire);assert wire.read_bytes()[76:].startswith(b"SPX\t24\n")
        roundtrip=d/"Round.spx";run(core,"roundtrip",source,roundtrip);assert roundtrip.read_bytes()==exact
        out=d/"Saved.spx";frames=[d/x for x in ("Before.bmp","Preview.bmp","Commit.bmp","Undo.bmp")]
        print(run(a.ui.resolve(),source,out,*frames).strip())
        colors={bytes.fromhex("6CB8FF"),bytes.fromhex("90DBF7")}
        def mask(path):
            at=pixels(path);return {(x,y):at(x,y) for y in range(110,700) for x in range(10,900) if at(x,y) in colors}
        before,preview,committed,undo=map(mask,frames)
        assert before and len(set(before)^set(preview))>20 and before==undo and preview==committed
        # Viewport scene itself changes, not only a target crosshair.
        old,new,done,restored=map(pixels,frames);diff=[(x,y) for y in range(150,650) for x in range(10,870) if old(x,y)!=new(x,y)]
        assert len(diff)>100 and all(new(x,y)==done(x,y) and old(x,y)==restored(x,y) for x,y in diff)
        assert source.read_bytes()==exact and out.read_bytes()!=exact
        print("native target masks and solved bones changed",len(diff),"pixels; preview=commit and Undo exact")
if __name__=="__main__":main()
