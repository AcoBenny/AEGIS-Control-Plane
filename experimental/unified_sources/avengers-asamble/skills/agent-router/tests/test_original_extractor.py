#!/usr/bin/env python3
import importlib.util
import pathlib
import unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('extract_original_context',ROOT/'scripts'/'extract_original_context.py')
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
class ExtractorTests(unittest.TestCase):
    def test_three_fidelity(self):
        text="Art. 1. Condiția A.\n\nArt. 2. Condiția B, cu diacritice: ș, ț.\n\nArt. 3. Excepția C."
        res=mod.extract(text,"Condiția B")
        self.assertEqual(res['before'],"Art. 1. Condiția A.")
        self.assertEqual(res['target'],"Art. 2. Condiția B, cu diacritice: ș, ț.")
        self.assertEqual(res['after'],"Art. 3. Excepția C.")
    def test_missing_needle(self):
        with self.assertRaises(ValueError):mod.extract("A\n\nB\n\nC","D")
    def test_duplicate_needle(self):
        with self.assertRaises(ValueError):mod.extract("A\n\nB\n\nB\n\nC","B")
    def test_first_paragraph(self):
        with self.assertRaises(ValueError):mod.extract("A\n\nB\n\nC","A")
    def test_last_paragraph(self):
        with self.assertRaises(ValueError):mod.extract("A\n\nB\n\nC","C")
    def test_no_fake_paragraphs(self):
        with self.assertRaises(ValueError):mod.extract("A\nB\nC","B")
if __name__=='__main__':unittest.main()
