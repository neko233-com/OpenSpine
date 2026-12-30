#!/usr/bin/env python3
"""Independent tiny scene-media oracle. Requires actual frozen Wang stdout.
No codecs installed, no network, no real project/media. Run only after actual
official qualification with explicit existing ffmpeg/ffprobe executables.
This checks emitted bytes; the producer receipt separately proves execution.
"""
import argparse, hashlib, json, pathlib, re, runpy, struct, subprocess, tempfile
P=pathlib.Path
W,H,RATE,DELTA=7,5,30000,1001
SCENE="a4af3d64659df50a33f6f2f222a257a67ba1df85b06986280567551171664b71"
PNG="ef72435971adf56b2cac9758121b47df84552741825b1a51c529fabd90fa0fb7"
RGBA_HASHES=["99ffb9158c9a5ea58974e24eb795afa7b729a0cc236f4640c3735e0c9f90b4ed",
             "d0346749f8b0b4b0432f08bf4e15debb376e2fae8e18504c96b637ae5c1c6891",
             "510d78a7334b43e57da01b270142d1cccc299598295a2071d37db5d3fc2342f8"]
JPEG_VERIFIER="5349be3e10c7e11c2b37e14a53ed6152018ea5cf4313b3c479126baf8a798dd7"
MOV_VERIFIER="6c73fa818238a5c668fec2a5e24041cfb2094cdb6fa912988e6a56cb3de20167"
def need(ok,msg):
    if not ok: raise ValueError(msg)
def sha(data): return hashlib.sha256(data).hexdigest()
def read(path,maximum):
    need(path.is_file() and not path.is_symlink() and 0<path.stat().st_size<=maximum,"input extent/custody: "+str(path))
    return path.read_bytes()
def sha_file(path):
    with path.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def fixture(root):
    need(sha(read(root/"Scene.spx",2048))==SCENE,"exact synthetic source")
    need(sha(read(root/"Art/Scene.png",4096))==PNG,"exact synthetic image")
    frames=[read(root/f"Expected{i}.rgba",140) for i in range(3)]
    need([sha(f) for f in frames]==RGBA_HASHES and all(len(f)==140 and f[3::4]==b"\xff"*35 for f in frames),"independent synthetic reference")
    return frames
def output(path,expected_sha):
    raw=read(path,32*1024);need(sha(raw)==expected_sha,"actual stdout receipt SHA mismatch")
    rows=raw.decode("ascii").splitlines()
    labels=["RGBA0","JPEG","WEBP","RGBA1","RGBA2","MOV","SUBMOV"]
    need(len(rows)==8 and rows[-1]=="SceneMedia exact synthetic fixture","exact emitted record inventory")
    result={}
    for row,label in zip(rows,labels):
        key,sep,hex_=row.partition(":")
        need(key==label and sep==":" and re.fullmatch(r"[0-9a-fA-F]+",hex_) is not None and len(hex_)%2==0,"unexpected emitted record")
        result[label]=bytes.fromhex(hex_)
    return result
def webp_structure(data,rgba):
    need(len(data)==318 and data[:4]==b"RIFF" and data[8:16]==b"WEBPVP8L","literal VP8L container")
    need(struct.unpack_from("<I",data,4)==(310,) and struct.unpack_from("<I",data,16)==(298,),"RIFF exact bounds")
    need(data[20]==0x2f and struct.unpack_from("<I",data,21)==(6+4*16384,),"opaque 7x5 VP8L header")
    pos=25*8
    def bits(n):
        nonlocal pos
        need(pos+n<=len(data)*8,"bit extent")
        value=sum(((data[(pos+i)//8]>>((pos+i)%8))&1)<<i for i in range(n));pos+=n
        return value
    need(bits(3)==0,"no transforms/cache/meta tree")
    for green in (True,False,False,False):
        need(bits(1)==0 and bits(4)+4==12,"literal code lengths")
        need([bits(3) for _ in range(12)]==[0,0,1,0,0,0,0,0,0,0,0,1],"canonical prefix")
        need(bits(1)==0 and [bits(1) for _ in range(256)]==[1]*256,"literal tree")
        if green:need(bits(24)==0,"no LZ length symbols")
    need(bits(4)==1 and pos==25*8+1223,"distance singleton")
    decoded=bytearray()
    for _ in range(35):
        codes=[]
        for _ in range(4):
            symbol=0
            for _ in range(8):symbol=2*symbol+bits(1)
            codes.append(symbol)
        decoded.extend((codes[1],codes[0],codes[2],codes[3]))
    need(bytes(decoded)==rgba and pos==len(data)*8-1 and bits(1)==0,"exact hidden RGB/alpha and final pad")
def rgb(rgba):return bytes(v for i,v in enumerate(rgba) if i%4!=3)
def codec_path(path):
    need(path.is_absolute() and path.is_file(),"explicit existing decoder path required")
    return path.resolve(strict=True)
def capture(exe,args,limit=256*1024):
    # Own tiny synthetic inputs only; no stdout path supplied from inside
    # decoded data, no shell or network, bounded time/output after process.
    result=subprocess.run([str(exe),*args],capture_output=True,timeout=20,check=True)
    need(len(result.stdout)<=limit and len(result.stderr)<=limit,"oracle output bound")
    return result.stdout
def inspect(ffprobe,path):
    return json.loads(capture(ffprobe,["-v","error","-show_streams","-show_frames","-of","json",str(path)]))
def decode(ffmpeg,path,mode):
    return capture(ffmpeg,["-v","error","-nostdin","-threads","1","-i",str(path),"-map","0:v:0","-fps_mode","passthrough","-f","rawvideo","-pix_fmt",mode,"pipe:1"])
def one_video(probe,codec):
    streams=probe["streams"]
    need(len(streams)==1 and streams[0]["codec_type"]=="video" and streams[0]["codec_name"]==codec and (streams[0]["width"],streams[0]["height"])==(W,H),"exact one video stream and shape")
    return streams[0]
def independent_mov(data,frames,mov_helpers,folder,ffmpeg,ffprobe,label):
    # Reuse the exact reviewed independent structural oracle, with COUNT
    # scoped to this explicitly chosen fixture (3 or 1). No other globals or
    # source logic are patched; it verifies all atoms/sample table/raw pixels.
    count=len(frames);verify=mov_helpers["verify_structure"]
    g=verify.__globals__;old=g["COUNT"];need(old==3 and count in (1,3),"unreviewed cohort")
    try:
        g["COUNT"]=count
        verify(data,frames)
    finally:g["COUNT"]=old
    p=folder/(label+".mov");p.write_bytes(data)
    if ffprobe is not None:
        info=inspect(ffprobe,p);s=one_video(info,"rawvideo")
        need(s["pix_fmt"]=="argb" and s["time_base"]=="1/30000" and s["r_frame_rate"]=="30000/1001" and s["duration_ts"]==count*DELTA,"exact movie metadata")
        rows=info["frames"];need(len(rows)==count,"exact frame inventory")
        for i,row in enumerate(rows):
            need(row["pts"]==i*DELTA and row.get("duration",row.get("pkt_duration"))==DELTA,"exact relative video PTS/duration")
    pixels=decode(ffmpeg,p,"rgba");need(pixels==b"".join(frames),"exact opaque RGBA decode/order")
    # Independently observe decoded frame timebase, PTS and duration from
    # FFmpeg in addition to exact MOV atom/sample table validation.
    observed=subprocess.run([str(ffmpeg),"-v","info","-nostdin","-threads","1","-i",str(p),"-map","0:v:0","-fps_mode","passthrough","-vf","showinfo","-f","null","-"],capture_output=True,timeout=20,check=True)
    need(len(observed.stdout)<=256*1024 and len(observed.stderr)<=256*1024,"bounded FFmpeg timing output")
    log=observed.stderr.decode("utf-8",errors="strict")
    need(re.search(r"Stream #0:0.*Video: rawvideo .*argb, 7x5",log) and not re.search(r"Stream #0:[1-9].*Audio:",log),"one raw ARGB video, no audio")
    need("config in time_base: 1/30000, frame_rate: 30000/1001" in log,"exact independent timebase")
    timings=[(int(a),int(b),int(c)) for a,b,c in re.findall(r"n:\s*(\d+) pts:\s*(\d+).*?duration:\s*(\d+) .*?fmt:argb",log)]
    need(timings==[(i,i*DELTA,DELTA) for i in range(count)],"exact independently observed PTS/duration")
    return {"bytes":len(data),"sha256":sha(data),"decoded_sha256":sha(pixels),"pts":[i*DELTA for i in range(count)],"pts_proof":"exact structural sample timing and FFmpeg showinfo","time_base":"1/30000","frame_rate":"30000/1001"}
def main():
    a=argparse.ArgumentParser();a.add_argument("stdout",type=P);a.add_argument("stdout_sha256");a.add_argument("fixture",type=P)
    a.add_argument("jpeg_verifier",type=P);a.add_argument("mov_verifier",type=P);a.add_argument("--ffmpeg",type=P,required=True);a.add_argument("--ffprobe",type=P);a.add_argument("--structure-only-timing",action="store_true")
    x=a.parse_args();need(re.fullmatch(r"[0-9a-f]{64}",x.stdout_sha256) is not None,"expected producer receipt digest")
    frames=fixture(x.fixture);rows=output(x.stdout,x.stdout_sha256)
    need([rows[f"RGBA{i}"] for i in range(3)]==frames,"actual raster must match independent mathematical frame oracle")
    need(sha(read(x.jpeg_verifier,32768))==JPEG_VERIFIER and sha(read(x.mov_verifier,32768))==MOV_VERIFIER,"independent oracle source pins")
    j=runpy.run_path(str(x.jpeg_verifier));m=runpy.run_path(str(x.mov_verifier))
    need(bool(x.ffprobe)!=x.structure_only_timing,"choose actual ffprobe or explicit structural timing only")
    ffmpeg=codec_path(x.ffmpeg);ffprobe=codec_path(x.ffprobe) if x.ffprobe else None
    need(609<=len(rows["JPEG"])<=4096,"bounded JPEG")
    quant,blocks=j["parse"](rows["JPEG"],W,H,100)
    need(len(blocks)==3 and all(v==1 for table in quant for v in table),"exact one quality100 MCU")
    webp_structure(rows["WEBP"],frames[0])
    with tempfile.TemporaryDirectory(prefix="openspine-scene-media-oracle-") as td:
        folder=P(td)
        jp=folder/"frame.jpg";jp.write_bytes(rows["JPEG"])
        if ffprobe is not None:one_video(inspect(ffprobe,jp),"mjpeg")
        pixels=decode(ffmpeg,jp,"rgb24");ref=rgb(frames[0]);need(len(pixels)==len(ref)==105,"JPEG pixel extent")
        errors=[abs(a-b) for a,b in zip(pixels,ref)]
        mae=sum(errors)/len(errors);peak=max(errors)
        need(mae<=3 and peak<=8,"quality100 lossy JPEG orientation/color tolerance")
        wp=folder/"frame.webp";wp.write_bytes(rows["WEBP"])
        if ffprobe is not None:one_video(inspect(ffprobe,wp),"webp")
        web_pixels=decode(ffmpeg,wp,"rgba");need(web_pixels==frames[0],"independent WebP exact RGBA decode")
        movie=independent_mov(rows["MOV"],frames,m,folder,ffmpeg,ffprobe,"sequence")
        subset=independent_mov(rows["SUBMOV"],frames[1:2],m,folder,ffmpeg,ffprobe,"subset")
    print(json.dumps({"format":"openspine-scene-media-oracle/1","producer_stdout_sha256":x.stdout_sha256,
        "expected_source_sha256":SCENE,"raster_sha256":RGBA_HASHES,"ffmpeg_sha256":sha_file(ffmpeg),"ffprobe_sha256":sha_file(ffprobe) if ffprobe else None,"ffprobe_run":ffprobe is not None,"timing_proof":"structural sample tables, FFmpeg showinfo and ffprobe" if ffprobe else "structural sample tables and FFmpeg showinfo; ffprobe not run",
        "jpeg":{"bytes":len(rows["JPEG"]),"sha256":sha(rows["JPEG"]),"quality":100,"rgb_mean_abs_error":mae,"rgb_max_abs_error":peak},
        "webp":{"bytes":len(rows["WEBP"]),"sha256":sha(rows["WEBP"]),"exact_rgba":True},
        "mov":movie,"first_clip_frame":0,"subset_mov":subset,"subset_first_clip_frame":1,
        "scope":"actual emitted bytes and independent decoder only; producer custody separate; no audio, transparent scene, OS window or full project parity"},sort_keys=True))
if __name__=="__main__":main()
