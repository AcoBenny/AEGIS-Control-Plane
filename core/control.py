"""One advisory read path over the existing compiler, ACE and AKG/APM.
Never alter the compiled phase prompt or automatically apply graph/memory hints.
"""
import argparse
import json
from pathlib import Path
from ppe import require
from strategy import prompt
from ace import Convergence
from akg import build


def prepare(convergence,contract,phase,scope,*,current_dependencies=(),method_ids=(),query=None,recall_options=None):
    require(isinstance(convergence,Convergence),'explicit journal required')
    require(isinstance(scope,dict) and scope.get('phase')==phase,'recall scope must match prompt phase')
    base=prompt(contract,phase)
    status=convergence.status(contract)
    if not method_ids and query is None:method_ids=[c['id'] for c in contract.get('arsenal',[])]
    graph,meta=build(convergence.memory,scope,current_dependencies=current_dependencies,method_ids=method_ids,query=query,contract=contract,convergence=convergence)
    options=dict(recall_options or {})
    options.setdefault('query',query or '')
    if not options.get('query') and not options.get('seeds'):
        options['seeds']=['objective:'+contract['owner_lock']]
    result=graph.recall(**options)
    return {'compiled_prompt':base,'research_control':status,'graph_index':meta,'recall':result,'guidance':'Apply ACE decision to research only. Review graph hints and actual prerequisites; never expand authority or bypass ACCEPT. No automatic candidate activation.','assurance':'GUIDED_ONLY'}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',type=Path);p.add_argument('--db',type=Path,required=True);a=p.parse_args()
    with Convergence(a.db) as c:out=prepare(c,**json.loads(a.input.read_text(encoding='utf-8')))
    print(json.dumps(out,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
