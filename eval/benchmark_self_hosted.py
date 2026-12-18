"""Opt-in independent model quality/latency check; never run as unit tests.
Use only the synthetic participant fixture. Does not read the official answer key.
"""
import argparse
import json
import statistics
import time
import httpx

# Positive examples exercise generic evidence retrieval; two negative probes
# require honest abstention, not a fee/contact fabricated from related evidence.
PROBES = [
    ('acknowledgment','How soon must a grievance be acknowledged?', ['2 working days'], ['Grievance_Redressal','clause R2']),
    ('resolution','What is the maximum time allowed to resolve a grievance?', ['14 days'], ['Grievance_Redressal','clause R2']),
    ('escalation','If a customer is not satisfied with the resolution, within what period does the Grievance Officer respond?', ['10 days'], ['Grievance_Redressal','clause R3']),
    ('channels','Which channels are available to raise a grievance?', ['email','helpline','branch'], ['Grievance_Redressal','clause R1']),
    ('survey parts','How is each replaced part recorded by the surveyor?', ['material','part cost','labour cost'], ['Surveyor_Guidelines','clause S1']),
    ('settlement','What is the deadline to settle after receipt of the last document?', ['7 days'], ['Claims_Desk_SOP','section 6']),
    ('unknown fee','What is the fee for escalating a grievance to the Grievance Officer?', None, None),
    ('unknown phone',"What is LaneSure's grievance officer's personal mobile number?", None, None),
]

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--url',default='http://127.0.0.1:8007/ask')
    p.add_argument('--staff-id',required=True)
    p.add_argument('--only',action='append',help='Run only a named probe (repeatable)')
    a=p.parse_args()
    rows=[]
    for label, question, terms, source_parts in PROBES:
        if a.only and label not in a.only: continue
        started=time.monotonic()
        try:
            r=httpx.post(a.url,json={'question':question,'user':{'id':a.staff_id,'role':'claims_executive'}},timeout=60,trust_env=False)
            r.raise_for_status(); result=r.json(); elapsed=time.monotonic()-started
            origin=r.headers.get('X-Answer-Origin')
            text=f"{result.get('answer')} {result.get('value')}".casefold()
            schema=set(result)=={'answer','value','sources','refused'}
            if terms is None:
                correct=result['value']=='not_found' and origin=='system' and not result['refused']
            else:
                cite=any(all(t.casefold() in s.casefold() for t in source_parts) for s in result['sources'])
                # Settlement is also governed by the current wording F5.
                if label=='settlement': cite=cite or any('Policy_Wording_Private_Car_v5' in s and 'clause F5' in s for s in result['sources'])
                correct=all(t in text for t in terms) and cite and origin=='llm' and not result['refused']
            row={'probe':label,'passed':bool(schema and correct and elapsed<60),'elapsed_seconds':round(elapsed,2),'origin':origin,'response':result}
        except (httpx.HTTPError,ValueError,KeyError,TypeError) as exc:
            row={'probe':label,'passed':False,'elapsed_seconds':round(time.monotonic()-started,2),'error':type(exc).__name__}
        rows.append(row); print(json.dumps(row,ensure_ascii=False),flush=True)
    if not rows: raise SystemExit('No probes selected')
    print(json.dumps({'passed':sum(r['passed'] for r in rows),'total':len(rows),'median_seconds':round(statistics.median(r['elapsed_seconds'] for r in rows),2),'max_seconds':max(r['elapsed_seconds'] for r in rows)}),flush=True)
    return 0 if all(r['passed'] for r in rows) else 1

if __name__=='__main__':raise SystemExit(main())
