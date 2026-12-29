"""Small asymmetric rotated/trimmed atlas: native CLI, runtime package, actual UI pixels."""
from pathlib import Path
import argparse
import binascii
import struct
import tempfile
import zlib
import re
from VerifyDrawOrder import ROOT, run, source_text
from VerifyGlassFrames import pixels

COLORS = ((245, 10, 20), (18, 240, 30), (30, 32, 235), (235, 220, 12))
NEIGHBOR=(235,20,235)
def image():
    def chunk(tag,data):
        return struct.pack(">I",len(data))+tag+data+struct.pack(">I",binascii.crc32(tag+data)&0xffffffff)
    def color(x,y):
        if 1<=x<5 and 1<=y<3:
            return COLORS[(y-1)*2+(x-1)//2]
        return NEIGHBOR
    raw=b"".join(b"\0"+bytes(c for x in range(8) for c in (*color(x,y),255)) for y in range(8))
    return b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",8,8,8,6,0,0,0))+chunk(b"IDAT",zlib.compress(raw))+chunk(b"IEND",b"")
def fixture():
    def hx(x):return struct.pack(">d",x).hex()
    rows=[]
    for s in source_text().splitlines():
        p=s.split("\t")
        if p[0]=="region":p[5]=hx(-100);p[8]=hx(100);p[9]=hx(100)
        if p[0]=="vertex":
            x=struct.unpack(">d",bytes.fromhex(p[4]))[0];y=struct.unpack(">d",bytes.fromhex(p[5]))[0]
            p[4]=hx(x*2.5+100);p[5]=hx(y*2.5)
        rows.append("\t".join(p))
    return ("\n".join(rows)+"\n").encode()
TEXT="Atlas.png\nsize: 8,8\nfilter: Nearest,Nearest\npma: false\nPart\nbounds: 1,1,2,4\noffsets: 1,1,4,6\nrotate: 90\nindex: -1\n"

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("core",type=Path);p.add_argument("--ui",type=Path,required=True);a=p.parse_args();core=a.core.resolve()
    with tempfile.TemporaryDirectory(dir=ROOT/"build",prefix="atlas-frame-") as temp:
        d=Path(temp).relative_to(ROOT);(d/"Art").mkdir();source=d/"Source.spx";source.write_bytes(fixture());output=d/"Bound.spx"
        atlas=d/"Art/Sheet.atlas";png=d/"Art/Atlas.png";atlas.write_text(TEXT);png.write_bytes(image())
        run(core,"bind-atlas-region",source,output,"Art/Sheet.atlas","Region","Part");run(core,"bind-atlas-region",output,output,"Art/Sheet.atlas","Mesh","Part")
        run(core,"add-bone",output,output,"Child","Root",0,0,0,10);run(core,"add-clip",output,output,"Idle",1)
        for i in range(4):run(core,"set-vertex-weights",output,output,"Mesh",i,"Root",600000,"Child",400000)
        exact=output.read_bytes();assert exact.startswith(b"SPX\t23\n")
        assert run(core,"inspect-atlas-rects",output).strip()=="Region\t1\t1\t4\t2\t4\t6\t1\t1\t90\nMesh\t1\t1\t4\t2\t4\t6\t1\t1\t90"
        roundtrip=d/"Round.spx";run(core,"roundtrip",output,roundtrip);assert roundtrip.read_bytes()==exact
        other=d/"Art/Bad.atlas";other.write_text(TEXT.replace("offsets: 1,1,4,6","offsets: 3,1,4,6"));run(core,"bind-atlas-region",output,output,"Art/Bad.atlas","Region","Part",success=False);assert output.read_bytes()==exact
        clipped=d/"Clipped.spx";run(core,"set-clipping",output,clipped,"Mask","Mask","Root",1,"Region","-","Region",-100,-40,-40,-40,-40,40,-100,40)
        run(core,"export-runtime",clipped,d/"Clipped.spxr");run(core,"export-resources",clipped,d/"Resources.json")
        import json
        manifest=json.loads((d/"Resources.json").read_bytes());assert manifest["attachments"][0]["crop"]["rotation"]==90
        full,clip,undo,saved=[d/x for x in ("Full.bmp","Clip.bmp","Undo.bmp","Saved.spx")]
        log=run(a.ui.resolve(),output,clipped,full,clip,undo,saved);print(log.strip())
        projections=re.findall(r"projection ([-\d]+),([-\d]+),([\d.]+)",log);assert len(projections)==2,log
        def check(path,projection,half):
            cx,cy,scale=map(float,projection);at=pixels(path)
            def sample(x,y):return tuple(at(round(cx+x*scale),round(cy-y*scale))[::-1])
            # 90° packing: TL takes BL packed blue; TR takes TL red;
            # BL takes BR yellow; BR takes TR green. Sample interior, no adjacent atlas pixels.
            for x in (-100,100):
                for dx,dy,color in [(-12,16,COLORS[2]),(12,16,COLORS[0]),(-12,-16,COLORS[3]),(12,-16,COLORS[1])]:
                    got=sample(x+dx,dy)
                    if half and x==-100 and dx<0:assert got not in COLORS and got!=NEIGHBOR,(path,x,dx,dy,got)
                    else:assert max(abs(q-r) for q,r in zip(got,color))<=6,(path,x,dx,dy,got,color)
                assert sample(x+36,0) not in COLORS and sample(x+36,0)!=NEIGHBOR
            print(path.name,"exact asymmetric orientation/trim sampling",projection)
        check(full,projections[0],False);check(undo,projections[0],False);check(clip,projections[1],True)
        assert saved.read_bytes()==exact and output.read_bytes()==exact and source.read_bytes()==fixture() and png.read_bytes()==image() and atlas.read_text()==TEXT
if __name__=="__main__":main()
