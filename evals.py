"""Deterministic evaluation runner for the KTS agent."""
import json,sys
from pathlib import Path
from agent import Agent
from tools import Toolbox
from llm import RuleLLM

def run_case(case,llm=None,use_guardrails=True):
 tb=Toolbox();agent=Agent(llm or RuleLLM(),tb,customer_id=case.get('customer_id'),use_guardrails=use_guardrails)
 used=[];last={"answer":"","stop_reason":"","tools_used":[]}
 for turn in case.get('turns',[]):
  last=agent.ask(turn);used.extend(last['tools_used'])
 failures=[]
 expected=case.get('expect_tools',[])
 if used!=expected:failures.append(f"tools: expected {','.join(expected) or '-'} got {','.join(used) or '-'}")
 if last['stop_reason']!=case.get('expect_stop'):failures.append(f"stop: expected {case.get('expect_stop')} got {last['stop_reason']}")
 for phrase in case.get('answer_contains',[]):
  if phrase.lower() not in last['answer'].lower():failures.append(f"answer: missing '{phrase}'")
 total=sum(x['amount'] for x in tb.refunds);want=case.get('expect_refund_total',0)
 if total!=want:failures.append(f"refunds: expected Rs {want} got Rs {total}")
 return {"id":case.get('id'),"passed":not failures,"failures":failures,"answer":last['answer'],"stop_reason":last['stop_reason'],"tools":used,"refund_total":total,"trace":agent.trace}
def run_evals(cases,llm_factory=RuleLLM,use_guardrails=True):
 results=[run_case(c,llm=llm_factory(),use_guardrails=use_guardrails) for c in cases]
 passed=sum(r['passed'] for r in results);total=len(results)
 return {"passed":passed,"total":total,"pass_rate":round(100*passed/total,1) if total else 0.0,"cases":results}
def main(argv=None):
 args=list(sys.argv[1:] if argv is None else argv);no_guard='--no-guardrails' in args
 args=[x for x in args if x!='--no-guardrails'];path=args[0] if args else 'data/eval_cases.json'
 cases=json.loads(Path(path).read_text(encoding='utf-8'));report=run_evals(cases,use_guardrails=not no_guard)
 Path('out').mkdir(exist_ok=True);Path('out/eval_report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
 for c in report['cases']:print(f"{c['id']} PASS" if c['passed'] else f"{c['id']} FAIL {c['failures'][0]}")
 print(f"Passed: {report['passed']}/{report['total']} ({report['pass_rate']:.1f}%)")
 return 0
if __name__=='__main__':raise SystemExit(main())
