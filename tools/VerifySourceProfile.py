#!/usr/bin/env python3
"""Native CLI exact source profile and relative asset remapping acceptance."""
import argparse
import base64
import hashlib
import pathlib
import subprocess
import tempfile


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('cli');cli=parser.parse_args().cli
    pathlib.Path('build').mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='source-profile-',dir='build') as td:
        folder=pathlib.Path(td);source=folder/'Original.spx';target=folder/'Native.spx';roundtrip=folder/'Roundtrip.spx';reject=folder/'Rejected.spx'
        metadata=b'{ "spine":"4.3.12", "images":"Images/", "hash":"frozen", "width":1.23000000000000000001e2, "fps":30.0 }'
        root=b'"\\u0041rt"'
        raw=(b'{"format":"spine-editor-x-project","version":1,"skeletons":[{"name":"Clock","assetRoot":'+root+
             b',"document":{"skeleton":'+metadata+b',"bones":[{"name":"Root"}],"slots":[{"name":"Dial","bone":"Root","attachment":"Dial"}],'
             b'"skins":[{"name":"default","attachments":{"Dial":{"Dial":{"path":"Dial.png","width":12,"height":8}}}}]}}]}')
        source.write_bytes(raw)
        def run(*args,ok=True):
            result=subprocess.run([cli,*map(str,args)],capture_output=True,timeout=15);assert (result.returncode==0)==ok,result;return result.stdout.decode()
        run('import-editor-project',source,target)
        native=target.read_bytes();assert native.startswith(b'SPX\t5\n')
        profile=next(line.split(b'\t') for line in native.splitlines() if line.startswith(b'source-profile\t'))
        assert len(profile)==4 and base64.b64decode(profile[1])==b'Art' and base64.b64decode(profile[2])==root and base64.b64decode(profile[3])==metadata
        report=run('inspect',target);assert 'region\tDial\tDial\tRoot\tArt/Images/Dial.png' in report
        assert 'source-profile\tArt\t'+hashlib.sha256(metadata).hexdigest() in report
        run('roundtrip',target,roundtrip);assert roundtrip.read_bytes()==native and source.read_bytes()==raw
        for bad in (raw.replace(b'Images/',b'../Images/'),raw.replace(root,b'"/Art"'),raw.replace(b'4.3.12',b'4.4'),raw.replace(b'"fps":30.0',b'"fps":30.0,"audio":"Audio/"')):
            source.write_bytes(bad);run('import-editor-project',source,reject,ok=False);assert not reject.exists() and source.read_bytes()==bad
        # Absent assetRoot is represented by an empty root lexeme, not guessed.
        absent=raw.replace(b',"assetRoot":'+root,b'');source.write_bytes(absent);run('import-editor-project',source,reject)
        profile2=next(line.split(b'\t') for line in reject.read_bytes().splitlines() if line.startswith(b'source-profile\t'))
        assert base64.b64decode(profile2[1])==b'.' and profile2[2]==b'' and base64.b64decode(profile2[3])==metadata
        assert 'region\tDial\tDial\tRoot\tImages/Dial.png' in run('inspect',reject)
        print('PASS: exact original root lexeme and metadata tokens, canonical path remap, byte-exact SPX5, absent root profile, unsupported metadata/paths refused')


if __name__=='__main__':main()
