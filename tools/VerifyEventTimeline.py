"""Native event definitions, payload inheritance, interval dispatch, and actual editor lane."""
from __future__ import annotations
import argparse
import base64
from pathlib import Path
import tempfile
from VerifyDrawOrder import ROOT, run
from VerifyGlassFrames import pixels

SOURCE = '{"format":"spine-editor-x-project","version":1,"skeletons":[{"name":"Events","document":{"skeleton":{"spine":"4.3"},"bones":[{"name":"Root"}],"events":{"Hit":{"int":-2147483648,"float":2.5,"string":"default"},"Start":{}},"animations":{"Only":{"events":[{"name":"Start"},{"time":0.3,"name":"Hit"},{"time":0.3,"name":"Hit","int":2147483647,"string":""},{"time":1,"name":"Hit","float":0}]}}}}]}'


def events(core,path,clip,start,end,wraps):
    rows=[line.split("\t") for line in run(core,"events-between",path,clip,start,end,wraps).splitlines()]
    return [(int(row[0]),row[1],float(row[2]),row[3],int(row[4]),float(row[5]),base64.b64decode(row[6]).decode()) for row in rows]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("core",type=Path)
    p.add_argument("--ui",type=Path)
    args=p.parse_args()
    core=args.core.resolve()
    (ROOT/"build").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="event-timeline-",dir=ROOT/"build") as temp:
        f=Path(temp).relative_to(ROOT)
        source,out,copy,invalid=[f/n for n in ("Source.spx","Native.spx","Copy.spx","Invalid.spx")]
        source.write_text(SOURCE)
        run(core,"import-editor-project",source,out)
        data=out.read_bytes();assert data.startswith(b"SPX\t11\n")
        run(core,"roundtrip",out,copy);assert copy.read_bytes()==data
        first=events(core,out,"Only",-1,.5,0)
        assert [row[3] for row in first]==["Start","Hit","Hit"]
        assert [row[1] for row in first]==["Event_0_0","Event_0_1","Event_0_2"]
        assert first[1][4:]==(-2147483648,2.5,"default")
        assert first[2][4:]==(2147483647,2.5,"")
        wrap=events(core,out,"Only",.75,.5,1)
        assert [(row[0],row[3]) for row in wrap]==[(0,"Hit"),(1,"Start"),(1,"Hit"),(1,"Hit")]
        assert wrap[0][4:]==(-2147483648,0,"default")
        assert not events(core,out,"Only",.5,.5,0)
        run(core,"events-between",out,"Only",.75,.5,0,success=False)
        for verb,extra in [
            ("remove-event-definition",["Hit"]),
            ("set-event-key",["Bad","Only",.25,"Missing",0,0,0,""]),
            ("set-event-key",["Bad","Only",.25,"Hit",0,1,0,""]),
        ]:
            run(core,verb,out,out,*extra,success=False)
            assert out.read_bytes()==data
        invalid.write_text(SOURCE.replace('"string":"default"','"string":"default","audio":"Sound.ogg"'))
        run(core,"import-editor-project",invalid,out,success=False)
        assert source.read_text()==SOURCE and out.read_bytes()==data
        # Native authored event with exact explicit payload.
        run(core,"set-event-definition",out,copy,"Custom",12,3.25,"你好\ncue")
        run(core,"set-event-key",copy,copy,"CustomKey","Only",.75,"Custom",0,0,0,"")
        authored=events(core,copy,"Only",.5,.75,0)[0]
        assert authored[1]=="CustomKey" and abs(authored[2]-.75)<1e-12 and authored[3]=="Custom" and authored[4]==12 and abs(authored[5]-3.25)<1e-12 and authored[6]=="你好\ncue",authored
        print("native source event-only clip, default/explicit override, same-time duplicate order, forward/wrap exact and failed output unchanged")
        if args.ui:
            sample=Path("examples/ClockworkBird.spx");initial=sample.read_bytes()
            frames=[f/n for n in ("Before.bmp","Event.bmp","Undo.bmp")]
            print(run(args.ui.resolve(),sample,*frames).strip())
            a,b,undo=map(pixels,frames)
            coordinates=[(x,y) for y in range(650,775) for x in range(10,1260)]
            changed=sum(a(x,y)!=b(x,y) for x,y in coordinates)
            restored=sum(a(x,y)!=undo(x,y) for x,y in coordinates)
            assert changed>1500 and restored<changed//5,(changed,restored)
            assert sample.read_bytes()==initial
            print("Actual event lane pixels changed",changed,"Undo residual",restored,"(model exact, source unchanged)")


if __name__=="__main__":
    main()
