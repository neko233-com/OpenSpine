"""Native skin creation, stable clone/override, guarded deletion and actual UI Save/Undo."""
from __future__ import annotations
import argparse
from pathlib import Path
import tempfile
from VerifyDrawOrder import ROOT,run
from VerifyGlassFrames import pixels

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("core",type=Path);p.add_argument("--ui",type=Path)
    args=p.parse_args();core=args.core.resolve()
    with tempfile.TemporaryDirectory(prefix="skin-author-",dir=ROOT/"build") as temp:
        f=Path(temp).relative_to(ROOT);source,enabled,clone,expected,rejected=[f/n for n in ("Source.spx","Enabled.spx","Clone.spx","Expected.spx","Reject.spx")]
        run(core,"new",source,"SkinAuthor","Root",50)
        run(core,"set-region",source,source,"Region","Region","Root","Art/Atlas.png",-40,0,0,80,80)
        run(core,"new-mesh-triangle",source,source,"Mesh","Mesh","Art/Atlas.png","Root",0,0,80,0,40,80)
        run(core,"add-clip",source,source,"Move",1);run(core,"set-slot-group",source,source,"Body","Region","Region","Mesh")
        run(core,"set-attachment-key",source,source,"Move",.5,"Body","Mesh")
        run(core,"enable-asset-catalog",source,source);original=source.read_bytes()
        run(core,"enable-native-skins",source,enabled);run(core,"clone-skin",enabled,clone,"default","Skin1","Skin1");run(core,"set-active-skin",clone,clone,"Skin1")
        rows=[r.split("\t") for r in run(core,"inspect-skins",clone).splitlines()]
        placeholder=next(r[1] for r in rows if r[0]=="placeholder" and r[3]=="Region")
        geometry=next(r[3] for r in rows if r[0]=="variant" and r[1]=="Skin1" and r[2]==placeholder)
        run(core,"set-region",clone,expected,geometry,"Region","Root","Art/Atlas.png",-40,0,0,85,80)
        run(core,"remove-skin",clone,rejected,"Skin1",success=False);assert not rejected.exists()
        run(core,"remove-skin-placeholder",clone,rejected,placeholder,success=False);assert not rejected.exists()
        run(core,"remove-skin-variant",clone,clone,"Skin1",placeholder);run(core,"clone-skin-variant",clone,clone,"Skin1",placeholder,"default")
        rows2=[r.split("\t") for r in run(core,"inspect-skins",clone).splitlines()];assert any(r==["variant","Skin1",placeholder,geometry] for r in rows2)
        assert source.read_bytes()==original
        print("CLI native enable/clone/override deterministic geometry ID, active skin and referenced placeholder delete refused")
        if args.ui:
            output=f/"Saved.spx";frames=[f/n for n in ("Clone.bmp","Edited.bmp","Undo.bmp")]
            print(run(args.ui.resolve(),source,output,*frames).strip())
            assert output.read_bytes()==expected.read_bytes() and source.read_bytes()==original
            a,b,c=map(pixels,frames);selected=bytes.fromhex("5e663b");changed=0;mismatch=0
            for y in range(140,550):
                for x in range(10,820):
                    if (a(x,y)==selected)!=(b(x,y)==selected):changed+=1
                    if (a(x,y)==selected)!=(c(x,y)==selected):mismatch+=1
            assert changed>100 and mismatch==0,(changed,mismatch)
            print("Actual native cloned region edit",changed,"pixels, Save byte-identical to CLI and exact Undo")
if __name__=="__main__":main()
