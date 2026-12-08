#!/usr/bin/env python3
"""Deterministic evidence-classification preflight: never adjudicates answers.

Usage:
  python terminology_authority_gate.py selftest
  python terminology_authority_gate.py check case.json

Inputs must be auditor-reported booleans or strings, NOT facts verified by code.
"""
import argparse
import json
from pathlib import Path


def classify(case):
    required = ('question_id', 'canonical_key', 'exam_question_officially_published',
                'official_answer_key_directly_verified', 'grade_scope_match',
                'concept_scope_match', 'historical_key_observed',
                'alternative_interpretation_key', 'terminology_change_proven',
                'technical_ambiguity', 'edition_scope_verified')
    missing = [key for key in required if key not in case]
    if missing:
        raise ValueError('Missing keys: ' + ', '.join(missing))
    key = case['canonical_key']
    if key not in {'A', 'B', 'C'}:
        raise ValueError('canonical_key not ABC')
    alt = case['alternative_interpretation_key']
    if alt is not None and alt not in {'A', 'B', 'C'}:
        raise ValueError('alternative_interpretation_key not ABC/null')
    if case['historical_key_observed'] is not None and case['historical_key_observed'] not in {'A','B','C'}:
        raise ValueError('historical_key_observed not ABC/null')
    if case['grade_scope_match'] not in {'yes', 'no', 'unknown'}:
        raise ValueError('grade_scope_match invalid')
    if case['concept_scope_match'] not in {'same', 'adjacent', 'unknown'}:
        raise ValueError('concept_scope_match invalid')
    flags = []
    if case['grade_scope_match'] == 'no' or case['concept_scope_match'] == 'adjacent':
        route = 'BLOCKED_SOURCE_SCOPE_MISMATCH'
    elif case['grade_scope_match'] == 'unknown' or case['concept_scope_match'] == 'unknown':
        route = 'BLOCKED_SOURCE_SCOPE_UNVERIFIED'
    elif case['official_answer_key_directly_verified']:
        route = 'OFFICIAL_EXAM_KEY_EVIDENCE_WITH_CONTENT_REVIEW_PENDING'
    elif case['historical_key_observed'] is not None:
        route = 'HISTORICAL_KEY_PROVISIONAL_NOT_OFFICIAL'
    else:
        route = 'NO_VERIFIED_EXAM_KEY'

    if case['exam_question_officially_published'] and not case['official_answer_key_directly_verified']:
        flags.append('OFFICIAL_QUESTION_DOES_NOT_PROVE_OFFICIAL_ANSWER')
    if case['historical_key_observed'] is not None and not case['official_answer_key_directly_verified']:
        flags.append('HISTORICAL_ANSWER_IS_NOT_OFFICIAL_SIGNOFF')
    if alt is not None and alt != key:
        flags.append('ALTERNATIVE_INTERPRETATION_PRESERVE')
    if not case['terminology_change_proven']:
        flags.append('NO_CHRONOLOGY_CLAIM_WITHOUT_DIACHRONIC_EVIDENCE')
    if case['technical_ambiguity']:
        flags.append('TECHNICAL_AMBIGUITY_UNRESOLVED')
    if not case['edition_scope_verified']:
        flags.append('APPLICABLE_EDITION_NOT_VERIFIED')
    if case['historical_key_observed'] is not None and case['historical_key_observed'] != key:
        flags.append('HISTORICAL_KEY_CONFLICT_WITH_CANONICAL')

    return {'question_id':case['question_id'], 'canonical_key_preserved':key,
            'route':route, 'flags':flags, 'approved_for_learning':False,
            'technical_truth_certified':False,
            'independent_review_executed':False,
            'note':'Evidence routing only. No key modifications or semantic verification.'}


def selftest():
    base=dict(question_id='G1-ELE-057',canonical_key='A',
        exam_question_officially_published=True,official_answer_key_directly_verified=False,
        grade_scope_match='yes',concept_scope_match='same',historical_key_observed='A',
        alternative_interpretation_key='B',terminology_change_proven=False,
        technical_ambiguity=True,edition_scope_verified=False)
    def run(label,overrides,expected_route,expected_flags=(),absent_flags=()):
        got=classify(dict(base,**overrides));ok=got['route']==expected_route and all(x in got['flags'] for x in expected_flags) and all(x not in got['flags'] for x in absent_flags) and got['canonical_key_preserved']==dict(base,**overrides)['canonical_key'] and got['approved_for_learning'] is False
        print(('PASS' if ok else 'FAIL'),label,got['route']);return ok
    A='HISTORICAL_KEY_PROVISIONAL_NOT_OFFICIAL';B='BLOCKED_SOURCE_SCOPE_MISMATCH';C='BLOCKED_SOURCE_SCOPE_UNVERIFIED'
    checks=[
        run('ELE057_A_historical_B_user_not_official',{},A,('ALTERNATIVE_INTERPRETATION_PRESERVE','OFFICIAL_QUESTION_DOES_NOT_PROVE_OFFICIAL_ANSWER','NO_CHRONOLOGY_CLAIM_WITHOUT_DIACHRONIC_EVIDENCE')),
        run('official_question_not_same_as_answer',{'historical_key_observed':None},'NO_VERIFIED_EXAM_KEY',('OFFICIAL_QUESTION_DOES_NOT_PROVE_OFFICIAL_ANSWER',)),
        run('older_wrong_grade',{'grade_scope_match':'no'},B),
        run('adjacent_phasor_not_harmonic_definition',{'concept_scope_match':'adjacent'},B),
        run('scope_unknown',{'concept_scope_match':'unknown'},C),
        run('grade_unknown',{'grade_scope_match':'unknown'},C),
        run('verified_key_still_not_learning_approved',{'official_answer_key_directly_verified':True},'OFFICIAL_EXAM_KEY_EVIDENCE_WITH_CONTENT_REVIEW_PENDING',absent_flags=('OFFICIAL_QUESTION_DOES_NOT_PROVE_OFFICIAL_ANSWER',)),
        run('newer_wording_not_proof_of_change',{'alternative_interpretation_key':'B'},A,('NO_CHRONOLOGY_CLAIM_WITHOUT_DIACHRONIC_EVIDENCE',)),
        run('change_with_diachronic_evidence',{'terminology_change_proven':True},A,absent_flags=('NO_CHRONOLOGY_CLAIM_WITHOUT_DIACHRONIC_EVIDENCE',)),
        run('unambiguous_but_not_approved',{'technical_ambiguity':False},A,absent_flags=('TECHNICAL_AMBIGUITY_UNRESOLVED',)),
        run('key_conflict_needs_review',{'historical_key_observed':'C'},A,('HISTORICAL_KEY_CONFLICT_WITH_CANONICAL',)),
        run('edition_verified_does_not_certify_answer',{'edition_scope_verified':True},A,absent_flags=('APPLICABLE_EDITION_NOT_VERIFIED',)),
        run('no_alternative_key',{'alternative_interpretation_key':None},A,absent_flags=('ALTERNATIVE_INTERPRETATION_PRESERVE',)),
        run('synchrony_as_separate_scope',{'question_id':'synthetic_phasors','canonical_key':'B','historical_key_observed':None,'alternative_interpretation_key':None,'concept_scope_match':'same'},'NO_VERIFIED_EXAM_KEY'),
    ]
    print(f'TERMINOLOGY_AUTHORITY_GATE {sum(checks)}/{len(checks)} synthetic preflights PASS; NOT answer truth / independent QA')
    return all(checks)


def main():
    parser=argparse.ArgumentParser();sub=parser.add_subparsers(dest='cmd',required=True)
    sub.add_parser('selftest');c=sub.add_parser('check');c.add_argument('file')
    args=parser.parse_args()
    if args.cmd=='selftest':return 0 if selftest() else 1
    print(json.dumps(classify(json.loads(Path(args.file).read_text(encoding='utf-8'))),indent=2,ensure_ascii=False));return 0

if __name__=='__main__':
    raise SystemExit(main())
