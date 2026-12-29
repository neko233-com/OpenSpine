"""Original-shaped default skin alternatives → native slot/step keys and actual frames."""
from __future__ import annotations
import argparse
from pathlib import Path
import tempfile
from VerifyDrawOrder import ROOT,run
from VerifyGlassFrames import pixels

SOURCE='{"format":"spine-editor-x-project","version":1,"skeletons":[{"name":"Switch","document":{"skeleton":{"spine":"4.3"},"bones":[{"name":"Root","length":10}],"slots":[{"name":"Body","bone":"Root","attachment":"Idle"},{"name":"Overlay","bone":"Root","attachment":"Overlay"},{"name":"Blink","bone":"Root","attachment":"Blink"}],"skins":[{"name":"default","attachments":{"Body":{"Idle":{"type":"region","path":"Art/Idle.png","width":40,"height":40},"Attack":{"type":"region","path":"Art/Attack.png","width":40,"height":40}},"Overlay":{"Overlay":{"type":"region","path":"Art/Overlay.png","x":80,"width":10,"height":10}},"Blink":{"Blink":{"type":"region","path":"Art/Blink.png","x":-80,"width":10,"height":10}}}}],"animations":{"Move":{"slots":{"Body":{"attachment":[{"time":0.25,"name":"Attack"},{"time":0.5,"name":null},{"time":0.75,"name":"Idle"}]},"Blink":{"attachment":[{"time":0.5},{"time":0.75,"name":"Blink"}]}},"drawOrder":[{"time":0.5,"offsets":[{"slot":"Body","offset":2}]},{"time":1}]}}}}]}'


def named_visible(core,path,time):
    names={row[1]:row[2] for line in run(core,"inspect",path).splitlines() if (row:=line.split("\t"))[0]=="region"}
    return [names[line.split("\t")[1]] for line in run(core,"inspect-visible",path,"Move",time).splitlines()]


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("core",type=Path);p.add_argument("--ui",type=Path)
    args=p.parse_args();core=args.core.resolve()
    (ROOT/"build").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="source-slot-",dir=ROOT/"build") as temp:
        folder=Path(temp).relative_to(ROOT)
        source,target,copy,bad,rejected=[folder/n for n in ("Source.spx","Native.spx","Copy.spx","Invalid.spx","Rejected.spx")]
        source.write_text(SOURCE)
        sidecar=folder/"Source.spx.spineeditorx.json";companion=b"synthetic unsupported author state";sidecar.write_bytes(companion)
        run(core,"import-editor-project",source,rejected,success=False)
        assert not rejected.exists() and sidecar.read_bytes()==companion and source.read_text()==SOURCE
        sidecar.unlink()
        run(core,"import-editor-project",source,target)
        data=target.read_bytes();assert data.startswith(b"SPX\t13\n") and data.count(b"attachment-key\t")==5
        groups=run(core,"inspect-slot-groups",target).splitlines();assert len(groups)==2
        assert groups[0].split("\t")[0]=="Body" and groups[1].split("\t")==["Blink","Blink","Blink"]
        for t,want in [(0,["Idle","Overlay","Blink"]),(.25,["Attack","Overlay","Blink"]),(.5,["Overlay"]),(.75,["Overlay","Blink","Idle"]),(1,["Idle","Overlay","Blink"])]:
            assert named_visible(core,target,t)==want
        run(core,"roundtrip",target,copy);assert copy.read_bytes()==data
        for bad_source in [
            SOURCE.replace('"name":"Attack"','"name":"Missing"'),
            SOURCE.replace('"name":"Attack"','"name":""'),
            SOURCE.replace('"slot":"Body"','"slot":"Attack"'),
            SOURCE.replace('"name":"default"','"name":"alternate"'),
        ]:
            bad.write_text(bad_source)
            run(core,"import-editor-project",bad,rejected,success=False)
            assert not rejected.exists() and target.read_bytes()==data
        assert source.read_text()==SOURCE
        print("native original-shaped source mapping, promoted logical slots, exact held/null switches, logical draw offsets, companion refusal and original bytes preserved")
        if args.ui:
            frames=[folder/n for n in ("Idle.bmp","Attack.bmp","Hidden.bmp","Restored.bmp","Undo.bmp")]
            print(run(args.ui.resolve(),target,*frames).strip())
            idle,attack,hidden,restored,undo=map(pixels,frames)
            a=bytes.fromhex("5e663b");b=bytes.fromhex("654630")
            changed=[(x,y) for y in range(140,550) for x in range(10,780) if idle(x,y)==a and attack(x,y)==b]
            assert len(changed)>1000,len(changed)
            assert all(hidden(x,y)!=a and hidden(x,y)!=b and restored(x,y)==a and undo(x,y)==b for x,y in changed)
            assert target.read_bytes()==data and source.read_text()==SOURCE
            print("Actual imported region alternative pixels",len(changed),"switched/hidden, restored and exact source-key Undo")


if __name__=="__main__":
    main()
