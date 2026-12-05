# SPDX-License-Identifier: AGPL-3.0-only
"""Inspect the actual 1.0.0 source archives and exact Pillow wheels without building."""
import hashlib
import json
import re
import sys
import tempfile
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

EXPECTED = {}
REQUIRED = {
    'PDF-Minimal-1.0.0-macOS-arm64.dmg',
    'PDF-Minimal-1.0.0-Windows-x64.exe',
    'PDF-Minimal-1.0.0-macOS-arm64-sources.zip',
    'PDF-Minimal-1.0.0-Windows-x64-sources.zip',
}

def load_expected(metadata):
    release=json.loads(metadata.read_text(encoding='utf-8-sig'))
    if release['tag_name']!='v1.0.0' or release['draft'] is not True:
        raise ValueError('Expected unpublished v1.0.0 draft')
    for asset in release['assets']:
        filename=asset['name']
        if filename not in REQUIRED:
            continue
        sha=asset.get('digest','')
        if filename in EXPECTED or asset['state']!='uploaded' or not re.fullmatch(r'sha256:[a-f0-9]{64}',sha):
            raise ValueError('Invalid draft asset metadata')
        EXPECTED[filename]={'bytes':asset['size'],'sha256':sha.removeprefix('sha256:')}
    if set(EXPECTED)!=REQUIRED:
        raise ValueError('Incomplete release asset set')

def digest(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()
def check(p):
    expected=EXPECTED[p.name]
    if p.stat().st_size!=expected['bytes'] or digest(p)!=expected['sha256']:
        raise ValueError('Asset mismatch: '+p.name)
    print('Verified retained asset:',p.name,flush=True)
def download_wheel(item, dest):
    url=item['wheel']
    parsed=urllib.parse.urlsplit(url)
    sha=item['wheel_sha256']
    if parsed.scheme!='https' or parsed.netloc!='files.pythonhosted.org' or parsed.query or parsed.fragment or not re.fullmatch(r'[a-f0-9]{64}',sha):
        raise ValueError('Unexpected wheel URL or hash')
    with urllib.request.urlopen(url,timeout=60) as r, dest.open('xb') as f:
        if urllib.parse.urlsplit(r.geturl()).netloc!='files.pythonhosted.org':
            raise ValueError('Unexpected wheel redirect')
        size=0
        while chunk:=r.read(1024*1024):
            size+=len(chunk)
            if size>100*1024*1024:
                raise ValueError('Wheel too large')
            f.write(chunk)
    if digest(dest)!=sha:
        raise ValueError('Wheel digest differs from recorded build input')
    print('Verified exact Pillow wheel:',parsed.path.rsplit('/',1)[-1],sha,flush=True)

def inspect_bundle(p):
    check(p)
    with zipfile.ZipFile(p) as z:
        if z.testzip() is not None:
            raise ValueError('Corrupt archive: '+p.name)
        index=json.loads(z.read('SOURCE-INDEX.json'))
        filename=index['candidate']['path']
        if index['candidate']['sha256']!=EXPECTED[filename]['sha256'] or index['candidate']['bytes']!=EXPECTED[filename]['bytes']:
            raise ValueError('Source index does not match retained installer')
        names=set(z.namelist())
        assert 'application-source.zip' in names
        if not re.fullmatch(r'[a-f0-9]{40}',index['build_commit']) or index['python_version']!='3.15.2':
            raise ValueError('Invalid source commit or superseded CPython')
        if not any(x['name'].lower()=='pillow' and x['version']=='13.0.0' for x in index['python_packages']):
            raise ValueError('Superseded Pillow candidate')
        # Check actual application source contents, not just the index declaration.
        import io, subprocess
        commit=index['build_commit']
        subprocess.run(['git','merge-base','--is-ancestor',commit,'HEAD'],check=True)
        with zipfile.ZipFile(io.BytesIO(z.read('application-source.zip'))) as application:
            for path in ('engine/requirements.txt','engine/build-requirements.txt','package-lock.json','src-tauri/Cargo.lock','engine/pdf_engine.py'):
                data=subprocess.check_output(['git','show',commit+':'+path],timeout=30)
                archived=application.read(path)
                if archived!=data:
                    # Git archive may apply Windows checkout EOL conversion. Accept only
                    # exact CRLF-to-LF equivalence for these explicitly named text files.
                    if filename.endswith('.exe') and archived.replace(b'\r\n',b'\n')==data.replace(b'\r\n',b'\n'):
                        print('Verified Windows line-ending-only difference:',path,flush=True)
                    else:
                        raise ValueError('Application source mismatch: '+path)
            if b'Pillow==13.0.0' not in application.read('engine/requirements.txt'):
                raise ValueError('Superseded source tree')
        print('Application source revision:',index['build_commit'],flush=True)
        py=index['python_packages']
        print('CPython:',index['python_version'],flush=True)
        print('Native worker filenames:',json.dumps(index['worker_native_filenames'],ensure_ascii=True),flush=True)
        print('Recorded local codec versions (supplementary):',json.dumps(index['local_codec_versions'],ensure_ascii=True),flush=True)
        print('License expressions in Cargo graph:',json.dumps(sorted({str(x.get('license')) for x in index['rust_packages']})),flush=True)
        print('Non-permissive or undeclared Cargo license expressions:',json.dumps([{k:x.get(k) for k in ('name','version','license')} for x in index['rust_packages'] if not x.get('license') or re.search(r'GPL|MPL|EPL|CDDL|AGPL|LicenseRef',x['license'],re.I)]),flush=True)
        print('Notices and Python source archive count:',sum(n.startswith('notices/') for n in names),sum(n.startswith('python-sources/') for n in names),flush=True)
        print('Python source records:',json.dumps([{k:x.get(k) for k in ('name','version','source','sha256','review')} for x in py]),flush=True)
        pillow=next(x for x in py if x['name'].lower()=='pillow')
        with tempfile.TemporaryDirectory() as td:
            wheel=Path(td)/'pillow.whl'
            download_wheel(pillow,wheel)
            with zipfile.ZipFile(wheel) as w:
                sboms=[n for n in w.namelist() if '.dist-info/sboms/' in n and n.endswith('.json')]
                if not sboms:
                    print('No wheel SBOM found; inspect exact build recipes and native dependencies manually.',flush=True)
                for n in sboms:
                    bom=json.loads(w.read(n))
                    components=[]
                    for c in bom.get('components',[]):
                        components.append({k:c.get(k) for k in ('name','version','licenses','purl') if c.get(k) is not None})
                    print('Pillow SBOM components:',json.dumps(components,ensure_ascii=True),flush=True)
                print('Pillow wheel license entries:',json.dumps([n for n in w.namelist() if '.dist-info/licenses/' in n]),flush=True)
        print('Source archive structural checks passed; this is not a license clearance.',flush=True)

def main():
    directory=Path(sys.argv[1])
    load_expected(Path(sys.argv[2]))
    for filename in EXPECTED:
        if filename.endswith('.zip'):
            inspect_bundle(directory/filename)
        else:
            check(directory/filename)
if __name__=='__main__':
    main()
