"""Native scene cache, simultaneous atlas and mesh colors, bounded residency and external change."""
from __future__ import annotations
import argparse
from pathlib import Path
import tempfile
import struct
import zlib
from VerifyDrawOrder import ROOT,run
from VerifyGlassFrames import pixels
from VerifyTint import blended_match

def png(colors):
    def chunk(kind,data):return struct.pack(">I",len(data))+kind+data+struct.pack(">I",zlib.crc32(kind+data)&0xffffffff)
    row=b"\x00"+bytes(v for color in colors for v in color)
    return b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",len(colors),1,8,6,0,0,0))+chunk(b"IDAT",zlib.compress(row))+chunk(b"IEND",b"")
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("core",type=Path);p.add_argument("--ui",type=Path);args=p.parse_args();core=args.core.resolve()
    with tempfile.TemporaryDirectory(prefix="scene-png-",dir=ROOT/"build") as temp:
        f=Path(temp).relative_to(ROOT);source=f/"Source.spx";art=f/"Art";art.mkdir();atlas=art/"Atlas.png";blue=art/"Blue.png";replacement=art/"Replacement.png"
        atlas.write_bytes(png([(255,0,0,255),(0,255,0,255)]));blue.write_bytes(png([(0,0,255,128)]));replacement.write_bytes(png([(255,255,0,255),(255,0,255,255)]));blue_bytes=blue.read_bytes();replacement_bytes=replacement.read_bytes()
        run(core,"new",source,"ScenePNG","Root",10)
        for id,path,x,y in [("Left","Atlas.png",-100,0),("Right","Atlas.png",0,0),("Missing","Missing.png",0,90)]:run(core,"set-region",source,source,id,id,"Root","Art/"+path,x,y,0,75,65)
        run(core,"new-mesh-triangle",source,source,"Blue","Blue","Art/Blue.png","Root",60,-42,140,-42,100,42)
        run(core,"set-atlas-rect",source,source,"Left",0,0,1,1);run(core,"set-atlas-rect",source,source,"Right",1,0,1,1)
        run(core,"add-clip",source,source,"Move",1)
        for t,x in [(0,0),(.5,0),(1,40)]:run(core,"set-key",source,source,"Move","Root",t,x,0,0)
        for t,a in [(0,0),(.5,128/255)]:run(core,"set-tint-key",source,source,"Move",0,"Blue",t,2,"linear","native",0,0,0,a)
        run(core,"enable-asset-catalog",source,source);exact=source.read_bytes()
        if args.ui:
            frames=[f/n for n in ("BG.bmp","All.bmp","Moved.bmp","Updated.bmp","Off.bmp")]
            print(run(args.ui.resolve(),source,replacement,*frames).strip())
            bg,all_,moved,updated,off=map(pixels,frames);counts=[0]*5;red_x=[];moved_x=[];green_x=[];yellow_x=[];magenta_x=[]
            red=b"\x00\x00\xff";green=b"\x00\xff\x00";yellow=b"\x00\xff\xff";magenta=b"\xff\x00\xff";solid=bytes.fromhex("654630")
            for y in range(110,550):
                for x in range(10,815):
                    a=all_(x,y);m=moved(x,y);u=updated(x,y);o=off(x,y)
                    if a==red:red_x.append(x)
                    if a==green:green_x.append(x)
                    if m==red:moved_x.append(x)
                    if u==yellow:yellow_x.append(x)
                    if u==magenta:magenta_x.append(x)
                    if blended_match(a,bg(x,y),(255,0,0),128*128/255**2):counts[0]+=1
                    if a==solid:counts[1]+=1
                    if u==red or u==green:counts[2]+=1
                    if o==yellow or o==magenta:counts[3]+=1
                    if o==solid:counts[4]+=1
            assert min(map(len,(red_x,green_x,moved_x,yellow_x,magenta_x)))>100
            assert sum(green_x)/len(green_x)>sum(red_x)/len(red_x)+30
            assert sum(moved_x)/len(moved_x)>sum(red_x)/len(red_x)+30
            assert counts[0]>200 and counts[1]>100 and counts[2]==0 and counts[3]==0 and counts[4]>100,counts
            assert source.read_bytes()==exact and blue.read_bytes()==blue_bytes and replacement.read_bytes()==replacement_bytes and atlas.read_bytes()==replacement_bytes
            print("Actual scene atlas red/green, moved red, changed yellow/magenta",*[len(q) for q in (red_x,green_x,moved_x,yellow_x,magenta_x)],"mesh alpha/background fallback",counts)
if __name__=="__main__":main()
