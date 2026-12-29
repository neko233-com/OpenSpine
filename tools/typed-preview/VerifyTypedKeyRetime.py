#!/usr/bin/env python3
"""Actual stock0 typed editor rigid key marker/preview/review/retime acceptance."""
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile
import VerifyTypedEditorDev as proof
import TypedEditorDevClient as client
import VerifyTypedProject as project
import StageTypedProject as stager
from VerifyEditorAssets import PNG

HERE = Path(__file__).resolve().parent
# Add a separate bone's exact co-timed .75s key with unchanged local setup
# values; retiming root to that time must succeed while root time0 collision
# is refused. All bytes synthetic and preserved except exact edited time.
SOURCE = project.RAW.replace(b"clip\tReturn\t", b"key\t1\t3fe8000000000000\t4032000000000000\t4024000000000000\t0000000000000000\t0\nclip\tReturn\t")
RESULT = SOURCE.replace(b"key\t0\t3ff0000000000000\t403e000000000000", b"key\t0\t3fe8000000000000\t403e000000000000")
def sha(data):
    return hashlib.sha256(data).hexdigest()

def stage(root):
    project.stage(root)
    data = root / "data"
    (data / "Document.spx").write_bytes(SOURCE)
    manifest = (data / "ProjectManifest.tsv").read_bytes().replace(sha(project.RAW).encode(), sha(SOURCE).encode())
    (data / "ProjectManifest.tsv").write_bytes(manifest)
    return sha(manifest)

def capture(tool, active, snap):
    result = client.call(tool, active, "capture", {**proof.stamp(snap), "verified": True})
    assert result["ok"] and result["captureVerified"]
    receipt = result["captureReceipt"]
    path = active["run"] / receipt["name"]
    raw = client.private_read(path, 54 + 800*480*4)
    assert len(raw) == 54 + 800*480*4
    pixels = bytearray(800*480*4)
    for y in range(480):
        p = 54 + (479-y)*800*4
        row = raw[p:p+800*4]
        q = y*800*4
        pixels[q:q+800*4:4] = row[2::4]
        pixels[q+1:q+800*4:4] = row[1::4]
        pixels[q+2:q+800*4:4] = row[0::4]
        pixels[q+3:q+800*4:4] = row[3::4]
    assert sha(pixels) == proof.context(snap)["rgbaSha256"]
    return receipt["sha256"], bytes(pixels)

def pixel(raw, x, y):
    off = (y*800+x)*4
    return raw[off:off+4]

def roi(raw):
    return b"".join(raw[(y*800+188)*4:(y*800+614)*4] for y in range(54,356))

def value_control(key,axis):
    return "key-value:"+axis+":"+sha(("openspine-typed-key-control/1:"+key).encode())

def step_control(key,axis,direction):
    return "key-step:"+axis+":"+direction+":"+sha(("openspine-typed-key-control/1:"+key).encode())

def verify_values(tool,base,dev,font,env):
    # Independent explicit project fixture: one non-grid x on the other bone
    # remains readable and cannot acquire a numeric capability.
    original = SOURCE.replace(b"key\t1\t3fe8000000000000\t4032000000000000",
                              b"key\t1\t3fe8000000000000\t"+struct.pack(">d",18.0001).hex().encode())
    selected=project.root_with_data(tool,base,"values-selected")
    pin0=stage(selected)
    data=selected/"data"
    (data/"Document.spx").write_bytes(original)
    manifest=(data/"ProjectManifest.tsv").read_bytes().replace(sha(SOURCE).encode(),sha(original).encode())
    (data/"ProjectManifest.tsv").write_bytes(manifest)
    pin=sha(manifest)
    assert pin!=pin0
    active=proof.start(tool,base,dev,font,"key-values",env,lambda root: stager.materialize(data,pin,root))
    try:
        snap=proof.inspect(tool,active)
        assert proof.act(tool,active,snap,"stage:Animation")["ok"]
        snap=proof.inspect(tool,active)
        clip=proof.context(snap)["clipId"]
        clip_hash=clip.removeprefix("clip:")
        other="key:"+clip_hash+":"+proof.BONE+":3fe8000000000000"
        key="key:"+clip_hash+":"+proof.ROOT_BONE+":3ff0000000000000"
        assert proof.act(tool,active,snap,other)["ok"]
        snap=proof.inspect(tool,active)
        assert proof.context(snap)["selectedKey"]==other
        assert not proof.act(tool,active,snap,value_control(other,"x"),action="set-value",value=18000)["ok"]
        snap=proof.inspect(tool,active)
        assert proof.act(tool,active,snap,"timeline:"+clip,action="set-value",value=500000)["ok"]
        snap=proof.inspect(tool,active)
        assert proof.act(tool,active,snap,key)["ok"]
        snap=proof.inspect(tool,active)
        baseline_bmp,baseline=capture(tool,active,snap)
        snap=proof.inspect(tool,active)
        current=original
        row=b"key\t0\t3ff0000000000000\t403e000000000000\t0000000000000000\t4034000000000000\t0"
        vals=[("x",42125,3,30.0,320),("y",-8250,4,0.0,348),("rotation",35500,5,20.0,376)]
        receipts=[]
        # Actual visible +/-1 step is one draft, source immutable, Cancel.
        assert proof.act(tool,active,snap,step_control(key,"y","plus"))["ok"]
        snap=proof.inspect(tool,active);ctx=proof.context(snap)
        assert ctx["keyDraftAxis"]=="y" and ctx["keyDraftValueMilli"]==1000 and ctx["sourceSha256"]==sha(current)
        assert proof.act(tool,active,snap,"agent:cancel-key")["ok"]
        snap=proof.inspect(tool,active)
        _,cancelled=capture(tool,active,snap)
        assert cancelled==baseline
        for index,(axis,milli,field,old_value,y) in enumerate(vals,1):
            snap=proof.inspect(tool,active);before=proof.context(snap)
            ident=value_control(key,axis)
            assert not proof.act(tool,active,snap,ident,action="set-value",value=int(old_value*1000))["ok"]
            snap=proof.inspect(tool,active);assert proof.context(snap)==before
            assert not proof.act(tool,active,snap,ident,action="set-value",value=36000001)["ok"]
            snap=proof.inspect(tool,active);assert proof.context(snap)==before
            assert proof.act(tool,active,snap,ident,action="set-value",value=milli)["ok"]
            snap=proof.inspect(tool,active);ctx=proof.context(snap)
            assert ctx["keyDraft"] and ctx["keyDraftAxis"]==axis and ctx["keyDraftValueMilli"]==milli
            assert ctx["sourceSha256"]==sha(current) and ctx["undo"]==index-1 and ctx["selectedKey"]==key and ctx["assetManifestSha256"]==pin
            draft_bmp,draft=capture(tool,active,snap)
            assert pixel(draft,740,y+12)[:3]==bytes.fromhex("385a77")
            assert roi(draft)!=roi(baseline if index==1 else prior_applied)
            if index==1:
                assert not proof.act(tool,active,snap,"agent:apply-key")["ok"]
                snap=proof.inspect(tool,active)
                assert proof.act(tool,active,snap,"agent:cancel-key")["ok"]
                snap=proof.inspect(tool,active);_,cancelled=capture(tool,active,snap)
                assert cancelled==baseline
                assert proof.act(tool,active,snap,ident,action="set-value",value=milli)["ok"]
                snap=proof.inspect(tool,active)
            before_review=snap
            assert proof.act(tool,active,snap,"agent:review-key")["ok"]
            snap=proof.inspect(tool,active);review=proof.context(snap)
            fields=row.split(b"\t");fields[field]=struct.pack(">d",milli/1000.0).hex().encode()
            new_row=b"\t".join(fields);expected=current.replace(row,new_row)
            assert expected!=current and len(expected)==len(current)
            exact=sha(("openspine-typed-key-value/1\n"+sha(current)+"\n"+str(index)+"\n"+key+"\n"+axis+"\n"+str(milli)+"\n"+sha(expected)).encode())
            assert review["reviewed"] and review["planSha256"]==exact and review["resultSha256"]==sha(expected)
            assert not proof.act(tool,active,before_review,"agent:apply-key")["ok"]
            snap=proof.inspect(tool,active)
            assert proof.act(tool,active,snap,"agent:apply-key")["ok"]
            snap=proof.inspect(tool,active);ctx=proof.context(snap)
            assert ctx["sourceSha256"]==sha(expected) and ctx["undo"]==index and ctx["selectedKey"]==key and not ctx["keyDraft"]
            applied_bmp,prior_applied=capture(tool,active,snap)
            assert roi(prior_applied)==roi(draft) and pixel(prior_applied,610,425)[:3]==bytes.fromhex("8bc6ff")
            receipts.append((axis,exact,sha(expected),draft_bmp,sha(draft),applied_bmp,sha(prior_applied),sha(roi(prior_applied))))
            row=new_row;current=expected
        snap=proof.inspect(tool,active)
        assert proof.act(tool,active,snap,"agent:save-copy")["ok"]
        snap=proof.inspect(tool,active)
        assert (active["run"]/"data/Reviewed.spx").read_bytes()==current
        assert not proof.act(tool,active,snap,"agent:save-copy")["ok"]
        for index in range(3):
            snap=proof.inspect(tool,active);assert proof.act(tool,active,snap,"undo")["ok"]
        snap=proof.inspect(tool,active)
        assert proof.context(snap)["sourceSha256"]==sha(original) and proof.context(snap)["selectedKey"]==key and proof.context(snap)["undo"]==0
        _,restored=capture(tool,active,snap)
        assert roi(restored)==roi(baseline)
        for index in range(3):
            snap=proof.inspect(tool,active);assert proof.act(tool,active,snap,"redo")["ok"]
        snap=proof.inspect(tool,active);_,redone=capture(tool,active,snap)
        assert redone==prior_applied and proof.context(snap)["sourceSha256"]==sha(current)
        assert proof.digest(active["run"]/"data/Document.spx")==sha(original) and proof.digest(active["run"]/"data/ProjectManifest.tsv")==pin
        for name,encoded in PNG.items():assert (active["run"]/"data/Assets/Art"/name).read_bytes()==encoded
        assert client.call(tool,active,"close",proof.stamp(snap))["ok"] and active["child"].wait(timeout=3)==0
        print("Actual X/Y/rotation fixed-point draft, visible step/fields, non-grid read-only, one Undo each, exact save/three Undo/Redo PASS")
        print("value source",sha(original),"manifest",pin,"baseline",baseline_bmp,sha(baseline))
        for receipt in receipts:print("value",*receipt)
    except BaseException:
        if active["child"].poll() is not None:
            print(active["child"].stdout.read().decode(errors="replace").replace(active["token"],"[redacted]")[-2000:])
        raise
    finally:
        proof.stop_owned(active)

def verify_structure(tool,base,dev,font,env):
    first_key=b"key\t0\t0000000000000000\t0000000000000000\t0000000000000000\t0000000000000000\t0\n"
    source=SOURCE.replace(first_key,first_key[:-2]+b"1\n")
    root_row=b"key\t0\t3fe0000000000000\t0000000000000000\t0000000000000000\t4024000000000000\t1\n"
    hand_row=b"key\t2\t3fe0000000000000\t4032000000000000\t0000000000000000\t402e000000000000\t0\n"
    end_row=b"key\t0\t3ff0000000000000\t403e000000000000\t0000000000000000\t4034000000000000\t0\n"
    hand="4f045e3e7f41185bc870ac8d03cef460"
    selected=project.root_with_data(tool,base,"structure-selected")
    stage(selected)
    data=selected/"data";(data/"Document.spx").write_bytes(source)
    manifest=(data/"ProjectManifest.tsv").read_bytes().replace(sha(SOURCE).encode(),sha(source).encode())
    (data/"ProjectManifest.tsv").write_bytes(manifest);pin=sha(manifest)
    active=proof.start(tool,base,dev,font,"key-structure",env,lambda root: stager.materialize(data,pin,root))
    try:
        snap=proof.inspect(tool,active)
        assert proof.act(tool,active,snap,"stage:Animation")["ok"]
        snap=proof.inspect(tool,active);clip=proof.context(snap)["clipId"];h=clip.removeprefix("clip:")
        root_key="key:"+h+":"+proof.ROOT_BONE+":3fe0000000000000"
        hand_key="key:"+h+":"+hand+":3fe0000000000000"
        root_end="key:"+h+":"+proof.ROOT_BONE+":3ff0000000000000"
        assert proof.act(tool,active,snap,"boneGuid:"+proof.ROOT_BONE)["ok"]
        snap=proof.inspect(tool,active)
        # A pixel scrub can produce a non-exact integer microsecond time;
        # the insert capability is unavailable until explicitly exact.
        assert client.call(tool,active,"action",{**proof.stamp(snap),"id":"timeline:"+clip,"ordinal":0,"x":253,"y":448})["ok"]
        snap=proof.inspect(tool,active)
        assert not proof.act(tool,active,snap,"keyInsert")["ok"]
        snap=proof.inspect(tool,active)
        # Off-grid playhead intentionally exposes no exact semantic numeric
        # capability. Return to the representable actual midpoint by its
        # registered timeline coordinate, not by hidden rounding.
        assert client.call(tool,active,"action",{**proof.stamp(snap),"id":"timeline:"+clip,"ordinal":0,"x":431,"y":448})["ok"]
        snap=proof.inspect(tool,active);assert proof.context(snap)["time"]==0.5
        baseline_bmp,baseline=capture(tool,active,snap)
        current=source;receipts=[]
        # Two insertions: inherited root step mask and distinct same-time
        # non-world Hand sampled local setup with animated parent.
        for index,(guid,key,row,y) in enumerate(((proof.ROOT_BONE,root_key,root_row,425),(hand,hand_key,hand_row,447)),1):
            snap=proof.inspect(tool,active)
            if index==2:
                assert proof.act(tool,active,snap,"boneGuid:"+guid)["ok"]
                snap=proof.inspect(tool,active);_,baseline=capture(tool,active,snap)
            assert proof.act(tool,active,snap,"keyInsert")["ok"]
            snap=proof.inspect(tool,active);ctx=proof.context(snap)
            assert ctx["keyDraft"] and ctx["keyDraftAxis"]=="insert" and ctx["keyDraftMicros"]==500000 and ctx["sourceSha256"]==sha(current) and ctx["undo"]==index-1
            draft_bmp,draft=capture(tool,active,snap)
            assert pixel(draft,431,y)[:3]==bytes.fromhex("74e2ad") and roi(draft)==roi(baseline)
            if index==1:
                assert proof.act(tool,active,snap,"agent:cancel-key")["ok"]
                snap=proof.inspect(tool,active);_,cancelled=capture(tool,active,snap)
                assert cancelled==baseline
                assert proof.act(tool,active,snap,"keyInsert")["ok"]
                snap=proof.inspect(tool,active)
            before_review=snap
            assert proof.act(tool,active,snap,"agent:review-key")["ok"]
            snap=proof.inspect(tool,active);review=proof.context(snap)
            expected=current.replace(b"clip\tReturn\t",row+b"clip\tReturn\t")
            exact=sha(("openspine-typed-key-insert/1\n"+sha(current)+"\n"+str(index)+"\n"+key+"\n500000\n"+sha(expected)).encode())
            assert review["reviewed"] and review["planSha256"]==exact and review["resultSha256"]==sha(expected)
            assert not proof.act(tool,active,before_review,"agent:apply-key")["ok"]
            snap=proof.inspect(tool,active)
            assert proof.act(tool,active,snap,"agent:apply-key")["ok"]
            snap=proof.inspect(tool,active);ctx=proof.context(snap)
            assert ctx["sourceSha256"]==sha(expected) and ctx["selectedKey"]==key and ctx["undo"]==index and not ctx["keyDraft"]
            applied_bmp,applied=capture(tool,active,snap)
            assert pixel(applied,431,y)[:3]==bytes.fromhex("8bc6ff") and roi(applied)==roi(draft)
            snap=proof.inspect(tool,active);before=proof.context(snap);assert not proof.act(tool,active,snap,"keyInsert")["ok"];snap=proof.inspect(tool,active);assert proof.context(snap)==before
            receipts.append(("insert",guid,exact,sha(expected),draft_bmp,applied_bmp,sha(roi(applied))))
            current=expected
        # Remove original root endpoint: candidate at .75 changes rotation;
        # removing last Hand key later restores no-track setup semantics.
        snap=proof.inspect(tool,active)
        assert proof.act(tool,active,snap,"timeline:"+clip,action="set-value",value=750000)["ok"]
        for index,(key,row,x,y) in enumerate(((root_end,end_row,610,425),(hand_key,hand_row,431,447)),3):
            snap=proof.inspect(tool,active)
            assert proof.act(tool,active,snap,key)["ok"]
            snap=proof.inspect(tool,active);_,baseline=capture(tool,active,snap)
            assert proof.act(tool,active,snap,"keyRemove")["ok"]
            snap=proof.inspect(tool,active);ctx=proof.context(snap)
            assert ctx["keyDraftAxis"]=="remove" and ctx["sourceSha256"]==sha(current) and ctx["undo"]==index-1
            draft_bmp,draft=capture(tool,active,snap)
            assert pixel(draft,x,y)[:3]==bytes.fromhex("ee827e")
            if index==3:
                assert roi(draft)!=roi(baseline)
                assert proof.act(tool,active,snap,"agent:cancel-key")["ok"]
                snap=proof.inspect(tool,active);_,cancelled=capture(tool,active,snap);assert cancelled==baseline
                assert proof.act(tool,active,snap,"keyRemove")["ok"]
                snap=proof.inspect(tool,active)
            else:
                assert roi(draft)==roi(baseline)
            assert proof.act(tool,active,snap,"agent:review-key")["ok"]
            snap=proof.inspect(tool,active);review=proof.context(snap)
            expected=current.replace(row,b"",1)
            exact=sha(("openspine-typed-key-remove/1\n"+sha(current)+"\n"+str(index)+"\n"+key+"\n"+sha(expected)).encode())
            assert review["reviewed"] and review["planSha256"]==exact and review["resultSha256"]==sha(expected)
            assert proof.act(tool,active,snap,"agent:apply-key")["ok"]
            snap=proof.inspect(tool,active);ctx=proof.context(snap)
            assert ctx["sourceSha256"]==sha(expected) and ctx["selectedKey"]=="" and ctx["undo"]==index
            applied_bmp,applied=capture(tool,active,snap)
            assert pixel(applied,x,y)[:3]!=bytes.fromhex("ee827e") and roi(applied)==roi(draft)
            receipts.append(("remove",key,exact,sha(expected),draft_bmp,applied_bmp,sha(roi(applied))))
            current=expected
        snap=proof.inspect(tool,active);final_frame=applied
        assert proof.act(tool,active,snap,"agent:save-copy")["ok"]
        snap=proof.inspect(tool,active)
        assert (active["run"]/"data/Reviewed.spx").read_bytes()==current
        assert not proof.act(tool,active,snap,"agent:save-copy")["ok"]
        for i in range(4):
            snap=proof.inspect(tool,active);assert proof.act(tool,active,snap,"undo")["ok"]
        snap=proof.inspect(tool,active);assert proof.context(snap)["sourceSha256"]==sha(source) and proof.context(snap)["undo"]==0
        for i in range(4):
            snap=proof.inspect(tool,active);assert proof.act(tool,active,snap,"redo")["ok"]
        snap=proof.inspect(tool,active);_,redone=capture(tool,active,snap)
        assert redone==final_frame and proof.context(snap)["sourceSha256"]==sha(current)
        assert proof.digest(active["run"]/"data/Document.spx")==sha(source) and proof.digest(active["run"]/"data/ProjectManifest.tsv")==pin
        for name,encoded in PNG.items():assert (active["run"]/"data/Assets/Art"/name).read_bytes()==encoded
        assert client.call(tool,active,"close",proof.stamp(snap))["ok"] and active["child"].wait(timeout=3)==0
        print("Actual canonical local sampled insertion/root step/no-track child, exact removal/last bone key, draft markers, collision and 4 Undo/Redo PASS")
        print("structure source",sha(source),"manifest",pin,"final",sha(current),"RGBA",sha(final_frame))
        for receipt in receipts:print("structure",*receipt)
    except BaseException:
        if active["child"].poll() is not None:
            print(active["child"].stdout.read().decode(errors="replace").replace(active["token"],"[redacted]")[-2000:])
        raise
    finally:
        proof.stop_owned(active)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--compiler", type=Path, required=True)
    p.add_argument("--compiler-sha256", default=proof.COMPILER)
    p.add_argument("--font", type=Path, required=True)
    p.add_argument("--gui-tool", required=True)
    p.add_argument("--dev-only", action="store_true", help="Incremental rerun after paired Release gate already passed")
    p.add_argument("--values", action="store_true", help="Also verify all three exact value edits in a second isolated session using the same compiled Dev")
    p.add_argument("--structure", action="store_true", help="Verify sampled insertion/removal in another isolated session, same compiled Dev")
    p.add_argument("--structure-only", action="store_true", help="Incremental structure retry after adjacent paired retime/value/Release passed")
    ap = p.parse_args()
    compiler, font = ap.compiler.resolve(strict=True), ap.font.resolve(strict=True)
    assert proof.digest(compiler)==ap.compiler_sha256 and proof.digest(font)==proof.FONT
    env = proof.environment(os.environ)
    tool = client.load_tool(ap.gui_tool)
    with tempfile.TemporaryDirectory(prefix="openspine-typed-retime-") as temp:
        base = Path(temp).resolve()
        dev = proof.build(base, compiler, "EditorDev", env, False)
        project.report_relocations(base, "Dev", dev)
        if ap.structure_only:
            verify_structure(tool,base,dev,font,env)
            return
        if not ap.dev_only:
            release = proof.build(base, compiler, "Editor", env, False)
            project.report_relocations(base, "Release", release)
            # Previous unchanged ordinary Release golden; same executable, no
            # second compile. New project mode setup frame also unchanged.
            previous = base / "prior-release"
            tool.private_dir(previous, create=True)
            for d in ("Fixtures","Fonts","tmp"):
                (previous/d).mkdir(mode=0o700)
            shutil.copyfile(HERE/"profiles/Editor/fixtures/TypedEditor.spx", previous/"Fixtures/TypedEditor.spx")
            shutil.copyfile(font, previous/"Fonts/NotoSansSC-Regular.ttf")
            old = subprocess.run([str(release)], cwd=previous, env={**env,"WANG_SANDBOX":str(previous),"TMPDIR":str(previous/"tmp")}, capture_output=True, timeout=20)
            assert old.returncode==0 and proof.digest(previous/"After.rgba")=="96b33dd6d8cd04f7ac3889f4fc7ac22e817631be667a3617530ca9a5bc199948"
        selected = project.root_with_data(tool, base, "selected")
        pin = stage(selected)
        active = proof.start(tool, base, dev, font, "retime", env, lambda root: stager.materialize(selected/"data", pin, root))
        try:
            snap=proof.inspect(tool, active)
            assert proof.context(snap)["sourceSha256"]==sha(SOURCE) and proof.context(snap)["assetManifestSha256"]==pin
            assert proof.act(tool, active, snap, "stage:Animation")["ok"]
            snap=proof.inspect(tool, active)
            ctx=proof.context(snap)
            clip=ctx["clipId"]
            assert ctx["clip"]=="Move"
            clip_hash=clip.removeprefix("clip:")
            old_id="key:"+clip_hash+":"+proof.ROOT_BONE+":3ff0000000000000"
            new_id="key:"+clip_hash+":"+proof.ROOT_BONE+":3fe8000000000000"
            assert proof.act(tool,active,snap,"timeline:"+clip,action="set-value",value=500000)["ok"]
            snap=proof.inspect(tool,active)
            assert proof.act(tool,active,snap,old_id)["ok"]
            snap=proof.inspect(tool,active)
            ctx=proof.context(snap)
            assert ctx["selectedKey"]==old_id and ctx["selectedBoneGuid"]==proof.ROOT_BONE
            baseline_bmp, baseline=capture(tool,active,snap)
            assert pixel(baseline,610,425)[:3]==bytes.fromhex("8bc6ff")
            # Input and collision refusal leave exact frame/stamp unchanged.
            field="key-time:"+old_id
            snap=proof.inspect(tool,active);unchanged=proof.context(snap)
            assert not proof.act(tool,active,snap,field,action="set-value",value=0)["ok"]
            snap=proof.inspect(tool,active);assert proof.context(snap)==unchanged
            assert not proof.act(tool,active,snap,field,action="set-value",value=1000001)["ok"]
            snap=proof.inspect(tool,active);assert proof.context(snap)==unchanged
            assert proof.act(tool,active,snap,field,action="set-value",value=750000)["ok"]
            snap=proof.inspect(tool,active);ctx=proof.context(snap)
            assert ctx["keyDraft"] and ctx["keyDraftMicros"]==750000 and ctx["sourceSha256"]==sha(SOURCE) and ctx["undo"]==0
            draft_bmp,draft=capture(tool,active,snap)
            assert pixel(draft,521,425)[:3]==bytes.fromhex("9adaff") and roi(draft)!=roi(baseline)
            assert not proof.act(tool,active,snap,"agent:apply-key")["ok"]
            snap=proof.inspect(tool,active)
            assert proof.act(tool,active,snap,"agent:cancel-key")["ok"]
            snap=proof.inspect(tool,active)
            _,cancelled=capture(tool,active,snap)
            assert cancelled==baseline and not proof.context(snap)["keyDraft"]
            assert proof.act(tool,active,snap,field,action="set-value",value=750000)["ok"]
            snap=proof.inspect(tool,active);before_review=snap
            assert proof.act(tool,active,snap,"agent:review-key")["ok"]
            snap=proof.inspect(tool,active);review=proof.context(snap)
            exact=sha(("openspine-typed-retime/1\n"+sha(SOURCE)+"\n1\n"+old_id+"\n750000\n"+sha(RESULT)).encode())
            assert review["reviewed"] and review["reviewKind"]=="key" and review["planSha256"]==exact and review["resultSha256"]==sha(RESULT)
            assert not proof.act(tool,active,before_review,"agent:apply-key")["ok"]
            snap=proof.inspect(tool,active)
            assert proof.act(tool,active,snap,"agent:apply-key")["ok"]
            snap=proof.inspect(tool,active);ctx=proof.context(snap)
            assert ctx["sourceSha256"]==sha(RESULT) and ctx["selectedKey"]==new_id and ctx["undo"]==1 and not ctx["keyDraft"]
            applied_bmp,applied=capture(tool,active,snap)
            assert pixel(applied,521,425)[:3]==bytes.fromhex("8bc6ff") and roi(applied)==roi(draft)
            assert proof.act(tool,active,snap,"agent:save-copy")["ok"]
            snap=proof.inspect(tool,active)
            assert (active["run"]/"data/Reviewed.spx").read_bytes()==RESULT
            assert not proof.act(tool,active,snap,"agent:save-copy")["ok"]
            snap=proof.inspect(tool,active)
            assert proof.act(tool,active,snap,"undo")["ok"]
            snap=proof.inspect(tool,active)
            assert proof.context(snap)["sourceSha256"]==sha(SOURCE) and proof.context(snap)["selectedKey"]==old_id
            _,undone=capture(tool,active,snap)
            assert roi(undone)==roi(baseline)
            assert proof.act(tool,active,snap,"redo")["ok"]
            snap=proof.inspect(tool,active)
            assert proof.context(snap)["sourceSha256"]==sha(RESULT) and proof.context(snap)["selectedKey"]==new_id
            _,redone=capture(tool,active,snap)
            assert redone==applied
            assert proof.digest(active["run"]/"data/Document.spx")==sha(SOURCE)
            assert proof.digest(active["run"]/"data/ProjectManifest.tsv")==pin
            for name,data in PNG.items():
                assert (active["run"]/"data/Assets/Art"/name).read_bytes()==data
            assert client.call(tool,active,"close",proof.stamp(snap))["ok"] and active["child"].wait(timeout=3)==0
            print("Actual rigid key retime, staged preview ghost+pose, collision/co-timed distinct bone, exact source apply and Undo/Redo PASS")
            print("source",sha(SOURCE),"manifest",pin,"plan",exact,"result",sha(RESULT))
            print("baseline",baseline_bmp,sha(baseline),"draft",draft_bmp,sha(draft),"applied",applied_bmp,sha(applied),"viewport",sha(roi(applied)))
        except BaseException:
            if active["child"].poll() is not None:
                print(active["child"].stdout.read().decode(errors="replace").replace(active["token"],"[redacted]")[-2000:])
            raise
        finally:
            proof.stop_owned(active)
        if ap.values:
            verify_values(tool,base,dev,font,env)
        if ap.structure:
            verify_structure(tool,base,dev,font,env)

if __name__=="__main__":
    main()
