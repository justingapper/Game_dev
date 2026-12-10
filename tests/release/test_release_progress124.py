import unittest,json
from release_progress124 import browser_receipt,battle_receipt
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
if __name__=='__main__':unittest.main(verbosity=2)
