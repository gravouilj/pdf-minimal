# SPDX-License-Identifier: AGPL-3.0-only
"""Regression tests for the fail-closed dependency advisory policy."""
from datetime import date
import importlib.util
from pathlib import Path
import unittest

spec=importlib.util.spec_from_file_location('audit_dependencies',Path(__file__).resolve().parents[1]/'scripts'/'audit-dependencies.py')
audit=importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)

class AdvisoryPolicyTests(unittest.TestCase):
    def test_exact_review_only(self):
        for key,(revision,_) in audit.REVIEWED_MAINTENANCE.items():
            row=key[:3]
            item={'id':key[3],'modified':revision}
            with self.subTest(key=key):
                blocking,report=audit.classify(row,item,date(2026,12,5))
                self.assertFalse(blocking)
                self.assertEqual(report['classification'],'reviewed-maintenance-warning')
                for bad in ({'id':key[3]},dict(item,modified='changed'),dict(item,id='CVE-2026-12345')):
                    self.assertTrue(audit.classify(row,bad,date(2026,12,5))[0])
                self.assertTrue(audit.classify((*row[:2],'different'),item,date(2026,12,5))[0])
                self.assertTrue(audit.classify(row,item,audit.REVIEW_UNTIL)[0])

    def test_unknown_pillow_advisory_blocks(self):
        self.assertTrue(audit.classify(('PyPI','pillow','13.0.0'),
            {'id':'GHSA-test-test-test','modified':'2026-12-05T00:00:00Z'},date(2026,12,5))[0])

if __name__=='__main__':
    unittest.main()
