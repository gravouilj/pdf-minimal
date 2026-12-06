# SPDX-License-Identifier: AGPL-3.0-only
"""Local synthetic compression evaluation. Never downloads or modifies user PDFs."""
import argparse, hashlib, json, math, os, platform, random, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFont
from pypdf import PdfReader, PdfWriter
from pypdf.generic import DictionaryObject, NameObject, DecodedStreamObject
from importlib.metadata import version

ROOT=Path(__file__).resolve().parents[1]
MODES=('light','recommended','maximum')
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def command(args, **kw):
    return subprocess.run([str(x) for x in args],capture_output=True,check=True,timeout=180,**kw)
def vector_pdf(path):
    w=PdfWriter()
    page=w.add_blank_page(595,842)
    font=DictionaryObject({NameObject('/Type'):NameObject('/Font'),NameObject('/Subtype'):NameObject('/Type1'),NameObject('/BaseFont'):NameObject('/Helvetica')})
    page[NameObject('/Resources')]=DictionaryObject({NameObject('/Font'):DictionaryObject({NameObject('/F1'):w._add_object(font)})})
    lines=['BT /F1 14 Tf 40 790 Td (Synthetic invoice - no personal data) Tj ET']
    for i in range(32):
        lines.append('BT /F1 9 Tf 40 '+str(755-i*18)+' Td (Row '+str(i+1)+' - item quantity 12 - total 123.45 EUR) Tj ET')
    for i in range(14):
        lines.append('0.2 0.4 0.6 rg '+str(40+i*35)+' 70 20 '+str(6+i*5)+' re f')
    stream=DecodedStreamObject()
    stream.set_data(('\n'.join(lines)).encode('ascii'))
    page[NameObject('/Contents')]=w._add_object(stream)
    w.add_metadata({'/Title':'Synthetic benchmark document','/Producer':'PDF Minimal benchmark'})
    with path.open('wb') as f:w.write(f)
def join(path, *sources):
    w=PdfWriter()
    for source in sources:w.append(PdfReader(source))
    with path.open('wb') as f:w.write(f)
def corpus(root):
    root.mkdir()
    vector=root/'vector-text.pdf'; vector_pdf(vector)
    photo=root/'photo-like.pdf'; scan=root/'scan-small-text.pdf'; optimized=root/'already-compressed.pdf'
    rng=random.Random(4201)
    # Color gradients and seeded noise; not a natural-photography corpus.
    size=(1200,1600)
    noise=Image.frombytes('L',size,rng.randbytes(size[0]*size[1]))
    image=Image.merge('RGB',(noise,noise.point(lambda x:int(x*.65+35)),noise.point(lambda x:255-x)))
    draw=ImageDraw.Draw(image)
    draw.rectangle((100,100,1000,700),fill=(45,110,180));draw.ellipse((300,200,850,900),fill=(215,180,90))
    image.save(photo,'PDF',quality=98,resolution=180)
    image.resize((600,800)).save(optimized,'PDF',quality=45,resolution=90)
    paper=Image.new('RGB',(1240,1754),'white');d=ImageDraw.Draw(paper)
    try: font=ImageFont.load_default(size=17)
    except TypeError: font=ImageFont.load_default()
    for i in range(65):
        d.text((40,40+i*25),f'INVOICE {i:03d}    TOTAL 123.45 EUR    0123456789 ABCDEFG',font=font,fill='black')
        d.line((38,62+i*25,1150,62+i*25),fill=(195,195,195),width=1)
    paper.save(scan,'PDF',quality=95,resolution=150)
    mixed=root/'mixed-multipage.pdf';join(mixed,vector,scan,photo)
    blank=root/'blank.pdf';w=PdfWriter();w.add_blank_page(595,842)
    with blank.open('wb') as f:w.write(f)
    return [vector,photo,scan,optimized,mixed,blank]
def normalized_text(p):
    # Compare each page separately so page reordering does not pass.
    out=command(['pdftotext','-layout','-enc','UTF-8',p,'-']).stdout.decode('utf-8')
    pages=out.split('\f')
    if pages and not pages[-1].strip():pages.pop()
    return [' '.join(x.split()) for x in pages]
def structure(p):
    r=PdfReader(p)
    return [[round(float(v),3) for v in list(page.mediabox)+list(page.cropbox)]+[int(page.rotation)] for page in r.pages]
def render(p,folder):
    folder.mkdir()
    command(['pdftoppm','-r','100','-png',p,folder/'p'])
    return sorted(folder.glob('p-*.png'),key=lambda f:int(re.search(r'-(\d+)\.png$',f.name)[1]))
def compare(a,b):
    if len(a)!=len(b) or not a:return {'same_dimensions':False,'mean_pixel_similarity':None,'worst_page_similarity':None}
    values=[]
    for p,q in zip(a,b):
        with Image.open(p) as x,Image.open(q) as y:
            if x.size!=y.size:return {'same_dimensions':False,'mean_pixel_similarity':None,'worst_page_similarity':None}
            hist=ImageChops.difference(x.convert('RGB'),y.convert('RGB')).histogram()
            mae=sum((i%256)*count for i,count in enumerate(hist))/(3*x.width*x.height)
            values.append(1-mae/255)
    return {'same_dimensions':True,'mean_pixel_similarity':round(sum(values)/len(values),6),'worst_page_similarity':round(min(values),6)}
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True,help='New JSON report path; existing files are not overwritten.')
    parser.add_argument('--engine',type=Path,default=ROOT/'engine'/'pdf_engine.py')
    parser.add_argument('--worker',type=Path,help='Optional independently selected installed worker executable; configure its bundled runtime explicitly.')
    args=parser.parse_args()
    if args.output.exists():parser.error('Output already exists')
    for tool in ('pdftoppm','pdftotext'):
        if not shutil.which(tool):parser.error('Missing independent Poppler tool: '+tool)
    worker=args.worker.resolve() if args.worker else None
    engine=args.engine.resolve()
    invocation=[str(worker)] if worker else [sys.executable,'-I',str(engine)]
    def invoke(q):
        return json.loads(command(invocation,input=json.dumps(q).encode('utf-8')).stdout)
    report={'scope':'synthetic development baseline; not released-binary or competitor evidence','platform':platform.platform(),'machine':platform.machine(),'python':platform.python_version(),'pillow':version('Pillow'),'pypdf':version('pypdf'),'worker_sha256':sha(worker or engine),'poppler':command(['pdftoppm','-v']).stderr.decode(errors='replace').strip(),'commit':command(['git','-C',ROOT,'rev-parse','HEAD']).stdout.decode().strip() if (ROOT/'.git').exists() else None,'rows':[]}
    gs=os.environ.get('PDFMINIMAL_BUNDLED_GS') or shutil.which('gs') or shutil.which('gswin64c')
    report['ghostscript']=command([gs,'--version']).stdout.decode().strip() if gs else 'unknown'
    status=invoke({'op':'status'})
    if not status.get('ok') or not status.get('engine'):raise RuntimeError('Worker unavailable')
    with tempfile.TemporaryDirectory(prefix='pdfminimal-benchmark-') as td:
        root=Path(td)
        for src in corpus(root/'corpus'):
            original_hash=sha(src); before=src.stat().st_size
            expected_structure=structure(src); expected_text=normalized_text(src)
            reference=render(src,root/(src.stem+'-reference'))
            modes=[(m,{'level':m}) for m in MODES]
            modes += [('target-1MB',{'target_bytes':1000000}),('target-100KB',{'target_bytes':100000})]
            for label,options in modes:
                dst=root/(src.stem+'-'+label+'.pdf')
                start=time.perf_counter()
                row={'document':src.name,'input_sha256':original_hash,'input_bytes':before,'mode':label}
                try:
                    result=invoke({'op':'compress','paths':[str(src)],'destination':str(dst),**options})
                    row['seconds']=round(time.perf_counter()-start,4)
                    if not result.get('ok'):raise RuntimeError('Worker refused input')
                    saved=result.get('saved') is True
                    effective=dst if saved else src
                    after=effective.stat().st_size
                    assert dst.exists()==saved and result['bytes']==after and result['before']==before
                    row.update(output_bytes=after,reduction_pct=round(100*(1-after/before),3),saved=saved,output_sha256=sha(effective),geometry_equal=structure(effective)==expected_structure,text_equal=normalized_text(effective)==expected_text,original_unchanged=sha(src)==original_hash)
                    row.update(compare(reference,render(effective,root/(src.stem+'-'+label+'-render')) if saved else reference))
                    if 'target_bytes' in options:
                        row.update(target_bytes=options['target_bytes'],target_met=after<=options['target_bytes'],reported_target_status=result.get('target_status'))
                    row['status']='measured'
                    row['hard_checks_pass']=row['geometry_equal'] and row['text_equal'] and row['original_unchanged'] and row['same_dimensions'] and after<=before
                except Exception as e:
                    row.update(status='error',error_type=type(e).__name__,hard_checks_pass=False)
                report['rows'].append(row)
                print(json.dumps(row),flush=True)
    report['summary']={'cases':len(report['rows']),'measured':sum(r['status']=='measured' for r in report['rows']),'hard_checks_passed':sum(r['hard_checks_pass'] for r in report['rows'])}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open('x',encoding='utf-8') as f:json.dump(report,f,indent=2);f.write('\n')
    print('BASELINE_SUMMARY '+json.dumps(report['summary']),flush=True)
if __name__=='__main__':main()
