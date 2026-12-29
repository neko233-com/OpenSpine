"""Tiny owned staging-path guard fixture. No editor or project files."""
from pathlib import Path
import os
import tempfile
import json
from StageAgentBatch import stage,sha
ROOT=Path(__file__).resolve().parent.parent
def refuse(fn):
    try:fn()
    except (OSError,ValueError):return
    raise AssertionError("unexpected stage success")
def main():
    if os.name!="posix":print("POSIX staging helper not supported");return
    (ROOT/"build").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=ROOT/"build",prefix="stage-batch-") as base:
        root=(Path(base)/"root");root.mkdir(mode=0o700);root=root.resolve()
        data=root/"data";data.mkdir(mode=0o700)
        ready=root/"ready.json";ready.write_text(json.dumps({"schema":"openspine-dev/v1","instance":"local-fixture","address":"127.0.0.1:9000"}));ready.chmod(0o600)
        sentinel=root/"Sentinel";sentinel.write_bytes(b"keep")
        target=data/"BatchRequest.json";target.symlink_to(sentinel)
        refuse(lambda:stage(root,b"{}",sha(b"keep")));refuse(lambda:stage(root,b"{}"))
        assert target.is_symlink() and sentinel.read_bytes()==b"keep";target.unlink()
        saved=stage(root,b"{}");assert saved["ok"] and target.read_bytes()==b"{}"
        refuse(lambda:stage(root,b"new"));refuse(lambda:stage(root,b"new","0"*64))
        assert target.read_bytes()==b"{}"
        amended=stage(root,b"{} ",saved["sha256"]);assert amended["ok"] and target.read_bytes()==b"{} "
        refuse(lambda:stage(root,b"x"*65537))
        assert list(data.iterdir())==[target]
        root.chmod(0o755);refuse(lambda:stage(root,b"{}"));root.chmod(0o700)
        assert target.read_bytes()==b"{} "
    print("private stage guard, symlink/existing/stale/size/private permissions refusal and no owned temp artifacts PASS")
if __name__=="__main__":main()
