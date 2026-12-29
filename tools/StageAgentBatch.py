"""Stage one bounded request in an already-owned POSIX OpenSpine Dev run root."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import stat
LIMIT=65536
NAME="BatchRequest.json"

def sha(data):return hashlib.sha256(data).hexdigest()
def private_dir(fd):
    s=os.fstat(fd)
    if not stat.S_ISDIR(s.st_mode) or s.st_uid!=os.getuid() or s.st_mode&0o077:
        raise ValueError("not an owner-private directory")
def read(fd,limit,private=False):
    s=os.fstat(fd)
    if not stat.S_ISREG(s.st_mode) or s.st_size>limit or (private and (s.st_uid!=os.getuid() or s.st_mode&0o077 or s.st_nlink!=1)):
        raise ValueError("not a bounded owned regular file")
    out=bytearray()
    while len(out)<=limit:
        part=os.read(fd,min(8192,limit+1-len(out)))
        if not part:break
        out.extend(part)
    if len(out)>limit:raise ValueError("file exceeds bound")
    return bytes(out)
def stage(root:Path,raw:bytes,expected:str|None=None):
    if os.name!="posix":raise ValueError("POSIX stage helper only; use your verified private Windows Dev root")
    if not 0<len(raw)<=LIMIT:raise ValueError("request must be 1..65536 bytes")
    raw.decode("utf-8",errors="strict")
    if expected and not re.fullmatch("[0-9a-f]{64}",expected):raise ValueError("expected lowercase SHA-256")
    absolute=root.absolute()
    if absolute.resolve(strict=True)!=absolute:raise ValueError("session root must be its exact canonical path")
    root_fd=os.open(absolute,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    data_fd=None;temp=None
    try:
        private_dir(root_fd)
        marker=os.open("ready.json",os.O_RDONLY|os.O_NOFOLLOW,dir_fd=root_fd)
        try:receipt=json.loads(read(marker,4096,True))
        finally:os.close(marker)
        if receipt.get("schema")!="openspine-dev/v1" or not receipt.get("instance") or not receipt.get("address","").startswith("127.0.0.1:"):
            raise ValueError("not a ready isolated OpenSpine Dev root")
        data_fd=os.open("data",os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=root_fd)
        private_dir(data_fd)
        old_stat=None
        if expected is not None:
            old=os.open(NAME,os.O_RDONLY|os.O_NOFOLLOW,dir_fd=data_fd)
            try:
                if sha(read(old,LIMIT,True))!=expected:raise ValueError("stale staged request SHA-256")
                old_stat=os.fstat(old)
            finally:os.close(old)
        temp=f".BatchRequest-{secrets.token_hex(8)}.tmp"
        fd=os.open(temp,os.O_CREAT|os.O_EXCL|os.O_WRONLY|os.O_NOFOLLOW,0o600,dir_fd=data_fd)
        with os.fdopen(fd,"wb") as file:file.write(raw);file.flush();os.fsync(file.fileno())
        if expected is None:
            os.link(temp,NAME,src_dir_fd=data_fd,dst_dir_fd=data_fd,follow_symlinks=False)
            os.unlink(temp,dir_fd=data_fd);temp=None
        else:
            current=os.stat(NAME,dir_fd=data_fd,follow_symlinks=False)
            if (current.st_dev,current.st_ino,current.st_size,current.st_mtime_ns)!=(old_stat.st_dev,old_stat.st_ino,old_stat.st_size,old_stat.st_mtime_ns):
                raise ValueError("staged request changed during preparation")
            # Private single-owner staging replacement ONLY. Not an FS compare-
            # and-swap promise; the editor independently rechecks full digest.
            os.replace(temp,NAME,src_dir_fd=data_fd,dst_dir_fd=data_fd);temp=None
        return {"ok":True,"path":"data/"+NAME,"sha256":sha(raw),"bytes":len(raw)}
    finally:
        if temp is not None and data_fd is not None:
            try:os.unlink(temp,dir_fd=data_fd)
            except FileNotFoundError:pass
        if data_fd is not None:os.close(data_fd)
        os.close(root_fd)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--session-root",type=Path,required=True);p.add_argument("--request",type=Path,required=True);p.add_argument("--expected-existing-sha256")
    a=p.parse_args()
    try:
        if os.name!="posix":raise ValueError("POSIX stage helper only")
        fd=os.open(a.request,os.O_RDONLY|os.O_NOFOLLOW)
        try:raw=read(fd,LIMIT)
        finally:os.close(fd)
        print(json.dumps(stage(a.session_root,raw,a.expected_existing_sha256)))
    except (OSError,ValueError,UnicodeError) as error:
        print(json.dumps({"ok":False,"error":str(error)}));raise SystemExit(2)
if __name__=="__main__":main()
