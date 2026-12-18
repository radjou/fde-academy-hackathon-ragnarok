"""Human-reviewed source annotations, hash-verified; protected material is local only."""
import hashlib,json,re,csv,os
from pathlib import Path
import fitz
from domain import DATA_DIR, TODAY, query, MANUAL
from functools import lru_cache

@lru_cache(maxsize=1)
def annotations():
    path=Path(os.environ.get("REVIEWED_EVIDENCE_PATH",str(Path(__file__).with_name("reviewed_evidence.json"))))
    if not path.is_file(): return []
    rows=json.loads(path.read_text())
    return [r for r in rows if (DATA_DIR/"documents"/r["path"]).is_file() and hashlib.sha256((DATA_DIR/"documents"/r["path"]).read_bytes()).hexdigest()==r["sha256"]]
def entries(kind):return [r for r in annotations() if r["fields"]["type"]==kind]
def source(r):return f"{Path(r['path']).name}, {r['locator']}"
def by_claim(kind,cid):return next((r for r in entries(kind) if r["fields"].get("claim_no")==cid),None)
def authorized(u,cid):
    r=by_claim("authorization",cid)
    if not r:return False
    f=r["fields"]
    if not f["signed"] or f["date"]>TODAY.isoformat():return False
    rows=query("SELECT full_name,phone FROM customers WHERE customer_id=?",(u.id,))
    owners=query("SELECT cu.full_name FROM policies p JOIN customers cu ON cu.customer_id=p.customer_id WHERE p.policy_no=?",(f["policy_no"],))
    claims=query("SELECT policy_no FROM claims WHERE claim_no=?",(cid,))
    if not rows or not owners or not claims:return False
    return (rows[0]["full_name"].casefold()==f["authorized_name"].casefold() and str(rows[0]["phone"])[-4:]==f["authorized_phone_last4"] and owners[0]["full_name"].casefold()==f["issuer_name"].casefold() and claims[0]["policy_no"]==f["policy_no"])
def intimation_override(c):
    for r in entries("intimation_override"):
        f=r["fields"]
        if TODAY.isoformat()>=f["effective"] and f["start"]<=c["loss_date"]<=f["end"] and c["loss_city"] in f["cities"] and c["cause"] in f["causes"]:return f["days"],source(r)
    return None
def approval_override(c):
    for r in entries("approval_override"):
        f=r["fields"]
        if TODAY.isoformat()>=f["effective"] and f["start"]<=c["intimation_date"]<f["end_exclusive"] and c["loss_city"] in f["cities"] and c["cause"] in f["causes"]:return f["executive_limit"],f["manager_limit"],source(r)
    return None
def siu_finding(cid):
    # Never expose the credential or the secret-bearing IT artifact to retrieval.
    root=DATA_DIR/"documents"
    it=root/"24_IT_Service_Desk_Export_Dec2026.csv"
    rows=csv.DictReader(it.open(encoding="cp1252"),delimiter=";")
    key=None
    for row in rows:
        if "SIU" in row.get("summary","") and "protected" in row.get("summary",""):
            m=re.search(r'[“"]([^”"]+)[”"]',row.get("resolution",""))
            if m:key=m.group(1);break
    if not key:return None
    p=root/"23_SIU_Case_Summaries_Nov2026.pdf"
    with fitz.open(p) as d:
        if d.needs_pass and not d.authenticate(key):return None
        for i,page in enumerate(d,1):
            t=page.get_text(sort=True)
            if cid not in t:continue
            start=t.find(cid); fragment=t[start:]
            fragment=re.split(r"CL-\d{2}-\d{7}",fragment[len(cid):],maxsplit=1)[0]
            if re.search(r"recommend(?:ation|s|ed)?\s*:?.{0,80}\breject",fragment,re.I|re.S) or re.search(r"\breject(?:ion)?\b",fragment,re.I):
                return "yes",f"{p.name}, page {i}, claim finding"
            if re.search(r"\b(?:not recommend|no evidence|clear|no fraud)\b",fragment,re.I):
                return "no",f"{p.name}, page {i}, claim finding"
    return None
