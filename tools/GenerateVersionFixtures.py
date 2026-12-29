"""Generate tiny canonical native SPX/1-26 fixture corpus from the frozen pre-GUID CLI.
Run only for intentional fixture refresh. The golden files are independent synthetic models.
"""
from pathlib import Path
import argparse
import shutil
import tempfile
from VerifyDrawOrder import ROOT,run,source_text
from VerifyAtlasRect import fixture as atlas_rect_fixture,png as rect_png
from VerifyAtlasFrame import TEXT as atlas_frame_text,image as frame_png
from VerifySampledCurve import SOURCE as sampled_curve
from VerifySampledDeform import SECTION as sampled_deform_section
from VerifySourceMesh import SOURCE as source_mesh

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("baseline",type=Path);p.add_argument("output",type=Path);a=p.parse_args();core=a.baseline.resolve();dest=a.output.resolve()
    assert not dest.exists(),dest
    with tempfile.TemporaryDirectory(dir=ROOT/"build",prefix="version-fixtures-") as temp:
        d=Path(temp).relative_to(ROOT);(d/"Art").mkdir();v={i:d/f"V{i:02}.spx" for i in range(1,27)}
        def write(n,src):v[n].write_bytes((ROOT/src).read_bytes())
        def edit(n,prior,*args):run(core,args[0],v[prior],v[n],*args[1:])
        def source(n,text):
            original=d/f"Original{n}.spx";original.write_text(text);run(core,"import-editor-project",original,v[n])
        write(1,"examples/ClockworkBird.spx");write(2,"examples/ClockworkBirdRegions.spx")
        v[3].write_text(source_text())
        edit(4,1,"set-ik","Aim","Wing","Feather",70,30,1)
        source(5,'{"format":"spine-editor-x-project","version":1,"skeletons":[{"name":"Profile","assetRoot":"Art","document":{"skeleton":{"spine":"4.3","images":"Images"},"bones":[{"name":"Root","length":1}]}}]}')
        edit(6,1,"set-step","Flap","Wing",0,4)
        edit(7,3,"set-draw-order","Mesh","Region")
        v8base=d/"V8Base.spx";v8base.write_bytes(atlas_rect_fixture());(d/"Art/Atlas.png").write_bytes(rect_png());run(core,"set-atlas-rect",v8base,v[8],"Region",0,0,16,16)
        edit(9,1,"set-curve","Flap","Wing",0,"rotation",0.2,-20,0.8,50)
        source(10,sampled_curve)
        edit(11,1,"set-event-definition","Ping",0,0,"event")
        clipbase=d/"ClipBase.spx";run(core,"add-clip",v[3],clipbase,"Move",1)
        run(core,"set-draw-key",clipbase,v[12],"Move",0,"Mesh","Region")
        run(core,"set-slot-group",v[3],v[13],"Logical","Region","Region","Mesh")
        source(14,source_mesh.replace('"path":"Art/Mesh.png"','"path":"Art/Mesh.png","hull":3,"edges":[0,2,2,4,4,0],"width":128,"height":64'))
        source(16,source_mesh.replace('"bones":{"Three"',sampled_deform_section))
        curve=run(core,"inspect-deform-curves",v[16]).strip().split("\t")
        run(core,"remove-deform-curve",v[16],v[15],curve[0],curve[1],.25)
        edit(17,3,"enable-asset-catalog")
        edit(18,13,"enable-native-skins")
        edit(19,3,"set-tint",0,"Region","FF8080FF")
        edit(20,1,"set-bone-scale","Wing",1.5,1)
        edit(21,1,"set-bone-shear","Wing",15,0)
        run(core,"set-clipping",v[3],v[22],"Mask","Mask","Root",0,"-","-","Region",-10,-10,10,-10,10,10,-10,10)
        (d/"Art/Atlas.png").write_bytes(frame_png());(d/"Art/Sheet.atlas").write_text(atlas_frame_text)
        run(core,"bind-atlas-region",v[3],v[23],"Art/Sheet.atlas","Region","Part")
        run(core,"new",v[24],"Limbs","Pelvis",5)
        for b,parent,x,length in [("Left","Pelvis",-50,40),("Right","Pelvis",50,40),("LeftChild","Left",40,40),("RightChild","Right",40,40)]:run(core,"add-bone",v[24],v[24],b,parent,x,0,0,length)
        run(core,"set-ik",v[24],v[24],"LeftAim","Left","LeftChild",-10,40,1);run(core,"set-ik",v[24],v[24],"RightAim","Right","RightChild",90,-40,-1)
        edit(25,4,"set-ik-mix","Aim",0.5)
        source(26,(ROOT/"tests/fixtures/OriginalTargetIk.spx").read_text())
        for n,file in v.items():
            data=file.read_bytes();assert data.startswith(f"SPX\t{n}\n".encode()),(n,data[:30])
            copy=d/"Round.spx";run(core,"roundtrip",file,copy);assert copy.read_bytes()==data
        dest.mkdir(parents=True)
        for file in v.values():shutil.copy2(file,dest/file.name)
        print("Generated 26 tiny independent exact baseline fixtures",sum(f.stat().st_size for f in dest.glob("*.spx")),"bytes")
if __name__=="__main__":main()
