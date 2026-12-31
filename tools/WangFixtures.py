"""Run the pinned Wang fixture generator. Python only transports its output."""
from functools import lru_cache
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent.parent
ENV = dict(os.environ, CWANG="0")


@lru_cache(maxsize=1)
def generator():
    (ROOT / "build").mkdir(exist_ok=True)
    stage = tempfile.TemporaryDirectory(prefix="png-generator-", dir=ROOT / "build")
    compiler = os.environ.get("OPENSPINE_WANG", "wang")
    subprocess.run([compiler, "build", "tools/FixturePng.wang", "-o", stage.name],
                   cwd=ROOT, env=ENV, check=True, stdout=subprocess.PIPE, timeout=180)
    binary = Path(stage.name) / ("openspine.exe" if os.name == "nt" else "openspine")
    return stage, binary


@lru_cache(maxsize=12)
def pattern(name):
    stage, binary = generator()
    with tempfile.TemporaryDirectory(dir=stage.name) as d:
        path = Path(d) / "pattern.png"
        subprocess.run([binary, name, path], cwd=ROOT, env=ENV, check=True, timeout=60)
        return path.read_bytes()
