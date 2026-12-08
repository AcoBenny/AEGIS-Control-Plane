"""Deterministic tests of declared frontier metadata; not LLM research tests."""
import unittest
from ard_frontier import select_round, convergence


def candidate(id='A', **kw):
    row=dict(id=id, concept='cache', scope='runtime-v1', question='memory',
             need='mechanism', query='cache memory', lane='GAP', essential=True,
             impact=2, novelty=1, cost=1, basis='INSPECTED', basis_ref='S1#p3',
             strategy='official-docs')
    row.update(kw)
    return row


def attempt(c, outcome='FAILED', recoverable=True):
    return {**c, 'outcome':outcome, 'recoverable':recoverable}


def selected(rows, history=(), budget=4, explore=True):
    return select_round(rows, history, budget, explore)['selected']


class SelectionTests(unittest.TestCase):
    def test_seed_question_can_be_hypothesis(self):
        self.assertEqual(selected([candidate(basis='HYPOTHESIS',basis_ref='user-goal')]), ['A'])
    def test_source_discovered_term_needs_locator(self):
        self.assertEqual(selected([candidate(basis_ref='')]), [])
    def test_synonym_same_intent_is_not_second_search(self):
        self.assertEqual(selected([candidate(),candidate('B',query='alternate words')]), ['A'])
    def test_different_scope_is_not_semantic_duplicate(self):
        self.assertEqual(selected([candidate(),candidate('B',scope='runtime-v2',query='version two cache')]), ['A','B'])
    def test_challenge_is_not_same_evidence_need(self):
        self.assertEqual(selected([candidate(),candidate('B',need='counterexample',lane='CHALLENGE',query='cache limitations',novelty=0)]), ['B','A'])
    def test_same_transport_query_deferred_not_discarded(self):
        r=select_round([candidate(),candidate('B',scope='runtime-v2')],[],4,True)
        self.assertEqual(r['selected'],['A']);self.assertIn('B',r['deferred'])
    def test_successful_search_not_repeated_by_synonyms(self):
        self.assertEqual(selected([candidate('B',query='other wording')],[attempt(candidate(),'INSPECTED')]), [])
    def test_failed_search_needs_changed_reason(self):
        self.assertEqual(selected([candidate('B')],[attempt(candidate())]), [])
    def test_one_recoverable_retry(self):
        self.assertEqual(selected([candidate('B',change_reason='source repaired',basis_ref='S2#p1')],[attempt(candidate())]), ['B'])
    def test_retry_limit_even_if_query_renamed(self):
        self.assertEqual(selected([candidate('C',change_reason='new wording',basis_ref='S3')],[attempt(candidate()),attempt(candidate('B',query='another query'))]), [])
    def test_hard_block_not_retried_on_same_strategy(self):
        self.assertEqual(selected([candidate('B',change_reason='try again')],[attempt(candidate(),'BLOCKED',False)]), [])
    def test_changed_route_requires_specific_reason(self):
        old=attempt(candidate(),'BLOCKED',False)
        self.assertEqual(selected([candidate('B',strategy='university-paper')],[old]),[])
        self.assertEqual(selected([candidate('B',strategy='university-paper',change_reason='official mirror has paper',basis_ref='S2')],[old]),['B'])
    def test_exploration_cannot_starve_required(self):
        rows=[candidate('E',essential=False,lane='EXPLORE',question='adjacent',query='adjacent concept',cost=1),candidate('G',cost=2)]
        self.assertEqual(selected(rows,budget=2),['G'])
    def test_promising_adjacent_discovery_with_budget(self):
        rows=[candidate('E',essential=False,lane='EXPLORE',question='adjacent',query='adjacent concept',cost=1),candidate('G',cost=2)]
        self.assertEqual(selected(rows,budget=3),['G','E'])
    def test_only_one_exploration_branch_per_round(self):
        rows=[candidate(str(i),essential=False,lane='EXPLORE',question=str(i),query='concept '+str(i)) for i in range(3)]
        self.assertEqual(selected(rows),['0'])
    def test_alias_or_low_impact_branch_not_novelty(self):
        self.assertEqual(selected([candidate(essential=False,lane='EXPLORE',novelty=0)]),[])
        self.assertEqual(selected([candidate(essential=False,lane='EXPLORE',impact=0)]),[])
    def test_no_forced_exploration_in_quick(self):
        self.assertEqual(selected([candidate(essential=False,lane='EXPLORE')],explore=False),[])
    def test_invalid_required_metadata_preserves_optional_capacity(self):
        rows=[candidate('G',basis_ref=''),candidate('E',essential=False,lane='EXPLORE',question='adjacent',query='adjacent concept')]
        self.assertEqual(selected(rows),[])
    def test_bad_cost_or_duplicate_id_fails_closed(self):
        self.assertEqual(selected([candidate(cost=True)]),[])
        self.assertEqual(selected([candidate(),candidate(question='other')]),[])
    def test_deferred_required_gap_prevents_optional_spend(self):
        rows=[candidate('G',cost=5),candidate('E',essential=False,lane='EXPLORE',question='adjacent',query='adjacent concept')]
        self.assertEqual(selected(rows,budget=2),[])
    def test_malformed_history_blocks_selection(self):
        self.assertEqual(selected([candidate()],[{'id':'bad'}]),[])
    def test_invalid_source_kind_rejected(self):
        self.assertEqual(selected([candidate(basis='VERIFIED_BY_AI')]),[])
    def test_budget_not_exceeded(self):
        r=select_round([candidate(cost=3),candidate('B',question='other',query='other',cost=2)],[],4,True)
        self.assertLessEqual(r['cost'],4);self.assertEqual(r['selected'],['B'])
        self.assertIn('A',r['deferred'])


class ConvergenceTests(unittest.TestCase):
    def test_verified_goal_without_required_discovery(self):
        self.assertEqual(convergence([],[],False,True,True,5),'COMPLETE')
    def test_exploration_objective_not_silently_discarded(self):
        self.assertEqual(convergence([],[],True,True,True,5),'CONTINUE')
    def test_required_claim_prevents_complete(self):
        self.assertEqual(convergence(['C1'],[],False,True,True,5),'CONTINUE')
    def test_inaccessible_does_not_count_as_saturation(self):
        rows=[{'adequate':False,'inspected':0,'material_delta':0}]*2
        self.assertEqual(convergence(['C1'],rows,False,False,True,5),'FRONTIER_EXHAUSTED_PARTIAL')
    def test_saturation_not_completion(self):
        rows=[{'adequate':True,'inspected':2,'material_delta':0}]*2
        self.assertEqual(convergence(['C1'],rows,False,False,True,5),'SATURATION_PARTIAL')
    def test_material_new_frontier_overrides_plateau(self):
        rows=[{'adequate':True,'inspected':2,'material_delta':0}]*2
        self.assertEqual(convergence(['C1'],rows,False,True,True,5),'CONTINUE')
    def test_no_web_and_exhausted_budget_are_distinct(self):
        self.assertEqual(convergence(['C1'],[],False,True,False,5),'RETRIEVAL_BLOCKED')
        self.assertEqual(convergence(['C1'],[],False,True,True,0),'BUDGET_LIMIT')
    def test_invalid_round_is_not_saturation(self):
        rows=[{'adequate':True,'inspected':0,'material_delta':0}]*2
        self.assertEqual(convergence(['C1'],rows,False,False,True,5),'FRONTIER_EXHAUSTED_PARTIAL')
    def test_recent_novel_evidence_breaks_plateau(self):
        rows=[{'adequate':True,'inspected':2,'material_delta':0},{'adequate':True,'inspected':2,'material_delta':1}]
        self.assertEqual(convergence(['C1'],rows,False,False,True,5),'FRONTIER_EXHAUSTED_PARTIAL')


if __name__ == '__main__':
    unittest.main()
