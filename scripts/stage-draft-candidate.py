# SPDX-License-Identifier: AGPL-3.0-only
"""Retain a complete, verified candidate in the existing unpublished 1.0.0 draft.
Never delete old assets, create a release, publish, or overwrite a file in place.
"""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import shutil
from pathlib import Path

REPO = 'gravouilj/pdf-minimal'
RELEASE_ID = '470420059'
ROOT = Path(__file__).resolve().parents[1]
def sha256(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()
def gh(*args):
    return subprocess.check_output(['gh', *args], text=True, timeout=600)
def release():
    data = json.loads(gh('api', f'repos/{REPO}/releases/{RELEASE_ID}'))
    if data['draft'] is not True or data['tag_name'] != 'v1.0.0':
        raise RuntimeError('Expected the original unpublished 1.0.0 draft')
    return data
def find(name):
    assets = [a for a in release()['assets'] if a['name'] == name]
    if len(assets) > 1:
        raise RuntimeError('Ambiguous asset name: '+name)
    return assets[0] if assets else None
def check(asset, file):
    if (asset is None or asset['state'] != 'uploaded' or
        asset['size'] != file.stat().st_size or
        asset.get('digest') != 'sha256:'+sha256(file)):
        raise RuntimeError('Draft asset differs: '+file.name)
def rename(asset, name):
    release()
    if find(name):
        raise RuntimeError('Destination already exists: '+name)
    gh('api', '--method', 'PATCH', f'repos/{REPO}/releases/assets/{asset["id"]}',
       '-f', 'name='+name)
    result = find(name)
    if not result or result['id'] != asset['id'] or result.get('digest') != asset.get('digest'):
        raise RuntimeError('Renamed asset differs: '+name)
def main():
    if os.environ.get('GITHUB_REPOSITORY') != REPO or os.environ.get('GITHUB_REF') != 'refs/heads/main':
        raise RuntimeError('Official main only')
    if len(sys.argv) != 2 or sys.argv[1] not in ('PDF-Minimal-1.0.0-macOS-arm64','PDF-Minimal-1.0.0-Windows-x64'):
        raise RuntimeError('Expected a 1.0.0 platform stem')
    stem = sys.argv[1]
    folder = ROOT/'release-local'/'draft'/stem
    installer = folder/(stem+('.dmg' if stem.endswith('arm64') else '.exe'))
    sources = folder/(stem+'-sources.zip')
    review = folder/(stem+'-review.json')
    report = json.loads(review.read_text(encoding='utf-8'))
    commit = os.environ['GITHUB_SHA']
    if (report['build_commit'] != commit or report['candidate']['path'] != installer.name or
        report['candidate']['sha256'] != sha256(installer) or report['source_bundle_sha256'] != sha256(sources)):
        raise RuntimeError('Candidate provenance differs')
    for f in (installer,sources):
        sidecar = Path(str(f)+'.sha256')
        if sidecar.read_text(encoding='ascii').split() != [sha256(f), f.name]:
            raise RuntimeError('Invalid checksum sidecar')
    files = [installer, Path(str(installer)+'.sha256'), sources, Path(str(sources)+'.sha256'), review]
    release()
    with tempfile.TemporaryDirectory() as td:
        staged = {}
        # Upload and verify all new bytes before moving any canonical old name.
        for f in files:
            current = find(f.name)
            if current and current.get('digest') == 'sha256:'+sha256(f):
                check(current,f)
                continue
            name = 'staged-'+commit[:12]+'-'+f.name
            a = find(name)
            if a is None:
                copy = Path(td)/name
                shutil.copyfile(f,copy)
                release()
                gh('release','upload','v1.0.0',str(copy),'--repo',REPO)
                a = find(name)
            check(a,f)
            staged[f.name] = a
        for f in files:
            if f.name not in staged:
                continue
            old = find(f.name)
            if old:
                rename(old,'superseded-'+str(old['id'])+'-'+old['name'])
            rename(staged[f.name],f.name)
            check(find(f.name),f)
    for f in files:
        check(find(f.name),f)
    print('Verified new draft candidate and matching source archive:',stem,commit)
    print('Superseded assets remain in the unpublished draft for evidence. Remove them only after final review, before publication.')
if __name__ == '__main__':
    main()
