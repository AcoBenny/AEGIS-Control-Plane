"""Synthetic offline demo. Never writes to a real project or calls an AI service."""
import argparse
import json
from pathlib import Path
from ppe import digest,propose,trial_prompt,research_depth,freeze_plan,evaluate
from apm import Memory,record,backend

SCOPE={'project':'acp-demo','task_class':'bugfix','version':'fixture-v1','phase':'execute'}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=['seed','recover','transfer']);p.add_argument('--dir',required=True,type=Path);a=p.parse_args();a.dir.mkdir(parents=True,exist_ok=True)
    db=a.dir/'demo-memory.sqlite';bundle=a.dir/'demo-memory.json'
    if a.mode=='seed':
        base={'contract_id':digest('synthetic-contract'),'owner_lock':digest('synthetic-owner'),'revision':'fixture-v1','phase':'execute','status':'READY_GUIDED','assurance':'GUIDED_ONLY','rules':[{'id':'R-1','mandatory':True,'instruction':'Preserve dataset','evidence':'dataset hash'}],'allowed':['read','test'],'protected':['dataset'],'budget':0}
        obs={'contract_id':base['contract_id'],'revision':base['revision'],'phase':'execute','obligation_id':'R-1','receipt':'synthetic/demo/observation','delta':'test repeated after unchanged evidence','cause':'prompt_ambiguity','material_change':True}
        candidate=propose(base,obs,'Reuse verified test receipts when their dependencies have not changed.')
        trial=trial_prompt(base,candidate)
        plan=freeze_plan(base,candidate,{**base,'phase':'accept','acceptance_checklist':base['rules']},{'model':'SYNTHETIC_NOT_RUN','budget':0},['case1','case2','case3'],['tune1'])
        outcome=evaluate(plan,[])
        lesson=record('evolution',SCOPE,json.dumps({'candidate_id':candidate['candidate_id'],'guidance':candidate['guidance'],'evaluation':outcome},ensure_ascii=False),['synthetic/demo/observation'],privacy='redacted')
        with Memory(db) as mem:
            added=mem.put(lesson);b=mem.export(SCOPE,reviewed_export=True)
        bundle.write_text(json.dumps(b,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        out={'mode':'seed','backend':backend(local_persistent=True),'depth':research_depth(gap=True,changed=True),'candidate_id':candidate['candidate_id'],'base_unchanged':{k:v for k,v in trial.items() if k!='ppe_trial'}==base,'evaluation':outcome,'added':added,'record_id':lesson['id'],'bundle_id':b['bundle_id']}
    elif a.mode=='recover':
        if not db.is_file():raise SystemExit('Run seed first')
        with Memory(db) as mem:out={'mode':'recover','records':mem.find(SCOPE),'reviewed_only':mem.find(SCOPE,reviewed_only=True)}
    else:
        if not bundle.is_file():raise SystemExit('Run seed first')
        b=json.loads(bundle.read_text(encoding='utf-8'))
        with Memory(a.dir/'imported-memory.sqlite') as mem:out={'mode':'transfer','import':mem.import_bundle(b,SCOPE),'records':mem.find(SCOPE),'reviewed_only':mem.find(SCOPE,reviewed_only=True)}
    print(json.dumps(out,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
