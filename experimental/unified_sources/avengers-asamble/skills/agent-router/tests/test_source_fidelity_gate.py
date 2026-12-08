#!/usr/bin/env python3
"""Deterministic fictional fixtures; NO law, live agent or ANRE answer is certified."""
import copy
import importlib.util
import pathlib
import unittest

MODULE = pathlib.Path(__file__).resolve().parents[1] / "scripts" / "source_fidelity_gate.py"
spec = importlib.util.spec_from_file_location("source_fidelity_gate", MODULE)
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)

REFERENCE = {
    "question": {"text": "Întrebarea de test?", "options": {"A": "Da", "B": "Nu", "C": "Doar când este aprobat"}},
    "source": {"title": "Regulament FICTIV", "edition": "2026-01-01", "locator": "art. 2", "url": "https://example.org/fictional",
               "reproduction_rights": "user_supplied", "extraction_verified": True,
               "before": "Art. 1. Textul integral anterior nu poate fi prescurtat.",
               "target": "Art. 2. Dispoziția centrală conține un termen important și o condiție.",
               "after": "Art. 3. Textul integral următor poate conține excepții."}
}
RENDERED = """## Întrebare
Întrebarea de test?
A. Da
B. Nu
C. Doar când este aprobat

## Documentație originală (Regulament FICTIV, ediția 2026-01-01, art. 2)
> Art. 1. Textul integral anterior nu poate fi prescurtat.
>
> Art. 2. Dispoziția centrală conține un **termen important** și o condiție.
>
> Art. 3. Textul integral următor poate conține excepții.

Sursa: https://example.org/fictional

## Interpretare
Rezultat fictiv, separat după sursă.
"""

# Make URL outside the excerpt but before interpretation by changing presentation test:
RENDERED = RENDERED.replace("\nSursa: https://example.org/fictional\n\n## Interpretare", "\n## Interpretare\nSursa: https://example.org/fictional")


class FidelityGateTests(unittest.TestCase):
    def assert_status(self, doc, expected, ref=None):
        result = gate.check(ref or REFERENCE, doc)
        self.assertEqual(result["status"], expected, result)

    def test_01_complete_original(self): self.assert_status(RENDERED, "PASS_FORMAT_ONLY")
    def test_02_missing_before(self): self.assert_status(RENDERED.replace("> Art. 1. Textul integral anterior nu poate fi prescurtat.\n>\n", ""), "FAIL")
    def test_03_missing_after(self): self.assert_status(RENDERED.replace("\n>\n> Art. 3. Textul integral următor poate conține excepții.", ""), "FAIL")
    def test_04_paraphrased_sentence(self): self.assert_status(RENDERED.replace("condiție.", "regulă."), "FAIL")
    def test_05_interleaved_interpretation(self): self.assert_status(RENDERED.replace("\n>\n> Art. 2.", "\n> Explicația mea: aici trebuie interpretat!\n>\n> Art. 2."), "FAIL")
    def test_06_wrong_paragraph_order(self): self.assert_status(RENDERED.replace("Art. 1. Textul integral anterior", "Art. 3. Textul integral anterior"), "FAIL")
    def test_07_modified_question(self): self.assert_status(RENDERED.replace("Întrebarea de test?", "O întrebare de test?"), "FAIL")
    def test_08_missing_edition(self): self.assert_status(RENDERED.replace("ediția 2026-01-01", "ediția necunoscută"), "FAIL")
    def test_09_not_reproducible(self):
        ref=copy.deepcopy(REFERENCE);ref["source"]["reproduction_rights"]="limited_external"
        self.assert_status(RENDERED,"BLOCKED_SOURCE_REPRODUCTION",ref)
    def test_10_not_verified(self):
        ref=copy.deepcopy(REFERENCE);ref["source"]["extraction_verified"]=False
        self.assert_status(RENDERED,"BLOCKED_UNVERIFIED_SOURCE",ref)
    def test_11_missing_link(self): self.assert_status(RENDERED.replace("https://example.org/fictional", ""), "FAIL")
    def test_12_no_quote_block(self): self.assert_status(RENDERED.replace("## Documentație originală", "## Comentariu"), "FAIL")
    def test_13_alternative_changed(self): self.assert_status(RENDERED.replace("B. Nu", "B. Niciodată"), "FAIL")
    def test_14_missing_source_locator(self): self.assert_status(RENDERED.replace("art. 2)", "articol necunoscut)"), "FAIL")
    def test_15_unbalanced_highlight(self): self.assert_status(RENDERED.replace("**termen important**", "**termen important"), "FAIL")


if __name__ == "__main__": unittest.main()
