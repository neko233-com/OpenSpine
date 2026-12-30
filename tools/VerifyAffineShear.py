"""Actual normal local shear matrix, signed scale and weighted deform, GPU source key authoring."""
from __future__ import annotations
import argparse
from pathlib import Path
import tempfile
from VerifyDrawOrder import ROOT,run
from VerifyGlassFrames import pixels
from VerifySceneTextures import png

def close(a,b):return abs(float(a)-b)<1e-6
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("core",type=Path);p.add_argument("--ui",type=Path);args=p.parse_args();core=args.core.resolve()
    with tempfile.TemporaryDirectory(prefix="shear-",dir=ROOT/"build") as temp:
        f=Path(temp).relative_to(ROOT);source,target,copy,output,rejected,bad=[f/n for n in ("Source.spx","Native.spx","Copy.spx","Saved.spx","Reject.spx","Bad.spx")]
        text=(ROOT/"tests/AffineShear.test.wang").read_text().split('return r#"',1)[1].split('"#;',1)[0];source.write_text(text)
        art=f/"Art";art.mkdir();tex=art/"Atlas.png";tex.write_bytes(png([(255,0,0,255),(0,255,0,255)]));png_bytes=tex.read_bytes()
        run(core,"import-editor-project",source,target);exact=target.read_bytes();assert exact.startswith(b"SPX\t21\n")
        rows=[r.split("\t") for r in run(core,"evaluate-matrix",target,"-",0).splitlines()[1:]]
        assert all(close(a,b) for a,b in zip(rows[1][1:],[109.28203230275511,111.96152422706632,-2.1650635094610973,-1.125,-2.75,-1.0825317547305484])),rows
        mesh=next(r.split("\t")[1] for r in run(core,"inspect",target).splitlines() if r.startswith("mesh\t"))
        row=run(core,"evaluate-mesh",target,mesh,"Move",.5).splitlines()[1].split("\t");assert close(row[1],18.8433011355852) and close(row[2],26.245932466364057),row
        run(core,"roundtrip",target,copy);assert copy.read_bytes()==exact
        run(core,"set-shear-key",target,copy,"Move","Root","x",.5,"linear","source",20)
        # SPX/30 preserves four-component affine Bezier controls. Keep a
        # malformed three-component rejection next to the positive wire test.
        curved=f/"Curved.spx"
        bad.write_text(text.replace('"stepped"','[0,0,1,1]'),encoding="utf-8")
        run(core,"import-editor-project",bad,curved)
        rows=curved.read_bytes().splitlines()
        assert rows[0]==b"SPX\t30"
        tracks=[row.split(b"\t") for row in rows if row.startswith(b"shear-curve\t")]
        assert len(tracks)==1 and tracks[0][-4:]==[b"0000000000000000"]*2+[b"3ff0000000000000"]*2
        run(core,"roundtrip",curved,copy)
        assert curved.read_bytes()==copy.read_bytes()
        for invalid in (text.replace('"rotation":90','"rotation":90,"inherit":"noScale"'),text.replace('"shearX":30','"shearX":3601'),text.replace('"stepped"','[0,0,1]')):
            bad.write_text(invalid);run(core,"import-editor-project",bad,rejected,success=False);assert not rejected.exists()
        assert target.read_bytes()==exact and source.read_text()==text and tex.read_bytes()==png_bytes
        print("Native original normal shear matrix and signed weighted deform, exact roundtrip/negative guards")
        if args.ui:
            frames=[f/n for n in ("Before.bmp","Edited.bmp","Undo.bmp")];print(run(args.ui.resolve(),target,output,*frames).strip())
            assert output.read_bytes()==copy.read_bytes() and source.read_text()==text and target.read_bytes()==exact and tex.read_bytes()==png_bytes
            a,b,c=map(pixels,frames);colors=[b"\x00\x00\xff",b"\x00\xff\x00",bytes.fromhex("704659")];counts=[0]*3;changed=[0]*3;mismatch=[0]*3
            for y in range(150,550):
                for x in range(10,815):
                    for i,color in enumerate(colors):
                        if a(x,y)==color:counts[i]+=1
                        if (a(x,y)==color)!=(b(x,y)==color):changed[i]+=1
                        if (a(x,y)==color)!=(c(x,y)==color):mismatch[i]+=1
            assert min(counts)>100 and min(changed)>100 and mismatch==[0,0,0],(counts,changed,mismatch)
            print("Actual sheared red/green region and weighted mesh mask",counts,"changed",changed,"exact Undo")
if __name__=="__main__":main()
