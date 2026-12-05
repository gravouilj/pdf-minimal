# SPDX-License-Identifier: AGPL-3.0-only
"""Build a local runtime. This is a build-time script; no runtime downloads."""
import importlib.metadata as md
import json
import os
import platform
import re
import shutil
import subprocess as sp
import sys
import sysconfig
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = ROOT / 'src-tauri' / 'runtime'
GS = RUNTIME / 'ghostscript'
BIN = GS / 'bin'
NOTICES = RUNTIME / 'notices'
APP_VERSION = json.loads((ROOT/'package.json').read_text())['version']
APPROVED_GS = '10.08.0'
EVIDENCE = ROOT/'release-local'/'audit'/f'homebrew-{APP_VERSION}'

def run(*args):
    return sp.check_output([str(x) for x in args], text=True).strip()

def copy(src, dest):
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dest)
    dest.chmod(dest.stat().st_mode | 0o200)

def tree(src, dest):
    if src.is_dir():
        shutil.copytree(src, dest, dirs_exist_ok=True, symlinks=False)

def brew_root():
    return Path(run('brew', '--prefix', 'ghostscript')).resolve()

def stage_mac():
    prefix = brew_root()
    homebrew = Path(run('brew','--prefix'))
    orig = (prefix/'bin'/'gs').resolve(strict=True)
    # Copy Ghostscript's on-disk resources. Most upstream resources are compiled in.
    candidates = [prefix/'share'/'ghostscript', homebrew/'share'/'ghostscript']
    for base in candidates:
        if not base.is_dir(): continue
        for folder in [base, *[x for x in base.iterdir() if x.is_dir() and re.match(r'^\d+\.\d+',x.name)]]:
            for name in ('Resource','lib','fonts','iccprofiles'):
                tree(folder/name,GS/name)
    # A local fontconfig configuration avoids references to Homebrew's etc/fonts.
    (GS/'fonts.conf').write_text('''<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "urn:fontconfig:fonts.dtd">
<fontconfig><dir>/System/Library/Fonts</dir><dir>/Library/Fonts</dir><dir prefix="xdg">fonts</dir><dir>~/.local/share/fonts</dir><dir prefix="relative">fonts</dir><cachedir prefix="xdg">fontconfig</cachedir></fontconfig>\n''')
    mapping = {}
    used = {}
    def rpaths(p):
        return re.findall(r'cmd LC_RPATH\s+cmdsize \d+\s+path (.*?) \(offset',run('otool','-l',p))
    def expand(s, p):
        return s.replace('@loader_path',str(p.parent)).replace('@executable_path',str(orig.parent))
    def resolve(dep, p):
        if dep.startswith(('/usr/lib/','/System/Library/')): return None
        if dep.startswith('@rpath/'):
            rel = dep[len('@rpath/'):]
            choices = [Path(expand(r,p))/rel for r in rpaths(p)+rpaths(orig)]
            choices.extend([p.parent/rel,homebrew/'lib'/rel,prefix/'lib'/rel])
        else: choices = [Path(expand(dep,p))]
        for c in choices:
            if c.is_file(): return c.resolve()
        raise RuntimeError(f'Mach-O dependency not found : {dep} ({p.name})')
    def visit(p, executable=False):
        p = p.resolve()
        if p in mapping: return mapping[p]
        name = 'gs' if executable else p.name
        if name in used and used[name]!=p: raise RuntimeError('Library filename collision : '+name)
        used[name]=p; dst=BIN/name; mapping[p]=dst; copy(p,dst)
        dep_lines = run('otool','-L',p).splitlines()[1:]
        deps = [line.strip().split(' (compatibility version')[0] for line in dep_lines if ' (compatibility version' in line]
        own = [] if executable else [x.strip() for x in run('otool','-D',p).splitlines()[1:]]
        for dep in dict.fromkeys(deps):
            if dep in own: continue
            resolved=resolve(dep,p)
            if resolved is None: continue
            target=visit(resolved)
            sp.run(['install_name_tool','-change',dep,'@loader_path/'+target.name,str(dst)],check=True)
        if not executable: sp.run(['install_name_tool','-id','@loader_path/'+dst.name,str(dst)],check=True)
        for rpath in dict.fromkeys(rpaths(p)):
            if not rpath.startswith(('/usr/lib','/System/Library')):
                sp.run(['install_name_tool','-delete_rpath',rpath,str(dst)],check=True)
        return dst
    visit(orig,True)
    for p,dst in mapping.items():
        # Never leave a dependency pointing to a build machine's filesystem.
        for line in run('otool','-L',dst).splitlines()[1:]:
            if ' (compatibility version' not in line: continue
            dep=line.strip().split(' (compatibility version')[0]
            if not dep.startswith(('/usr/lib/','/System/Library/','@loader_path/')):
                raise RuntimeError('Remaining external dependency : '+dep)
            if dep.startswith('@loader_path/') and not (BIN/dep.split('/',1)[1]).exists():
                raise RuntimeError('Bundled dependency missing : '+dep)
        sp.run(['codesign','--force','--sign','-',str(dst)],check=True)
    # Capture exact installed versions and available notices, not a claim of a complete audit.
    formula_roots={prefix}
    for p in mapping:
        if 'Cellar' in p.parts:
            i=p.parts.index('Cellar')
            if len(p.parts)>i+2: formula_roots.add(Path(*p.parts[:i+3]))
    if EVIDENCE.exists(): shutil.rmtree(EVIDENCE)
    EVIDENCE.mkdir(parents=True)
    (NOTICES/'homebrew-versions.txt').write_text('\n'.join(sorted(p.parent.name+' '+p.name for p in formula_roots))+'\n')
    for p in formula_roots:
        label=p.parent.name+'-'+p.name
        for f in p.iterdir():
            if f.is_file() and f.name.upper().startswith(('LICENSE','LICENCE','COPYING','COPYRIGHT','NOTICE')):
                copy(f,NOTICES/'homebrew'/label/f.name)
        # Some formulae (e.g. Leptonica) install notices below share/doc.
        for folder in (p/'share'/'doc', p/'share'/'licenses'):
            if folder.is_dir():
                for f in folder.rglob('*'):
                    if (f.is_file() and f.stat().st_size <= 2*1024*1024
                            and re.search(r'(?:^|[-_])(licen[cs]e|copying|copyright|notice)', f.name, re.I)):
                        copy(f,NOTICES/'homebrew'/label/f.relative_to(p))
        # Receipts and installed formula snapshots may contain local build metadata.
        # Keep them in local audit evidence, not in the distributed application.
        if (p/'INSTALL_RECEIPT.json').is_file(): copy(p/'INSTALL_RECEIPT.json', EVIDENCE/label/'INSTALL_RECEIPT.json')
        tree(p/'.brew', EVIDENCE/label/'formula')
    (EVIDENCE/'bundled-library-origins.json').write_text(json.dumps({dst.name: str(p.relative_to(homebrew)) if p.is_relative_to(homebrew) else p.name for p,dst in mapping.items()},indent=2)+'\n')
    return BIN/'gs'

def stage_windows():
    explicit=os.getenv('PDFMINIMAL_GS_SOURCE')
    options=[]
    if explicit:
        p=Path(explicit); options=[p/'bin'/'gswin64c.exe' if p.is_dir() else p]
    else:
        p=shutil.which('gswin64c')
        if p: options.append(Path(p))
        for k in ('ProgramFiles','ProgramFiles(x86)'):
            if os.getenv(k):
                options.extend(sorted((Path(os.environ[k])/'gs').glob('gs*/bin/gswin64c.exe'),reverse=True))
    exe=next((p.resolve() for p in options if p.is_file()),None)
    if exe is None: raise RuntimeError('Install official Ghostscript AGPL x64. See README.md.')
    prefix=exe.parent.parent
    for name in ('bin','lib','Resource','fonts','iccprofiles'):
        tree(prefix/name,GS/name)
    for f in prefix.iterdir():
        if f.is_file() and f.name.upper().startswith(('LICENSE','LICENCE','COPYING','COPYRIGHT','NOTICE','README')): copy(f,NOTICES/'ghostscript'/f.name)
    return BIN/'gswin64c.exe'

def pip_artifact_evidence():
    # Raw pip reports may contain machine paths or private index URLs.
    # Only public PyPI artifacts and SHA-256 digests enter the distributed manifest.
    report_path = ROOT/'release-local'/'audit'/'pip-install-report.json'
    if not report_path.is_file():
        return []
    report = json.loads(report_path.read_text(encoding='utf-8'))
    result = []
    for item in report.get('install', []):
        metadata = item.get('metadata', {})
        download = item.get('download_info', {})
        url = download.get('url', '')
        parsed = urlsplit(url)
        digest = download.get('archive_info', {}).get('hashes', {}).get('sha256', '')
        name, version = metadata.get('name', ''), metadata.get('version', '')
        if not (re.fullmatch(r'[A-Za-z0-9._-]+', name) and re.fullmatch(r'[A-Za-z0-9._+!-]+', version)):
            continue
        if not (parsed.scheme == 'https' and parsed.netloc == 'files.pythonhosted.org'
                and parsed.path.startswith('/packages/') and not parsed.query and not parsed.fragment
                and re.fullmatch(r'[a-f0-9]{64}', digest)):
            continue
        if md.version(name) != version:
            raise RuntimeError('Installed package differs from pip report: '+name)
        result.append({'name': name, 'version': version, 'url': url, 'sha256': digest})
    return sorted(result, key=lambda x:x['name'].lower())

def main():
    if sys.platform not in ('darwin','win32'): raise SystemExit('Runtime packaging supports macOS and Windows only.')
    if RUNTIME.exists(): shutil.rmtree(RUNTIME)
    BIN.mkdir(parents=True); NOTICES.mkdir()
    exe=stage_mac() if sys.platform=='darwin' else stage_windows()
    if not exe.is_file(): raise RuntimeError('Ghostscript missing after staging.')
    gs_version=run(exe,'--version')
    if gs_version != APPROVED_GS: raise RuntimeError(f'Ghostscript {gs_version} : expected version {APPROVED_GS}. Review version and security advisories before changing the pin.')
    print('Bundled Ghostscript :',gs_version,flush=True)
    sp.run([sys.executable,'-m','PyInstaller','--noconfirm','--clean','--onefile','--console','--name','pdf-worker','--distpath',str(RUNTIME),'--workpath',str(ROOT/'.packaging'/'work'),'--specpath',str(ROOT/'.packaging'),str(ROOT/'engine'/'pdf_engine.py')],check=True)
    # Reject unexpected HEVC wheel components before creating an installer.
    from PyInstaller.archive.readers import CArchiveReader
    worker = RUNTIME/('pdf-worker.exe' if sys.platform=='win32' else 'pdf-worker')
    archive = CArchiveReader(str(worker))
    forbidden = ('pillow_heif', 'pillow-heif', 'libx265', 'libde265', 'libheif')
    if any(any(token in name.lower() for token in forbidden) for name in archive.toc):
        raise RuntimeError('Unexpected bundled HEIF/HEVC component in worker')
    # CPython itself is not a pip distribution; capture the installed runtime license separately.
    python_licenses = [Path(sys.base_prefix)/'LICENSE.txt', Path(sys.base_prefix)/'LICENSE',
                       Path(sysconfig.get_path('stdlib'))/'LICENSE.txt',
                       Path(sysconfig.get_path('stdlib'))/'LICENSE']
    python_license = next((p for p in python_licenses if p.is_file() and p.stat().st_size > 0),None)
    if python_license is None:
        raise RuntimeError('CPython license not found in the build environment. Locate the exact runtime license before distribution.')
    copy(python_license,NOTICES/'python'/'CPython'/'LICENSE.txt')
    copy(ROOT/'LICENSE',NOTICES/'PDF-Minimal-AGPL.txt')
    copy(ROOT/'DISTRIBUTION.md',NOTICES/'DISTRIBUTION.txt')
    for d in md.distributions():
        name=d.metadata.get('Name','unknown')
        for f in d.files or []:
            if f.name.lower().startswith(('license','licence','copying','notice','copyright','authors')) and f.suffix.lower() not in ('.py','.pyc'):
                p=Path(d.locate_file(f))
                if p.is_file(): copy(p,NOTICES/'python'/name/f.name)
    # Retain exact public Pillow wheel SBOMs alongside the bundled license text.
    pillow_dist = md.distribution('Pillow')
    for f in pillow_dist.files or []:
        if '.dist-info/sboms/' in f.as_posix() and f.suffix == '.json':
            p = Path(pillow_dist.locate_file(f))
            if p.is_file() and p.stat().st_size <= 8*1024*1024:
                json.loads(p.read_text(encoding='utf-8'))
                copy(p,NOTICES/'python'/'Pillow'/'sboms'/f.name)
    manifest={'app':APP_VERSION,'os':platform.platform(),'arch':platform.machine(),'python':sys.version,'ghostscript':gs_version,'python_packages':run(sys.executable,'-m','pip','freeze').splitlines(),'pypi_artifacts':pip_artifact_evidence()}
    (NOTICES/'build-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print('Runtime built.',flush=True)

if __name__=='__main__': main()
