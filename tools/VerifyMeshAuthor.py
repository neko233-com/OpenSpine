"""Exact native mesh topology/weight commands and actual GPU authoring probe."""
from __future__ import annotations
import argparse
from pathlib import Path
import tempfile
from VerifyDrawOrder import ROOT,run
from VerifyGlassFrames import pixels

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("core",type=Path);p.add_argument("--ui",type=Path)
    args=p.parse_args();core=args.core.resolve()
    with tempfile.TemporaryDirectory(prefix="mesh-author-",dir=ROOT/"build") as temp:
        path=Path(temp).relative_to(ROOT)/"Mesh.spx"
        run(core,"new",path,"Author","Root",20)
        for b in ["One","Two","Three"]:run(core,"add-bone",path,path,b,"Root",0,0,0,10)
        run(core,"add-clip",path,path,"Move",1)
        run(core,"set-key",path,path,"Move","Three",0,0,0,0)
        run(core,"set-key",path,path,"Move","Three",1,200,0,0)
        run(core,"new-mesh-triangle",path,path,"Mesh","Triangle","Art/T.png","Root",-70,-70,100,-70,-20,100)
        run(core,"set-vertex-weights",path,path,"Mesh",0,"Two",300000,"Root",400000,"One",300000)
        initial=path.read_bytes()
        for verb,extra in [("set-vertex-weights",["Mesh",0,"Root",1]),("set-vertex-weights",["Mesh",0,"Root",500000,"Root",500000]),("set-mesh-vertex",["Mesh",0,"bad",7,0,0]),("set-mesh-triangle",["Mesh",0,1,1,2]),("remove-mesh-vertex",["Mesh",1])]:
            run(core,verb,path,path,*extra,success=False);assert path.read_bytes()==initial
        tempmesh=path.with_name("Topology.spx")
        run(core,"append-mesh-vertex",path,tempmesh,"Mesh",100,100,1,1,"Three")
        run(core,"set-mesh-triangle",tempmesh,tempmesh,"Mesh",1,1,3,2)
        run(core,"set-vertex-weights",tempmesh,tempmesh,"Mesh",3,"Three",250000,"Two",250000,"One",250000,"Root",250000)
        run(core,"set-mesh-vertex",tempmesh,tempmesh,"Mesh",3,90,90,.5,.5)
        run(core,"remove-mesh-triangle",tempmesh,tempmesh,"Mesh",0)
        run(core,"remove-mesh-vertex",tempmesh,tempmesh,"Mesh",0)
        run(core,"validate",tempmesh)
        result=tempmesh.read_bytes();assert b"triangle\t0\t2\t1" in result and result.count(b"250000")==4
        assert path.read_bytes()==initial
        print("CLI exact arbitrary topology, full 4 influence units, remap and atomic malformed refusal")
        if args.ui:
            frames=[path.with_name(n) for n in ("Before.bmp","After.bmp","Undo.bmp")]
            print(run(args.ui.resolve(),path,*frames).strip())
            a,b,c=map(pixels,frames);color=bytes.fromhex("9b5e76")
            changed=[];mismatch=0
            for y in range(150,550):
                for x in range(250,940):
                    if (a(x,y)==color)!=(b(x,y)==color):changed.append((x,y))
                    if (a(x,y)==color)!=(c(x,y)==color):mismatch+=1
            assert len(changed)>100 and mismatch==0,(len(changed),mismatch)
            assert path.read_bytes()==initial
            print("Actual GPU triangle mask changed",len(changed),"pixels, exact Undo restores mask")
if __name__=="__main__":main()
