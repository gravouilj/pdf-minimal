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

if __name__=='__main__': unittest.main()
