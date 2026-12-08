#!/usr/bin/env python3
"""Deterministic static checks of Precision Lab overlay; not an LLM or independent-agent test."""
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[3]
router = (ROOT/'skills/agent-router/SKILL.md').read_text(encoding='utf-8')
bridge = (ROOT/'skills/agent-router/references/PRECISION_LAB_V01_BRIDGE.md').read_text(encoding='utf-8')

class BridgeTests(unittest.TestCase):
    def test_all_three_skills_mentioned_in_router(self):
        for n in ('prompt-architect','docs-intelligence','architecture-visualizer'):
            self.assertIn(n,router); self.assertIn(n,bridge)
    def test_core_roles_not_overwritten(self):
        self.assertIn('40 core role profiles remain unchanged',router)
        self.assertIn('No independent agent runtime is bundled',router)
    def test_original_source_first_and_contiguous(self):
        self.assertIn('continuous copy/paste',bridge)
        self.assertIn('adjacent complete paragraph before and after',bridge)
        self.assertIn('without paraphrase, splitting',bridge)
    def test_copyright_and_access_caveat(self):
        self.assertIn('external reproduction/access restrictions',bridge)
        self.assertIn('longest permitted',bridge)
    def test_no_duplicate_work(self):
        self.assertIn('not duplicate',bridge)
        self.assertIn('Prefer **one** of these per task',bridge)
    def test_prohibit_silent_answer_edits(self):
        self.assertIn('no edits to original QABC/keys, HTML, APK',bridge)
    def test_no_false_independent_agents(self):
        self.assertIn('NOT proof that three independent AI agents',bridge)
    def test_negative_cases(self):
        self.assertEqual(len(re.findall(r'^- \*\*NEG-\d+:',bridge,re.M)),8)
    def test_positive_cases(self):
        self.assertEqual(len(re.findall(r'^- \*\*POS-\d+:',bridge,re.M)),3)
    def test_fallback_when_plugin_missing(self):
        self.assertIn('PRECISION_LAB_EXTERNAL_UNAVAILABLE',bridge)

if __name__=='__main__':
    unittest.main()
