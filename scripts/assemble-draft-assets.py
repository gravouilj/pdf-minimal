# SPDX-License-Identifier: AGPL-3.0-only
"""Collect candidate source and notice assets for an unpublished release."""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import tempfile
import tomllib
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path
from supplemental_sources import add_supplemental_sources

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT/'release-local'
GS_SHA = '94943e3c4adb7115d132b3c28b913672f2e62e6a9d802f7e754e716b1634174a'

def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def verified(path, sha, size=None):
    if not path.is_file() or path.is_symlink() or not re.fullmatch(r'[a-f0-9]{64}', sha):
        raise ValueError('Missing or invalid file: '+path.name)
    if digest(path) != sha or (size is not None and path.stat().st_size != size):
        raise ValueError('Checksum or size mismatch: '+path.name)
    return path

def name(value):
    if not value or value in ('.','..') or re.search(r'[/\\:\x00-\x1f]',value):
        raise ValueError('Unsafe archive component')
    return value

def run(*args, binary=False):
    return subprocess.check_output(args,cwd=ROOT,timeout=420,text=not binary)

def notice_files(folder):
    return sorted(p for p in folder.iterdir() if p.is_file() and not p.is_symlink()
                  and p.stat().st_size <= 2*1024*1024
                  and re.match(r'^(license|licence|copying|copyright|notice|authors)(?:[._ -]|$)',p.name,re.I))

def write_notices(z, folder, prefix):
    files=notice_files(folder)
    for p in files:
        z.write(p,prefix+'/'+name(p.name))
    return [p.name for p in files]

def download(url, dest, sha):
    parsed=urllib.parse.urlsplit(url)
    if parsed.scheme!='https' or parsed.netloc!='files.pythonhosted.org' or parsed.query or parsed.fragment:
        raise ValueError('Unexpected PyPI download URL')
    with urllib.request.urlopen(url,timeout=120) as r, dest.open('xb') as f:
        if urllib.parse.urlsplit(r.geturl()).netloc!='files.pythonhosted.org':
            raise ValueError('Unexpected download redirect')
        total=0
        while chunk:=r.read(1024*1024):
            total+=len(chunk)
            if total>250*1024*1024:
                raise ValueError('Source exceeds size limit')
            f.write(chunk)
    verified(dest,sha)

def python_sources(z, manifest, temp):
    result=[]
    for item in manifest['pypi_artifacts']:
        package,version=item['name'],item['version']
        if not re.fullmatch(r'[A-Za-z0-9._+!-]+',package) or not re.fullmatch(r'[A-Za-z0-9._+!-]+',version):
            raise ValueError('Invalid Python package identity')
        with urllib.request.urlopen('https://pypi.org/pypi/'+package+'/'+version+'/json',timeout=60) as response:
            meta=json.load(response)
        if not any(a['url']==item['url'] and a['digests']['sha256']==item['sha256'] for a in meta['urls']):
            raise ValueError('Recorded wheel absent from PyPI release: '+package)
        row={'name':package,'version':version,'wheel':item['url'],'wheel_sha256':item['sha256']}
        sources=[a for a in meta['urls'] if a['packagetype']=='sdist']
        if not sources:
            row['review']='No PyPI sdist; obtain exact upstream source'
        else:
            a=next((x for x in sources if x['filename'].endswith('.tar.gz')),sources[0])
            dest=temp/name(a['filename'])
            download(a['url'],dest,a['digests']['sha256'])
            z.write(dest,'python-sources/'+dest.name)
            row.update(source=a['url'],sha256=a['digests']['sha256'])
            dest.unlink()
        result.append(row)
        print('Python source reviewed:',package,version,flush=True)
    return result

def rust_notices(z, target):
    metadata=json.loads(run('cargo','metadata','--locked','--format-version','1',
                           '--manifest-path','src-tauri/Cargo.toml','--filter-platform',target))
    ids={node['id'] for node in metadata['resolve']['nodes']}
    lock=tomllib.loads((ROOT/'src-tauri'/'Cargo.lock').read_text(encoding='utf-8'))
    checksums={(p['name'],p['version']):p.get('checksum') for p in lock['package']}
    result=[]
    for p in metadata['packages']:
        if p['id'] not in ids or not p.get('source'):
            continue
        package,version=name(p['name']),name(p['version'])
        if p['source']!='registry+https://github.com/rust-lang/crates.io-index':
            raise ValueError('Non-crates.io dependency requires review: '+package)
        folder=Path(p['manifest_path']).parent
        prefix='rust-notices/'+package+'-'+version
        files=write_notices(z,folder,prefix)
        if p.get('license_file'):
            lf=(folder/p['license_file']).resolve()
            if lf.is_relative_to(folder.resolve()) and lf.is_file() and lf.name not in files and lf.stat().st_size<=2*1024*1024:
                z.write(lf,prefix+'/'+name(lf.name))
                files.append(lf.name)
        result.append({'name':package,'version':version,'license':p.get('license'),
                       'source':'https://crates.io/api/v1/crates/'+package+'/'+version+'/download',
                       'sha256':checksums.get((package,version)), 'notices':files,
                       'review':None if files else 'No separate license file captured; inspect exact source'})
    return sorted(result,key=lambda p:(p['name'],p['version']))

def npm_notices(z):
    lock=json.loads((ROOT/'package-lock.json').read_text(encoding='utf-8'))
    result=[]
    for path,p in lock['packages'].items():
        if not path or not path.startswith('node_modules/'):
            continue
        folder=(ROOT/path).resolve()
        if not folder.is_relative_to((ROOT/'node_modules').resolve()) or not (folder/'package.json').is_file():
            if p.get('optional'):
                continue
            raise ValueError('Missing installed npm package: '+path)
        meta=json.loads((folder/'package.json').read_text(encoding='utf-8'))
        if meta['version']!=p['version']:
            raise ValueError('npm package version mismatch: '+meta['name'])
        prefix='npm-notices/'+'/'.join(name(part) for part in path.split('/')[1:])+'-'+name(meta['version'])
        files=write_notices(z,folder,prefix)
        resolved=p.get('resolved')
        if resolved and urllib.parse.urlsplit(resolved).netloc!='registry.npmjs.org':
            raise ValueError('Non-public npm source: '+meta['name'])
        result.append({'name':meta['name'],'version':p['version'],'license':meta.get('license'),
                       'source':resolved,'integrity':p.get('integrity'),'notices':files,
                       'dev':bool(p.get('dev')),'review':None if files else 'Inspect exact source for notice text'})
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stem',choices=[
        'PDF-Minimal-'+version+'-'+target
        for version in ('1.0.0','1.1.0','1.2.0')
        for target in ('macOS-arm64','Windows-x64')])
    parser.add_argument('--ghostscript-source',type=Path)
    args=parser.parse_args()
    stem=args.stem
    version=stem.split('-')[2]
    mac=stem.endswith('macOS-arm64')
    audit=LOCAL/'audit'/stem
    inventory=json.loads((audit/'inventory.json').read_text(encoding='utf-8'))
    manifest=inventory['manifest']
    if manifest['python'].split()[0]!='3.15.2' or not any(p.lower()=='pillow==13.0.0' for p in manifest['python_packages']):
        raise ValueError('Superseded candidate: require CPython 3.15.2 and Pillow 13.0.0')
    commit=inventory['git_commit']
    if inventory['git_clean'] is not True or not re.fullmatch(r'[a-f0-9]{40}',commit) or inventory['app_version']!=version or manifest['app']!=version:
        raise ValueError('Invalid clean build provenance')
    filename=stem+('.dmg' if mac else '.exe')
    if inventory['candidate']['path']!=filename or manifest['ghostscript']!='10.08.0':
        raise ValueError('Candidate target or Ghostscript mismatch')
    if json.loads(run('git','show',commit+':package.json'))['version']!=version:
        raise ValueError('Build commit version mismatch')
    if run('git','status','--porcelain').strip():
        raise ValueError('Checkout is not clean')
    for lock in ('package-lock.json','src-tauri/Cargo.lock','engine/requirements.txt','engine/build-requirements.txt'):
        if (ROOT/lock).read_bytes().replace(b'\r\n',b'\n')!=run('git','show',commit+':'+lock,binary=True).replace(b'\r\n',b'\n'):
            raise ValueError('Lock differs from candidate: '+lock)
    candidate=verified(LOCAL/filename,inventory['candidate']['sha256'],inventory['candidate']['bytes'])
    worker_report=(LOCAL/'prepared'/stem/'worker-source-review.json') if mac else (audit/'worker-source-review.json')
    worker=json.loads(worker_report.read_text(encoding='utf-8'))
    worker_entry=next(p for p in inventory['runtime_files'] if p['path']==('pdf-worker' if mac else 'pdf-worker.exe'))
    if worker['build_commit']!=commit or worker['worker_sha256']!=worker_entry['sha256'] or worker['worker_matches_candidate_inventory'] is not True:
        raise ValueError('Worker report differs from candidate')
    output=LOCAL/'draft'/stem
    if output.exists():
        raise FileExistsError('Draft directory already exists; preserve or rename it')
    output.parent.mkdir(parents=True,exist_ok=True)
    target='aarch64-apple-darwin' if mac else 'x86_64-pc-windows-msvc'
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        temp=Path(tmp)
        stage=temp/'assets'
        stage.mkdir()
        shutil.copy2(candidate,stage/filename)
        verified(stage/filename,inventory['candidate']['sha256'],inventory['candidate']['bytes'])
        app=temp/'application-source.zip'
        run('git','archive','--format=zip','--output='+str(app),commit)
        bundle=stage/(stem+'-sources.zip')
        # Registry archives may preserve Unix-epoch timestamps; ZIP starts at 1980.
        with zipfile.ZipFile(bundle,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=3,allowZip64=True,strict_timestamps=False) as z:
            z.write(app,'application-source.zip')
            for item in inventory['runtime_files']:
                if not item['path'].startswith('notices/') or item['path'].endswith(('/build-manifest.json','/homebrew-versions.txt')):
                    continue
                parts=[name(p) for p in item['path'].split('/')]
                path=verified(audit.joinpath(*parts),item['sha256'],item['bytes'])
                z.write(path,item['path'])
            if mac:
                archive=LOCAL/'prepared'/stem/(stem+'-homebrew-source-review.zip')
                proof=json.loads((archive.parent/'homebrew-source-evidence.json').read_text(encoding='utf-8'))
                if proof['build_commit']!=commit or proof['candidate_sha256']!=inventory['candidate']['sha256']:
                    raise ValueError('Homebrew archive belongs to a different candidate')
                z.write(verified(archive,proof['archive_sha256']),'homebrew-sources.zip')
            else:
                if args.ghostscript_source is None:
                    raise ValueError('Specify verified Ghostscript source archive')
                z.write(verified(args.ghostscript_source,GS_SHA),'ghostscript-source/ghostpdl-10.08.0.tar.xz')
            py=python_sources(z,manifest,temp)
            rust=rust_notices(z,target)
            npm=npm_notices(z)
            supplemental=add_supplemental_sources(z,temp) if version in ('1.1.0','1.2.0') else None
            index={'status':'DRAFT: source and notice review required before publication',
                   'version':version,'target':target,'build_commit':commit,
                   'candidate':inventory['candidate'],
                   'python_version':manifest['python'].split()[0],
                   'python_source':'https://github.com/python/cpython/tree/v'+manifest['python'].split()[0],
                   'python_packages':py,'rust_packages':rust,'npm_packages':npm,
                   'supplemental_sources':supplemental,
                   'worker_native_filenames':worker['native_filenames'],
                   'local_codec_versions':worker['local_environment_codec_info'],
                   'pillow_wheel_build_sources':'https://github.com/python-pillow/Pillow/tree/13.0.0',
                   'review':['Source distributions and notice files are not proof of complete corresponding source.',
                             'Review native Pillow and CPython dependencies, linked libraries, LGPL replacement/relinking, and fonts.',
                             'Windows: review Microsoft Distributable Code conditions in CPython LICENSE and the WebView2 terms.',
                             'Check all license expressions, missing notices and required upstream build scripts.',
                             'Verify final candidate on a clean target machine.']}
            z.writestr('SOURCE-INDEX.json',json.dumps(index,indent=2,ensure_ascii=False)+'\n')
            z.writestr('README.txt',f'PDF Minimal {version} — draft candidate sources and notices.\n'
                       'Application source is the exact recorded build commit. See SOURCE-INDEX.json for additional source locations and unresolved reviews.\n'
                       'This archive is not approval for redistribution.\n')
        for p in [stage/filename,bundle]:
            (stage/(p.name+'.sha256')).write_text(digest(p)+'  '+p.name+'\n',encoding='ascii')
        report={'build_commit':commit,'candidate':inventory['candidate'],
                'source_bundle_sha256':digest(bundle),'python_packages':len(py),
                'rust_packages':len(rust),'npm_packages':len(npm),
                'missing_rust_notices':[p['name']+' '+p['version'] for p in rust if not p['notices']],
                'missing_npm_notices':[p['name']+' '+p['version'] for p in npm if not p['notices']],
                'python_source_review':[p['name'] for p in py if 'review' in p],
                'status':'DRAFT REVIEW REQUIRED'}
        (stage/(stem+'-review.json')).write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
        stage.rename(output)
    print('Draft assets:',output)
    print(json.dumps(report,indent=2))
if __name__=='__main__':
    main()
