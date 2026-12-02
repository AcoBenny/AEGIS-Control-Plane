import unittest
from reuse import classify

BASE = {'core/a.py':'a','benchmarks/q60/acceptance.py':'b',
        '.github/workflows/aegis-windows-qualification.yml':'c','README.md':'d'}

class Tests(unittest.TestCase):
    def test_docs_only(self):
        self.assertEqual(classify(BASE, BASE | {'README.md':'x','docs/new.md':'z'}),
                         {'core':'REUSE','q60':'REUSE','unknown':[]})
    def test_core_change(self):
        self.assertEqual(classify(BASE,BASE | {'core/a.py':'x'})['core'],'RETEST')
        self.assertEqual(classify(BASE,BASE | {'core/a.py':'x'})['q60'],'REUSE')
    def test_q60_change(self):
        self.assertEqual(classify(BASE,BASE | {'benchmarks/q60/acceptance.py':'x'})['q60'],'RETEST')
        self.assertEqual(classify(BASE,BASE | {'benchmarks/q60/acceptance.py':'x'})['core'],'REUSE')
    def test_deleted(self):
        self.assertEqual(classify(BASE,{k:v for k,v in BASE.items() if k!='core/a.py'})['core'],'RETEST')
    def test_added(self):
        self.assertEqual(classify(BASE,BASE | {'core/new.py':'x'})['core'],'RETEST')
    def test_workflow(self):
        r=classify(BASE,BASE | {'.github/workflows/aegis-windows-qualification.yml':'x'})
        self.assertEqual((r['core'],r['q60']),('RETEST','RETEST'))
    def test_unknown_dependency(self):
        r=classify(BASE,BASE | {'requirements.txt':'x'})
        self.assertEqual((r['core'],r['q60']),('HOLD','HOLD'))
        self.assertEqual(r['unknown'],['requirements.txt'])
    def test_runbook(self):
        self.assertEqual(classify(BASE,BASE | {'benchmarks/q60/RUNBOOK.md':'x'})['q60'],'REUSE')
    def test_changed_evidence(self):
        r=classify(BASE | {'evidence/aegis-005/windows-receipt.json':'a'},BASE | {'evidence/aegis-005/windows-receipt.json':'b'})
        self.assertEqual((r['core'],r['q60']),('HOLD','HOLD'))
    def test_unknown_document(self):
        self.assertEqual(classify(BASE,BASE | {'docs/helper.py':'x'})['core'],'HOLD')
if __name__=='__main__': unittest.main()
