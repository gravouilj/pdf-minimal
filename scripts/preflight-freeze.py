# SPDX-License-Identifier: AGPL-3.0-only
"""Validate native PyInstaller/Pillow packaging without building the desktop installer."""
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from PyInstaller.archive.readers import CArchiveReader

ROOT=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory(prefix='pdfminimal-preflight-') as td:
    folder=Path(td)
    subprocess.run([sys.executable,'-m','PyInstaller','--noconfirm','--clean','--onefile','--console',
                    '--name','pdf-worker','--distpath',str(folder/'dist'),'--workpath',str(folder/'work'),
                    '--specpath',str(folder),str(ROOT/'engine'/'pdf_engine.py')],check=True,timeout=600)
    worker=folder/'dist'/('pdf-worker.exe' if os.name=='nt' else 'pdf-worker')
    archive=CArchiveReader(str(worker))
    forbidden=('pillow_heif','pillow-heif','libx265','libde265','libheif')
    bad=[n for n in archive.toc if any(s in n.lower() for s in forbidden)]
    if bad:
        raise RuntimeError('Unexpected bundled HEVC components: '+repr(bad))
    env=os.environ.copy()
    env['PDFMINIMAL_TEST_WORKER']=str(worker)
    env['PATH']=str(Path(os.environ.get('SystemRoot',r'C:\Windows'))/'System32') if os.name=='nt' else '/usr/bin:/bin:/usr/sbin:/sbin'
    for k in ('PYTHONHOME','PYTHONPATH','GS_LIB','GS_OPTIONS','GS_FONTPATH','DYLD_LIBRARY_PATH','DYLD_FALLBACK_LIBRARY_PATH','LD_LIBRARY_PATH','LD_PRELOAD'):
        env.pop(k,None)
    subprocess.run([sys.executable,str(ROOT/'tests'/'image_formats.py')],env=env,check=True,timeout=180)
    if not env.get('PDFMINIMAL_BUNDLED_GS'):
        raise RuntimeError('Approved Ghostscript required for native smoke tests')
    subprocess.run([sys.executable,str(ROOT/'tests'/'smoke.py')],env=env,check=True,timeout=600)
    print('OK — native frozen worker, actual Ghostscript smoke tests and no bundled HEVC components')
