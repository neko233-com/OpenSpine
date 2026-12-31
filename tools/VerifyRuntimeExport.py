"""Tiny synthetic exporter, atomic publication and independent runtime package gate."""
from __future__ import annotations
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import os
import struct
import subprocess
import tempfile
from VerifyTexturePreview import png

ROOT=Path(__file__).resolve().parent.parent

def run(args, success=True, cwd=ROOT, timeout=60):
    result=subprocess.run([str(a) for a in args],cwd=cwd,timeout=timeout,capture_output=True,text=True)
    assert (result.returncode==0)==success,(args,result.stdout,result.stderr)
    return result.stdout

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("core",type=Path)
    parser.add_argument("--wang",type=Path,required=True)
    parser.add_argument("--runtime-commit",help="exact public runtime subpackage commit; default tests local declared dependency")
    a=parser.parse_args()
    core=a.core.resolve(strict=True);wang=a.wang.resolve(strict=True)
    os.environ["OPENSPINE_WANG"]=str(wang)
    os.environ["CWANG"]="0"
    (ROOT/"build").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="runtime-export-",dir=ROOT/"build") as temp:
        d=Path(temp);source=d/"Original.spx"
        source.write_bytes((ROOT/"tests/fixtures/RuntimeOriginal.spx").read_bytes())
        original=source.read_bytes();art=d/"Art";art.mkdir();texture=art/"Atlas.png";texture.write_bytes(png())
        imported=d/"Imported.spx";catalog=d/"Catalog.spx";native=d/"Native.spx";wire=d/"Rig.spxr";manifest=d/"Resources.json"
        run([core,"import-editor-project",source,imported])
        run([core,"enable-asset-catalog",imported,catalog])
        run([core,"set-atlas-rect",catalog,native,"Front",0,0,2,1])
        exact=native.read_bytes()
        run([core,"export-runtime",native,wire]);run([core,"export-resources",native,manifest])
        data=wire.read_bytes();resources=manifest.read_bytes()
        assert data[:8]==b"SPXRBIN1" and struct.unpack(">I",data[8:12])[0]==len(data)-76
        digest=hashlib.sha256(data[76:]).hexdigest()
        report=json.loads(resources)
        assert data[12:76].decode("ascii")==digest==report["payloadSha256"]
        assert report["schema"]=="openspine-runtime/v1"
        assert len(report["resources"])==4 and len(report["attachments"])==4
        assert b"source-profile\t" in exact and b"FF8800FF" in exact
        assert b"source-profile\t" not in data[76:] and b"FF8800FF" not in data[76:]
        assert b"asset-catalog\t1\n" in data[76:]
        run([core,"export-runtime",native,wire],False)
        run([core,"export-resources",native,manifest],False)
        invalid=d/"Invalid.spx";invalid.write_bytes(b"not SPX");refused=d/"Refused.spxr"
        run([core,"export-runtime",invalid,refused],False);assert not refused.exists()
        race=d/"Race.spxr"
        with ThreadPoolExecutor(max_workers=2) as pool:
            jobs=[pool.submit(subprocess.run,[str(core),"export-runtime",str(native),str(race)],capture_output=True,timeout=30) for _ in range(2)]
            assert sorted(j.result().returncode==0 for j in jobs)==[False,True]
        assert race.read_bytes()==data
        if os.name!="nt": # Windows symlink creation is privilege-dependent; no elevation.
            redirected=d/"Redirect.spxr";redirected.symlink_to(wire)
            run([core,"export-runtime",native,redirected],False);assert redirected.is_symlink()
        assert native.read_bytes()==exact and source.read_bytes()==original and texture.read_bytes()==png()
        assert wire.read_bytes()==data and manifest.read_bytes()==resources

        consumer=d/"Consumer";(consumer/"src").mkdir(parents=True)
        (consumer/"src/Main.wang").write_bytes((ROOT/"runtime/examples/Consumer.wang").read_bytes())
        dependency=("OpenSpineRuntime = { git_package = { origin = \"https://github.com/neko233-com/OpenSpine\", branch = \"main\", subdir = \"runtime\" } }"
                    if a.runtime_commit else "OpenSpineRuntime = { path = "+json.dumps((ROOT/"runtime").as_posix())+" }")
        (consumer/"wang.toml").write_text('[package]\nname="runtime_consumer"\nversion="1.0.0"\nentry="src/Main.wang"\n[dependencies]\n'+dependency+'\n')
        (consumer/"wang-toolchain.toml").write_bytes((ROOT/"runtime/wang-toolchain.toml").read_bytes())
        if a.runtime_commit:
            run([wang,"get",consumer,"--install","OpenSpineRuntime","--commit",a.runtime_commit])
            lock=(consumer/"wang.lock").read_text()
            assert a.runtime_commit in lock
        run([wang,"check",consumer,"--ownership"])
        args=[native,wire,manifest]
        print(run([wang,"run",consumer,"--",*args]).strip())
        out=d/"OwnedNative";run([wang,"build",consumer,"-o",out])
        binary=out/("runtime_consumer.exe" if os.name=="nt" else "runtime_consumer")
        print(run([binary,*args]).strip())
        print(f"SPXRBIN1 {len(data)} bytes, manifest {len(resources)} bytes, SHA256 {digest}, source unchanged, concurrent exclusive new output")
        blend_source=d/"BlendOriginal.spx";blend_source.write_bytes((ROOT/"tests/fixtures/RuntimeBlendOriginal.spx").read_bytes())
        blend_original=blend_source.read_bytes();blend_native=d/"Blend.spx";blend_wire=d/"Blend.spxr"
        run([core,"import-editor-project",blend_source,blend_native])
        run([core,"export-runtime",blend_native,blend_wire])
        (consumer/"src/Main.wang").write_bytes((ROOT/"runtime/examples/BlendConsumer.wang").read_bytes())
        run([wang,"check",consumer,"--ownership"])
        print(run([wang,"run",consumer,"--",blend_wire]).strip())
        blend_out=d/"OwnedBlend";run([wang,"build",consumer,"-o",blend_out])
        blend_binary=blend_out/("runtime_consumer.exe" if os.name=="nt" else "runtime_consumer")
        print(run([blend_binary,blend_wire]).strip())
        assert blend_source.read_bytes()==blend_original
        if a.runtime_commit:
            print(f"Exact public Git package consumer {a.runtime_commit} verified")

if __name__=="__main__":main()
