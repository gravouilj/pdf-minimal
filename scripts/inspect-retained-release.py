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

EXPECTED = {
  "PDF-Minimal-1.0.0-macOS-arm64-sources.zip": {
    "bytes": 235432048,
    "sha256": "67d0d3da82058113a9db3d1e203d46e28d8bd933f80541bf3a577baa3e1e989a"
  },
  "PDF-Minimal-1.0.0-macOS-arm64.dmg": {
    "bytes": 45273754,
    "sha256": "48e9567587f5331f3dca71927cb8929f2bb0689b6609ed53bfa2ba0c06221791"
  },
  "PDF-Minimal-1.0.0-Windows-x64-sources.zip": {
    "bytes": 136636483,
    "sha256": "864843803b64e03c9582ae0eecd4dda3bb9eeaeba69dbcb49b009a0ace3759f7"
  },
  "PDF-Minimal-1.0.0-Windows-x64.exe": {
    "bytes": 38719855,
    "sha256": "b85d88a2ae1f60667f4a4fcc11de1ab25462366e69a152986a3a681aa8b9d9fb"
  }
}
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
        expected_commit='68c4d9de0380f0bfc3597b81b15ebfefc6a03cdb' if 'macOS' in filename else '077765e8c6dc3b814f5b65558d0c136b2b9feaf2'
        if index['build_commit']!=expected_commit:
            raise ValueError('Unexpected source commit')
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
    for filename in EXPECTED:
        if filename.endswith('.zip'):
            inspect_bundle(directory/filename)
        else:
            check(directory/filename)
if __name__=='__main__':
    main()
