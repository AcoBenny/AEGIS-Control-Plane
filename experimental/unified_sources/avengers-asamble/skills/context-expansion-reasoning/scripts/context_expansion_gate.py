#!/usr/bin/env python3
"""Structural context-expansion preflight only; NOT a semantic truth/agent QA check."""
import json,sys,argparse
from pathlib import Path

ALLOWED_DIRECTIONS={'BEFORE','AFTER','DEFINITION','EXCEPTION','DEPENDENCY','CAUSE','EFFECT','COUNTEREXAMPLE','CROSS_REFERENCE','COMPETING_SOURCE','CHRONOLOGY','LANGUAGE_CONTEXT'}
ALLOWED_EFFECTS={'SUPPORTS','QUALIFIES','CONTRADICTS','NO_CHANGE'}
ALLOWED_TRUST={'SOURCE_VERIFIED','SOURCE_PARTIAL','UNVERIFIED','USER_INTERPRETATION','HYPOTHESIS'}
VALID_STATUSES={'SUPPORTED_WITHIN_SCOPE','CONDITIONAL','BLOCKED','UNVERIFIED'}
VALID_STOP={'SUFFICIENT_EVIDENCE','DIMINISHING_RETURNS','RESOURCE_LIMIT','UNRESOLVED_CONFLICT'}

def check(c):
    errors=[]
    a=c.get('anchor') or {}
    for k in ('claim','object','scope','source_locator','version'):
        if not isinstance(a.get(k),str) or not a[k].strip():errors.append('ANCHOR_MISSING_'+k.upper())
    steps=c.get('context_steps')
    if not isinstance(steps,list) or not steps:
        errors.append('NO_CONTEXT_STEPS');steps=[]
    if len(steps)>6:errors.append('UNBOUNDED_CONTEXT_EXPANSION')
    verified_relevant=0
    for i,s in enumerate(steps):
        if not isinstance(s,dict):errors.append('INVALID_STEP');continue
        if s.get('direction') not in ALLOWED_DIRECTIONS:errors.append(f'STEP_{i}_BAD_DIRECTION')
        if s.get('effect') not in ALLOWED_EFFECTS:errors.append(f'STEP_{i}_BAD_EFFECT')
        if s.get('trust') not in ALLOWED_TRUST:errors.append(f'STEP_{i}_BAD_TRUST')
        for k in ('locator','detail','relevance'):
            if not isinstance(s.get(k),str) or not s[k].strip():errors.append(f'STEP_{i}_MISSING_{k.upper()}')
        if s.get('scope_match') is not True and s.get('effect') in {'SUPPORTS','QUALIFIES'}:errors.append(f'STEP_{i}_SCOPE_MISMATCH_USED_AS_PROOF')
        if s.get('scope_match') is True and s.get('trust')=='SOURCE_VERIFIED' and s.get('effect') in {'SUPPORTS','QUALIFIES'} and all(isinstance(s.get(k),str) and s[k].strip() for k in ('locator','detail','relevance')):
            verified_relevant+=1
    cc=c.get('conclusion') or {}
    if cc.get('status') not in VALID_STATUSES:errors.append('INVALID_STATUS')
    for k in ('text','scope'):
        if not isinstance(cc.get(k),str) or not cc[k].strip():errors.append('CONCLUSION_MISSING_'+k.upper())
    if cc.get('stop_reason') not in VALID_STOP:errors.append('NO_NAMED_STOP_REASON')
    if not isinstance(cc.get('unresolved_conflicts'),list):errors.append('CONFLICTS_NOT_LIST')
    if cc.get('status')=='SUPPORTED_WITHIN_SCOPE' and cc.get('unresolved_conflicts'):errors.append('OVERCLAIM_UNRESOLVED_CONFLICT')
    if cc.get('status') in {'SUPPORTED_WITHIN_SCOPE','CONDITIONAL'} and verified_relevant==0:errors.append('CONCLUSION_WITHOUT_RELEVANT_VERIFIED_SOURCE')
    if cc.get('status')=='SUPPORTED_WITHIN_SCOPE' and cc.get('stop_reason')=='UNRESOLVED_CONFLICT':errors.append('PREMATURE_APPROVAL')
    if c.get('independent_QA')=='COMPLETE' and not (isinstance(c.get('independent_QA_evidence'),str) and c['independent_QA_evidence'].strip()):errors.append('INDEPENDENT_QA_UNSUPPORTED')
    if c.get('user_input_role')=='PRIMARY_SOURCE_VERIFIED':errors.append('USER_OPINION_MISREPRESENTED_AS_SOURCE_AUTHENTICATION')
    if c.get('source_scope_mismatch') and cc.get('status') in {'SUPPORTED_WITHIN_SCOPE','CONDITIONAL'}:errors.append('SOURCE_SCOPE_MISMATCH_UNRESOLVED')
    if c.get('question_type')=='MULTIPLE_CHOICE':
        alts=c.get('alternatives')
        if not isinstance(alts,list) or set(a.get('choice') for a in alts if isinstance(a,dict))!={'A','B','C'} or len(alts)!=3:errors.append('MISSING_ABC_ANALYSIS')
        else:
            for q in alts:
                if not isinstance(q.get('reason'),str) or not q['reason'].strip():errors.append('ABC_MISSING_REASON')
        if cc.get('status') in {'SUPPORTED_WITHIN_SCOPE','CONDITIONAL'}:
            selected=c.get('candidate')
            selected_alts=[x for x in alts if isinstance(x,dict) and x.get('choice')==selected] if isinstance(alts,list) else []
            if len(selected_alts)!=1 or selected_alts[0].get('assessment') not in {'SUPPORTED','CONDITIONAL'} or not selected_alts[0].get('affirmative_source_locator'):
                errors.append('ELIMINATION_ONLY_WITHOUT_POSITIVE_PROOF')
    return sorted(set(errors))

def main():
    ap=argparse.ArgumentParser();ap.add_argument('action',choices=['selftest','check']);ap.add_argument('--cases',default=str(Path(__file__).resolve().parents[1]/'fixtures'/'cases.json'));ap.add_argument('--card');ns=ap.parse_args()
    if ns.action=='check':
        if not ns.card:ap.error('--card required for check')
        failures=check(json.loads(Path(ns.card).read_text(encoding='utf-8')))
        print(json.dumps({'status':'BLOCKED_STRUCTURAL_PREFLIGHT' if failures else 'CONTEXT_PREFLIGHT_PASS_NOT_ANSWER_APPROVAL','errors':failures},ensure_ascii=False));return int(bool(failures))
    data=json.loads(Path(ns.cases).read_text(encoding='utf-8'))
    fails=[]
    for item in data['cases']:
        errors=check(item['card']);accepted=not errors
        if accepted!=item['expect_preflight_pass']:
            fails.append({'id':item['id'],'unexpected_pass':accepted,'errors':errors})
    pos=sum(bool(x['expect_preflight_pass']) for x in data['cases']);neg=len(data['cases'])-pos
    print(json.dumps({'status':'PASS_SYNTHETIC_ONLY' if not fails else 'FAIL','passed':len(data['cases'])-len(fails),'total':len(data['cases']),'positive':pos,'negative':neg,'failures':fails,'certification':'NOT_CERTIFIED','independent_QA':'NOT_RUN'},ensure_ascii=False))
    return int(bool(fails))
if __name__=='__main__':sys.exit(main())
