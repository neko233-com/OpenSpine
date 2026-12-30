"""Actual reflected region texture and affine weighted deform, source key authoring and Undo."""
from __future__ import annotations
import argparse
from pathlib import Path
import tempfile
import struct
import zlib
from VerifyDrawOrder import ROOT,run
from VerifyGlassFrames import pixels

def png():
    def chunk(kind,data):
        return struct.pack(">I",len(data))+kind+data+struct.pack(">I",zlib.crc32(kind+data)&0xffffffff)
    row=b"\x00"+b"\xff\x00\x00\xff"+b"\x00\xff\x00\xff"
    return b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",2,1,8,6,0,0,0))+chunk(b"IDAT",zlib.compress(row))+chunk(b"IEND",b"")
def close(a,b):return abs(float(a)-b)<1e-6
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("core",type=Path);p.add_argument("--ui",type=Path);args=p.parse_args();core=args.core.resolve()
    with tempfile.TemporaryDirectory(prefix="affine-",dir=ROOT/"build") as temp:
        f=Path(temp).relative_to(ROOT);source,target,copy,output,rejected,bad=[f/n for n in ("Source.spx","Native.spx","Copy.spx","Saved.spx","Reject.spx","Bad.spx")]
        # Use public synthetic unit fixture, no original private contents.
        text=(ROOT/"tests/AffineScale.test.wang").read_text().split('return r#"',1)[1].split('"#;',1)[0];source.write_text(text)
        art=f/"Art";art.mkdir();texture=art/"Atlas.png";texture.write_bytes(png());original=texture.read_bytes()
        run(core,"import-editor-project",source,target);exact=target.read_bytes();assert exact.startswith(b"SPX\t20\n")
        rows=[r.split("\t") for r in run(core,"evaluate-matrix",target,"-",0).splitlines()[1:]]
        assert all(close(a,b) for a,b in zip(rows[1][1:],[-70,80,0,1,3,0])),rows
        rows=[r.split("\t") for r in run(core,"evaluate-matrix",target,"Move",.75).splitlines()[1:]]
        assert all(close(a,b) for a,b in zip(rows[0][1:],[10,20,2,0,0,1.5])),rows
        mesh=next(r.split("\t")[1] for r in run(core,"inspect",target).splitlines() if r.startswith("mesh\t"))
        row=run(core,"evaluate-mesh",target,mesh,"Move",.375).splitlines()[1].split("\t");assert close(row[1],-5.625) and close(row[2],125.0),row
        run(core,"roundtrip",target,copy);assert copy.read_bytes()==exact
        run(core,"set-scale-key",target,copy,"Move","Root","x",.375,"linear","source",.45)
        # SPX/30 preserves four-component affine Bezier controls. Keep a
        # malformed three-component rejection next to the positive wire test.
        curved=f/"Curved.spx"
        bad.write_text(text.replace('"stepped"','[0,0,1,1]'),encoding="utf-8")
        run(core,"import-editor-project",bad,curved)
        rows=curved.read_bytes().splitlines()
        assert rows[0]==b"SPX\t30"
        tracks=[row.split(b"\t") for row in rows if row.startswith(b"scale-curve\t")]
        assert len(tracks)==1 and tracks[0][-4:]==[b"0000000000000000"]*2+[b"3ff0000000000000"]*2
        run(core,"roundtrip",curved,copy)
        assert curved.read_bytes()==copy.read_bytes()
        for invalid in (text.replace('"normal"','"noScale"'),text.replace('"rotation":90','"rotation":90,"shearX":3601'),text.replace('"stepped"','[0,0,1]')):
            bad.write_text(invalid);run(core,"import-editor-project",bad,rejected,success=False);assert not rejected.exists()
        assert target.read_bytes()==exact and source.read_text()==text and texture.read_bytes()==original
        print("Native source affine matrices, signed scale, weighted deform, exact roundtrip and guards")
        if args.ui:
            frames=[f/n for n in ("Texture.bmp","Before.bmp","Edited.bmp","Undo.bmp")]
            print(run(args.ui.resolve(),target,output,*frames).strip())
            assert output.read_bytes()==copy.read_bytes() and target.read_bytes()==exact
            tex,a,b,c=map(pixels,frames);red=[];green=[];changed=[0,0];mismatched=[0,0];colors=[bytes.fromhex("654630"),bytes.fromhex("704659")]
            for y in range(150,550):
                for x in range(10,930):
                    v=tex(x,y)
                    if v==b"\x00\x00\xff":red.append(x)
                    if v==b"\x00\xff\x00":green.append(x)
                    for i,color in enumerate(colors):
                        if (a(x,y)==color)!=(b(x,y)==color):changed[i]+=1
                        if (a(x,y)==color)!=(c(x,y)==color):mismatched[i]+=1
            assert len(red)>100 and len(green)>100 and sum(red)/len(red)>sum(green)/len(green)+5,(len(red),len(green))
            assert min(changed)>100 and mismatched==[0,0],(changed,mismatched)
            assert source.read_text()==text and texture.read_bytes()==original
            print("Actual reflected GPU PNG red/green pixels",len(red),len(green),"region/mesh mask edit",changed,"exact Undo")
if __name__=="__main__":main()
