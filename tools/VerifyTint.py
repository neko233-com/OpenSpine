"""Actual original tint sampling, straight-alpha PNG and solid/mesh GPU compositing."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import struct
import tempfile
import zlib
from VerifyDrawOrder import ROOT,run
from VerifyGlassFrames import pixels
SOURCE="""{"format":"spine-editor-x-project","version":1,"skeletons":[{"name":"Tint","document":{"skeleton":{"spine":"4.3"},"bones":[{"name":"Root","length":60}],"slots":[{"name":"Body","bone":"Root","attachment":"Idle","color":"80FFFFFF","blend":"normal"},{"name":"Overlay","bone":"Root","attachment":"Overlay"}],"skins":[{"name":"default","attachments":{"Body":{"Idle":{"type":"region","path":"Art/White.png","color":"FF80FFFF","width":160,"height":160}},"Overlay":{"Overlay":{"type":"region","path":"Art/Other.png","x":150,"width":60,"height":60}}}}],"animations":{"Move":{"slots":{"Body":{"rgba":[{"time":0.25,"color":"ff000080"},{"time":0.75,"color":"0000ff00"}]},"Overlay":{"rgb":[{"color":"00ff00","curve":"stepped"},{"time":0.75,"color":"ff0000"}],"alpha":[{"time":0.25,"value":0.2},{"time":0.75,"value":0.8}]}}}}}}]}"""
def png():
    def chunk(kind,data):
        return struct.pack(">I",len(data))+kind+data+struct.pack(">I",zlib.crc32(kind+data)&0xffffffff)
    return b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",2,2,8,6,0,0,0))+chunk(b"IDAT",zlib.compress((b"\x00"+b"\xff\xff\xff\x80"*2)*2))+chunk(b"IEND",b"")
def blended_match(actual,background,fg,alpha):
    expected=[int(background[i]*(1-alpha)+fg[i]*alpha+.5) for i in range(3)]
    return sum(abs(actual[i]-background[i]) for i in range(3))>=4 and all(abs(actual[i]-expected[i])<=2 for i in range(3))
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("core",type=Path);p.add_argument("--ui",type=Path)
    args=p.parse_args();core=args.core.resolve()
    with tempfile.TemporaryDirectory(prefix="tint-",dir=ROOT/"build") as temp:
        f=Path(temp).relative_to(ROOT);source,target,copy,rejected,bad=[f/n for n in ("Source.spx","Native.spx","Copy.spx","Reject.spx","Bad.spx")]
        # Independent original-shaped mesh partial-color fixture; same white
        # half-alpha texture for both rigid and mesh paths.
        d=json.loads(SOURCE);doc=d["skeletons"][0]["document"];doc["slots"][1]["color"]="ffffff00"
        doc["skins"][0]["attachments"]["Overlay"]["Overlay"]={"type":"mesh","path":"Art/White.png","uvs":[0,0,1,0,0,1],"triangles":[0,1,2],"vertices":[110,-40,190,-40,150,40]}
        text=json.dumps(d,separators=(",",":"));source.write_text(text)
        art=f/"Art";art.mkdir();texture=art/"White.png";texture.write_bytes(png());tiny=texture.read_bytes()
        run(core,"import-editor-project",source,target);exact=target.read_bytes();assert exact.startswith(b"SPX\t19\n")
        keys=[r.split("\t") for r in run(core,"inspect-tint-keys",target).splitlines()];assert len(keys)==6
        body=next(r.split("\t")[1] for r in run(core,"inspect",target).splitlines() if r.startswith("region\t"))
        mesh=next(r.split("\t")[1] for r in run(core,"inspect",target).splitlines() if r.startswith("mesh\t"))
        assert run(core,"evaluate-tint",target,body,"Move",.5).split("\t")[-1].strip()=="64"
        assert run(core,"evaluate-tint",target,mesh,"Move",.5).split("\t")[-1].strip()=="128"
        run(core,"roundtrip",target,copy);assert copy.read_bytes()==exact
        run(core,"set-tint-key",target,copy,"Move",1,"Body",.5,3,"linear","source",0,1,0,.5)
        run(core,"remove-tint-key",copy,copy,"Move",1,"Body",.5,3);assert copy.read_bytes()==exact
        for invalid in [text.replace('"normal"','"additive"'),text.replace('"stepped"','[0,0,1,1]'),text.replace('"80FFFFFF"','"invalid"')]:
            bad.write_text(invalid);run(core,"import-editor-project",bad,rejected,success=False);assert not rejected.exists()
        assert source.read_text()==text and texture.read_bytes()==tiny
        print("Native original RGBA, independent RGB/alpha, exact source key roundtrip/negative controls")
        if args.ui:
            frames=[f/n for n in ("Texture.bmp","Background.bmp","Solid.bmp","Edited.bmp","Undo.bmp","Mesh.bmp","MeshBackground.bmp")]
            print(run(args.ui.resolve(),target,*frames).strip())
            tex,bg,solid,edited,undo,mesh,meshbg=map(pixels,frames);counts=[0,0,0,0];mismatch=0
            for y in range(150,550):
                for x in range(10,930):
                    background=bg(x,y)
                    if blended_match(tex(x,y),background,(128,0,128),128*64/255**2):counts[0]+=1
                    if blended_match(solid(x,y),background,(47,0,30),64/255):counts[1]+=1
                    if blended_match(edited(x,y),background,(47,0,30),90/255):counts[2]+=1
                    if blended_match(mesh(x,y),meshbg(x,y),(0,255,0),128*128/255**2):counts[3]+=1
                    if solid(x,y)!=undo(x,y):mismatch+=1
            assert all(n>200 for n in counts),(counts,mismatch)
            assert mismatch==0,mismatch
            assert target.read_bytes()==exact and source.read_text()==text and texture.read_bytes()==tiny
            print("Actual straight-alpha region texture/solid/edited/mesh expected blend pixels",counts,"exact Undo")
if __name__=="__main__":main()
