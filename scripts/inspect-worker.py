# SPDX-License-Identifier: AGPL-3.0-only
"""Inspect a trusted locally built worker without executing it or uploading data."""
import argparse
import hashlib
import importlib.metadata as md
import json
import re
from pathlib import Path, PurePosixPath
from PyInstaller.archive.readers import CArchiveReader

ROOT = Path(__file__).resolve().parents[1]
def sha_file(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()
def sha_bytes(data):
    return hashlib.sha256(data).hexdigest()
def inspect_worker(worker, inventory):
    expected = [r for r in inventory['runtime_files']
                if r['path'] in ('pdf-worker', 'pdf-worker.exe')]
    actual = sha_file(worker)
    if len(expected) != 1 or expected[0]['sha256'] != actual or expected[0]['bytes'] != worker.stat().st_size:
        raise ValueError('Worker does not match the recorded candidate. Do not mix build evidence.')
    archive = CArchiveReader(str(worker))
    native, licenses = [], []
    for name in sorted(archive.toc):
        # The archive is inspected in memory; no archive paths are extracted to disk.
        normalized = name.replace('\\', '/')
        leaf = PurePosixPath(normalized).name
        if re.search(r'\.(?:dylib|dll|pyd|so)(?:\.\d+)*$', leaf, re.I) or normalized.endswith('/Python'):
            data = archive.extract(name)
            native.append({'entry': normalized, 'bytes': len(data), 'sha256': sha_bytes(data)})
        elif re.match(r'^(license|licence|copying|notice|copyright)', leaf, re.I):
            data = archive.extract(name)
            licenses.append({'entry': normalized, 'sha256': sha_bytes(data),
                             'text': data.decode('utf-8', errors='replace')})
    return actual, native, licenses

def environment_metadata(manifest):
    expected = {}
    for line in manifest.get('python_packages', []):
        if '==' in line:
            k, v = line.split('==', 1)
            expected[k.lower().replace('_', '-')] = v
    result = {}
    for name in ('pypdf', 'Pillow', 'pillow-heif', 'PyInstaller'):
        key = name.lower().replace('_', '-')
        try:
            d = md.distribution(name)
            item = {'version': d.version, 'matches_build_manifest': expected.get(key) == d.version,
                    'license_expression': d.metadata.get('License-Expression'),
                    'license': d.metadata.get('License'),
                    'wheel_tags': [l.removeprefix('Tag: ') for l in (d.read_text('WHEEL') or '').splitlines() if l.startswith('Tag: ')]}
            # Only license texts, never local paths, direct_url or receipts.
            notices = []
            for f in d.files or []:
                if re.match(r'^(license|licence|copying|notice|copyright)', f.name, re.I) and not f.name.endswith(('.py', '.pyc')):
                    p = Path(d.locate_file(f))
                    if p.is_file() and p.stat().st_size <= 2 * 1024 * 1024:
                        data = p.read_bytes()
                        notices.append({'name': f.name, 'sha256': sha_bytes(data),
                                        'text': data.decode('utf-8', errors='replace')})
            item['notices'] = notices
            result[key] = item
        except md.PackageNotFoundError:
            result[key] = {'error': 'Not installed in inspection environment'}
    features = {}
    if result.get('pillow', {}).get('matches_build_manifest'):
        from PIL import features as pil_features
        features['pillow'] = {name: pil_features.version(name) for name in pil_features.get_supported()}
    if result.get('pillow-heif', {}).get('matches_build_manifest'):
        import pillow_heif
        features['heif'] = pillow_heif.libheif_info()
    return result, features

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('worker', type=Path)
    parser.add_argument('inventory', type=Path)
    args = parser.parse_args()
    inventory = json.loads(args.inventory.read_text(encoding='utf-8'))
    manifest = inventory['manifest']
    actual, native, licenses = inspect_worker(args.worker, inventory)
    packages, features = environment_metadata(manifest)
    families = sorted({PurePosixPath(r['entry']).name for r in native})
    report = {'status': 'REVIEW REQUIRED — NOT FOR DISTRIBUTION',
              'version': inventory['app_version'], 'build_commit': inventory['git_commit'],
              'worker_sha256': actual, 'worker_matches_candidate_inventory': True,
              'native_entries': native, 'native_filenames': families,
              'embedded_notices': licenses,
              'local_environment_packages': packages,
              'local_environment_codec_info': features,
              'x265_present': any('x265' in n.lower() for n in families),
              'limitations': ['Local package metadata and codec queries are not proof of exact frozen binary provenance, even when versions match.',
                              'Native filenames may encode ABI numbers rather than source versions.',
                              'Review upstream build recipes, licenses, exact sources, relinking and codec patent obligations.',
                              'The archive reader does not establish a complete native dependency graph or legal compliance.']}
    out = args.inventory.parent / 'worker-source-review.json'
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False, default=str) + '\n', encoding='utf-8')
    print(json.dumps({'worker_matches_candidate_inventory': True, 'native_entries': len(native),
                      'unique_native_filenames': len(families), 'embedded_notices': len(licenses),
                      'x265_present': report['x265_present'], 'report': out.name}, indent=2))
if __name__ == '__main__':
    main()
