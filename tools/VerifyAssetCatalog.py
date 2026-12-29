"""SPX/17 stable GUID catalog and guarded metadata refactor; tiny external move."""
from __future__ import annotations
import argparse
import hashlib
from pathlib import Path
import struct
import tempfile
import zlib
from VerifyDrawOrder import ROOT,run
from VerifyGlassFrames import pixels

def png_bytes():
    def chunk(kind,data):
        return struct.pack(">I",len(data))+kind+data+struct.pack(">I",zlib.crc32(kind+data)&0xffffffff)
    return b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",2,1,8,6,0,0,0))+chunk(b"IDAT",zlib.compress(b"\x00\xff\x00\x00\xff\x00\xff\x00\xff"))+chunk(b"IEND",b"")

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("core",type=Path);p.add_argument("--ui",type=Path)
    args=p.parse_args();core=args.core.resolve()
    with tempfile.TemporaryDirectory(prefix="asset-catalog-",dir=ROOT/"build") as temp:
        f=Path(temp).relative_to(ROOT);old=f/"Art"/"Atlas.png";old.parent.mkdir();old.write_bytes(png_bytes());digest=hashlib.sha256(old.read_bytes()).hexdigest()
        other=f/"Art"/"Other.png";other.write_bytes(png_bytes())
        source,catalog,moved,copy,rejected=[f/n for n in ("Legacy.spx","Catalog.spx","Moved.spx","Copy.spx","Reject.spx")]
        run(core,"new",source,"Catalog","Root",60)
        run(core,"set-region",source,source,"Region","Region","Root","Art/Atlas.png",-70,0,0,80,80)
        run(core,"new-mesh-triangle",source,source,"Mesh","Mesh","Art/Atlas.png","Root",20,-40,100,-40,50,40)
        run(core,"set-atlas-rect",source,source,"Region",0,0,1,1)
        run(core,"set-atlas-rect",source,source,"Mesh",1,0,1,1)
        initial=source.read_bytes();run(core,"enable-asset-catalog",source,catalog)
        exact=catalog.read_bytes();assert exact.startswith(b"SPX\t17\n") and source.read_bytes()==initial
        rows=[r.split("\t") for r in run(core,"inspect-assets",catalog).splitlines()];rev=int(rows[0][1]);guid=rows[1][1]
        assert len(guid)==32 and rows[1][2]=="Art/Atlas.png" and {tuple(r[1:]) for r in rows[2:]}=={("Region",guid),("Mesh",guid)}
        run(core,"roundtrip",catalog,copy);assert copy.read_bytes()==exact
        run(core,"register-asset",catalog,catalog,"11111111111111111111111111111111","Art/Other.png",rev)
        exact=catalog.read_bytes();rev+=1
        plan=run(core,"plan-asset-refactor",catalog,guid,rev,"Art/Atlas.png","Moved/Atlas.png")
        assert "binding\tRegion" in plan and "binding\tMesh" in plan and catalog.read_bytes()==exact and old.is_file()
        for args_bad in [(rev-1,"Art/Atlas.png","Moved/Atlas.png"),(rev,"Wrong.png","Moved/Atlas.png"),(rev,"Art/Atlas.png","../Atlas.png"),(rev,"Art/Atlas.png","art/other.png")]:
            run(core,"rename-asset-reference",catalog,rejected,guid,*args_bad,success=False);assert not rejected.exists()
        run(core,"rename-asset-reference",catalog,moved,guid,rev,"Art/Atlas.png","Moved/Atlas.png")
        assert catalog.read_bytes()==exact and source.read_bytes()==initial and old.is_file()
        destination=f/"Moved"/"Atlas.png";destination.parent.mkdir();assert not destination.exists();old.rename(destination)
        assert not old.exists() and hashlib.sha256(destination.read_bytes()).hexdigest()==digest
        lookup=run(core,"resolve-asset",moved,guid);assert "Moved/Atlas.png" in lookup and "binding\tRegion" in lookup and "binding\tMesh" in lookup
        assert run(core,"inspect-atlas-rects",moved)==run(core,"inspect-atlas-rects",catalog)
        print("Exact shared canonical GUID across two attachment IDs, stale/path/case alias refused, metadata-only plan/rename and explicit external tiny PNG move preserved SHA-256")
        if args.ui:
            # Deliberately reorder the two synthetic asset manifest rows to
            # prove selection ID is independent of the row ordinal.
            lines=moved.read_text().splitlines();indices=[i for i,r in enumerate(lines) if r.startswith("asset\t")]
            assert len(indices)==2;lines[indices[0]],lines[indices[1]]=lines[indices[1]],lines[indices[0]]
            moved.write_text("\n".join(lines)+"\n");run(core,"validate",moved);ui_exact=moved.read_bytes()
            frames=[f/n for n in ("Browser.bmp","Region.bmp","Mesh.bmp")]
            print(run(args.ui.resolve(),moved,guid,*frames).strip())
            region,mesh=map(pixels,frames[1:]);red=bytes.fromhex("0000ff");green=bytes.fromhex("00ff00")
            r=sum(region(x,y)==red for y in range(120,650) for x in range(10,930))
            g=sum(mesh(x,y)==green for y in range(120,650) for x in range(10,930))
            assert r>100 and g>100,(r,g)
            assert moved.read_bytes()==ui_exact and hashlib.sha256(destination.read_bytes()).hexdigest()==digest and not (destination.parent/"Renamed.png").exists()
            print("Actual browser filtering and GUID refactor/Undo; shared atlas selected crops red",r,"green",g,"pixels")
if __name__=="__main__":main()
