# SPDX-License-Identifier: AGPL-3.0-only
"""Exercise the frozen worker after relocation; no fallback to installed tools."""
import os, shutil, subprocess, sys, tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
runtime=Path(sys.argv[1]).resolve(strict=True)
with tempfile.TemporaryDirectory(prefix='PDF Minimal relocation ') as td:
    relocated=Path(td)/'Moteur déplacé'
    shutil.copytree(runtime,relocated)
    worker=relocated/('pdf-worker.exe' if sys.platform=='win32' else 'pdf-worker')
    gs=relocated/'ghostscript'/'bin'/('gswin64c.exe' if sys.platform=='win32' else 'gs')
    env=os.environ.copy()
    env.update(PDFMINIMAL_TEST_WORKER=str(worker),PDFMINIMAL_BUNDLED_GS=str(gs),PDFMINIMAL_GS_ROOT=str(relocated/'ghostscript'))
    env['PATH']=str(Path(os.environ.get('SystemRoot',r'C:\Windows'))/'System32') if sys.platform=='win32' else '/usr/bin:/bin:/usr/sbin:/sbin'
    for key in ('PYTHONHOME','PYTHONPATH','GS_LIB','GS_OPTIONS','GS_FONTPATH','DYLD_LIBRARY_PATH','DYLD_FALLBACK_LIBRARY_PATH','LD_LIBRARY_PATH'):
        env.pop(key,None)
    subprocess.run([sys.executable,str(ROOT/'tests'/'smoke.py')],env=env,check=True)
    subprocess.run([sys.executable,str(ROOT/'tests'/'image_formats.py')],env=env,check=True)
    # A deliberately absent bundled engine must fail, even if system GS exists.
    env['PDFMINIMAL_BUNDLED_GS']=str(relocated/'does-not-exist')
    import json
    p=subprocess.run([str(worker)],input='{"op":"status"}',text=True,capture_output=True,env=env,check=True)
    assert json.loads(p.stdout)['engine'] is False,p.stdout
    print('OK — relocated runtime, fixed engine path, no system fallback')
