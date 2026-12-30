"""Native stepped draw-order source offset migration and actual overlap/save/wrap."""
from __future__ import annotations
import argparse
from pathlib import Path
import tempfile
from VerifyDrawOrder import ROOT, run, source_text
from VerifyGlassFrames import pixels

SOURCE='{"format":"spine-editor-x-project","version":1,"skeletons":[{"name":"Order","document":{"skeleton":{"spine":"4.3"},"bones":[{"name":"Root"}],"slots":[{"name":"A","bone":"Root","attachment":"A"},{"name":"B","bone":"Root","attachment":"B"},{"name":"C","bone":"Root","attachment":"C"}],"skins":[{"name":"default","attachments":{"A":{"A":{"type":"region","path":"Art/A.png","width":20,"height":20}},"B":{"B":{"type":"region","path":"Art/B.png","width":20,"height":20}},"C":{"C":{"type":"region","path":"Art/C.png","width":20,"height":20}}}}],"animations":{"Layers":{"drawOrder":[{"time":0.5,"offsets":[{"slot":"A","offset":2}]},{"time":1}]}}}}]}'


def order(core,path,clip,time):
    return [line.split("\t")[1] for line in run(core,"inspect-draw-at",path,clip,time).splitlines()]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("core",type=Path)
    p.add_argument("--ui",type=Path)
    args=p.parse_args()
    core=args.core.resolve()
    (ROOT/"build").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="animated-order-",dir=ROOT/"build") as temp:
        f=Path(temp).relative_to(ROOT)
        source,target,copy,bad=[f/n for n in ("Source.spx","Native.spx","Copy.spx","Invalid.spx")]
        source.write_text(SOURCE);run(core,"import-editor-project",source,target)
        data=target.read_bytes();assert data.startswith(b"SPX\t12\n")
        for t,want in [(.49,["A","B","C"]),(.5,["B","C","A"]),(.999,["B","C","A"]),(1,["A","B","C"])]:
            assert order(core,target,"Layers",t)==want
        run(core,"roundtrip",target,copy);assert copy.read_bytes()==data
        for offsets in ['{"slot":"A","offset":1},{"slot":"B","offset":0}', '{"slot":"B","offset":1},{"slot":"A","offset":0}', '{"slot":"A","offset":3}']:
            bad.write_text(SOURCE.replace('{"slot":"A","offset":2}',offsets))
            run(core,"import-editor-project",bad,target,success=False)
            assert target.read_bytes()==data
        run(core,"set-draw-key",target,target,"Layers",.5,"A","A","C",success=False)
        assert target.read_bytes()==data and source.read_text()==SOURCE
        print("native source offsets exact boundaries/setup reset and invalid permutation/collision/order refused")
        # Native synthetic overlapping region and rigid-weight mesh.
        overlap,keyed,reset=[f/n for n in ("Overlap.spx","Keyed.spx","Reset.spx")]
        overlap.write_bytes(source_text().encode("utf-8"));run(core,"add-clip",overlap,overlap,"Move",1)
        before=overlap.read_bytes()
        run(core,"move-draw-key",overlap,keyed,"Move",.5,"Region","later")
        captured=keyed.read_bytes()
        assert order(core,keyed,"Move",.49)==["Region","Mesh"] and order(core,keyed,"Move",.5)==["Mesh","Region"]
        run(core,"remove-draw-key",keyed,reset,"Move",.5);assert reset.read_bytes()==before
        if args.ui:
            saved=f/"Saved.spx";frames=[f/n for n in ("Before.bmp","Key.bmp","Wrap.bmp","Undo.bmp")]
            print(run(args.ui.resolve(),overlap,saved,*frames).strip())
            assert saved.read_bytes()==captured
            a,b,wrap,undo=map(pixels,frames);lower=bytes.fromhex("704659");upper=bytes.fromhex("5E663B")
            changed=[(x,y) for y in range(140,550) for x in range(10,780) if a(x,y)==lower and b(x,y)==upper]
            assert len(changed)>1000,len(changed)
            assert all(wrap(x,y)==lower and undo(x,y)==lower for x,y in changed)
            assert overlap.read_bytes()==before
            print("Actual overlapping fill pixels",len(changed),"switched, exact wrap and Undo restoration; saved byte-identical to CLI key")


if __name__=="__main__":
    main()
