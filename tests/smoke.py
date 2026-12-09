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
    # A colored image, then check downsampling and grayscale through pdfwrite.
    color=d/'color.pdf'
    rgb=Image.merge('RGB',(im.getchannel('R'),Image.new('L',im.size,30),Image.new('L',im.size,210)))
    rgb.save(color,'PDF',quality=100,resolution=150)
    color_hash=hashfile(color)
    custom=d/'custom.pdf'
    custom_result=ok('compress',[color],destination=str(custom),custom={'dpi':72,'grayscale':True})
    assert custom_result['saved'] and len(PdfReader(custom).pages)==1
    assert custom.stat().st_size<color.stat().st_size
    embedded=list(PdfReader(custom).pages[0].images)
    assert embedded and all(img.image.width<1800 and img.image.height<2400 for img in embedded)
    assert all(img.image.convert('RGB').getpixel((0,0))[0]==img.image.convert('RGB').getpixel((0,0))[1]==img.image.convert('RGB').getpixel((0,0))[2] for img in embedded)
    assert hashfile(color)==color_hash
    invalid_custom=d/'invalid-custom.pdf'
    assert not call('compress',[color],destination=str(invalid_custom),custom={'dpi':42,'grayscale':True})['ok']
    # Real JPEG recompression of a synthetic image PDF with extractable overlay text.
    from pypdf.generic import DictionaryObject, NameObject, DecodedStreamObject
    from pypdf import PdfWriter
    w=PdfWriter()
    page=w.add_blank_page(595,842)
    font=DictionaryObject({NameObject('/Type'):NameObject('/Font'),NameObject('/Subtype'):NameObject('/Type1'),NameObject('/BaseFont'):NameObject('/Helvetica')})
    page[NameObject('/Resources')]=DictionaryObject({NameObject('/Font'):DictionaryObject({NameObject('/F1'):w._add_object(font)})})
    stream=DecodedStreamObject()
    stream.set_data(b'BT /F1 14 Tf 40 790 Td 3 Tr (Synthetic OCR text 12345) Tj ET')
    page[NameObject('/Contents')]=w._add_object(stream)
    overlay=d/'overlay.pdf'
    with overlay.open('wb') as file:w.write(file)
    scan=d/'scan-with-text.pdf'
    w=PdfWriter()
    w.append(PdfReader(color))
    w.pages[0].merge_page(PdfReader(overlay).pages[0])
    with scan.open('wb') as file:w.write(file)
    original=scan.read_bytes()
    jpeg=d/'scan-jpeg.pdf'
    rr=ok('compress',[scan],destination=str(jpeg),custom={'dpi':96,'grayscale':False,'jpeg':'balanced'})
    assert rr['saved'] and jpeg.stat().st_size<scan.stat().st_size,rr
    assert 'Synthetic OCR text 12345' in PdfReader(jpeg).pages[0].extract_text()
    assert scan.read_bytes()==original
    print('OK — opt-in JPEG recompression and synthetic hidden text retained')
    assert not invalid_custom.exists()
    print('OK — custom native resolution and grayscale, original preserved')
    target=d/'target.pdf'
    target_result=ok('compress',[p],destination=str(target),target_bytes=1000000)
    assert target_result['saved'] and target_result['target_status']=='met'
    assert target.stat().st_size<=1000000 and len(PdfReader(target).pages)==1
    tiny=d/'target-tiny.pdf'
    tiny_result=ok('compress',[p],destination=str(tiny),target_bytes=1)
    assert tiny_result['target_status']=='missed'
    assert not tiny_result['saved'] or tiny.stat().st_size<p.stat().st_size
    already=d/'target-already.pdf'
    assert ok('compress',[blank],destination=str(already),target_bytes=1000000)['target_status']=='already'
    assert not already.exists()
    print('OK — target size, original-input presets, unreachable and already small targets')
    # Actual native engine batch, including same-name inputs and a corrupt PDF.
    another=d/'another';another.mkdir();same=another/p.name;same.write_bytes(p.read_bytes())
    broken=d/'broken.pdf';broken.write_bytes(b'Not a PDF')
    batch_sources={x:hashfile(x) for x in (p,same,broken,blank)}
    batch=ok('compress_batch',[p,broken,same,blank],destination=str(d),level='maximum')
    assert batch['saved_count']>=2 and batch['failed_count']==1 and batch['count']==4,batch
    assert [row['status'] for row in batch['results'][:3]]==['saved','failed','saved'],batch
    outputs=[row['output'] for row in batch['results'] if row['status']=='saved']
    assert len(set(outputs))==len(outputs)
    assert all((d/batch['name']/name).is_file() for name in outputs)
    assert all(hashfile(x)==h for x,h in batch_sources.items())
    print('OK — batch compression, same-name outputs, partial failure, originals preserved')
    folder=d/'folder-inputs';folder.mkdir()
    sub=folder/'sub';sub.mkdir()
    root_pdf=folder/'first.PDF';root_pdf.write_bytes(p.read_bytes())
    nested_pdf=sub/'second.pdf';nested_pdf.write_bytes(blank.read_bytes())
    (folder/'notes.txt').write_text('ignored',encoding='utf-8')
    selected=ok('scan_pdfs',folder=str(folder))['paths']
    assert selected==[str(root_pdf.resolve())]
    selected=ok('scan_pdfs',folder=str(folder),recursive=True)['paths']
    assert set(selected)=={str(root_pdf.resolve()),str(nested_pdf.resolve())}
    target_batch=ok('compress_batch',selected,destination=str(d),target_bytes=1000000)
    assert [row['target_status'] for row in target_batch['results']]==['met','already']
    assert target_batch['saved_count']==1 and target_batch['unchanged_count']==1
    assert hashfile(root_pdf)==hashfile(p) and hashfile(nested_pdf)==hashfile(blank)
    print('OK — selected folders and explicit recursion with real batch compression')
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
