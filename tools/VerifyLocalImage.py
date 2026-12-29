"""Strict project-local PNG copy and stable GUID attach, actual native thumbnail/region."""
from pathlib import Path
import argparse, hashlib, struct, tempfile, zlib
from VerifyDrawOrder import ROOT,run
from VerifyGlassFrames import pixels
def png(w,h):
    def chunk(tag,data):
        return struct.pack(">I",len(data))+tag+data+struct.pack(">I",zlib.crc32(tag+data))
    raw=b"".join(b"\x00"+b"".join((b"\xff\x00\xff\xff" if x<w//2 else b"\x00\xff\x00\xff") for x in range(w)) for y in range(h))
    return b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,6,0,0,0))+chunk(b"IDAT",zlib.compress(raw))+chunk(b"IEND",b"")
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("core",type=Path);p.add_argument("--ui",type=Path);a=p.parse_args();core=a.core.resolve()
    with tempfile.TemporaryDirectory(prefix="verified-local-image-",dir=ROOT/"build") as temp:
        d=Path(temp).relative_to(ROOT);project=d/"Source.spx";raw=png(32,16);digest=hashlib.sha256(raw).hexdigest()
        (d/"Input").mkdir();(d/"Art").mkdir();(d/"Input/Source.png").write_bytes(raw)
        run(core,"new",project,"Image","Root",10);run(core,"enable-bone-guids",project,project);run(core,"enable-asset-catalog",project,project);initial=project.read_bytes()
        assert run(core,"verify-local-png",project,"Input/Source.png").strip()==digest+"\t32\t16"
        run(core,"copy-local-png",project,"Input/Source.png","Art/Imported.png",digest)
        copied=d/"Art/Imported.png";assert copied.read_bytes()==raw
        for path in ("../Source.png","/tmp/Source.png","Input/../Art/Imported.png","Input\\Source.png"):
            run(core,"verify-local-png",project,path,success=False)
        (d/"Input/Link.png").symlink_to("Source.png");run(core,"verify-local-png",project,"Input/Link.png",success=False)
        (d/"Link").symlink_to("Input",target_is_directory=True);run(core,"verify-local-png",project,"Link/Source.png",success=False)
        run(core,"copy-local-png",project,"Input/Source.png","Art/Imported.png",digest,success=False);assert copied.read_bytes()==raw
        run(core,"copy-local-png",project,"Input/Source.png","Art/Stale.png","0"*64,success=False);assert not (d/"Art/Stale.png").exists()
        run(core,"copy-local-png",project,"Input/Source.png","Link/Target.png",digest,success=False);assert not (d/"Input/Target.png").exists()
        bad=bytearray(raw);bad[-1]^=1;(d/"Input/Bad.png").write_bytes(bad);run(core,"verify-local-png",project,"Input/Bad.png",success=False)
        bone=run(core,"inspect-bone-guids",project).split("\t")[0]
        guid="1234567890abcdef1234567890abcdef";headless=d/"Headless.spx"
        run(core,"attach-local-png",project,headless,"Art/Imported.png",digest,guid,1,bone,"Region1")
        snapshot=headless.read_bytes();assert guid in snapshot.decode()
        run(core,"attach-local-png",project,headless,"Art/Imported.png",digest,guid,1,bone,"Region1",success=False);assert headless.read_bytes()==snapshot
        run(core,"attach-local-png",headless,d/"Stale.spx","Art/Imported.png",digest,guid,1,bone,"Region2",success=False)
        assert not (d/"Stale.spx").exists()
        if a.ui:
            saved=d/"Saved.spx";thumb=d/"Thumb.bmp";region=d/"Region.bmp";result=run(a.ui.resolve(),project,saved,"Art/Imported.png",thumb,region);print(result.strip())
            _,guid,sha,bone,revision=next(l for l in result.splitlines() if l.startswith("verified-image ")).split();assert sha==digest
            x=d/"Cli.spx";run(core,"attach-local-png",project,x,"Art/Imported.png",digest,guid,revision,bone,"Region1")
            assert x.read_bytes()==saved.read_bytes();run(core,"attach-local-png",project,x,"Art/Imported.png",digest,guid,revision,bone,"Region1",success=False)
            before=x.read_bytes();run(core,"attach-local-png",project,x,"Art/Imported.png","0"*64,guid,revision,bone,"Region1",success=False);assert x.read_bytes()==before
            run(core,"attach-local-png",project,d/"Input/Moved.spx","Art/Imported.png",digest,guid,revision,bone,"Region1",success=False);assert not (d/"Input/Moved.spx").exists()
            for path,roi in [(thumb,(360,565,330,470)),(region,(10,905,115,690))]:
                pixel=pixels(path);a,b,c,e=roi
                counts=[sum(pixel(x,y)==color for x in range(a,b) for y in range(c,e)) for color in (bytes.fromhex("ff00ff"),bytes.fromhex("00ff00"))]
                assert min(counts)>300,counts
                print(path.name,"actual magenta/green texture pixels",counts)
        assert project.read_bytes()==initial and copied.read_bytes()==raw and (d/"Input/Source.png").read_bytes()==raw
        print("strict decoded PNG SHA, no-replace copy, symlink/traversal/malformed/stale refused; source exact")
if __name__=="__main__":main()
