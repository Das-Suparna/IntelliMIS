import unittest,tempfile
from pathlib import Path
import core
class TestCore(unittest.TestCase):
 def test_pipeline(self):
  with tempfile.TemporaryDirectory() as d:
   core.DB=Path(d)/'test.db'; core.initialize(1000); df=core.load('2024-01-01','2026-12-31',['West','North','South','East']); self.assertEqual(len(df),1000); self.assertEqual(core.quality(df).failures.sum(),0); self.assertAlmostEqual(core.summarize(df,['region']).revenue.sum(),df.revenue.sum()); self.assertTrue(core.workbook(df).startswith(b'PK')); self.assertEqual(len(core.forecast(core.summarize(df,['month']))),3)
