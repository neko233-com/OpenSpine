"""Actual private-schema-compatible synthetic target-bone IK source, runtime/export and native UI evidence."""
from pathlib import Path
import argparse
import tempfile
from VerifyDrawOrder import ROOT,run
from VerifyGlassFrames import pixels

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("core",type=Path);p.add_argument("--ui",type=Path,required=True);a=p.parse_args();core=a.core.resolve()
    with tempfile.TemporaryDirectory(dir=ROOT/"build",prefix="target-ik-") as temp:
        d=Path(temp).relative_to(ROOT);source=d/"Original.spx";original=(ROOT/"tests/fixtures/OriginalTargetIk.spx").read_bytes();source.write_bytes(original)
        native=d/"Native.spx";run(core,"import-editor-project",source,native);exact=native.read_bytes();assert exact.startswith(b"SPX\t26\n")
        target=run(core,"inspect-ik-targets",native).strip().split("\t");assert target[:2]==["Aim","Target"] and list(map(float,target[2:]))==[50,50]
        refused=d/"Refused.spx";bad=d/"Unsupported.spx";bad.write_bytes(original.replace(b'"bendPositive":true',b'"bendPositive":true,"stretch":true'))
        run(core,"import-editor-project",bad,refused,success=False);assert not refused.exists()
        run(core,"bind-ik-target",native,native,"Aim","Tip",success=False);assert native.read_bytes()==exact
        roundtrip=d/"Round.spx";run(core,"roundtrip",native,roundtrip);assert roundtrip.read_bytes()==exact
        wire=d/"Rig.spxr";run(core,"export-runtime",native,wire);assert wire.read_bytes()[76:].startswith(b"SPX\t26\n")
        out=d/"Saved.spx";frames=[d/x for x in ("Setup.bmp","Motion.bmp","Return.bmp")]
        print(run(a.ui.resolve(),native,out,*frames).strip());assert out.read_bytes()==exact and native.read_bytes()==exact and source.read_bytes()==original
        before,after,back=map(pixels,frames);diff=[(x,y) for y in range(100,490) for x in range(10,650) if before(x,y)!=after(x,y)]
        assert len(diff)>100 and all(before(x,y)==back(x,y) for x,y in diff)
        print("actual source target-bone FK/IK movement",len(diff),"viewport pixels; exact return and source unchanged")
if __name__=="__main__":main()
