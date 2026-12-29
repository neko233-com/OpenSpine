"""Actual external-process Dev inspector/action/capture/isolation acceptance."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import secrets
import shutil
import signal
import socket
import struct
import subprocess
import tempfile
import time


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def exact_root(path: Path) -> Path:
    path.mkdir(mode=0o700, parents=True, exist_ok=False)
    if os.name != "nt":
        path.chmod(0o700)
    return path.resolve(strict=True)


class Dev:
    def __init__(self, binary: Path, root: Path, identity: str, offscreen=False, asset_fixture=False):
        self.root = exact_root(root)
        self.identity = identity
        for name in ("data", "cache", "tmp"):
            exact_root(self.root / name)
        self.token = secrets.token_hex(32)
        fd = os.open(self.root / "token", os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w", encoding="ascii") as token:
            token.write(self.token)
        self.log = self.root / "process.log"
        self.process = None
        kwargs = {"start_new_session": True} if os.name != "nt" else {}
        env = os.environ.copy()
        env["WANG_SANDBOX"] = str(self.root)
        with self.log.open("xb") as log:
            self.process = subprocess.Popen(
                [str(binary), "--session-root", str(self.root), "--instance", identity, "--address", "127.0.0.1:0"] + (["--offscreen"] if offscreen else []) + (["--asset-fixture"] if asset_fixture else []),
                cwd=self.root, env=env, stdout=log, stderr=subprocess.STDOUT, **kwargs,
            )
        try:
            until = time.monotonic() + 15.0
            ready = self.root / "ready.json"
            while not ready.is_file():
                if self.process.poll() is not None:
                    raise RuntimeError(f"Dev exited before ready: {identity}: {self.log.read_text(errors='replace')}")
                if time.monotonic() >= until:
                    raise TimeoutError(f"Dev readiness timeout: {identity}")
                time.sleep(0.025)
            receipt = json.loads(ready.read_text())
            assert receipt["schema"] == "openspine-dev/v1" and receipt["instance"] == identity
            if offscreen:
                assert receipt["surface"] == "offscreen"
            assert self.token not in ready.read_text()
            host, port = receipt["address"].rsplit(":", 1)
            assert host == "127.0.0.1" and 0 < int(port) < 65536
            self.port = int(port)
            assert (self.root / "data/Document.spx").is_file()
        except BaseException:
            self.stop()
            raise

    def request(self, operation: str, **fields):
        req = {"instance": self.identity, "token": self.token, "op": operation, **fields}
        message = (json.dumps(req, separators=(",", ":")) + "\n").encode("utf-8")
        if len(message) > 4096:
            raise AssertionError("Test request exceeds protocol bound")
        data = bytearray()
        with socket.create_connection(("127.0.0.1", self.port), timeout=3) as conn:
            conn.settimeout(3)
            conn.sendall(message)
            while not data.endswith(b"\n"):
                partial = conn.recv(65536)
                if not partial:
                    break
                data.extend(partial)
                if len(data) > 2_100_000:
                    raise AssertionError("Protocol response exceeded bound")
        assert data.endswith(b"\n"), f"incomplete response {self.identity}"
        return json.loads(data)

    def inspect(self):
        reply = self.request("inspect")
        assert reply["ok"] and reply["instance"] == self.identity, reply
        reply["state"] = json.loads(reply["context"])
        assert len(reply["controls"]) <= 4096
        return reply

    @staticmethod
    def ref(frame):
        return {"frame": frame["frame"], "fingerprint": frame["fingerprint"]}

    def act(self, frame, identity: str):
        candidates = [c for c in frame["controls"] if c["id"] == identity]
        assert candidates, f"missing semantic ID {identity}"
        # Choose an explicit frame-local ordinal. Prefer the right-side Tree or
        # Inspector instance when duplicate IDs point to the same action.
        candidates.sort(key=lambda c: c["x"], reverse=True)
        for candidate in candidates:
            reply = self.request("action", **self.ref(frame), id=identity, ordinal=candidate["ordinal"])
            if reply.get("ok") is True:
                return json.loads(reply["data"])
            if reply.get("code") not in {"occluded-control", "outside-control", "control-occluded"}:
                raise AssertionError(reply)
        raise AssertionError(f"No currently interactable occurrence of {identity}")

    def close(self):
        frame = self.inspect()
        reply = self.request("close", **self.ref(frame))
        assert reply["ok"], reply
        assert self.process.wait(timeout=4) == 0

    def stop(self):
        if self.process is None or self.process.poll() is not None:
            return
        if os.name != "nt":
            try:
                os.killpg(self.process.pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
        else:
            self.process.terminate()
        try:
            self.process.wait(timeout=3)
        except subprocess.TimeoutExpired:
            if os.name != "nt":
                try:
                    os.killpg(self.process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
            else:
                self.process.kill()
            self.process.wait(timeout=3)


def install_copy(binary: Path, folder: Path, name: str) -> Path:
    folder.mkdir(mode=0o700)
    suffix = ".exe" if os.name == "nt" else ""
    target = folder / (name + suffix)
    shutil.copy2(binary, target)
    assert digest(target) == digest(binary)
    return target


def run(dev_binary: Path, capture_out: Path | None = None, offscreen=False):
    with tempfile.TemporaryDirectory(prefix="openspine-installed-dev-") as scratch:
        base = Path(scratch)
        installed = install_copy(dev_binary, base / "InstalledDev", "OpenSpineDev")
        a = b = None
        try:
            a = Dev(installed, base / "SessionA", "openspine-a", offscreen)
            b = Dev(installed, base / "SessionB", "openspine-b", offscreen)
            assert a.port != b.port and a.root != b.root and a.token != b.token
            frame_a = a.inspect()
            frame_b = b.inspect()
            initial_a = frame_a["state"]["modelSha256"]
            initial_b = frame_b["state"]["modelSha256"]
            assert initial_a == initial_b == digest(a.root / "data/Document.spx") == digest(b.root / "data/Document.spx")
            assert not frame_a["state"]["dirty"] and not frame_b["state"]["dirty"]
            assert frame_a["verifiedCapture"] is True
            tabs = a.request("query", role="tab", limit=2)
            assert tabs["ok"] and tabs["total"] >= 11 and len(tabs["controls"]) == 2 and tabs["nextOffset"] == 2
            next_tabs = a.request("query", role="tab", offset=2, limit=2, **a.ref(tabs))
            assert next_tabs["ok"] and len(next_tabs["controls"]) == 2
            tree = a.request("query", role="treeitem")
            root_row = next(c for c in tree["controls"] if c["id"] == "bone:0")
            wing_row = next(c for c in tree["controls"] if c["id"] == "bone:1")
            assert wing_row["label"] == "Wing"
            children = a.request("children", id="bone:0", ordinal=root_row["ordinal"], **a.ref(tree))
            assert children["ok"] and any(c["id"] == "bone:1" and c["ordinal"] == wing_row["ordinal"] for c in children["controls"])
            typed = a.request("action", **a.ref(frame_a), id="treeSearch", action="set-text", value="Wing")
            assert typed["ok"] and json.loads(typed["data"])["treeSearchSha256"] == hashlib.sha256(b"Wing").hexdigest()
            frame_a = a.inspect()
            typed = a.request("action", **a.ref(frame_a), id="treeSearch", action="set-text", value="")
            assert typed["ok"] and json.loads(typed["data"])["treeSearchSha256"] == hashlib.sha256(b"").hexdigest()
            assert b.inspect()["state"]["treeSearchSha256"] == hashlib.sha256(b"").hexdigest()
            frame_a = a.inspect()
            invalid = b.request("inspect", token=a.token)
            assert invalid == {"ok": False, "code": "unauthorized"}, invalid
            candidates = [c for c in frame_a["controls"] if c["id"] == "bone:1"]
            assert len(candidates) >= 2, "fixture must exercise duplicate Tree/viewport semantic ID"
            ambiguous = a.request("action", **a.ref(frame_a), id="bone:1")
            assert not ambiguous["ok"] and ambiguous["code"] == "ambiguous-control" and len(ambiguous["candidates"]) >= 2
            select = a.act(frame_a, "bone:1")
            assert select["selectedBone"] == "Wing" and select["modelSha256"] == initial_a
            stale = a.request("action", **a.ref(frame_a), id="bone:1", ordinal=candidates[0]["ordinal"])
            assert not stale["ok"] and stale["code"] == "stale-frame", stale
            anim = a.act(a.inspect(), "animate")
            assert anim["animation"] and anim["clip"] == "Flap"
            slider = a.request("query", id="timeline", role="slider")
            assert slider["ok"] and slider["controls"][0]["numeric"]["minimum"] == 0 and slider["controls"][0]["numeric"]["step"] == 1
            invalid = a.request("action", **a.ref(slider), id="timeline", action="set-value", value=-1)
            assert not invalid["ok"]
            scrub = a.request("action", **a.ref(slider), id="timeline", action="set-value", value=500000)
            assert scrub["ok"], scrub
            key = json.loads(scrub["data"])
            assert key["currentKey"] and key["time"] == 0.5 and key["keys"] == 3
            changed_slider = a.request("query", id="timeline")
            assert changed_slider["controls"][0]["numeric"]["value"] == 500000
            toggle = a.request("action", **a.ref(changed_slider), id="timelineSnap", action="toggle")
            assert toggle["ok"] and json.loads(toggle["data"])["timelineSnap"] is True
            toggle = a.request("action", **a.ref(a.inspect()), id="timelineSnap", action="toggle")
            assert toggle["ok"] and json.loads(toggle["data"])["timelineSnap"] is False
            edit = a.act(a.inspect(), "rotation+")
            assert edit["dirty"] and edit["modelSha256"] != initial_a and edit["keys"] == 3
            other = b.inspect()["state"]
            assert other["modelSha256"] == initial_b and not other["dirty"] and not other["animation"]
            undo = a.act(a.inspect(), "undo")
            assert undo["modelSha256"] == initial_a and not undo["dirty"]
            assert digest(a.root / "data/Document.spx") == initial_a
            obsolete = a.request("capture", **a.ref(frame_a), verified=True)
            assert not obsolete["ok"] and obsolete["code"] == "stale-frame"
            requested = a.inspect()
            snap = a.request("capture", **a.ref(requested), verified=True)
            assert snap["ok"] and snap["code"] == "captured", snap
            receipt = snap["captureReceipt"]
            assert receipt["schema"] == "wang-gui-capture/v1" and receipt["frame"] == requested["frame"] and receipt["fingerprint"] == requested["fingerprint"]
            data = json.loads(snap["data"])
            name = data["capture"]
            assert name.startswith("Capture") and name.endswith(".bmp") and Path(name).name == name
            image = a.root / name
            raw = image.read_bytes()
            assert raw[:2] == b"BM" and len(raw) <= 8_400_000
            width, height = struct.unpack_from("<ii", raw, 18)
            assert width >= 840 and abs(height) >= 580
            assert receipt["name"] == name and receipt["width"] == width and receipt["height"] == abs(height) and receipt["byteLength"] == len(raw)
            assert data["context"]["modelSha256"] == initial_a
            if capture_out is not None:
                with capture_out.open("xb") as output:
                    output.write(raw)
            a.close()
            b.close()
            report = {"installedDevSha256": digest(installed), "initialModelSha256": initial_a,
                      "captureSha256": hashlib.sha256(raw).hexdigest(), "captureWidth": width,
                      "captureHeight": abs(height), "independentAddresses": True,
                      "auth": "passed", "ambiguity": "passed", "stale": "passed",
                      "selection": "Wing", "keyEditUndo": "passed", "secondInstance": "unchanged",
                      "semanticHierarchy": "passed", "typedSearchSliderToggle": "passed", "verifiedCapture": True, "offscreen": offscreen, "bothClosed": True}
            print(json.dumps(report, indent=2))
        finally:
            if a is not None:
                a.stop()
            if b is not None:
                b.stop()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dev", type=Path)
    parser.add_argument("--capture-out", type=Path, help="optional new owned framebuffer output")
    opts = parser.parse_args()
    dev = opts.dev.resolve(strict=True)
    capture = opts.capture_out.resolve() if opts.capture_out else None
    if capture and capture.exists():
        parser.error("--capture-out already exists")
    run(dev, capture, opts.offscreen)


if __name__ == "__main__":
    main()
