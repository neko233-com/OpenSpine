"""Strict native probe dispatcher generation and exact child command routing."""
from pathlib import Path
import os
import re

WRAPPER = re.compile(
    r'\s*import\s+OperatingSystem\s*;\s*import\s+"\.\./src/Editor\.wang"\s+as\s+Editor\s*;\s*'
    r'(?:@Version\("1"\)\s*)?fn\s+main\s*\(\s*\)\s*\{\s*'
    r'(?:const|var)\s+(?P<args>[a-z]+)\s*=\s*OperatingSystem\.args\(\)\s*;\s*'
    r'AssertEq\(\s*(?P=args)\.Len\(\)\s*,\s*(?P<count>[0-9]+)\s*\)\s*;\s*'
    r'Editor\.(?P<function>Run[A-Za-z0-9]+)\(\s*(?P<values>[^;]*)\)\s*;\s*\}\s*'
)



def dispatch_source(wrappers):
    """Only canonical forwarding wrappers are accepted; unexpected code fails."""
    lines = ['import OperatingSystem;', 'import "../../src/Editor.wang" as Editor;',
             '@Version("1") fn main(){', 'const a=OperatingSystem.args();', 'Assert(a.Len()>0);']
    names = set()
    for path in sorted(wrappers):
        name = path.stem
        if not re.fullmatch(r"Editor[A-Za-z0-9]+Probe", name) or name in names:
            raise ValueError(f"invalid or duplicate native probe name: {name}")
        raw = path.read_text(encoding="utf-8")
        matched = WRAPPER.fullmatch(raw)
        if matched is None:
            raise ValueError(f"unsupported probe wrapper: {path.name}")
        n = int(matched["count"])
        if not 1 <= n <= 32:
            raise ValueError(f"invalid argument count: {name}")
        values = [v.strip() for v in matched["values"].split(",")]
        expected = [f'{matched["args"]}.Get({i})' for i in range(n)]
        if values[:n] != expected or any(not re.fullmatch(r"[0-9]{1,8}", v) for v in values[n:]):
            raise ValueError(f"unsupported argument forwarding: {name}")
        forwarded = [f"a.Get({i+1})" for i in range(n)] + values[n:]
        lines.append(f'if (a.Get(0)=="{name}"){{AssertEq(a.Len(),{n+1});'
                     f'Editor.{matched["function"]}({",".join(forwarded)});return;}}')
        names.add(name)
    if not names:
        raise ValueError("no native probes")
    lines.extend(['Assert(false);', '}'])
    return "\n".join(lines) + "\n", names


def probe_command(binary, *args):
    """Only map the exact configured dispatcher. Ordinary core/standalone probes stay unchanged."""
    cmd = [str(binary), *map(str, args)]
    target = os.environ.get("OPENSPINE_NATIVE_DISPATCH_PATH")
    stem = os.environ.get("OPENSPINE_NATIVE_DISPATCH_PROBE")
    if target and Path(binary).resolve() == Path(target).resolve():
        if not stem or not re.fullmatch(r"Editor[A-Za-z0-9]+Probe", stem):
            raise ValueError("invalid dispatcher selector")
        cmd.insert(1, stem)
    return cmd
