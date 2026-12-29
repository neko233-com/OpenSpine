"""Actual native source cubic tint, exact external runtime payload and explicit UI linearization."""
from pathlib import Path
import argparse, json, tempfile, hashlib
from VerifyTint import SOURCE,png,blended_match
from VerifyDrawOrder import ROOT,run
from VerifyGlassFrames import pixels

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("core",type=Path);p.add_argument("--ui",type=Path);args=p.parse_args()
    core=args.core.resolve()
    with tempfile.TemporaryDirectory(prefix="sampled-tint-",dir=ROOT/"build") as temp:
        f=Path(temp).relative_to(ROOT);source,target,copy,bad,refused,wire=[f/n for n in ("Source.spx","Native.spx","Copy.spx","Bad.spx","Reject.spx","Rig.spxr")]
        d=json.loads(SOURCE);doc=d["skeletons"][0]["document"];tracks=doc["animations"]["Move"]["slots"]
        tracks["Body"]["rgba"][0]["curve"]=[.3,1,.7,.8,.3,.8,.7,.8,.3,.1,.7,.2,.3,.5,.7,.5]
        tracks["Overlay"]["alpha"][0]["curve"]=[.3,.2,.7,.2]
        raw=json.dumps(d,separators=(",",":"));source.write_text(raw);art=f/"Art";art.mkdir();texture=art/"White.png";tiny=png();texture.write_bytes(tiny)
        run(core,"import-editor-project",source,target);exact=target.read_bytes();assert exact.startswith(b"SPX\t28\n")
        body=next(r.split("\t")[1] for r in run(core,"inspect",target).splitlines() if r.startswith("region\t"))
        c=run(core,"evaluate-tint",target,body,"Move",.5).split("\t");print("actual sampled color",c)
        assert c[-1].strip()=="112",c
        assert len(run(core,"inspect-tint-curves",target).splitlines())==2
        run(core,"roundtrip",target,copy);assert copy.read_bytes()==exact
        run(core,"set-tint-key",target,refused,"Move",1,"Body",.5,3,"linear","source",0,1,0,.5,success=False);assert not refused.exists()
        run(core,"remove-tint-curve",target,copy,"Move",1,"Body",.25,3);assert len(run(core,"inspect-tint-curves",copy).splitlines())==1
        assert run(core,"evaluate-tint",copy,body,"Move",.5).split("\t")[-1].strip()=="64"
        run(core,"export-runtime",target,wire);data=wire.read_bytes();assert data[:8]==b"SPXRBIN1" and data[76:].startswith(b"SPX\t28\n") and b"tint-curve\t" in data[76:]
        assert hashlib.sha256(data[76:]).hexdigest().encode()==data[12:76]
        for invalid in [raw.replace('"4.3"','"4.2"'),raw.replace('0.3,1,0.7,0.8','0.7,1,0.3,0.8'),raw.replace('0.3,1,0.7,0.8','0.3,2,0.7,0.8')]:
            bad.write_text(invalid);run(core,"import-editor-project",bad,refused,success=False);assert not refused.exists()
        if args.ui:
            frames=[f/n for n in ("Curve.bmp","Linear.bmp","Undo.bmp","Background.bmp")]
            print(run(args.ui.resolve(),target,*frames).strip())
            curve,linear,undo,bg=map(pixels,frames);counts=[0,0];changed=0;mismatch=0
            for y in range(150,550):
                for x in range(10,930):
                    background=bg(x,y)
                     # BMP storage is BGR; asymmetric sampled RGB proves channel order.
                    if blended_match(curve(x,y),background,(61,77,204),128*112/255**2):counts[0]+=1
                    if blended_match(linear(x,y),background,(128,0,128),128*64/255**2):counts[1]+=1
                    if curve(x,y)!=linear(x,y):changed+=1
                    if curve(x,y)!=undo(x,y):mismatch+=1
            assert min(counts)>200 and changed>200 and mismatch==0,(counts,changed,mismatch)
            print("Actual sampled vs linear RGBA native pixels",counts,"changed",changed,"exact viewport Undo")
        assert target.read_bytes()==exact and source.read_text()==raw and texture.read_bytes()==tiny
if __name__=="__main__": main()
