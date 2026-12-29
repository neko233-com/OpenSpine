"""Original-shaped weighted mesh conversion and actual GPU preview."""
from __future__ import annotations
import argparse
from pathlib import Path
import tempfile
from VerifyDrawOrder import ROOT,run
from VerifyGlassFrames import pixels
SOURCE = """{"format":"spine-editor-x-project","version":1,"skeletons":[{"name":"Mesh","document":{"skeleton":{"spine":"4.3"},"bones":[{"name":"Root","length":10},{"name":"One","parent":"Root"},{"name":"Two","parent":"Root"},{"name":"Three","parent":"Root"}],"slots":[{"name":"Body","bone":"Root","attachment":"Weighted"},{"name":"Region","bone":"Root","attachment":"Region"}],"skins":[{"name":"default","attachments":{"Body":{"Weighted":{"type":"mesh","path":"Art/Mesh.png","uvs":[0,0,1,0,0,1],"triangles":[0,1,2],"vertices":[4,3,-70,-70,0.25,1,-70,-70,0.25,2,-70,-70,0.25,0,-70,-70,0.25,1,0,100,-70,1,1,0,-20,100,1]},"Rigid":{"type":"mesh","path":"Art/Rigid.png","uvs":[0,0,1,0,0,1],"triangles":[0,1,2],"vertices":[-70,-70,100,-70,-20,100]}},"Region":{"Region":{"type":"region","path":"Art/Region.png","x":-200,"width":10,"height":10}}}}],"animations":{"Move":{"bones":{"Three":{"translate":[{"x":0},{"time":1,"x":200}]}},"slots":{"Body":{"attachment":[{"time":0.75,"name":"Rigid"}]}},"drawOrder":[{"time":0.5,"offsets":[{"slot":"Body","offset":1}]}]}}}}]}"""

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("core",type=Path);p.add_argument("--ui",type=Path)
    args=p.parse_args();core=args.core.resolve()
    with tempfile.TemporaryDirectory(prefix="source-mesh-",dir=ROOT/"build") as temp:
        folder=Path(temp).relative_to(ROOT)
        source,target,copy,bad,rejected=[folder/n for n in ["Source.spx","Native.spx","Copy.spx","Bad.spx","Rejected.spx"]]
        source.write_text(SOURCE);sidecar=source.with_name(source.name+".spineeditorx.json");sidecar.write_bytes(b"synthetic author state")
        run(core,"import-editor-project",source,rejected,success=False)
        assert not rejected.exists() and sidecar.read_bytes()==b"synthetic author state"
        sidecar.unlink();run(core,"import-editor-project",source,target)
        exact=target.read_bytes();assert exact.startswith(b"SPX\t13\n") and exact.count(b"250000")==4
        run(core,"roundtrip",target,copy);assert copy.read_bytes()==exact
        for invalid in [SOURCE.replace("0.25,1,-70","0.24,1,-70"),SOURCE.replace("3,-70,-70,0.25,1","1,-70,-70,0.25,1"),SOURCE.replace("0,1,2","0,1,3"),SOURCE.replace('"triangles":[0,1,2]','"hull":4,"triangles":[0,1,2]')]:
            bad.write_text(invalid);run(core,"import-editor-project",bad,rejected,success=False)
            assert not rejected.exists() and target.read_bytes()==exact
        assert source.read_text()==SOURCE
        print("Native weighted/unweighted original-shaped mesh import, exact canonical units, byte roundtrip, malformed and companion refusals")
        if args.ui:
            frames=[folder/n for n in ("Setup.bmp","Motion.bmp","Rigid.bmp")]
            print(run(args.ui.resolve(),target,*frames).strip())
            a,b,c=map(pixels,frames);selected=bytes.fromhex("9b5e76")
            changed=sum((a(x,y)==selected)!=(b(x,y)==selected) for y in range(150,550) for x in range(250,940))
            rigid=sum((b(x,y)==selected)!=(c(x,y)==selected) for y in range(150,550) for x in range(250,940))
            assert changed>100 and rigid>100,(changed,rigid)
            assert source.read_text()==SOURCE and target.read_bytes()==exact
            print("Actual imported weighted GPU mask moved",changed,"pixels; alternate rigid selection changed",rigid,"pixels")
if __name__=="__main__":main()
