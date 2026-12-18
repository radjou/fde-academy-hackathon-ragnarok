"""Independent source-grounded retrieval probes; never imported by runtime.

A hit requires the deciding source AND locator substring, not merely a similar
answer. Each query has one gold chunk; R@k is fraction of queries hitting it.
Audio is evaluated separately by authenticated claim-scoped lookup, not public search.
"""
import json, sys, time, statistics
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
from retrieval import Retriever

# Based on direct review of source clauses and rows, not the official answer key.
MANUAL = "16_Motor_Claims_Manual_2026.pdf"
V5 = "15_Policy_Wording_Private_Car_v5.pdf"
SOP = "04_Claims_Desk_SOP.docx"
LABOUR = "26_Labour_Rate_Card_2026.xlsx"
PROBES = [
 ("text PDF", "Does the customer's loan provider have priority when a car is written off?", MANUAL, "section 15.4,", None),
 ("text PDF", "Who keeps the wreckage after constructive total loss?", MANUAL, "section 15.1,", None),
 ("text PDF", "What paperwork from the towing operator must identify pickup and destination?", MANUAL, "section 7.5,", None),
 ("text PDF", "How many claims are sampled monthly in the supervisor quality recheck?", MANUAL, "section 17.1,", None),
 ("text PDF", "Does a vehicle with pre-existing damage qualify for that damage?", V5, "clause E6,", "v5"),
 ("text PDF", "Is damage while the car is used for speed testing excluded?", V5, "clause E3,", "v5"),
 ("text PDF", "How long does the grievance officer have after escalation?", "14_Grievance_Redressal_Policy.pdf", "page 1", None),
 ("scanned PDF", "Which heavy rainfall losses in Satara between November 20 and November 30 get special reporting treatment?", "Circular_LS-CL-2026-41_scanned.pdf", "page 1", None),
 ("scanned PDF", "What temporary delegated approval limit applies to flood claims handled by Region West-3?", "Circular_LS-CL-2026-44_scanned.pdf", "page 1", None),
 ("scanned PDF", "On September 15 2026 what new photograph assessment threshold was communicated for collisions?", "Circular_LS-CL-2026-33_scanned.pdf", "page 1", None),
 ("image", "What form number is used for a surveyor field note with a handwritten correction?", "_field_note.jpg", "image OCR", None),
 ("image", "Which source records a rear-end impact from a tempo and damage to the tail lamp?", "chat_screenshot_", "image OCR", None),
 ("spreadsheet", "What is the base charge for a wheel alignment operation?", LABOUR, "sheet Rates_2026, row 6", None),
 ("spreadsheet", "What is the multiplier for Tier 3?", LABOUR, "sheet Multipliers, row 4", None),
 ("spreadsheet", "What is the unit and base labour rate for engine overhaul?", LABOUR, "sheet Rates_2026, row 7", None),
 ("Word", "What fraud signals apply when a claim comes in during the first month of a policy?", SOP, "section 7", None),
 ("Word", "How should a caller be verified before a claim is discussed?", SOP, "section 2", None),
 ("Word", "What terms in the desk's workflow mean assessment is pending after inspection?", SOP, "section 9", None),
]
def run():
    retriever=Retriever(); result={}
    for mode in (("bm25","hybrid","dense_hybrid") if retriever.encoder is not None else ("bm25","hybrid")):
        groups=defaultdict(list); times=[]
        for kind,q,file,loc,version in PROBES:
            start=time.perf_counter()
            ranked=retriever.search(q,version=version,limit=5,hybrid=(mode!="bm25"),dense_enabled=(mode=="dense_hybrid"))
            times.append((time.perf_counter()-start)*1000)
            rank=next((i for i,c in enumerate(ranked,1) if file in c.file and loc in c.locator),0)
            groups[kind].append(rank); groups["overall"].append(rank)
        result[mode]={g:{"n":len(v),"recall_at_1":sum(x==1 for x in v)/len(v),"recall_at_5":sum(x>0 for x in v)/len(v)} for g,v in groups.items()}
        result[mode]["median_ms"]=round(statistics.median(times),2)
    print(json.dumps(result,indent=2))
if __name__=="__main__":run()
