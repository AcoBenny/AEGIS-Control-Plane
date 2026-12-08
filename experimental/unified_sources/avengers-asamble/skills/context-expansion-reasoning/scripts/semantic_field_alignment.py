#!/usr/bin/env python3
"""Detect shifted research cards before QA. NON semantic, no answer approvals.

Usage:
  python semantic_field_alignment.py selftest
  python semantic_field_alignment.py scan --archive cards.zip --bank canonical.csv
  python semantic_field_alignment.py recover --archive cards.zip --out repaired.zip --bank canonical.csv

Never overwrites input archives. A repair creates a separate superseding artifact.
"""
import argparse,csv,hashlib,io,json,re,sys,zipfile
from copy import deepcopy
from pathlib import Path


def prefix(s):
    if not isinstance(s,str):return None
    m=re.match(r'^\s*([ABC])(?=\s|[:=«(])',s,re.I)
    return m.group(1).upper() if m else None


def has_shift(c):
    s=c.get('exact_source') or {}
    return prefix(s.get('locator'))=='A' and prefix(c.get('A_research'))=='B' and prefix(c.get('B_research'))=='C'


def errors(c):
    issues=[];source=c.get('exact_source') or {}
    if has_shift(c):issues.append('FIVE_FIELD_OPTION_TO_SOURCE_SHIFT')
    locator=source.get('locator')
    if not isinstance(locator,str) or not locator.strip():issues.append('SOURCE_LOCATOR_EMPTY')
    elif prefix(locator) in {'A','B','C'}:issues.append('SOURCE_LOCATOR_IS_OPTION_REASON')
    for key in 'ABC':
        reason=c.get(f'{key}_research')
        if not isinstance(reason,str) or not reason.strip():issues.append(f'OPTION_{key}_MISSING_REASON')
        elif prefix(reason) not in (None,key):issues.append(f'OPTION_{key}_REASON_LABEL_MISMATCH')
    context=c.get('context_romanian')
    if not isinstance(context,str) or len(context.strip())<110:issues.append('CONTEXT_PARAGRAPH_MISSING_OR_TOO_SHORT')
    if c.get('changes_to_original') is not False:issues.append('ORIGINAL_QABC_EDIT_FLAG_UNSAFE')
    if c.get('approved_for_learning') is not False:issues.append('UNSUPPORTED_LEARNER_APPROVAL_FLAG')
    return sorted(set(issues))


def repair(c):
    t=deepcopy(c)
    if not has_shift(c):return t
    t['exact_source']['locator']=c['context_romanian']
    t['A_research']=c['exact_source']['locator']
    t['B_research']=c['A_research']
    t['C_research']=c['B_research']
    t['context_romanian']=c['C_research']
    t['field_alignment_repair']={'source_bug':'FIVE_FIELD_SHIFT','original_question_ABC_key_unchanged':True,'no_answer_approval':True}
    return t


def get_cards(d):
    if isinstance(d,list):return d
    if isinstance(d,dict):
        if isinstance(d.get('cards'),list):return d['cards']
        if isinstance(d.get('cases'),list):return d['cases']
    raise ValueError('No cards[] list')


def canonical_check(c,canonical):
    original=c.get('original',{});id=c.get('unit_ref');ref=canonical.get(id)
    if ref is None:return ['MISSING_CANONICAL_ID']
    mapkeys={'ID':'ID','question':'Intrebare','A':'A','B':'B','C':'C','key_UNCHANGED':'Raspuns'}
    return ['CANONICAL_MISMATCH_'+name for name,key in mapkeys.items() if original.get(name)!=ref.get(key)]


def load_archive(p):
    with zipfile.ZipFile(p) as z:
        docs={name:json.loads(z.read(name)) for name in z.namelist() if name.endswith('.json') and name.split('/')[-1].startswith('L047-')}
    if not docs:raise ValueError('Expected L047-...json records in archive')
    return docs


def scan(docs,bank=None):
    rec=[];counts={}
    for name,doc in docs.items():
        cards=get_cards(doc)
        for c in cards:
            findings=errors(c)
            if bank is not None:findings.extend(canonical_check(c,bank))
            rec.append({'ID':c.get('unit_ref'),'batch':name,'field_shift':has_shift(c),'errors':sorted(set(findings))})
            for fault in findings:counts[fault]=counts.get(fault,0)+1
    return {'status':'BLOCKED_ALIGNMENT' if counts else 'ALIGNMENT_PREFLIGHT_PASS_NOT_SOURCE_QA',
            'total_cards':len(rec),'field_shifted_cards':sum(c['field_shift'] for c in rec),
            'problem_cards':sum(bool(c['errors']) for c in rec),'issue_counts':counts,'details':rec,
            'independent_QA':'NOT_RUN','technical_correctness':'NOT_VERIFIED'}


def test():
    clean={'unit_ref':'TEST-001','original':{'ID':'TEST-001','question':'Test?','A':'a','B':'b','C':'c','key_UNCHANGED':'C'},
           'exact_source':{'locator':'Doc §12.2'},'A_research':'A invalid','B_research':'B invalid','C_research':'C valid',
           'context_romanian':'Conform normei, condițiile de aplicare au un rol important. Contextul a fost examinat în ambele direcții. Ipoteza rămâne nedemonstrată fără alte surse.',
           'changes_to_original':False,'approved_for_learning':False}
    old=deepcopy(clean)
    old['exact_source']['locator']='A invalid'
    old['A_research']='B invalid'
    old['B_research']='C valid'
    old['C_research']=clean['context_romanian']
    old['context_romanian']='Doc §12.2'
    bank={'TEST-001':{'ID':'TEST-001','Intrebare':'Test?','A':'a','B':'b','C':'c','Raspuns':'C'}}
    checks={
     'shift_found':has_shift(old),
     'shift_blocked':bool(errors(old)),
     'restores_locator':repair(old)['exact_source']['locator']==clean['exact_source']['locator'],
     'restores_all_explanations':all(repair(old)[k]==clean[k] for k in ['A_research','B_research','C_research','context_romanian']),
     'original_key_preserved':repair(old)['original']==clean['original'],
     'repair_idempotent':repair(repair(old))==repair(old),
     'clean_passes':not errors(clean),
     'valid_A_article_not_full_shift':not has_shift({**clean,'exact_source':{'locator':'Art. 1(a)'}}),
     'wrong_B_label_caught':'OPTION_B_REASON_LABEL_MISMATCH' in errors({**clean,'B_research':'A is true'}),
     'missing_source_caught':'SOURCE_LOCATOR_EMPTY' in errors({**clean,'exact_source':{'locator':''}}),
     'missing_context_caught':'CONTEXT_PARAGRAPH_MISSING_OR_TOO_SHORT' in errors({**clean,'context_romanian':'Doc §2'}),
     'key_mismatch_caught':bool(canonical_check({**clean,'original':{**clean['original'],'key_UNCHANGED':'B'}},bank)),
     'false_approval_blocked':'UNSUPPORTED_LEARNER_APPROVAL_FLAG' in errors({**clean,'approved_for_learning':True}),
     'no_evidence_reviewer_claimed':scan({'f.json':{'cards':[clean]}},bank)['independent_QA']=='NOT_RUN',
    }
    return {'status':'PASS_SYNTHETIC_ONLY' if all(checks.values()) else 'FAIL','checks':checks,'passed':sum(checks.values()),'total':len(checks),'certification':'NOT_CERTIFIED'}


def main():
    p=argparse.ArgumentParser();p.add_argument('action',choices=('scan','recover','selftest'))
    p.add_argument('--archive');p.add_argument('--bank');p.add_argument('--out');p.add_argument('--report');a=p.parse_args()
    if a.action=='selftest':
        result=test();print(json.dumps(result,ensure_ascii=False));return int(result['status']=='FAIL')
    if not a.archive:p.error('--archive is required')
    docs=load_archive(a.archive);bank=None
    if a.bank:
        with open(a.bank,encoding='utf-8-sig',newline='') as f:bank={r['ID']:r for r in csv.DictReader(f)}
    before=scan(docs,bank)
    if a.action=='scan':
        if a.report:Path(a.report).write_text(json.dumps(before,ensure_ascii=False,indent=2))
        print(json.dumps({k:v for k,v in before.items() if k!='details'},ensure_ascii=False));return int(before['status']=='BLOCKED_ALIGNMENT')
    if not a.out:p.error('--out required for recover')
    output=Path(a.out)
    if output.resolve()==Path(a.archive).resolve():p.error('input archive must not be overwritten')
    fixed=deepcopy(docs)
    for doc in fixed.values():doc['cards']=[repair(c) for c in get_cards(doc)]
    after=scan(fixed,bank)
    if after['status']=='BLOCKED_ALIGNMENT':
        print(json.dumps({'status':'REFUSE_OUTPUT_REMAINS_BLOCKED','after_issues':after['issue_counts']},ensure_ascii=False));return 2
    with zipfile.ZipFile(output,'w',zipfile.ZIP_DEFLATED) as z:
        for name,doc in fixed.items():
            doc['semantic_field_alignment_report']={'original_archive_sha256':hashlib.sha256(Path(a.archive).read_bytes()).hexdigest(),
              'actual_shifted_cards_fixed':before['field_shifted_cards'],'no_answer_approval':True}
            z.writestr(name.replace('.json','_REPAIRED.json'),json.dumps(doc,ensure_ascii=False,indent=2))
    report={'status':'CORRECTED_DOCUMENTATION_ONLY','before':{k:v for k,v in before.items() if k!='details'},'after':{k:v for k,v in after.items() if k!='details'},'output_sha256':hashlib.sha256(output.read_bytes()).hexdigest()}
    if a.report:Path(a.report).write_text(json.dumps(report,ensure_ascii=False,indent=2))
    print(json.dumps(report,ensure_ascii=False));return 0

if __name__=='__main__':sys.exit(main())
