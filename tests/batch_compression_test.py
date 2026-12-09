# SPDX-License-Identifier: AGPL-3.0-only
"""Test batch orchestration without requiring a second PDF engine."""
import importlib.util
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
spec=importlib.util.spec_from_file_location('pdf_engine',Path(__file__).resolve().parents[1]/'engine'/'pdf_engine.py')
engine=importlib.util.module_from_spec(spec)
spec.loader.exec_module(engine)

class BatchTests(unittest.TestCase):
    def test_isolated_names_and_partial_failure(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            inputs=[]
            for sub in ('a','b','c','d'):
                folder=root/sub;folder.mkdir()
                p=folder/'same.pdf';p.write_bytes(b'original');inputs.append(p)
            calls=[]
            def fake_run(q):
                calls.append(q)
                n=len(calls)
                if n==2: raise engine.UserError('PDF chiffré : non pris en charge dans cette version.')
                if n==4: return {'saved':False,'before':8,'bytes':8}
                Path(q['destination']).write_bytes(b'new')
                return {'saved':True,'before':8,'bytes':3}
            with patch.object(engine,'run',side_effect=fake_run):
                r=engine.compress_batch({'paths':list(map(str,inputs)),'destination':td,'level':'maximum'})
            self.assertEqual((r['saved_count'],r['failed_count'],r['unchanged_count']),(2,1,1))
            self.assertEqual((r['before'],r['bytes']),(16,6))
            self.assertEqual(len(set(x['destination'] for x in calls)),4)
            self.assertEqual(len(list((root/r['name']).iterdir())),2)
            self.assertTrue(all(x.read_bytes()==b'original' for x in inputs))
            self.assertTrue(all(x['level']=='maximum' for x in calls))

    def test_no_gain_leaves_no_output_folder(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'source.pdf';p.write_bytes(b'original')
            with patch.object(engine,'run',return_value={'saved':False,'before':8,'bytes':8}):
                r=engine.compress_batch({'paths':[str(p)],'destination':td})
            self.assertFalse(r['saved'])
            self.assertEqual(r['unchanged_count'],1)
            self.assertEqual(list(Path(td).iterdir()),[p])

    def test_invalid_level_rejected_before_output(self):
        with tempfile.TemporaryDirectory() as td:
            with self.assertRaises(engine.UserError):
                engine.compress_batch({'paths':['missing.pdf'],'destination':td,'level':'unknown'})
            self.assertEqual(list(Path(td).iterdir()),[])

class ImageHintTests(unittest.TestCase):
    def test_large_image_hint_and_blank_pdf(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'scan.pdf'
            engine.Image.new('RGB',(1400,1800),'white').save(p,'PDF',resolution=150)
            self.assertTrue(engine.large_image_hint(p))
            blank=Path(td)/'blank.pdf'
            writer=engine.PdfWriter()
            writer.add_blank_page(width=595,height=842)
            engine.write_writer(writer,blank)
            self.assertFalse(engine.large_image_hint(blank))
            bad=Path(td)/'bad.pdf'
            bad.write_bytes(b'not a PDF')
            self.assertFalse(engine.large_image_hint(bad))

class AdviceResultTests(unittest.TestCase):
    def test_candidate_size_reported_without_saving_or_changing_original(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'source.pdf';p.write_bytes(b'x'*100)
            out=Path(td)/'result.pdf'
            def fake_compress(src,dst,level,custom):
                self.assertEqual(src,p.resolve(strict=True))
                dst.write_bytes(b'y'*120)
            with patch.object(engine,'compress_file',side_effect=fake_compress), patch.object(engine,'large_image_hint',return_value=True):
                result=engine.run({'op':'compress','paths':[str(p)],'destination':str(out),'level':'maximum'})
            self.assertFalse(result['saved'])
            self.assertEqual((result['before'],result['bytes'],result['attempted_bytes']),(100,100,120))
            self.assertTrue(result['large_image_hint'])
            self.assertFalse(out.exists())
            self.assertEqual(p.read_bytes(),b'x'*100)

class TargetTests(unittest.TestCase):
    def test_first_success_and_original_input(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'source.pdf';p.write_bytes(b'x'*100)
            out=Path(td)/'result.pdf'
            calls=[]
            def fake_compress(src,dst,level):
                self.assertEqual(src,p)
                calls.append(level)
                dst.write_bytes(b'x'*{'light':90,'recommended':50,'maximum':20}[level])
            with patch.object(engine,'compress_file',side_effect=fake_compress):
                status,size,_=engine.compress_to_target(p,out,60,100)
            self.assertEqual((status,size),('met',50))
            self.assertEqual(calls,['light','recommended'])
            self.assertEqual(out.stat().st_size,50)
            self.assertEqual(p.stat().st_size,100)

    def test_nonmonotonic_and_missed(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'source.pdf';p.write_bytes(b'x'*100)
            out=Path(td)/'result.pdf'
            def fake_compress(src,dst,level):
                dst.write_bytes(b'x'*{'light':80,'recommended':40,'maximum':60}[level])
            with patch.object(engine,'compress_file',side_effect=fake_compress):
                status,size,_=engine.compress_to_target(p,out,10,100)
            self.assertEqual((status,size),('missed',40))
            self.assertEqual(out.stat().st_size,40)

    def test_already_small_and_invalid_target(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'source.pdf';p.write_bytes(b'x'*100)
            out=Path(td)/'result.pdf'
            with patch.object(engine,'reader'),patch.object(engine,'compress_file') as compress:
                self.assertEqual(engine.compress_to_target(p,out,100,100)[:2],('already',100))
                compress.assert_not_called()
            self.assertFalse(out.exists())
        for value in (None,True,0,-1,1.2,'2',10**12+1):
            with self.assertRaises(engine.UserError): engine.target_size({'target_bytes':value})

class CustomTests(unittest.TestCase):
    def test_native_options(self):
        for dpi in engine.CUSTOM_RESOLUTIONS:
            c=engine.custom_settings({'custom':{'dpi':dpi,'grayscale':True}})
            args=engine.compression_args('recommended',c)
            self.assertIn(f'-dColorImageResolution={dpi}',args)
            self.assertIn(f'-dGrayImageResolution={dpi}',args)
            self.assertIn('-sColorConversionStrategy=Gray',args)
            self.assertNotIn('-dPDFSETTINGS=/ebook',args)
        self.assertNotIn('-sColorConversionStrategy=Gray',engine.compression_args('light',{'dpi':150,'grayscale':False}))
        self.assertEqual(engine.compression_args('recommended'),['-dPDFSETTINGS=/ebook'])

    def test_invalid_and_conflicting_parameters(self):
        for c in (None,{}, {'dpi':'72','grayscale':False},
                  {'dpi':72,'grayscale':1},{'dpi':71,'grayscale':False},
                  {'dpi':72,'grayscale':False,'flags':['-dNOSAFER']}):
            with self.assertRaises(engine.UserError): engine.custom_settings({'custom':c})
        with self.assertRaises(engine.UserError):
            engine.custom_settings({'custom':{'dpi':72,'grayscale':True},'target_bytes':100})

    def test_jpeg_options_are_allowlisted(self):
        for mode in ('detail','balanced','small'):
            c=engine.custom_settings({'custom':{'dpi':96,'grayscale':False,'jpeg':mode}})
            args=engine.jpeg_args(c)
            self.assertIn('-dPassThroughJPEGImages=false',args)
            self.assertIn('-dColorImageFilter=/DCTEncode',args)
            self.assertIn('setdistillerparams',args[-1])
        for mode in ('auto','-dNOSAFER',None,1,[],{}):
            with self.assertRaises(engine.UserError):
                engine.custom_settings({'custom':{'dpi':96,'grayscale':False,'jpeg':mode}})
        self.assertEqual(engine.jpeg_args({'dpi':96,'grayscale':False}),[])

    def test_text_verification_rejects_changes(self):
        from types import SimpleNamespace
        def doc(*texts):
            return SimpleNamespace(pages=[SimpleNamespace(extract_text=lambda t=t:t) for t in texts])
        self.assertTrue(engine.verify_extractable_text(doc('a  b','c'),doc('a b','c')))
        self.assertFalse(engine.verify_extractable_text(doc('a','b'),doc('b','a')))
        self.assertFalse(engine.verify_extractable_text(doc('a'),doc('')))
        self.assertFalse(engine.verify_extractable_text(doc('a'),doc('a','b')))

    def test_batch_forwards_custom_settings(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'source.pdf';p.write_bytes(b'original')
            c={'dpi':72,'grayscale':True}
            with patch.object(engine,'run',return_value={'saved':False,'before':8,'bytes':8}) as run:
                engine.compress_batch({'paths':[str(p)],'destination':td,'custom':c})
                self.assertEqual(run.call_args.args[0]['custom'],c)
            self.assertEqual(list(Path(td).iterdir()),[p])

class FolderTests(unittest.TestCase):
    def test_explicit_recursion_and_regular_pdf_only(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)/'source';root.mkdir()
            sub=root/'nested';sub.mkdir()
            a=root/'a.PDF';a.write_bytes(b'a')
            b=sub/'b.pdf';b.write_bytes(b'b')
            (root/'ignore.txt').write_bytes(b'txt')
            (root/'directory.pdf').mkdir()
            self.assertEqual(engine.scan_pdfs({'folder':str(root)})['paths'],[str(a.resolve())])
            self.assertEqual(set(engine.scan_pdfs({'folder':str(root),'recursive':True})['paths']),
                             {str(a.resolve()),str(b.resolve())})
            self.assertEqual(a.read_bytes(),b'a')
            self.assertEqual(b.read_bytes(),b'b')

    def test_skip_links_and_loops(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)/'source';root.mkdir()
            outside=Path(td)/'outside';outside.mkdir()
            p=outside/'secret.pdf';p.write_bytes(b'outside')
            try:
                (root/'outside').symlink_to(outside,target_is_directory=True)
                (root/'loop').symlink_to(root,target_is_directory=True)
                (root/'linked.pdf').symlink_to(p)
            except OSError:
                self.skipTest('Creating symlinks unavailable on this runner')
            self.assertEqual(engine.scan_pdfs({'folder':str(root),'recursive':True})['paths'],[])

    def test_invalid_recursion_type(self):
        with tempfile.TemporaryDirectory() as td:
            with self.assertRaises(engine.UserError):
                engine.scan_pdfs({'folder':td,'recursive':'true'})

if __name__=='__main__': unittest.main()
