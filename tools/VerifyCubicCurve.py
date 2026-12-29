"""Native cubic CLI endpoint/midpoint/negative gates plus optional Graph framebuffer."""
from __future__ import annotations
import argparse
from pathlib import Path
import tempfile
from VerifyDrawOrder import ROOT, run
from VerifyGlassFrames import pixels


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("core", type=Path)
    p.add_argument("--ui", type=Path)
    args = p.parse_args()
    core = args.core.resolve()
    (ROOT / "build").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="cubic-curve-", dir=ROOT / "build") as temp:
        f = Path(temp).relative_to(ROOT)
        source, curved, reset = [f / n for n in ("Source.spx", "Curved.spx", "Reset.spx")]
        run(core, "new", source, "Synthetic", "Root", 10)
        run(core, "add-clip", source, source, "Move", 1)
        run(core, "set-key", source, source, "Move", "Root", 0, 0, 3, 0)
        run(core, "set-key", source, source, "Move", "Root", 1, 10, 3, 40)
        original = source.read_bytes()
        run(core, "set-curve", source, curved, "Move", "Root", 0, "x", 0.25, 0, 0.75, 10)
        run(core, "set-curve", curved, curved, "Move", "Root", 0, "y", 0.333333, 9, 0.666667, 9)
        encoded = curved.read_bytes()
        assert encoded.startswith(b"SPX\t9\n")
        rows = [row.split("\t") for row in run(core, "inspect-curves", curved).splitlines()]
        assert len(rows)==2 and rows[0][0:2]==["Move","Root"] and rows[0][4]=="x"
        assert all(abs(float(a)-b)<1e-12 for a,b in zip(rows[0][5:], [0.25,0,0.75,10]))
        for t, want in [(0, (0, 3, 0)), (0.5, (5, 7.5, 20)), (1, (10, 3, 40))]:
            row = run(core, "evaluate", curved, "Move", t).splitlines()[-1].split("\t")
            values = tuple(map(float, row[1:4]));assert all(abs(x-y)<1e-6 for x,y in zip(values,want)), values
            print(t, values)
        for verb, extra in [
            ("set-curve", ["Move","Root",0,"x",0.8,0,0.2,10]),
            ("set-step", ["Move","Root",0,1]),
            ("set-key", ["Move","Root",0.5,5,3,20]),
            ("remove-key", ["Move","Root",1]),
        ]:
            run(core, verb, curved, curved, *extra, success=False)
            assert curved.read_bytes() == encoded
        run(core, "remove-curve", curved, reset, "Move", "Root", 0, "x")
        run(core, "remove-curve", reset, reset, "Move", "Root", 0, "y")
        assert reset.read_bytes() == source.read_bytes() == original
        print("native cubic exact endpoint/midpoint, negative atomic preservation and legacy reset passed")
        if args.ui:
            sample = Path("examples/ClockworkBird.spx")
            initial = sample.read_bytes()
            frames = [f / n for n in ("Before.bmp", "Ease.bmp", "Undo.bmp")]
            print(run(args.ui.resolve(), sample, *frames).strip())
            a,b,undo=map(pixels,frames)
            cyan = bytes.fromhex("ffd383")
            masks = [{(x,y) for y in range(480,780) for x in range(220,1260) if pixel(x,y)==cyan} for pixel in (a,b,undo)]
            assert min(len(m) for m in masks)>200, list(map(len,masks))
            changed = len(masks[0]^masks[1])
            assert changed>200 and masks[0]==masks[2], (changed, len(masks[0]^masks[2]))
            assert sample.read_bytes()==initial
            print("Actual graph line pixels changed", changed, "and exact graph mask restored by Undo")


if __name__ == "__main__":
    main()
