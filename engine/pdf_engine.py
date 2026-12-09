# SPDX-License-Identifier: AGPL-3.0-only
"""Local document worker. JSON over stdin/stdout; no network or telemetry."""
import base64, json, os, re, shutil, stat, subprocess, sys, tempfile, warnings
from pathlib import Path
from pypdf import PdfReader, PdfWriter
from PIL import Image, ImageOps
# Treat decompression-bomb warnings as failures, rather than allocating unbounded image buffers.
warnings.simplefilter('error', Image.DecompressionBombWarning)
# Use the macOS system decoder instead of redistributing HEVC libraries.
SIPS = Path('/usr/bin/sips')
HEIC_EXTENSIONS = {'.heic', '.heif'}
IMAGE_FORMATS = {'.jpg':'JPEG', '.jpeg':'JPEG', '.png':'PNG', '.webp':'WEBP',
                 '.tif':'TIFF', '.tiff':'TIFF', '.bmp':'BMP'}
def heic_supported():
    return sys.platform == 'darwin' and SIPS.is_file()

PROFILES = {'maximum': ('/screen', 96, 50), 'recommended': ('/ebook', 150, 78), 'light': ('/printer', 300, 92)}
class UserError(Exception): pass

def decode_heic(p, destination):
    if not heic_supported():
        raise UserError('Format de fichier non pris en charge.')
    env = {k:v for k,v in os.environ.items() if not k.startswith('DYLD_') and k not in ('LD_LIBRARY_PATH', 'LD_PRELOAD')}
    env['LC_ALL'] = 'C'
    def sips(*args):
        return subprocess.run([str(SIPS), *args], env=env, cwd=destination.parent,
                              capture_output=True, text=True, timeout=120)
    error = 'Impossible de décoder cette image HEIC. L’original est intact.'
    properties = sips('-g', 'pixelWidth', '-g', 'pixelHeight', str(p))
    width = re.search(r'^\s*pixelWidth:\s*(\d+)\s*$', properties.stdout, re.M)
    height = re.search(r'^\s*pixelHeight:\s*(\d+)\s*$', properties.stdout, re.M)
    if properties.returncode or not width or not height:
        raise UserError(error)
    pixels = int(width[1]) * int(height[1])
    if not 0 < pixels <= Image.MAX_IMAGE_PIXELS:
        raise UserError(error)
    result = sips('-s', 'format', 'png', str(p), '--out', str(destination))
    if result.returncode or not destination.is_file():
        raise UserError(error)
    with Image.open(destination, formats=['PNG']) as image:
        if image.format != 'PNG':
            raise UserError(error)
    return destination


def gs_path():
    bundled = os.getenv('PDFMINIMAL_BUNDLED_GS')
    if bundled:
        p = Path(bundled)
        if p.is_file(): return str(p.resolve())
        raise UserError('Le moteur Ghostscript intégré est introuvable.')
    if getattr(sys, 'frozen', False):
        raise UserError('Moteur intégré non configuré.')
    paths = [Path('/opt/homebrew/bin/gs'), Path('/usr/local/bin/gs'), Path('/opt/local/bin/gs')]
    for name in ('gswin64c', 'gswin32c', 'gs'):
        found = shutil.which(name)
        if found: paths.append(Path(found))
    for env in ('ProgramFiles', 'ProgramFiles(x86)'):
        if os.getenv(env):
            paths.extend(sorted((Path(os.environ[env])/'gs').glob('gs*/bin/gswin*c.exe'), reverse=True))
    for p in paths:
        if p.is_file(): return str(p.resolve())
    raise UserError('Ghostscript est absent. Installez-le avant de lancer cette version de développement.')

def gs_run(args):
    env = os.environ.copy()
    for name in list(env):
        if name.upper().startswith('GS_'): env.pop(name, None)
    root = os.getenv('PDFMINIMAL_GS_ROOT')
    if root:
        root = Path(root)
        dirs = [root/'Resource'/'Init', root/'Resource', root/'lib', root/'fonts', root/'Resource'/'Font', root/'iccprofiles']
        env['GS_LIB'] = os.pathsep.join(str(p) for p in dirs if p.is_dir())
        if sys.platform == 'darwin':
            env['FONTCONFIG_FILE'] = str(root/'fonts.conf')
            env['FONTCONFIG_PATH'] = str(root)
        # Prevent inherited dynamic-loader settings from overriding the bundled libraries.
        for k in list(env):
            if k.startswith('DYLD_') or k in ('LD_LIBRARY_PATH','LD_PRELOAD'): env.pop(k, None)
        if sys.platform == 'win32' and getattr(sys, 'frozen', False):
            # PyInstaller modifies the Windows DLL search path; reset it for external GS.
            import ctypes
            ctypes.windll.kernel32.SetDllDirectoryW(None)
    opts = {'creationflags': subprocess.CREATE_NO_WINDOW} if sys.platform == 'win32' else {}
    with tempfile.TemporaryDirectory(prefix='pdfminimal-gs-') as cwd:
        result = subprocess.run([gs_path(), '-dSAFER','-dBATCH','-dNOPAUSE','-dPDFSTOPONERROR', *args], cwd=cwd, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=600, **opts)
    if result.returncode: raise UserError('Ghostscript n’a pas pu traiter ce PDF. L’original est intact.')

def source(value, exts):
    if not isinstance(value, str): raise UserError('Fichier invalide.')
    p = Path(value).expanduser().resolve(strict=True)
    if not p.is_file() or p.suffix.lower() not in exts: raise UserError('Format de fichier non pris en charge.')
    return p

def reader(p, edit=True):
    r=PdfReader(str(p))
    if r.is_encrypted: raise UserError('PDF chiffré : non pris en charge dans cette version.')
    if not len(r.pages): raise UserError('PDF sans page.')
    if edit:
        root=r.trailer['/Root']
        if root.get('/AcroForm') or root.get('/Perms'):
            raise UserError('PDF avec formulaire ou signature détectée : traitement refusé par précaution.')
        for page in r.pages:
            for ref in page.get('/Annots', []):
                a=ref.get_object()
                if a.get('/FT') == '/Sig' or a.get('/Subtype') == '/Widget':
                    raise UserError('PDF avec signature ou formulaire détecté : traitement refusé.')
    return r

def large_image_hint(p):
    """Conservative sampled metadata hint, not a scan/OCR classifier.

    Inspect only direct image XObjects on at most eight sampled pages and
    at most sixteen resources per page. Do not decode image pixels or text.
    Unknown, nested or malformed resources must not block compression.
    """
    try:
        r=reader(p,edit=False)
        n=len(r.pages)
        sample=sorted({i*(n-1)//7 for i in range(8)})
        image_pages=0
        for i in sample:
            resources=r.pages[i].get('/Resources')
            if resources is None:
                continue
            resources=resources.get_object()
            objects=resources.get('/XObject')
            if objects is None:
                continue
            objects=objects.get_object()
            for j,ref in enumerate(objects.values()):
                if j>=16:
                    break
                obj=ref.get_object()
                if obj.get('/Subtype')!='/Image':
                    continue
                w,h=obj.get('/Width'),obj.get('/Height')
                if isinstance(w,int) and isinstance(h,int) and min(w,h)>=700 and w*h>=1000000:
                    image_pages+=1
                    break
        return image_pages*2>=len(sample)
    except Exception:
        return False

def profile(name):
    if name not in PROFILES: raise UserError('Niveau de compression invalide.')
    return PROFILES[name]

CUSTOM_RESOLUTIONS=(72,96,150,200,300)

def custom_settings(q):
    if 'custom' not in q:
        return None
    c=q['custom']
    if (not isinstance(c,dict) or set(c) not in ({'dpi','grayscale'},{'dpi','grayscale','jpeg'})
            or type(c['dpi']) is not int or c['dpi'] not in CUSTOM_RESOLUTIONS
            or type(c['grayscale']) is not bool):
        raise UserError('Paramètres de compression invalides.')
    if 'jpeg' in c and c['jpeg'] not in ('detail','balanced','small'):
        raise UserError('Paramètres de compression invalides.')
    if 'target_bytes' in q:
        raise UserError('Modes de compression incompatibles.')
    return c

def compression_args(level, custom=None):
    if custom is None:
        preset, _, _=profile(level)
        return [f'-dPDFSETTINGS={preset}']
    dpi=custom['dpi']
    args=[]
    for kind in ('Color','Gray'):
        args.extend([f'-dDownsample{kind}Images=true',
                     f'-d{kind}ImageResolution={dpi}',
                     f'-d{kind}ImageDownsampleType=/Bicubic'])
    if custom['grayscale']:
        args.append('-sColorConversionStrategy=Gray')
    return args

# Fixed, reviewed PostScript snippets only; no user-supplied command or expression.
JPEG_QFACTORS={'detail':'0.5','balanced':'0.9','small':'1.5'}
def jpeg_args(custom):
    if not custom or 'jpeg' not in custom:
        return []
    factor=JPEG_QFACTORS[custom['jpeg']]
    return ['-dAutoFilterColorImages=false','-dAutoFilterGrayImages=false',
            '-dColorImageFilter=/DCTEncode','-dGrayImageFilter=/DCTEncode',
            '-dPassThroughJPEGImages=false','-dPassThroughJPXImages=false',
            '-c',f'<< /ColorImageDict << /QFactor {factor} /Blend 1 /HSamples [1 1 1 1] /VSamples [1 1 1 1] >> /GrayImageDict << /QFactor {factor} /Blend 1 >> >> setdistillerparams']

def verify_extractable_text(original, result):
    """Conservative per-page comparison, not a proof of OCR accuracy."""
    try:
        for a,b in zip(original.pages,result.pages,strict=True):
            if ' '.join((a.extract_text() or '').split()) != ' '.join((b.extract_text() or '').split()):
                return False
        return True
    except Exception:
        return False

def compress_file(p, out, level, custom=None):
    original=reader(p)
    count=len(original.pages)
    gs_run(['-sDEVICE=pdfwrite',*compression_args(level,custom),f'-sOutputFile={out}',*jpeg_args(custom), '-f',str(p)])
    if not out.is_file(): raise UserError('Le PDF généré n’a pas passé le contrôle du nombre de pages.')
    result=reader(out, edit=False)
    if len(result.pages)!=count: raise UserError('Le PDF généré n’a pas passé le contrôle du nombre de pages.')
    if custom and 'jpeg' in custom and not verify_extractable_text(original,result):
        raise UserError('Le texte extractible n’a pas pu être conservé ou vérifié. L’original est intact.')

def target_size(q):
    if 'target_bytes' not in q:
        return None
    size=q['target_bytes']
    if type(size) is not int or not 1<=size<=10**12:
        raise UserError('Taille cible invalide.')
    return size

def compress_to_target(p, candidate, target, before):
    """Try existing presets, preferring less compression. Never recompress a result."""
    if before<=target:
        reader(p,edit=False)
        return 'already',before,None
    best=before
    attempt=candidate.with_name('attempt.pdf')
    for level in ('light','recommended','maximum'):
        compress_file(p,attempt,level)
        size=attempt.stat().st_size
        if size<best:
            os.replace(attempt,candidate)
            best=size
        else:
            attempt.unlink()
        if best<=target:
            return 'met',best,level
    return 'missed',best,None

def output_path(value, inputs):
    if not isinstance(value,str): raise UserError('Destination invalide.')
    p=Path(value).expanduser().absolute()
    if p.suffix.lower() != '.pdf': raise UserError('Choisissez un nom de fichier PDF.')
    if not p.parent.is_dir(): raise UserError('Dossier de destination introuvable.')
    for original in inputs:
        if p.resolve()==original.resolve() or (p.exists() and os.path.samefile(p, original)):
            raise UserError('Choisissez un autre nom pour préserver le document original.')
    return p

def atomic_copy(src, dst):
    fd, tmp=tempfile.mkstemp(prefix='.pdfminimal-',suffix='.tmp',dir=dst.parent)
    try:
        with os.fdopen(fd,'wb') as f, src.open('rb') as s: shutil.copyfileobj(s,f)
        os.replace(tmp,dst)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)

def write_writer(w, path):
    with path.open('wb') as f: w.write(f)

def jpeg_pages(p, out_dir, level):
    count=len(reader(p, edit=False).pages)
    _,dpi,quality=profile(level)
    gs_run(['-sDEVICE=jpeg',f'-r{dpi}',f'-dJPEGQ={quality}',f'-sOutputFile={out_dir / "page-%06d.jpg"}', '-f',str(p)])
    files=sorted(out_dir.glob('page-*.jpg'))
    if len(files)!=count: raise UserError('Toutes les pages n’ont pas pu être converties.')
    return files

def scan_pdfs(q):
    """List regular PDFs in the explicitly selected folder; never traverse links."""
    folder=q.get('folder')
    recursive=q.get('recursive',False)
    if not isinstance(folder,str) or not folder or type(recursive) is not bool:
        raise UserError('Sélectionnez un dossier.')
    root=Path(folder).resolve(strict=True)
    if not root.is_dir():
        raise UserError('Sélectionnez un dossier.')
    pending=[root]
    files=[]
    while pending:
        directory=pending.pop()
        with os.scandir(directory) as entries:
            for entry in entries:
                info=entry.stat(follow_symlinks=False)
                # Reparse points include Windows junctions. Do not follow them.
                if stat.S_ISLNK(info.st_mode) or (
                    getattr(info,'st_file_attributes',0) &
                    getattr(stat,'FILE_ATTRIBUTE_REPARSE_POINT',0x400)):
                    continue
                path=Path(entry.path)
                if stat.S_ISDIR(info.st_mode) and recursive:
                    pending.append(path)
                elif stat.S_ISREG(info.st_mode) and path.suffix.lower()=='.pdf':
                    files.append(str(path))
    return {'paths':sorted(files,key=lambda p:(p.casefold(),p))}

def compress_batch(q):
    """Reuse the single-PDF operation, sequentially, with isolated output names."""
    paths=q.get('paths')
    if not isinstance(paths,list) or not paths or any(not isinstance(p,str) for p in paths):
        raise UserError('Sélectionnez un fichier.')
    level=q.get('level','recommended')
    profile(level)
    target=target_size(q)
    custom=custom_settings(q)
    destination=q.get('destination')
    if not isinstance(destination,str):
        raise UserError('Destination invalide.')
    folder=Path(destination).resolve(strict=True)
    if not folder.is_dir():
        raise UserError('Sélectionnez un dossier.')
    final=Path(tempfile.mkdtemp(prefix='PDF-Minimal-',dir=folder))
    results=[]
    for i,value in enumerate(paths,1):
        name=Path(value).name
        row={'name':name,'status':'failed'}
        try:
            p=source(value,{'.pdf'})
            # Numbered names in a new directory prevent same-name collisions.
            out=final/f'{i:04d}-{p.stem[:80]}-compressed.pdf'
            request={'op':'compress','paths':[str(p)],'destination':str(out),'level':level}
            if target is not None: request['target_bytes']=target
            if custom is not None: request['custom']=custom
            result=run(request)
            row.update(status='saved' if result['saved'] else 'unchanged',
                       before=result['before'],bytes=result['bytes'])
            if 'attempted_bytes' in result:
                row['attempted_bytes']=result['attempted_bytes']
            if result.get('large_image_hint') is True:
                row['large_image_hint']=True
            if target is not None:
                row['target_status']=result['target_status']
            if result['saved']:
                row['output']=out.name
        except UserError as e:
            row['error']=str(e)
        except subprocess.TimeoutExpired:
            row['error']='Temps de traitement dépassé. L’original est intact.'
        except Exception:
            row['error']='Traitement impossible. Les originaux sont intacts.'
        results.append(row)
    saved=sum(row['status']=='saved' for row in results)
    if not saved:
        # Never recursively delete a folder the user may have accessed.
        try: final.rmdir()
        except OSError: pass
    return {'saved':saved>0,'name':final.name if saved else '',
            'count':len(results),'saved_count':saved,
            'unchanged_count':sum(row['status']=='unchanged' for row in results),
            'failed_count':sum(row['status']=='failed' for row in results),
            'before':sum(row['before'] for row in results if row['status']=='saved'),
            'bytes':sum(row['bytes'] for row in results if row['status']=='saved'),
            'results':results}

def run(q):
    op=q.get('op')
    if op=='scan_pdfs': return scan_pdfs(q)
    if op=='compress_batch': return compress_batch(q)
    if op=='status':
        try: gs_run(['--version']); ready=True
        except UserError: ready=False
        return {'engine':ready,'heic':heic_supported()}
    paths=q.get('paths',[])
    if not isinstance(paths,list) or not paths: raise UserError('Sélectionnez un fichier.')
    if op=='images_to_pdf':
        ext=set(IMAGE_FORMATS) | (HEIC_EXTENSIONS if heic_supported() else set())
    else: ext={'.pdf'}
    inputs=[source(v,ext) for v in paths]
    if op not in ('merge','images_to_pdf') and len(inputs)!=1: raise UserError('Sélectionnez un seul PDF.')
    if op=='inspect':
        r=reader(inputs[0],edit=False)
        return {'pages':len(r.pages),'bytes':inputs[0].stat().st_size}
    if op=='thumbnails':
        p=inputs[0]; count=len(reader(p,edit=False).pages)
        first=q.get('first'); last=q.get('last')
        if type(first)!=int or type(last)!=int or not 1<=first<=last<=count or last-first>=12:
            raise UserError('Intervalle de miniatures invalide.')
        with tempfile.TemporaryDirectory(prefix='pdfminimal-') as td:
            folder=Path(td)
            gs_run(['-sDEVICE=jpeg','-r72','-g240x320','-dFIXEDMEDIA','-dPDFFitPage','-dJPEGQ=75',f'-dFirstPage={first}',f'-dLastPage={last}',f'-sOutputFile={folder / "thumb-%06d.jpg"}','-f',str(p)])
            files=sorted(folder.glob('thumb-*.jpg'))
            if len(files)!=last-first+1: raise UserError('Certaines miniatures sont indisponibles.')
            return {'thumbnails':[{'page':n,'image':base64.b64encode(f.read_bytes()).decode('ascii')} for n,f in zip(range(first,last+1),files)]}
    if op=='preview':
        p=inputs[0]; n=q.get('page'); count=len(reader(p,edit=False).pages)
        if not isinstance(n,int) or not 1<=n<=count: raise UserError('Page invalide.')
        with tempfile.TemporaryDirectory(prefix='pdfminimal-') as td:
            out=Path(td)/'preview.jpg'
            gs_run(['-sDEVICE=jpeg','-r72','-g1000x1400','-dFIXEDMEDIA','-dPDFFitPage','-dJPEGQ=65',f'-dFirstPage={n}',f'-dLastPage={n}',f'-sOutputFile={out}','-f',str(p)])
            return {'image':base64.b64encode(out.read_bytes()).decode('ascii')}
    if op=='pdf_to_images':
        folder=Path(q['destination']).resolve(strict=True)
        if not folder.is_dir(): raise UserError('Sélectionnez un dossier.')
        with tempfile.TemporaryDirectory(prefix='pdfminimal-') as td:
            files=jpeg_pages(inputs[0],Path(td),q.get('level','recommended'))
            final=Path(tempfile.mkdtemp(prefix=inputs[0].stem[:60]+'-images-',dir=folder))
            try:
                for f in files: shutil.copyfile(f, final/f.name)
            except Exception:
                shutil.rmtree(final,ignore_errors=True); raise
            return {'saved':True,'pages':len(files),'name':final.name,'before':inputs[0].stat().st_size,'bytes':sum(f.stat().st_size for f in files)}
    if op not in ('compress','merge','images_to_pdf','remove_pages'): raise UserError('Opération inconnue.')
    dst=output_path(q.get('destination'),inputs)
    with tempfile.TemporaryDirectory(prefix='pdfminimal-') as td:
        tmp=Path(td); raw=tmp/'original.pdf'; candidate=tmp/'compressed.pdf'; before=sum(p.stat().st_size for p in inputs)
        target_info={}
        if op=='compress':
            target=target_size(q)
            custom=custom_settings(q)
            if target is None:
                compress_file(inputs[0],candidate,q.get('level','recommended'),custom)
                best=candidate.stat().st_size
            else:
                status,best,_=compress_to_target(inputs[0],candidate,target,before)
                target_info={'target_status':status,'target_bytes':target}
            if best>=before:
                # Report the measured candidate, not an invented gain. Target mode's
                # best includes the original and may not correspond to a generated file.
                attempted={'attempted_bytes':best} if target is None else {}
                hint=custom is None and target_info.get('target_status')!='already' and large_image_hint(inputs[0])
                return {'saved':False,'before':before,'bytes':before,'message':'Ce niveau ne réduit pas le fichier. L’original est conservé.',**attempted,**target_info,**({'large_image_hint':True} if hint else {})}
            chosen=candidate
            compression_before=before
        else:
            w=PdfWriter()
            if op=='merge':
                if len(inputs)<2: raise UserError('Sélectionnez au moins deux PDF.')
                expected=0
                for p in inputs:
                    r=reader(p); expected+=len(r.pages); w.append(r,import_outline=False)
                write_writer(w,raw)
            elif op=='remove_pages':
                r=reader(inputs[0]); n=len(r.pages); remove=q.get('remove',[])
                if not isinstance(remove,list) or any(type(i)!=int or not 1<=i<=n for i in remove): raise UserError('Sélection de pages invalide.')
                keep=[i for i in range(n) if i+1 not in set(remove)]
                if not remove or not keep: raise UserError('Sélectionnez au moins une page à supprimer et conservez au moins une page.')
                w.append(r,pages=keep,import_outline=False); expected=len(keep); write_writer(w,raw)
            else:
                # Image par image : limite la mémoire. L'original n'est pas réécrit.
                expected=len(inputs)
                for i,p in enumerate(inputs):
                    image_path=decode_heic(p,tmp/f'heic-{i}.png') if p.suffix.lower() in HEIC_EXTENSIONS else p
                    # Select only the advertised decoder; do not dispatch to arbitrary Pillow plugins
                    # based on a disguised file's header (e.g. EPS or other unsupported formats).
                    expected_format = 'PNG' if p.suffix.lower() in HEIC_EXTENSIONS else IMAGE_FORMATS[p.suffix.lower()]
                    with Image.open(image_path, formats=[expected_format]) as im:
                        im=ImageOps.exif_transpose(im)
                        if im.mode in ('RGBA','LA') or 'transparency' in im.info:
                            rgba=im.convert('RGBA'); bg=Image.new('RGB',rgba.size,'white'); bg.paste(rgba,mask=rgba.getchannel('A')); im=bg
                        else: im=im.convert('RGB')
                        # Pillow produit un PDF image, avec fond blanc pour la transparence.
                        page=tmp/f'image-{i}.pdf'; im.save(page,'PDF',resolution=150,quality=95)
                    w.append(PdfReader(str(page)),import_outline=False)
                write_writer(w,raw)
            if len(reader(raw,edit=False).pages)!=expected: raise UserError('Le PDF généré n’a pas passé le contrôle du nombre de pages.')
            chosen=raw
            compression_before=raw.stat().st_size
            if q.get('compress') is True:
                compress_file(raw,candidate,q.get('level','recommended'))
                if candidate.stat().st_size<raw.stat().st_size: chosen=candidate
        pages=len(reader(chosen,edit=False).pages)
        size=chosen.stat().st_size
        atomic_copy(chosen,dst)
        return {'saved':True,'before':before,'bytes':size,'pages':pages,'compressed':chosen==candidate,'compression_before':compression_before,'name':dst.name,**target_info}

def main():
    try:
        q=json.load(sys.stdin)
        result=run(q)
        print(json.dumps({'ok':True,**result},ensure_ascii=True))
    except UserError as e: print(json.dumps({'ok':False,'error':str(e)},ensure_ascii=True))
    except subprocess.TimeoutExpired: print(json.dumps({'ok':False,'error':'Temps de traitement dépassé. L’original est intact.'}))
    except Exception as e:
        # Pas de chemin ni de contenu dans les erreurs. Type utile pour le diagnostic.
        print(json.dumps({'ok':False,'error':f'Traitement impossible ({type(e).__name__}). Les originaux sont intacts.'},ensure_ascii=True))
if __name__=='__main__': main()
