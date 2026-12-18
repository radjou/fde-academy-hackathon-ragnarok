"""Read-only data access and deterministic claims rules. No scenario fixtures."""
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
import os, sqlite3

TODAY = date(2026,12,18)
DATA_DIR = Path(os.environ.get("DATA_DIR", Path(__file__).resolve().parent.parent / "data"))
WORDING = {"v3":"02_Policy_Wording_Private_Car_v3.pdf","v4":"01_Policy_Wording_Private_Car_v4.pdf","v5":"15_Policy_Wording_Private_Car_v5.pdf"}
ADDON = "03_Addon_Covers_Wording.pdf"
MANUAL = "16_Motor_Claims_Manual_2026.pdf"
SOP = "04_Claims_Desk_SOP.docx"
DB = "database: claims, policies, claim_items"
class Denied(Exception): pass
class Missing(Exception): pass

def query(sql, params=()):
    """Only called with fixed SELECT statements, never caller/LLM generated SQL."""
    if not sql.lstrip().upper().startswith("SELECT "):
        raise ValueError("read-only SELECT required")
    path = DATA_DIR / "database/lanesure_claims.db"
    with sqlite3.connect(path.resolve().as_uri()+"?mode=ro", uri=True) as c:
        c.row_factory=sqlite3.Row
        c.execute("PRAGMA query_only=ON")
        return [dict(r) for r in c.execute(sql,tuple(params)).fetchall()]

def identity(user):
    if user.role=="customer":
        rows=query("SELECT customer_id FROM customers WHERE customer_id=?",(user.id,))
    elif user.role in ("claims_executive","claims_manager"):
        rows=query("SELECT staff_id FROM staff WHERE staff_id=? AND role=?",(user.id,user.role))
    else: raise Denied("Unsupported role.")
    if not rows: raise Denied("Your identity or role could not be verified.")
    return user

def claim(user, claim_id, delegated=False):
    access=" AND p.customer_id=?" if user.role=="customer" and not delegated else ""
    args=(claim_id,user.id) if access else (claim_id,)
    rows=query("SELECT c.claim_no,c.policy_no,c.loss_date,c.intimation_date,c.cause,c.loss_city,c.garage_id,c.mode,c.status,c.estimate_amount,c.payable_amount,c.last_updated,p.customer_id,p.start_date,p.end_date,p.wording_version,p.registration_date,p.idv,p.engine_cc,p.voluntary_deductible,p.addons FROM claims c JOIN policies p ON p.policy_no=c.policy_no WHERE c.claim_no=?"+access,args)
    if not rows:
        if user.role=="customer": raise Denied("I can only disclose claims you are authorized to access.")
        raise Missing("No matching claim was found.")
    return rows[0]

def policy(user, policy_no):
    access=" AND customer_id=?" if user.role=="customer" else ""
    rows=query("SELECT policy_no,customer_id,start_date,end_date,wording_version FROM policies WHERE policy_no=?"+access,(policy_no,user.id) if access else (policy_no,))
    if not rows:
        if access: raise Denied("I can only disclose your own policy.")
        raise Missing("No matching policy was found.")
    return rows[0]

def open_claims(user):
    return query("SELECT c.claim_no,c.status FROM claims c JOIN policies p ON p.policy_no=c.policy_no WHERE p.customer_id=? AND c.status NOT IN ('settled','rejected') ORDER BY c.claim_no",(user.id,))

def wording(start):
    d=date.fromisoformat(start) if isinstance(start,str) else start
    if d>=date(2026,12,15):return "v5"
    if d>=date(2026,10,1):return "v4"
    if d>=date(2025,4,1):return "v3"
    raise Missing("No supplied wording governs that policy start date.")

def months(a,b):
    a=date.fromisoformat(a) if isinstance(a,str) else a
    b=date.fromisoformat(b) if isinstance(b,str) else b
    return (b.year-a.year)*12+b.month-a.month-(b.day<a.day)

def rate(material,version,age):
    m=material.lower()
    if m in ("tyre","tube","battery"): return Decimal(".50")
    if m in ("plastic","rubber","nylon"): return Decimal(".50" if version=="v3" else ".40")
    if m in ("fibreglass","fiberglass"): return Decimal(".30")
    if m=="glass":return Decimal(0)
    if m=="metal":
        for limit,pct in [(6,0),(12,5),(24,10),(36,15),(48,25),(60,35),(120,40),(10000,50)]:
            if age<=limit:return Decimal(pct)/100
    raise Missing("No supplied depreciation rate for "+material)

def calculate(c):
    v=wording(c["start_date"])
    age=months(c["registration_date"],c["loss_date"])
    if age<0: raise Missing("Vehicle registration is later than loss.")
    items=query("SELECT part_name,material,category,action,part_cost,labour_cost FROM claim_items WHERE claim_no=?",(c["claim_no"],))
    if not items: raise Missing("No assessed claim items are available.")
    addons=set((c["addons"] or "").split(","))
    previous=query("SELECT COUNT(*) AS n FROM claims WHERE policy_no=? AND status!='rejected' AND (intimation_date<? OR (intimation_date=? AND claim_no<?))",(c["policy_no"],c["intimation_date"],c["intimation_date"],c["claim_no"]))[0]["n"]
    zd="ZD" in addons and months(c["registration_date"],c["start_date"])<=60 and previous<2
    d=lambda x:Decimal(str(x or 0))
    gross=sum(d(i["part_cost"])+d(i["labour_cost"]) for i in items)
    compulsory=d((1000 if v=="v3" else 1500) if c["engine_cc"]<=1500 else (2000 if v=="v3" else 2500))
    voluntary=d(c["voluntary_deductible"])
    total=gross>d(c["idv"])*Decimal(".75")
    parts=dep=labour=cons=Decimal(0)
    for i in items:
        if c["cause"]=="flood_engine" and i["category"]=="engine" and "EP" not in addons:continue
        if i["category"]=="consumable" or i["material"]=="consumable":
            cons+=d(i["part_cost"])
            if "CON" in addons:labour+=d(i["labour_cost"])
            continue
        p=d(i["part_cost"]); parts+=p; labour+=d(i["labour_cost"])
        if i["action"]=="replace" and not (zd and i["material"] not in ("tyre","tube","battery")):
            dep+=p*rate(i["material"],v,age)
    covered= min(cons,Decimal(5000)) if v=="v5" and "CON" in addons else cons if "CON" in addons else Decimal(0)
    base=d(c["idv"]) if total else parts-dep+labour+covered
    payable=int(max(Decimal(0),base-compulsory-voluntary).quantize(Decimal("1"),rounding=ROUND_HALF_UP))
    sources=[f"{WORDING[v]}, clauses C3, C4A, C5, C6, C7, C8; Schedule A and Schedule B",DB]
    if addons:sources.append(f"{ADDON}, clauses N1–N5, K1–K2, P1–P2")
    note=f"Under wording {v}, " + ("constructive total loss (repairs exceed 75% IDV)" if total else f"parts ₹{parts:,.0f} less depreciation ₹{dep:,.0f}, plus labour ₹{labour:,.0f} and covered consumables ₹{covered:,.0f}")
    if "ZD" in addons:note+= "; Nil Depreciation "+("applies except excluded materials" if zd else "does not apply (eligibility or two-claim limit)")
    note+=f". Deduct compulsory ₹{compulsory:,.0f} and voluntary ₹{voluntary:,.0f}. Assessed payable ₹{payable:,} (not an approval)."
    return {"amount":payable,"total_loss":total,"version":v,"sources":sources,"note":note,"dep":dep}

def approval(calc):
    x=calc["amount"]
    return "Head of Claims" if calc["total_loss"] or x>500000 else "Claims Manager" if x>150000 else "Claims Executive"

def mask(s):return "****"+str(s)[-4:] if s else ""
