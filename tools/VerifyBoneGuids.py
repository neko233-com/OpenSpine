"""Actual native GUID migration/resolve/refactor/permutation, renderer and runtime export."""
from pathlib import Path
import argparse
import tempfile
import json
from VerifyDrawOrder import ROOT,run
from VerifyGlassFrames import pixels

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("core",type=Path);p.add_argument("--ui",type=Path,required=True);a=p.parse_args();core=a.core.resolve()
    with tempfile.TemporaryDirectory(dir=ROOT/"build",prefix="bone-guids-") as temp:
        d=Path(temp).relative_to(ROOT);source=d/"Source.spx";source.write_bytes((ROOT/"tests/fixtures/OriginalTargetIk.spx").read_bytes());native=d/"Native.spx"
        run(core,"import-editor-project",source,native);original=native.read_bytes();assert original.startswith(b"SPX\t26\n")
        first,second=[d/x for x in ("First.spx","Second.spx")];run(core,"enable-bone-guids",native,first);run(core,"enable-bone-guids",native,second);exact=first.read_bytes();assert exact==second.read_bytes() and exact.startswith(b"SPX\t27\n")
        rows=[row.split("\t") for row in run(core,"inspect-bone-guids",first).splitlines()];assert len(rows)==6;ids=[row[0] for row in rows];assert len(set(ids))==6 and all(len(x)==32 for x in ids)
        guid=ids[1];renamed=d/"Renamed.spx";run(core,"rename-bone-guid",first,renamed,guid,"Root","RenamedRoot")
        changed=renamed.read_bytes();run(core,"rename-bone-guid",renamed,renamed,guid,"Root","Wrong",success=False);assert renamed.read_bytes()==changed
        reordered=d/"Reordered.spx";order=[ids[i] for i in (0,4,5,1,2,3)]
        run(core,"reorder-bones",renamed,reordered,*order);after=reordered.read_bytes()
        run(core,"reorder-bones",reordered,reordered,ids[1],ids[0],*order[2:],success=False);assert reordered.read_bytes()==after
        assert run(core,"resolve-bone-guid",reordered,guid).strip().split("\t")[:3]==[guid,"3","RenamedRoot"]
        payload=d/"Rig.spxr";manifest=d/"Resources.json";run(core,"export-runtime",reordered,payload);run(core,"export-resources",reordered,manifest)
        report=json.loads(manifest.read_bytes());assert report["bones"][3]["guid"]==guid and report["bones"][3]["name"]=="RenamedRoot" and payload.read_bytes()[76:].startswith(b"SPX\t27\n")
        output=d/"Saved.spx";frames=[d/x for x in ("Before.bmp","After.bmp","Undo.bmp")];print(run(a.ui.resolve(),native,output,*frames).strip())
        assert output.read_bytes()==after and native.read_bytes()==original
        before,after_frame,undo=map(pixels,frames)
        # Bone geometry and selection stay in the same scene coordinates;
        # the hierarchy/Inspector text and GUID order change outside this ROI.
        changed_pixels=sum(before(x,y)!=after_frame(x,y) for y in range(115,690) for x in range(10,905));undo_pixels=sum(before(x,y)!=undo(x,y) for y in range(115,690) for x in range(10,905))
        assert changed_pixels==0 and undo_pixels==0,(changed_pixels,undo_pixels)
        print("Actual native scene preserves identical geometry and selected bone pixels across GUID rename/reorder/Undo")
if __name__=="__main__":main()
