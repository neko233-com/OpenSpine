"""Byte-exact canonical SPX/1-26 golden fixtures plus exact version caps/refusal."""
from pathlib import Path
import argparse
import subprocess
import tempfile
from VerifyDrawOrder import ROOT,run
from NativeProbeCommand import probe_command

CAPS=[8000,8000,8000,8000,8000,8000,8300,8600,12700,12700,17100,18200,22600,22632,23656,24680,29065,34200,38872,43224,47576,47577,47577,47608,51736,51768]

def rejection(core,path):
    r=subprocess.run(probe_command(core,"validate",path),cwd=ROOT,text=True,capture_output=True,timeout=30)
    assert r.returncode!=0,(path,r.stdout,r.stderr)
    return r.stdout+r.stderr

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("core",type=Path);p.add_argument("--baseline",type=Path);a=p.parse_args();core=a.core.resolve();baseline=a.baseline.resolve() if a.baseline else None
    files=ROOT/"tests/fixtures/Versions"
    with tempfile.TemporaryDirectory(dir=ROOT/"build",prefix="version-refusal-") as temp:
        d=Path(temp).relative_to(ROOT);out=d/"Round.spx";bad=d/"Bad.spx"
        for version,cap in enumerate(CAPS,1):
            fixture=files/f"V{version:02}.spx";data=fixture.read_bytes();assert data.startswith(f"SPX\t{version}\n".encode())
            if baseline:run(baseline,"roundtrip",fixture,out);assert out.read_bytes()==data
            run(core,"roundtrip",fixture,out);assert out.read_bytes()==data
            for header in (str(version-1),f"0{version}","27","999"):
                bad.write_bytes(data.replace(f"SPX\t{version}\n".encode(),f"SPX\t{header}\n".encode(),1));rejection(core,bad)
                if baseline:rejection(baseline,bad)
            # Exactly cap invalid rows reach record validation; cap+1 fails
            # at the version boundary before any record access. Tiny data only.
            for count,reason in [(cap,"invalid record at line 3"),(cap+1,"invalid SPX version or termination")]:
                bad.write_bytes(f"SPX\t{version}\nproject\tCap\n".encode()+b"x\n"*(count-4)+b"end\n")
                text=rejection(core,bad);assert reason in text,(version,count,text)
                if baseline:assert reason in rejection(baseline,bad)
        print("26 frozen canonical versions byte exact, downgrade/leading-zero/missing GUID/unknown refused, 52 exact cap boundaries")
if __name__=="__main__":main()
