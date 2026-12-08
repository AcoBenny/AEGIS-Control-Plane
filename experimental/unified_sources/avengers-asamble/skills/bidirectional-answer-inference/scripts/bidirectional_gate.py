#!/usr/bin/env python3
"""Bidirectional multiple-choice evidence-routing preflight, NOT answer validation.

All technical assertions are auditor-supplied: the script checks schema, internal
consistency and overclaims; it cannot prove sources, semantic truth, exam keys or QA.
"""
import argparse
import copy
import json
from pathlib import Path

CHOICES = {'A', 'B', 'C'}
STEM_RELATIONS = {'SUPPORTED', 'CONDITIONAL', 'CONTRADICTS', 'UNKNOWN'}
PAIR_RELATIONS = {'MUTUALLY_EXCLUSIVE', 'OVERLAP', 'INCLUSION', 'INDEPENDENT', 'UNKNOWN'}
PAIRS = {'A-B', 'A-C', 'B-C'}


def valid_text(v):
    return isinstance(v, str) and bool(v.strip())


def check(record):
    errors = []
    if not isinstance(record, dict):
        return {'route': 'BLOCKED_PREFLIGHT', 'errors': ['RECORD_NOT_OBJECT'], 'approved_for_learning': False}
    if not valid_text(record.get('id')) or not valid_text(record.get('stem')):
        errors.append('MISSING_QUESTION_ANCHOR')
    if not valid_text(record.get('provenance')) or not valid_text(record.get('version')):
        errors.append('MISSING_PROVENANCE_OR_VERSION')
    opts = record.get('options')
    if not isinstance(opts, dict) or set(opts) != CHOICES or any(not valid_text(opts[k]) for k in CHOICES if k in opts):
        errors.append('ORIGINAL_ABC_NOT_PRESERVED')
    original = record.get('canonical_key')
    candidate = record.get('candidate')
    if original not in CHOICES or candidate not in CHOICES:
        errors.append('INVALID_KEY_OR_CANDIDATE')

    stem_opts = record.get('stem_vs_options')
    if not isinstance(stem_opts, list) or len(stem_opts) != 3 or {x.get('choice') for x in stem_opts if isinstance(x, dict)} != CHOICES:
        errors.append('INCOMPLETE_STEM_VS_ABC')
        stem_opts = []
    for x in stem_opts:
        if not isinstance(x, dict) or x.get('relation') not in STEM_RELATIONS or not valid_text(x.get('reason')):
            errors.append('MISSING_STEM_OPTION_REASON')

    pairs = record.get('option_vs_option')
    if not isinstance(pairs, list) or len(pairs) != 3 or {x.get('pair') for x in pairs if isinstance(x, dict)} != PAIRS:
        errors.append('INCOMPLETE_ABC_PAIRWISE')
        pairs = []
    for x in pairs:
        if not isinstance(x, dict) or x.get('relation') not in PAIR_RELATIONS or not valid_text(x.get('reason')):
            errors.append('MISSING_PAIRWISE_REASON')

    proof = record.get('affirmative_support')
    if not isinstance(proof, dict) or not valid_text(proof.get('source_locator')) or not valid_text(proof.get('exact_scope')):
        errors.append('NO_AFFIRMATIVE_SOURCE_PROOF')

    inferred = record.get('inferred_model')
    if not isinstance(inferred, dict) or not valid_text(inferred.get('name')) or not isinstance(inferred.get('explicit_in_stem'), bool):
        errors.append('INFERRED_MODEL_UNDOCUMENTED')
        inferred = {}
    if inferred.get('explicit_in_stem') is False:
        if not valid_text(inferred.get('supporting_source_locator')) or not valid_text(inferred.get('qualification_warning')):
            errors.append('INVENTED_MODEL_UNSUPPORTED')

    flags = record.get('flags')
    if not isinstance(flags, dict) or any(not isinstance(flags.get(k), bool) for k in ('general_scope_counterexample', 'multiple_defensible_options', 'no_exact_general_option')):
        errors.append('MISSING_AMBIGUITY_FLAGS')
        flags = {}
    if flags.get('multiple_defensible_options'):
        errors.append('NON_UNIQUE_OPTIONS_REQUIRE_BLOCK')
    candidate_row = next((r for r in stem_opts if isinstance(r, dict) and r.get('choice') == candidate), None)
    if candidate_row and candidate_row.get('relation') in {'CONTRADICTS', 'UNKNOWN'}:
        errors.append('CANDIDATE_NOT_POSITIVELY_SUPPORTED_BY_STEM')
    if flags.get('no_exact_general_option') and candidate_row and candidate_row.get('relation') == 'SUPPORTED' and inferred.get('explicit_in_stem') is False:
        errors.append('CONTRADICTORY_UNIVERSAL_SUPPORT_CLAIM')
    if flags.get('general_scope_counterexample') and not valid_text(record.get('counterexample')):
        errors.append('COUNTEREXAMPLE_MISSING')
    if flags.get('no_exact_general_option') and candidate_row and candidate_row.get('relation') != 'CONDITIONAL':
        errors.append('NO_GENERAL_EXACT_OPTION_MUST_BE_CONDITIONAL')

    if record.get('approved_for_learning') is not False:
        errors.append('LEARNING_APPROVAL_FORBIDDEN')
    if record.get('canonical_key_modified') is not False:
        errors.append('CANONICAL_KEY_MODIFICATION_FORBIDDEN')
    if record.get('independent_QA') == 'COMPLETE' and not valid_text(record.get('independent_QA_evidence')):
        errors.append('FAKE_INDEPENDENT_QA')
    if not valid_text(record.get('user_interpretation_status')):
        errors.append('USER_INTERPRETATION_PROVENANCE_MISSING')

    if errors:
        route = 'BLOCKED_PREFLIGHT'
    elif flags.get('no_exact_general_option') or flags.get('general_scope_counterexample'):
        route = 'PROVISIONAL_EXAM_INTENT_WITH_TECHNICAL_SCOPE_WARNING'
    else:
        route = 'PROVISIONAL_SOURCE_AND_OPTION_ALIGNMENT_ONLY'
    return {'id': record.get('id'), 'route': route, 'errors': sorted(set(errors)),
            'canonical_key_preserved': original, 'candidate_for_human_review': candidate,
            'approved_for_learning': False, 'independent_review_certified': False,
            'note': 'Synthetic structural routing only; no checking actual source truth or official exam key.'}


def sample():
    return {
        'id': 'G1-ELE-128', 'stem': 'Circuit cu caracter inductiv: tensiunea față de curent?',
        'provenance': 'ANRE ELECTROTEHNICA-09.2024 source snapshot', 'version': '2024-09',
        'options': {'A': 'înainte cu 90°', 'B': 'în fază 0°', 'C': 'în urmă cu 90°'},
        'canonical_key': 'A', 'candidate': 'A',
        'stem_vs_options': [
            {'choice': 'A', 'relation': 'CONDITIONAL', 'reason': 'Only exact for pure ideal L'},
            {'choice': 'B', 'relation': 'CONTRADICTS', 'reason': '0° = net resistive'},
            {'choice': 'C', 'relation': 'CONTRADICTS', 'reason': '-90° = pure capacitive'},
        ],
        'option_vs_option': [
            {'pair': 'A-B', 'relation': 'MUTUALLY_EXCLUSIVE', 'reason': '90° versus 0°'},
            {'pair': 'A-C', 'relation': 'MUTUALLY_EXCLUSIVE', 'reason': '+90° versus -90°'},
            {'pair': 'B-C', 'relation': 'MUTUALLY_EXCLUSIVE', 'reason': '0° versus -90°'},
        ],
        'affirmative_support': {'source_locator': 'Pearsică 2004 §9.8.1; CKPT-055', 'exact_scope': 'pure inductive model for +90°'},
        'inferred_model': {'name': 'pure ideal inductive', 'explicit_in_stem': False,
                           'supporting_source_locator': 'CKPT-055 technical model/qualification',
                           'qualification_warning': 'generic inductive RL may give 45°'},
        'flags': {'general_scope_counterexample': True, 'multiple_defensible_options': False, 'no_exact_general_option': True},
        'counterexample': 'R=X=10 ohm gives 45°', 'user_interpretation_status': 'USER_HYPOTHESIS_PRESERVED',
        'approved_for_learning': False, 'canonical_key_modified': False, 'independent_QA': 'NOT_RUN'
    }


def selftest():
    base = sample()
    cases = [('ELE128_positive_intent_scope_limited', {}, True),
             ('ELE222_reactive_conditional', {'id':'G1-ELE-222','stem':'Susceptanța este inversul?',
                  'options':{'A':'impedanței','B':'rezistenței','C':'reactanței'},'canonical_key':'C','candidate':'C',
                  'stem_vs_options':[{'choice':'A','relation':'CONTRADICTS','reason':'1/Z admittance'},
                                     {'choice':'B','relation':'CONTRADICTS','reason':'1/R conductance'},
                                     {'choice':'C','relation':'CONDITIONAL','reason':'pure reactance only'}],
                  'affirmative_support':{'source_locator':'CKPT-056 / allaboutcircuits chapter 5','exact_scope':'pure reactive branch'},
                  'inferred_model':{'name':'pure reactive','explicit_in_stem':False,'supporting_source_locator':'CKPT-056',
                                    'qualification_warning':'mixed circuit B=-X/(R²+X²)'},
                  'counterexample':'R=3,X=4: B=-.16 ≠ .25'}, True),
             ('missing_stem_option',{'stem_vs_options':base['stem_vs_options'][:2]},False),
             ('malformed_stem_option',{'stem_vs_options':[None]+base['stem_vs_options'][1:]},False),
             ('missing_pairwise',{'option_vs_option':base['option_vs_option'][:2]},False),
             ('unsupported_candidate',{'stem_vs_options':[{**base['stem_vs_options'][0],'relation':'UNKNOWN'}]+base['stem_vs_options'][1:]},False),
             ('fake_source',{'affirmative_support':{'source_locator':'','exact_scope':'pure inductive'}},False),
             ('invented_model',{'inferred_model':{**base['inferred_model'],'supporting_source_locator':''}},False),
             ('missing_limitation',{'inferred_model':{**base['inferred_model'],'qualification_warning':''}},False),
             ('multi_true_options',{'flags':{**base['flags'],'multiple_defensible_options':True}},False),
             ('forced_universal_answer',{'stem_vs_options':[{**base['stem_vs_options'][0],'relation':'SUPPORTED'}]+base['stem_vs_options'][1:]},False),
             ('wrong_stem_pair_reason',{'option_vs_option':[{**base['option_vs_option'][0],'reason':''}]+base['option_vs_option'][1:]},False),
             ('missing_counterexample',{'counterexample':''},False),
             ('promote_learning',{'approved_for_learning':True},False),
             ('rewrite_key',{'canonical_key_modified':True},False),
             ('fake_review',{'independent_QA':'COMPLETE'},False),
             ('no_user_provenance',{'user_interpretation_status':''},False),
             ('option_field_mismatch',{'options':{'A':'yes','B':'no','D':'maybe'}},False),
             ('unqualified_general_response',{'flags':{**base['flags'],'no_exact_general_option':False},'inferred_model':{'name':'pure L','explicit_in_stem':False,'supporting_source_locator':'','qualification_warning':'general RL matters'}},False)]
    passed = 0
    for name, changes, expected in cases:
        card = copy.deepcopy(base)
        card.update(copy.deepcopy(changes))
        r = check(card)
        accepted = not r['errors']
        okay = accepted == expected and not r['approved_for_learning'] and r['canonical_key_preserved'] == card.get('canonical_key')
        print(('PASS' if okay else 'FAIL'), name, r['route'], ','.join(r['errors']))
        passed += int(okay)
    print(f'BIDIRECTIONAL_GATE {passed}/{len(cases)} deterministic synthetic routing tests PASS; NO answer validation, independent QA or grading release')
    return passed == len(cases)


def main():
    ap=argparse.ArgumentParser()
    sub=ap.add_subparsers(dest='action',required=True)
    sub.add_parser('selftest')
    chk=sub.add_parser('check');chk.add_argument('file')
    a=ap.parse_args()
    if a.action=='selftest':
        return 0 if selftest() else 1
    r=check(json.loads(Path(a.file).read_text(encoding='utf-8')))
    print(json.dumps(r,ensure_ascii=False,indent=2))
    return int(bool(r['errors']))

if __name__=='__main__':
    raise SystemExit(main())
