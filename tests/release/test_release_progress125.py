import unittest,json
from release_progress125 import browser_receipt,battle_receipt,split_receipt
class ReceiptTests(unittest.TestCase):
    def test_browser_partial_is_not_pass(self):self.assertEqual(browser_receipt(None,'PASS x\n',1),('pending',0))
    def test_browser_wrong_count(self):self.assertEqual(browser_receipt('0','PASS x\n',2),('failed',0))
    def test_browser_failure_after_pass(self):self.assertEqual(browser_receipt('0','PASS x\nFAIL error\n',1),('failed',0))
    def test_browser_nonzero(self):self.assertEqual(browser_receipt('124','PASS x\n',1),('failed',0))
    def test_browser_valid(self):self.assertEqual(browser_receipt('0','PASS x\nPASS y\n',2),('passed',2))
    def test_battle_partial_is_not_pass(self):self.assertEqual(battle_receipt(None,'{}','{}',1),('pending',0,0))
    def test_battle_invalid(self):self.assertEqual(battle_receipt('0','{}','{}',1),('failed',0,0))
    def test_battle_outcome_changed(self):self.assertEqual(battle_receipt('0','{}','[]',1),('failed',0,0))
    def test_battle_not_finished(self):
        log=json.dumps(dict(phase='move',blue=1,red=1));self.assertEqual(battle_receipt('0',log,log,1),('failed',0,0))
    def test_battle_valid(self):
        log=json.dumps(dict(phase='over',blue=1,red=0,checkpoints=11));self.assertEqual(battle_receipt('0',log,log,1),('passed',1,11))
class SplitReceiptTests(unittest.TestCase):
    baseline=json.dumps(dict(seed=125,phase='over',round=7,blue=0,red=2,splitShots=2,shots=106,checkpoints=88))
    def test_valid(self):self.assertEqual(split_receipt('0',self.baseline,self.baseline)[0],'passed')
    def test_pending(self):self.assertEqual(split_receipt(None,self.baseline,self.baseline)[0],'pending')
    def test_missing(self):self.assertEqual(split_receipt('0',None,self.baseline)[0],'failed')
    def test_nonzero(self):self.assertEqual(split_receipt('1',self.baseline,self.baseline)[0],'failed')
    def test_mutated_outcome(self):
        for k,v in dict(seed=124,round=8,red=1,splitShots=1,shots=107,checkpoints=89,phase='fire').items():
            with self.subTest(field=k):
                row=json.loads(self.baseline);row[k]=v
                self.assertEqual(split_receipt('0',json.dumps(row),self.baseline)[0],'failed')
    def test_boolean_number(self):
        row=json.loads(self.baseline);row['blue']=False
        self.assertEqual(split_receipt('0',json.dumps(row),self.baseline)[0],'failed')
    def test_nonterminal_baseline(self):
        row=json.loads(self.baseline);row['blue']=1
        raw=json.dumps(row);self.assertEqual(split_receipt('0',raw,raw)[0],'failed')
    def test_extra_field(self):
        row=json.loads(self.baseline);row['extra']='fake';raw=json.dumps(row)
        self.assertEqual(split_receipt('0',raw,raw)[0],'failed')
if __name__=='__main__':unittest.main(verbosity=2)
