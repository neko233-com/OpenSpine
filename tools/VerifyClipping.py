"""Actual GPU convex clipping with preserved UV/alpha, hidden end, native authoring and exact Undo."""
from __future__ import annotations
import argparse
from pathlib import Path
import tempfile
from VerifyDrawOrder import ROOT,run
from VerifyGlassFrames import pixels
from VerifySceneTextures import png
from VerifyTint import blended_match

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("core",type=Path);p.add_argument("--ui",type=Path);args=p.parse_args();core=args.core.resolve()
    with tempfile.TemporaryDirectory(prefix="clipping-",dir=ROOT/"build") as temp:
        f=Path(temp).relative_to(ROOT);source,target,copy,saved,rejected,bad=[f/n for n in ("Source.spx","Native.spx","Copy.spx","Saved.spx","Reject.spx","Bad.spx")]
        text=(ROOT/"tests/Clipping.test.wang").read_text().split('return r#"',1)[1].split('"#;',1)[0];source.write_text(text)
        art=f/"Art";art.mkdir();assets={"Atlas.png":png([(255,0,0,255),(0,255,0,255)]),"Blue.png":png([(0,0,255,128)]),"Outside.png":png([(255,255,0,255)])}
        for name,data in assets.items():(art/name).write_bytes(data)
        run(core,"import-editor-project",source,target);exact=target.read_bytes();assert exact.startswith(b"SPX\t22\n")
        row=run(core,"inspect-clipping",target).strip().split("\t");assert row[:6]==["Mask","Convex","Root","2","End","FF8800FF"],row
        assert len(run(core,"inspect-visible",target,"Move",0).splitlines())==4
        assert len(run(core,"inspect-visible",target,"Move",.5).splitlines())==5
        run(core,"roundtrip",target,copy);assert copy.read_bytes()==exact
        run(core,"set-clipping",target,copy,"Mask","Convex","Root",2,"End","FF8800FF","-",-95,-140,0,-140,0,50,-100,50)
        for invalid in (text.replace('"inverse":false','"inverse":true'),text.replace('"vertexCount":4','"vertexCount":3'),text.replace('"end":"End"','"end":"Unknown"')):
            bad.write_text(invalid);run(core,"import-editor-project",bad,rejected,success=False);assert not rejected.exists()
        print("Native source clipping stable identity/end/hidden active slots, exact roundtrip and guards")
        if args.ui:
            frames=[f/n for n in ("Hidden.bmp","Active.bmp","Edited.bmp","Undo.bmp","Clear.bmp")]
            print(run(args.ui.resolve(),target,saved,*frames).strip())
            assert saved.read_bytes()==copy.read_bytes() and target.read_bytes()==exact
            h,a,e,u,c=map(pixels,frames);red=b"\x00\x00\xff";green=b"\x00\xff\x00";yellow=b"\x00\xff\xff";colors=[red,green,yellow];counts=[[0]*4 for _ in range(5)];changed=0;undo=0;yellow_mismatch=0
            checker=[bytes.fromhex("24201e"),bytes.fromhex("302b28")];alpha=128*128/255**2
            def blue(v):return any(blended_match(v,bg,(255,0,0),alpha) for bg in checker)
            for y in range(110,550):
                for x in range(10,815):
                    values=[p(x,y) for p in (h,a,e,u,c)]
                    for i,v in enumerate(values):
                        for k,col in enumerate(colors):counts[i][k]+=v==col
                        counts[i][3]+=blue(v)
                    if values[0]!=values[2] and ((values[0]==red or values[2]==red) or (blue(values[0]) or blue(values[2]))):changed+=1
                    if (values[0]==red)!=(values[3]==red) or blue(values[0])!=blue(values[3]):undo+=1
                    if any((values[0]==yellow)!=(v==yellow) for v in values[1:4]):yellow_mismatch+=1
            assert counts[0][0]>500 and counts[0][1]==0 and counts[1][1]==0 and counts[3][1]==0 and counts[4][1]>500,counts
            assert counts[0][2]>500 and counts[4][2]>500 and yellow_mismatch==0,(counts,yellow_mismatch)
            assert counts[0][3]>500 and counts[4][3]>counts[0][3]*1.6,(counts,changed,undo)
            assert changed>20 and undo==0,(counts,changed,undo)
            print("Actual mask pixels red/green/yellow/alpha mesh",counts,"changed by vertex edit",changed,"exact Undo and unmasked after hidden end")
        assert source.read_text()==text and target.read_bytes()==exact and all((art/name).read_bytes()==data for name,data in assets.items())
if __name__=="__main__":main()
