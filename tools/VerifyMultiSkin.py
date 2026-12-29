"""Original multi-skin placeholder/fallback runtime and actual skin GPU selection."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import tempfile
from VerifyDrawOrder import ROOT,run
from VerifyGlassFrames import pixels
SOURCE="""{"format":"spine-editor-x-project","version":1,"skeletons":[{"name":"Skins","document":{"skeleton":{"spine":"4.3"},"bones":[{"name":"Root","length":60}],"slots":[{"name":"Body","bone":"Root","attachment":"Idle"},{"name":"Overlay","bone":"Root","attachment":"Overlay"}],"skins":[{"name":"default","attachments":{"Body":{"Idle":{"type":"region","path":"Art/Idle.png","width":160,"height":160},"Attack":{"type":"region","path":"Art/Attack.png","width":100,"height":100}},"Overlay":{"Overlay":{"type":"region","path":"Art/Overlay.png","x":155,"width":20,"height":20}}}},{"name":"Alternate","attachments":{"Body":{"Idle":{"type":"mesh","path":"Art/Alt.png","uvs":[0,0,1,0,0,1],"triangles":[0,1,2],"vertices":[-80,-80,80,-80,0,80]},"Exclusive":{"type":"region","path":"Art/Exclusive.png","width":60,"height":60}}}}],"animations":{"Move":{"slots":{"Body":{"attachment":[{"time":0.25,"name":"Attack"},{"time":0.5,"name":"Exclusive"},{"time":0.75,"name":null},{"time":1,"name":"Idle"}]}},"drawOrder":[{"time":0.5,"offsets":[{"slot":"Body","offset":1}]},{"time":1}],"attachments":{"Alternate":{"Body":{"Idle":{"deform":[{"time":0.25},{"time":1,"vertices":[20,0]}]}}}}}}}}]}"""
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("core",type=Path);p.add_argument("--ui",type=Path)
    args=p.parse_args();core=args.core.resolve()
    with tempfile.TemporaryDirectory(prefix="multi-skin-",dir=ROOT/"build") as temp:
        f=Path(temp).relative_to(ROOT);source,target,copy,rejected=[f/n for n in ("Source.spx","Native.spx","Copy.spx","Reject.spx")]
        source.write_text(SOURCE);sidecar=source.with_name(source.name+".spineeditorx.json");sidecar.write_bytes(b"synthetic unsupported author state")
        run(core,"import-editor-project",source,rejected,success=False);assert not rejected.exists() and sidecar.read_bytes()==b"synthetic unsupported author state"
        sidecar.unlink();run(core,"import-editor-project",source,target);exact=target.read_bytes();assert exact.startswith(b"SPX\t18\n")
        rows=[r.split("\t") for r in run(core,"inspect-skins",target).splitlines()]
        alt=next(r[1] for r in rows if r[0]=="skin" and r[2]=="Alternate")
        ph={r[3]:r[1] for r in rows if r[0]=="placeholder"}
        variants={(r[1],r[2]):r[3] for r in rows if r[0]=="variant"}
        def visible(skin,time):return [r.split("\t")[1] for r in run(core,"inspect-visible-skin",target,skin,"Move",time).splitlines()]
        assert visible(alt,0)[0]==variants[alt,ph["Idle"]] and visible("default",0)[0]==variants["default",ph["Idle"]]
        assert visible(alt,.25)[0]==variants["default",ph["Attack"]] and len(visible("default",.5))==1
        assert visible(alt,.5)[1]==variants[alt,ph["Exclusive"]] and len(visible(alt,.75))==1
        # Skin/attachment dictionary order is not an identity input.
        reordered=json.loads(SOURCE);skins=reordered["skeletons"][0]["document"]["skins"];skins.reverse()
        for skin in skins:
            for key,value in skin["attachments"].items():
                skin["attachments"][key]=dict(reversed(list(value.items())))
        re_source=f/"Reordered.spx";re_target=f/"ReorderedNative.spx"
        re_source.write_text(json.dumps(reordered,separators=(",",":")))
        run(core,"import-editor-project",re_source,re_target)
        identity_rows=lambda path:sorted(r for r in run(core,"inspect-skins",path).splitlines() if r.startswith(("skin\t","skin-slot\t","placeholder\t","variant\t")))
        assert identity_rows(target)==identity_rows(re_target)
        run(core,"roundtrip",target,copy);assert copy.read_bytes()==exact
        run(core,"set-active-skin",target,copy,alt);active=copy.read_bytes();assert active!=exact
        run(core,"set-skin-key",copy,copy,"Move",.125,"Body","");run(core,"remove-skin-key",copy,copy,"Move",.125,"Body");assert copy.read_bytes()==active
        run(core,"set-skin-key",target,rejected,"Move",.125,"Body",ph["Overlay"],success=False);assert not rejected.exists()
        run(core,"set-active-skin",copy,copy,"default");assert copy.read_bytes()==exact
        assert source.read_text()==SOURCE and target.read_bytes()==exact
        print("Native original multi-skin exact IDs/default fallback/alternate-only hide/draw order and guarded key Undo-equivalent roundtrip")
        if args.ui:
            frames=[f/n for n in ("Base.bmp","Alt.bmp","Fallback.bmp","Exclusive.bmp","Hidden.bmp","Undo.bmp")]
            print(run(args.ui.resolve(),target,*frames).strip())
            a,b,c,d,e,u=map(pixels,frames);region=bytes.fromhex("654630");mesh=bytes.fromhex("704659")
            changed=0;fallback=0;exclusive=0;mismatch=0
            for y in range(140,550):
                for x in range(10,820):
                    if a(x,y)==region and b(x,y)==mesh:changed+=1
                    if c(x,y)==region and b(x,y)!=region:fallback+=1
                    if d(x,y)==region and e(x,y)!=region:exclusive+=1
                    if (a(x,y)==region)!=(u(x,y)==region):mismatch+=1
            assert changed>500 and fallback>100 and exclusive>100 and mismatch==0,(changed,fallback,exclusive,mismatch)
            assert target.read_bytes()==exact and source.read_text()==SOURCE
            print("Actual GPU skin region→mesh",changed,"pixels, default fallback",fallback,"pixels, exclusive hide",exclusive,"pixels, exact Undo")
if __name__=="__main__":main()
