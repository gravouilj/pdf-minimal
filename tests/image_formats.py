# SPDX-License-Identifier: AGPL-3.0-only
"""Benign format and original-file regression tests; no Ghostscript required."""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from PIL import Image
from pypdf import PdfReader

ROOT=Path(__file__).resolve().parents[1]
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def call(inputs,out):
    worker=os.environ.get('PDFMINIMAL_TEST_WORKER')
    cmd=[worker] if worker else [sys.executable,'-I',str(ROOT/'engine'/'pdf_engine.py')]
    p=subprocess.run(cmd,input=json.dumps({'op':'images_to_pdf','paths':[str(p) for p in inputs],
                     'destination':str(out),'compress':False}),text=True,capture_output=True,check=True,timeout=120)
    return json.loads(p.stdout)

with tempfile.TemporaryDirectory(prefix='pdfminimal-images-') as td:
    folder=Path(td)
    rgb=Image.new('RGB',(90,60),'navy')
    alpha=Image.new('RGBA',(90,60),(0,128,255,90))
    exif=rgb.getexif()
    exif[274]=6
    inputs=[]
    for suffix,fmt in [('jpg','JPEG'),('jpeg','JPEG'),('png','PNG'),('webp','WEBP'),('tif','TIFF'),('tiff','TIFF'),('bmp','BMP')]:
        p=folder/('image à tester.'+suffix)
        if fmt=='JPEG':
            rgb.save(p,fmt,exif=exif)
        else:
            (alpha if fmt in ('PNG','WEBP') else rgb).save(p,fmt)
        inputs.append(p)
    before={p:sha(p) for p in inputs}
    out=folder/'mixed.pdf'
    result=call(inputs,out)
    assert result['ok'],result
    pages=PdfReader(out).pages
    assert len(pages)==len(inputs)
    assert float(pages[0].mediabox.width)<float(pages[0].mediabox.height), 'EXIF orientation lost'
    assert all(sha(p)==h for p,h in before.items()),'Source changed'
    print('OK — JPEG/EXIF, PNG alpha, WebP, TIFF, BMP; all originals intact')
    for bad,data in [('wrong-extension.jpg',inputs[2].read_bytes()),('broken.tif',b'Not a TIFF')]:
        p=folder/bad;p.write_bytes(data);h=sha(p)
        dest=folder/(bad+'.pdf')
        response=call([p],dest)
        assert not response['ok'] and not dest.exists() and sha(p)==h,response
    print('OK — mismatched and corrupt images rejected without altering originals')
