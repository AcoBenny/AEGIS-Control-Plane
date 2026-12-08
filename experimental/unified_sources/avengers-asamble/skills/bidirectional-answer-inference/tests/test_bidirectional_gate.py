"""Additional regression checks for the v0.4.6 gate."""
import importlib.util
from pathlib import Path
import unittest

P = Path(__file__).resolve().parents[1] / 'scripts' / 'bidirectional_gate.py'
spec = importlib.util.spec_from_file_location('bidirectional_gate', P)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

class BidirectionalGateTest(unittest.TestCase):
    def test_positive_route_remains_provisional(self):
        card = module.sample()
        out = module.check(card)
        self.assertFalse(out['errors'])
        self.assertEqual(out['route'], 'PROVISIONAL_EXAM_INTENT_WITH_TECHNICAL_SCOPE_WARNING')
        self.assertFalse(out['approved_for_learning'])

    def test_missing_stem_analysis_blocks(self):
        card = module.sample()
        card['stem_vs_options'] = card['stem_vs_options'][:2]
        self.assertIn('INCOMPLETE_STEM_VS_ABC', module.check(card)['errors'])

    def test_pairwise_comparison_mandatory(self):
        card = module.sample()
        card['option_vs_option'] = card['option_vs_option'][:1]
        self.assertIn('INCOMPLETE_ABC_PAIRWISE', module.check(card)['errors'])

    def test_user_opinion_never_certifies(self):
        card = module.sample()
        card['independent_QA'] = 'COMPLETE'
        self.assertIn('FAKE_INDEPENDENT_QA', module.check(card)['errors'])

    def test_key_changes_block(self):
        card = module.sample()
        card['canonical_key_modified'] = True
        self.assertIn('CANONICAL_KEY_MODIFICATION_FORBIDDEN', module.check(card)['errors'])

if __name__ == '__main__':
    unittest.main()
