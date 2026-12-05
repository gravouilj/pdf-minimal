# SPDX-License-Identifier: AGPL-3.0-only
"""Capture actual candidate artifacts and dependency evidence. Never uploads files.
The report is an inventory, NOT a certification or corresponding-source archive.
"""
import hashlib, json, shutil, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def sha256(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def record(p,base):
    return {'path':p.relative_to(base).as_posix(),'bytes':p.stat().st_size,'sha256':sha256(p)}
def main():
    runtime=Path(sys.argv[1]).resolve(strict=True)
    artifact=Path(sys.argv[2]).resolve(strict=True)
    dest=ROOT/'release-local'/'audit'/artifact.stem
    dest.mkdir(parents=True,exist_ok=True)
    manifest=json.loads((runtime/'notices'/'build-manifest.json').read_text())
    version=json.loads((ROOT/'package.json').read_text())['version']
    assert manifest['app']==version, 'Runtime version mismatch'
    assert manifest['ghostscript']=='10.08.0', 'Unapproved Ghostscript version'
    for name in ('package-lock.json','src-tauri/Cargo.lock','engine/requirements.txt','engine/build-requirements.txt'):
        src=ROOT/name
        if not src.is_file(): raise RuntimeError('Missing dependency or lockfile : '+name)
        target=dest/name
        target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(src,target)
    shutil.copytree(runtime/'notices',dest/'notices',dirs_exist_ok=True)
    commit=None; clean=None
    try:
        commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
        clean=not bool(subprocess.check_output(['git','status','--porcelain'],cwd=ROOT,text=True).strip())
    except (OSError,subprocess.CalledProcessError): pass
    report={'schema':1,'app_version':version,'git_commit':commit,'git_clean':clean,
      'candidate':record(artifact,artifact.parent),
      'runtime_scope':'macOS packaged app resources' if sys.platform=='darwin' else 'Windows staging resources, not extracted installer',
      'runtime_files':[record(p,runtime) for p in sorted(runtime.rglob('*')) if p.is_file()],
      'manifest':manifest,'compliance':'NOT VERIFIED: corresponding source, redistribution terms and clean-machine tests required'}
    (dest/'inventory.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print('Local inventory :',dest)
if __name__=='__main__': main()
