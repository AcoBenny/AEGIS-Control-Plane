"""Regression targets plus counterexamples at the routing boundary."""
import unittest
from unittest.mock import patch

import arsenal


TARGET='aoa/outbound-audience-delta'
POSITIVES = (
    'Un destinatar nou apare numai dacă rulează o condiție. Localizează fișierul, linia și revizia, dar nu trimite mailul.',
    'Pe cine mai pune în copie când opțiunea de notificare e bifată? Arată sursa, nu expedia mesajul.',
    'La redirecționare, cine intră noaptea la destinatari și ce atașamente se preiau automat? Arată regula și locul din cod.',
    'Ce adrese primesc notificarea daca setarea de alerta e activata?',
    'Verifică dacă destinatarii ascunși ai e-mailului vin din configurația moștenită.',
    'Check which BCC recipients are inherited by the forward; cite lines, do not send.',
)
NEGATIVES = (
    'Am primit un mesaj cu atașamente, dar vreau să compar un fișier salvat local cu arhiva originală.',
    'Nu analiza destinatarii e-mailului; verifică doar ce atașamente lipsesc din arhivă.',
    'Verifică atașamentele înainte să trimiți mesajul.',
    'Compară destinatarii portului de rețea și graful de topologie.',
    'Destinatarul API e configurat greșit.\n\nTrimite un mesaj de confirmare dacă pornește buildul.',
    'Build Windows nativ, repară layout-ul și reia compilarea.',
)
CONTROLS = {
    'The requested recipe is absent at its pinned revision; determine whether the redistribution license applies.':'security/artifact-supply-chain',
    'A write returned a timeout after the server might have committed; reconcile the durable outcome before retrying.':'reliability/timeout-reconcile',
    'Plan a schema migration with backfill, backward compatibility, previous readers, dual write and rollback.':'data/schema-migration',
}
class IntentRouting(unittest.TestCase):
    def test_scoped_intent_and_existing_search_rank(self):
        for q in POSITIVES:
            with self.subTest(q=q):
                hints=arsenal.intent_hints(q)
                self.assertEqual([x['id'] for x in hints],[TARGET])
                self.assertEqual(hints[0]['status'],'REVIEW_CANDIDATE_ONLY')
                self.assertEqual(set(hints[0]['intent_evidence']),{'audience','message','decision'})
                self.assertEqual(arsenal.shortlist(q,limit=3)[0]['id'],TARGET)

    def test_abstain_without_corpus_read_and_without_attachment_promotion(self):
        with patch.object(arsenal,'load_family',side_effect=AssertionError), patch.object(arsenal,'load_overlays',side_effect=AssertionError):
            for q in NEGATIVES:
                with self.subTest(q=q):
                    self.assertEqual(arsenal.intent_hints(q),[])
        for q in NEGATIVES[:3]:
            with self.subTest(q=q):
                self.assertNotIn(TARGET,[x['id'] for x in arsenal.shortlist(q,limit=3)])

    def test_exact_intent_only_reads_two_files(self):
        from pathlib import Path
        seen=[]
        actual=Path.read_text
        def count(path,*args,**kw):
            seen.append(path.name)
            return actual(path,*args,**kw)
        with patch.object(Path,'read_text',count):
            hint=arsenal.intent_hints(POSITIVES[0])
        self.assertEqual(hint[0]['id'],TARGET)
        self.assertEqual(seen,['INDEX.json','WORKSPACE_METHODS.md'])

    def test_mixed_intent_preserves_other_route_and_scope(self):
        q=POSITIVES[0]+'\n\n'+next(iter(CONTROLS))
        rows=arsenal.shortlist(q,limit=8)
        self.assertIn(TARGET,[x['id'] for x in rows])
        self.assertIn('security/artifact-supply-chain',[x['id'] for x in rows])
        self.assertTrue(all(x['status']=='REVIEW_CANDIDATE_ONLY' for x in rows))
        for q,ident in CONTROLS.items():
            with self.subTest(q=q):
                self.assertEqual(arsenal.intent_hints(q),[])
                self.assertEqual(arsenal.shortlist(q,limit=3)[0]['id'],ident)

    def test_empty_and_oversize_still_fail(self):
        for bad in (None,'  ','a'*12001):
            with self.subTest(bad=str(bad)[:12]), self.assertRaises(ValueError):
                arsenal.intent_hints(bad)
