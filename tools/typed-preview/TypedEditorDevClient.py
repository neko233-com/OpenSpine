#!/usr/bin/env python3
"""Mac stock0 typed-editor Dev client. Existing verified GUI wire/capture code."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import stat
import sys

TOOL_SHA = "28ca4981bc116bdea9226c20b351bf820aeb9fe68599f5b1b6fc1fa202002430"
SHA = re.compile(r"[0-9a-f]{64}\Z")

def load_tool(path):
    path = Path(path).resolve(strict=True)
    if path.stat().st_size > 512_000 or hashlib.sha256(path.read_bytes()).hexdigest() != TOOL_SHA:
        raise RuntimeError("Expected exact verified Wang GUI Dev client source")
    spec = importlib.util.spec_from_file_location("typed_editor_gui_dev", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def private_read(path, cap):
    before = path.lstat()
    def identity(st):
        return st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, st.st_nlink
    if not stat.S_ISREG(before.st_mode) or before.st_uid != os.getuid() or before.st_mode & 0o077 or before.st_nlink != 1 or before.st_size > cap:
        raise RuntimeError("Expected bounded private owner-only single-link file")
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    with os.fdopen(fd, "rb") as stream:
        held = os.fstat(stream.fileno())
        if identity(held) != identity(before):
            raise RuntimeError("Private file changed during open")
        data = stream.read(cap + 1)
        if len(data) != before.st_size or identity(os.fstat(stream.fileno())) != identity(before):
            raise RuntimeError("Private file changed during read")
    if identity(path.lstat()) != identity(before):
        raise RuntimeError("Private file path changed")
    return data

def active_session(tool, root):
    if sys.platform != "darwin":
        raise RuntimeError("Typed Editor Dev private admission is currently Mac only")
    root = Path(root).absolute()
    # Do not resolve a caller symlink before the existing private-dir check.
    root = tool.private_dir(root)
    ready = json.loads(private_read(tool.local_file(root, "ready.json"), 4096))
    token = private_read(tool.local_file(root, "token"), 64).decode("ascii")
    if not SHA.fullmatch(token) or ready.get("schema") != "openspine-typed-dev/v1" or ready.get("surface") != "offscreen" or not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", ready.get("instance", "")):
        raise RuntimeError("Invalid private typed editor readiness")
    tool.endpoint(ready["address"])
    return {"instance": ready["instance"], "token": token, "address": ready["address"], "run": root}

def call(tool, active, operation, fields=None):
    fields = dict(fields or {})
    result = tool.app_request(active, operation, fields)
    if operation == "capture" and result.get("ok") is True:
        result = tool.verify_capture_response(active, fields, result)
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gui-tool", required=True)
    parser.add_argument("--session-root", required=True)
    parser.add_argument("operation", choices=("inspect", "query", "children", "action", "capture", "close"))
    parser.add_argument("--frame", type=int)
    parser.add_argument("--fingerprint")
    parser.add_argument("--id")
    parser.add_argument("--ordinal", type=int)
    parser.add_argument("--role")
    parser.add_argument("--offset", type=int)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--action", choices=("activate", "set-text", "set-value"))
    parser.add_argument("--value")
    parser.add_argument("--x", type=int)
    parser.add_argument("--y", type=int)
    args = parser.parse_args()
    tool = load_tool(args.gui_tool)
    active = active_session(tool, args.session_root)
    fields = {key: getattr(args, key) for key in ("frame", "fingerprint", "id", "ordinal", "role", "offset", "limit", "action", "x", "y") if getattr(args, key) is not None}
    if args.operation in ("action", "capture", "close") and (args.frame is None or not SHA.fullmatch(args.fingerprint or "")):
        parser.error("current --frame and --fingerprint are required")
    if args.operation == "capture":
        fields["verified"] = True
    if args.value is not None:
        if args.action == "set-value":
            if not re.fullmatch(r"-?[0-9]+", args.value):
                parser.error("set-value requires exact integer")
            fields["value"] = int(args.value)
        elif args.action == "set-text":
            fields["value"] = args.value
        else:
            parser.error("value is only for explicit set-text/set-value")
    answer = call(tool, active, args.operation, fields)
    print(json.dumps(answer, ensure_ascii=False, separators=(",", ":")))
    return 0 if answer.get("ok") else 2

if __name__ == "__main__":
    sys.exit(main())
