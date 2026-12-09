# SPDX-License-Identifier: AGPL-3.0-only
"""Verify local candidate/source pairing; print only selected review facts, not raw receipts."""
import hashlib
import json
import sys
import zipfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()
def main():
    if len(sys.argv)!=2 or sys.argv[1] not in (
        'PDF-Minimal-1.1.0-macOS-arm64','PDF-Minimal-1.1.0-Windows-x64',
        'PDF-Minimal-1.2.0-macOS-arm64','PDF-Minimal-1.2.0-Windows-x64'):
        raise ValueError('Expected an approved platform stem')
    stem=sys.argv[1]
    version=stem.split('-')[2]
    local=ROOT/'release-local'
    folder=local/'draft'/stem
    mac=stem.endswith('macOS-arm64')
    inv=json.loads((local/'audit'/stem/'inventory.json').read_text(encoding='utf-8'))
    report=json.loads((folder/(stem+'-review.json')).read_text(encoding='utf-8'))
    bundle=folder/(stem+'-sources.zip')
    installer=folder/(stem+('.dmg' if mac else '.exe'))
    assert inv['app_version']==version and inv['git_clean'] is True
    assert report['build_commit']==inv['git_commit'] and report['candidate']==inv['candidate']
    assert sha(installer)==inv['candidate']['sha256']
    assert installer.stat().st_size==inv['candidate']['bytes']
    assert sha(bundle)==report['source_bundle_sha256']
    with zipfile.ZipFile(bundle) as z:
        assert z.testzip() is None
        index=json.loads(z.read('SOURCE-INDEX.json'))
        assert index['version']==version
        assert index['build_commit']==inv['git_commit'] and index['candidate']==inv['candidate']
        assert 'application-source.zip' in z.namelist()
        assert ('homebrew-sources.zip' if mac else 'ghostscript-source/ghostpdl-10.08.0.tar.xz') in z.namelist()
        supplemental=index['supplemental_sources']['sources']
        assert len(supplemental)==20 and len({row['path'] for row in supplemental})==20
        for row in supplemental:
            with z.open(row['path']) as f:
                assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256']
        wheels=[p for p in index['python_packages'] if p['name'].lower()=='pillow']
        assert len(wheels)==1 and wheels[0]['version']=='13.0.0'
        print(json.dumps({
            'status':'REVIEW REQUIRED — no distribution authorization',
            'version':index['version'],'target':index['target'],'build_commit':index['build_commit'],
            'installer_sha256':inv['candidate']['sha256'],'source_archive_sha256':sha(bundle),
            'source_archive_bytes':bundle.stat().st_size,
            'python_packages':report['python_packages'],'rust_packages':report['rust_packages'],
            'npm_packages':report['npm_packages'],
            'pillow_wheel_sha256':wheels[0]['wheel_sha256'],
            'native_filenames':index['worker_native_filenames'],
            'codec_versions_from_build_environment':index['local_codec_versions'],
            'missing_rust_notices':report['missing_rust_notices'],
            'missing_npm_notices':report['missing_npm_notices'],
            'python_source_review':report['python_source_review'],
            'remaining':index['review'],
        },indent=2,ensure_ascii=True))
    print('OK — source ZIP integrity and exact candidate/source pairing; no files uploaded.')
if __name__=='__main__': main()
