"""Actual native logical slot selection/hide and GPU overlap/wrap/save/Undo."""
from __future__ import annotations
import argparse
from pathlib import Path
import tempfile
from VerifyDrawOrder import ROOT,run,source_text
from VerifyGlassFrames import pixels


def visible(core, path, *args):
    return [row.split("\t")[1] for row in run(core,"inspect-visible",path,*args).splitlines()]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("core",type=Path)
    p.add_argument("--ui",type=Path)
    args=p.parse_args();core=args.core.resolve()
    (ROOT/"build").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="slot-group-",dir=ROOT/"build") as temp:
        f=Path(temp).relative_to(ROOT)
        source,group,keyed,reset=[f/n for n in ("Source.spx","Group.spx","Keyed.spx","Reset.spx")]
        source.write_bytes(source_text().encode("utf-8"));run(core,"add-clip",source,source,"Move",1)
        original=source.read_bytes()
        run(core,"set-slot-group",source,group,"Slot","Region","Region","Mesh")
        assert visible(core,group)==["Region"]
        before=group.read_bytes();assert before.startswith(b"SPX\t13\n")
        run(core,"set-attachment-key",group,keyed,"Move",.5,"Slot","Mesh")
        run(core,"set-attachment-key",keyed,keyed,"Move",.75,"Slot","")
        expected=keyed.read_bytes()
        for time,ids in [(.49,["Region"]),(.5,["Mesh"]),(.749,["Mesh"]),(.75,[]),(1,[])]:
            assert visible(core,keyed,"Move",time)==ids
        for verb,extra in [
            ("remove-slot-group",["Slot"]),
            ("remove-mesh",["Mesh"]),
            ("set-slot-group",["Slot","Region","Region"]),
            ("set-attachment-key",["Move",.6,"Slot","Missing"]),
        ]:
            run(core,verb,keyed,keyed,*extra,success=False)
            assert keyed.read_bytes()==expected
        run(core,"remove-attachment-key",keyed,reset,"Move",.75,"Slot")
        run(core,"remove-attachment-key",reset,reset,"Move",.5,"Slot")
        assert reset.read_bytes()==before
        run(core,"remove-slot-group",reset,reset,"Slot")
        assert reset.read_bytes()==original and source.read_bytes()==original
        print("native exact one active/hidden, frame boundaries, unsafe group/member deletion/rebinding protected, prior bytes restored")
        if args.ui:
            saved=f/"Saved.spx";frames=[f/n for n in ("Before.bmp","Active.bmp","Hide.bmp","Wrap.bmp","Undo.bmp")]
            print(run(args.ui.resolve(),group,saved,*frames).strip())
            assert saved.read_bytes()==expected
            a,b,hidden,wrap,undo=map(pixels,frames)
            region=bytes.fromhex("654630");mesh=bytes.fromhex("9b5e76")
            changed=[(x,y) for y in range(140,550) for x in range(10,780) if a(x,y)==region and b(x,y)==mesh]
            assert len(changed)>1000,len(changed)
            assert all(hidden(x,y)!=region and hidden(x,y)!=mesh and wrap(x,y)==region and undo(x,y)==region for x,y in changed)
            assert group.read_bytes()==before and source.read_bytes()==original
            print("Actual logical slot overlapping fill pixels",len(changed),"switched then hidden; exact wrap/Undo restoration, saved CLI-identical")


if __name__=="__main__":
    main()
