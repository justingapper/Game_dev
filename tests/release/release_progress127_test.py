import copy,json,unittest
from pathlib import Path
from release_progress127 import tactical_receipt
class TacticalReceiptTests(unittest.TestCase):
 def setUp(self):
  self.raw=Path('tactical127-baseline.json').read_text();self.row=json.loads(self.raw)
 def check(self,mutation,baseline_mutated=False):
  row=copy.deepcopy(self.row);mutation(row);log=json.dumps(row)
  self.assertEqual(tactical_receipt('0',log,log if baseline_mutated else self.raw)[0],'failed')
 def test_exact(self):self.assertEqual(tactical_receipt('0',self.raw,self.raw)[0],'passed')
 def test_missing(self):self.assertEqual(tactical_receipt(None,None,self.raw)[0],'pending')
 def test_nonzero(self):self.assertEqual(tactical_receipt('1',self.raw,self.raw)[0],'failed')
 def test_changed_outcome(self):self.check(lambda r:r.update(red=1))
 def test_no_split(self):self.check(lambda r:r.update(splitSalvos=0),True)
 def test_no_prompts(self):self.check(lambda r:r.update(prompts=1),True)
 def test_not_terminal(self):self.check(lambda r:r.update(phase='fire'),True)
 def test_bad_types(self):self.check(lambda r:r.update(shots=True),True)
 def test_bad_counts(self):self.check(lambda r:r.update(splitShots=1),True)
 def test_schema(self):self.check(lambda r:r.update(extra=1),True)
 def test_no_restores(self):self.check(lambda r:r.update(checkpoints=0),True)
if __name__=='__main__':unittest.main()
