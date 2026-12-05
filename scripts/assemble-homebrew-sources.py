# SPDX-License-Identifier: AGPL-3.0-only
"""Assemble verified local Homebrew sources and notices for review, not publication."""
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
def sha_file(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def verified(path, digest, size=None):
    if not path.is_file() or path.is_symlink() or not re.fullmatch(r'[a-f0-9]{64}', digest):
        raise ValueError(f'Invalid evidence file: {path.name}')
    if (size is not None and path.stat().st_size != size) or sha_file(path) != digest:
        raise ValueError(f'Evidence mismatch: {path.name}')
    return path

def safe_name(name):
    if not re.fullmatch(r'[A-Za-z0-9._%+-]+', name) or name in ('.','..'):
        raise ValueError('Unsafe evidence name')
    return name

def main():
    if len(sys.argv) != 2 or not re.fullmatch(r'PDF-Minimal-\d+\.\d+\.\d+-macOS-(arm64|x86_64)', sys.argv[1]):
        raise SystemExit('Usage: python scripts/assemble-homebrew-sources.py PDF-Minimal-VERSION-macOS-ARCH')
    stem = sys.argv[1]
    folder = ROOT/'release-local'/'prepared'/stem
    inventory = json.loads((folder/'inventory.json').read_text(encoding='utf-8'))
    report = json.loads((folder/'source-collection'/'collection-report.json').read_text(encoding='utf-8'))
    version = inventory['app_version']
    if (inventory['git_clean'] is not True or report['version'] != version or
            stem != 'PDF-Minimal-'+version+'-'+report['target'] or report['build_commit'] != inventory['git_commit']):
        raise ValueError('Source report does not match candidate')
    evidence = ROOT/'release-local'/'audit'/('homebrew-'+version)
    entries, seen, leptonica = [], set(), None
    def add(source, destination):
        if destination in seen:
            raise ValueError('Duplicate archive entry')
        seen.add(destination)
        entries.append((source, destination))
    for recipe in report['recipes']:
        formula, name = safe_name(recipe['formula']), safe_name(recipe['file'])
        if recipe['unresolved'] or not recipe['items']:
            raise ValueError('Unresolved recipe: '+formula)
        path = verified(evidence/formula/'formula'/name, recipe['recipe_sha256'])
        add(path, 'recipes/'+formula+'/'+name)
        for item in recipe['items']:
            if not item['status'].startswith('verified-'):
                raise ValueError('Unverified source: '+formula)
            parts = item['file'].split('/')
            if len(parts) != 2 or parts[0] != formula:
                raise ValueError('Invalid source path')
            source = verified(folder/'source-collection'/formula/safe_name(parts[1]), item['sha256'])
            add(source, 'sources/'+item['file'])
            if formula.startswith('leptonica-') and source.name.endswith('.tar.gz'):
                if leptonica is not None:
                    raise ValueError('Ambiguous Leptonica source archive')
                leptonica = source
    # Match the formula list recorded in the actual runtime inventory.
    versions = next(x for x in inventory['runtime_files'] if x['path']=='notices/homebrew-versions.txt')
    versions_path = verified(folder/versions['path'], versions['sha256'], versions['bytes'])
    expected = {line.replace(' ', '-', 1) for line in versions_path.read_text().splitlines() if line}
    actual = {recipe['formula'] for recipe in report['recipes']}
    if actual != expected:
        raise ValueError('Recipe list does not match runtime formula list')
    for item in inventory['runtime_files']:
        if not item['path'].startswith('notices/'):
            continue
        parts = item['path'].split('/')
        for part in parts:
            safe_name(part)
        # Exclude machine/build metadata from the review archive.
        if item['path'] in ('notices/build-manifest.json','notices/homebrew-versions.txt'):
            continue
        add(verified(folder.joinpath(*parts), item['sha256'], item['bytes']), item['path'])
    if leptonica is None:
        raise ValueError('Leptonica source missing')
    # For the exact verified 1.87.0 release, retain the upstream tag's
    # original notice even if the release tarball uses a different filename.
    # Do not silently substitute this notice for a different source version.
    expected_archive = 'c73363397f96eb1295602bf44d708a994ad42046c791bf03ea0505d829bdb6a7'
    if sha_file(leptonica) != expected_archive:
        raise ValueError('Leptonica source changed; review its exact license before assembly')
    notice = ROOT/'third-party-notices'/'leptonica-1.87.0.txt'
    license_text = notice.read_bytes()
    blob_hash = hashlib.sha1(b'blob '+str(len(license_text)).encode('ascii')+b'\x00'+license_text).hexdigest()
    if blob_hash != '73d44c601c0746534128804c3fb0b93772897f82':
        raise ValueError('Pinned upstream Leptonica notice differs')
    print('Leptonica notice: verified upstream tag 1.87.0 (exact source archive pinned)')
    output = folder/(stem+'-homebrew-source-review.zip')
    if output.exists():
        raise FileExistsError('Review archive already exists; preserve or rename it')
    temporary = output.with_suffix('.partial')
    try:
        with zipfile.ZipFile(temporary, 'x', compression=zipfile.ZIP_STORED, allowZip64=True, strict_timestamps=False) as z:
            for source, dest in entries:
                z.write(source, dest)
            z.writestr('notices/additional/Leptonica-license.txt', license_text)
            z.writestr('README-REVIEW.txt', 'Local review archive — NOT approved for public distribution.\n'
                       'Contains verified recipe files, their literal source inputs and inventoried notices.\n'
                       'Review recipe contents, test resources, exact binary provenance, additional native/Python/Rust/JS notices and applicable corresponding source obligations before distribution.\n'
                       'No receipts, raw inventories or installers included.\n')
        temporary.rename(output)
    finally:
        if temporary.exists():
            temporary.unlink()
    print('Local review archive:', output)
    print('Entries:', len(entries)+2)
    checksum = sha_file(output)
    (folder/'homebrew-source-evidence.json').write_text(json.dumps({'build_commit':inventory['git_commit'],
        'candidate_sha256':inventory['candidate']['sha256'],'archive_sha256':checksum},indent=2)+'\n',encoding='utf-8')
    print('SHA-256:', checksum)
if __name__ == '__main__':
    main()
