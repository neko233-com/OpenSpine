#!/usr/bin/env python3
"""Independently verify an immutable opaque project/companion snapshot."""
import argparse
import base64
import concurrent.futures
import hashlib
import json
import pathlib
import subprocess
import tempfile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cli')
    cli = parser.parse_args().cli
    pathlib.Path('build').mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='editor-snapshot-', dir='build') as folder:
        folder = pathlib.Path(folder)
        source = folder / 'Source.spx'; side = folder / 'Source.spx.spineeditorx.json'
        archive = folder / 'Archive.spx.snapshot.json'; race = folder / 'Race.spx.snapshot.json'
        project_part = folder / 'Project.payload'; side_part = folder / 'Companion.payload'
        raw = ('{\r\n"format":"spine-editor-x-project","version":1,"extensions":{"x":9007199254740993123456789},'
               '"skeletons":[{"name":"翼","document":{"bones":[{"name":"Root"}]}}]}\r\n').encode()
        companion = ('{\r\n"format":"SpineEditorX.authoring","version":99,"unknown":1.23000000000000000001}\r\n').encode()
        source.write_bytes(raw); side.write_bytes(companion)

        def call(*args):
            return subprocess.run([cli,*map(str,args)],capture_output=True,timeout=15)

        def run(*args, ok=True):
            result=call(*args);assert (result.returncode==0)==ok,result
            return result.stdout.decode()

        run('snapshot-editor-project',source,archive)
        captured=archive.read_bytes();obj=json.loads(captured)
        assert obj['format']=='openspine-editor-snapshot' and obj['version']==1
        assert base64.b64decode(obj['projectBase64'],validate=True)==raw
        assert base64.b64decode(obj['companionBase64'],validate=True)==companion
        assert obj['projectSha256']==hashlib.sha256(raw).hexdigest()
        assert obj['companionSha256']==hashlib.sha256(companion).hexdigest()
        report=json.loads(run('inspect-editor-snapshot',archive));assert report['projectBytes']==len(raw) and report['companionBytes']==len(companion)
        run('extract-editor-snapshot',archive,project_part,'project');run('extract-editor-snapshot',archive,side_part,'companion')
        assert project_part.read_bytes()==raw and side_part.read_bytes()==companion
        run('snapshot-editor-project',source,archive,ok=False)
        run('extract-editor-snapshot',archive,project_part,'project',ok=False)
        run('extract-editor-snapshot',archive,folder/'Active.spx','project',ok=False)
        assert archive.read_bytes()==captured and source.read_bytes()==raw and side.read_bytes()==companion
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
            jobs=[executor.submit(call,'snapshot-editor-project',source,race) for _ in range(2)]
            results=[job.result() for job in jobs]
        assert sum(result.returncode==0 for result in results)==1,results
        run('inspect-editor-snapshot',race)
        tampered=folder/'Tampered.spx.snapshot.json';obj['projectBase64']='!'+obj['projectBase64'][1:];tampered.write_text(json.dumps(obj))
        run('inspect-editor-snapshot',tampered,ok=False);run('extract-editor-snapshot',tampered,folder/'Rejected.payload','project',ok=False)
        assert not (folder/'Rejected.payload').exists()
        assert not any(p.name.startswith('.tmp-') for p in folder.iterdir())
        print('PASS: independent raw Base64/SHA256 project+unknown companion, exact inactive payloads, one race winner, tampering/active path rejection, no mutation')


if __name__ == '__main__':
    main()
