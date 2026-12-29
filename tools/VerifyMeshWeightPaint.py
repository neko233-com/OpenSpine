"""Actual native selected weighted mesh brush and actual heat-map pixel proof."""
from pathlib import Path
import argparse
import tempfile
from VerifyDrawOrder import ROOT,run
from VerifyTexturePreview import png,COLORS
from VerifyGlassFrames import pixels

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("core",type=Path);p.add_argument("--ui",type=Path,required=True);a=p.parse_args();core=a.core.resolve()
    with tempfile.TemporaryDirectory(dir=ROOT/"build",prefix="mesh-weight-paint-") as temp:
        d=Path(temp).relative_to(ROOT);source=d/"Mesh.spx"
        run(core,"new",source,"Drag","Root",20)
        for b in ["One","Two"]:run(core,"add-bone",source,source,b,"Root",0,0,0,10)
        run(core,"add-clip",source,source,"Move",1)
        run(core,"new-mesh-triangle",source,source,"Mesh","Triangle","Art/T.png","Root",-70,-70,100,-70,-20,100)
        run(core,"set-vertex-weights",source,source,"Mesh",0,"Two",300000,"Root",400000,"One",300000)
        art=d/"Art";art.mkdir();texture=art/"T.png";texture.write_bytes(png());original=source.read_bytes()
        frames=[d/x for x in ("Before.bmp","Preview.bmp","Commit.bmp","Undo.bmp")];out=d/"Saved.spx"
        print(run(a.ui.resolve(),source,*frames,out).strip());run(core,"validate",out)
        def mask(f):
            at=pixels(f);return {(x,y):at(x,y) for y in range(110,700) for x in range(10,940) if at(x,y)[1]==32 and at(x,y)[0]+at(x,y)[2]==255}
        before,preview,commit,undo=map(mask,frames)
        changed=sum(before.get(p)!=preview.get(p) for p in set(before)|set(preview));assert changed>=80,(changed,len(before))
        assert preview==commit,(len(preview),len(commit))
        assert before==undo and source.read_bytes()==original and texture.read_bytes()==png()
        assert out.read_bytes()!=original
        print("Actual heatmap mask",len(before),"preview changed pixels",changed,"preview equals commit, Undo exact")
if __name__=="__main__":main()
