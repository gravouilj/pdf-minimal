# SPDX-License-Identifier: AGPL-3.0-only
import hashlib, json, os, subprocess, sys, tempfile
from pathlib import Path
from pypdf import PdfWriter, PdfReader
from PIL import Image
ENGINE=Path(__file__).resolve().parents[1]/'engine'/'pdf_engine.py'

def call(op, paths=None, **kw):
    worker=os.environ.get('PDFMINIMAL_TEST_WORKER')
    command=[worker] if worker else [sys.executable,'-I',str(ENGINE)]
    p=subprocess.run(command,input=json.dumps({'op':op,'paths':[str(x) for x in (paths or [])],**kw}),text=True,capture_output=True,check=True)
    result=json.loads(p.stdout)
    return result

def ok(op,paths=None,**kw):
    r=call(op,paths,**kw); assert r['ok'],r; return r

def hashfile(p):return hashlib.sha256(p.read_bytes()).hexdigest()
with tempfile.TemporaryDirectory() as td:
    d=Path(td); p=d/'original à tester.pdf'; png=d/'image.png'; jpg=d/'photo.jpg'; blank=d/'blank.pdf'
    # Generate an RGB test image without personal documents.
    im=Image.effect_noise((1800,2400),90).convert('RGB'); im.save(jpg,quality=100); im.save(png)
    im.save(p,'PDF',quality=100,resolution=150)
    w=PdfWriter();w.add_blank_page(400,600);w.add_blank_page(400,600);w.write(str(blank))
    sources={x:hashfile(x) for x in (p,png,jpg,blank)}
    status=ok('status'); assert status['engine']; assert ok('inspect',[blank])['pages']==2; print('OK — engine and inspection')
    for lev in ('maximum','recommended','light'):
        out=d/f'{lev}.pdf'; r=ok('compress',[p],destination=str(out),level=lev)
        if r['saved']: assert len(PdfReader(out).pages)==1 and out.stat().st_size<p.stat().st_size
        print(f'OK — compression {lev}: {r["bytes"]} bytes (original {r["before"]})')
    merged=d/'merge.pdf'; r=ok('merge',[blank,p],destination=str(merged),compress=False); assert r['pages']==3; print('OK — merge and page order')
    cut=d/'cut.pdf'; r=ok('remove_pages',[merged],destination=str(cut),remove=[1,3],compress=True,level='recommended'); assert r['pages']==1;print('OK — page removal and optional compression')
    converted=d/'images.pdf'; r=ok('images_to_pdf',[png,jpg],destination=str(converted),compress=True,level='recommended'); assert r['pages']==2;print('OK — images to PDF with compression')
    heic=d/'photo à tester.heic'
    if sys.platform=='darwin':
        assert status['heic']
        subprocess.run(['/usr/bin/sips','-s','format','heic',str(jpg),'--out',str(heic)],capture_output=True,check=True,timeout=120)
        original_hash=hashfile(heic)
        assert ok('images_to_pdf',[heic,png],destination=str(d/'heic-mixed.pdf'),compress=False)['pages']==2
        assert hashfile(heic)==original_hash
        broken=d/'invalid.heic';broken.write_bytes(b'Not a HEIC image')
        invalid=d/'invalid.pdf'
        assert not call('images_to_pdf',[broken],destination=str(invalid))['ok'] and not invalid.exists()
        print('OK — native HEIC input, mixed images, corrupt input and original preservation')
    else:
        assert not status['heic']
        heic.write_bytes(b'Not a HEIC image')
        assert not call('images_to_pdf',[heic],destination=str(d/'unsupported.pdf'))['ok']
        print('OK — unavailable HEIC rejected')
    r=ok('pdf_to_images',[merged],destination=str(d),level='maximum'); assert r['pages']==3 and len(list((d/r['name']).glob('*.jpg')))==3;print('OK — JPEG export')
    import base64, io
    huge=d/'large-page.pdf'; w=PdfWriter(); w.add_blank_page(15000,20000); w.write(str(huge))
    for doc,page in ((merged,3),(huge,1)):
        data=ok('preview',[doc],page=page)['image']
        with Image.open(io.BytesIO(base64.b64decode(data))) as image: assert image.size==(1000,1400)
    print('OK — bounded JPEG preview, including oversized page')
    thumbs=ok('thumbnails',[merged],first=2,last=3)['thumbnails']; assert [t['page'] for t in thumbs]==[2,3]
    for t in thumbs:
        with Image.open(io.BytesIO(base64.b64decode(t['image']))) as thumb: assert thumb.size==(240,320)
    assert not call('thumbnails',[merged],first=0,last=2)['ok'];print('OK — thumbnail batches, order, dimensions and invalid range')
    assert r['before']==merged.stat().st_size
    assert ok('merge',[blank,p],destination=str(d/'merge2.pdf'),compress=False)['compression_before']>0;print('OK — success result data')
    assert not call('compress',[p],destination=str(p),level='maximum')['ok']
    if os.name != 'nt':
        alias=d/'alias.pdf'; alias.symlink_to(p)
        assert not call('compress',[p],destination=str(alias),level='maximum')['ok']
        hard=d/'hard.pdf'; os.link(p,hard)
        assert not call('compress',[p],destination=str(hard),level='maximum')['ok']
    assert not call('merge',[blank,p],destination=str(blank))['ok']; print('OK — original and alias protection')
    assert not call('remove_pages',[blank],destination=str(cut),remove=[1,2])['ok'];print('OK — reject removing every page')
    assert all(hashfile(x)==h for x,h in sources.items());print('OK — originals unchanged (SHA-256)')
