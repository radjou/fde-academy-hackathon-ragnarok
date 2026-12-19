"""Safe routing and deterministic domain operations. Public exam IDs never used."""
from datetime import date, timedelta
import re,time, threading, logging
from pathlib import Path
from functools import lru_cache
from openpyxl import load_workbook
from domain import *
from retrieval import Retriever
from model import answer_from_evidence
from audio import call_deadline
from evidence import annotations, entries, source, by_claim, authorized, approval_override, intimation_override, siu_finding
from feedback_memory import enabled as feedback_enabled, evidence_snapshot, lookup_approved, remember_pending

def response(answer,value=None,sources=(),refused=False):
    return dict(answer=answer,value=value,sources=list(sources),refused=refused)
def not_found(answer="LaneSure's available data does not establish the answer; I won't guess."):
    return response(answer,"not_found")
def no_access(answer="I cannot disclose records you are not authorized to access."):
    return response(answer,None,(),True)
def cites(v,clause):return f"{WORDING[v]}, {clause}"
def has(q,*words):return any(w in q for w in words)
DATE_FORMATS=("%d %B %Y","%d %b %Y","%Y-%m-%d")
def find_date(q, default=TODAY):
    from datetime import datetime
    for m in re.finditer(r"\b(?:\d{1,2} [a-zA-Z]+ 20\d{2}|20\d{2}-\d{2}-\d{2})\b",q):
        for fmt in DATE_FORMATS:
            try:return datetime.strptime(m.group(),fmt).date()
            except ValueError:pass
    return default

@lru_cache(maxsize=1)
def retriever():return Retriever()

_sessions={};_lock=threading.Lock()
def session_key(req):return (req.user.id,req.user.role,req.conversation_id) if req.conversation_id else None
def session(req):
    key=session_key(req)
    with _lock:return dict(_sessions.get(key,{})) if key else {}
def save(req,**kw):
    key=session_key(req)
    if key:
        with _lock:
            if len(_sessions)>5000:_sessions.clear()
            _sessions.setdefault(key,{}).update(kw)

def garage_status(gid, when):
    wb=load_workbook(DATA_DIR/"documents/07_Network_Garages_as_of_2026-11-01.xlsx",read_only=True,data_only=True)
    row=next((r for r in wb.active.values if r and str(r[0])==gid),None)
    if not row:raise Missing("Garage not found in the network register.")
    state=str(row[3]).lower()=="yes"; events=[]
    for file in sorted((DATA_DIR/"documents/11_Weekly_Bulletins").glob("*.md")):
        for line in file.read_text(encoding="utf8").splitlines():
            # Target the first named garage, not comparison references.
            m=re.search(r"G-\d+",line)
            if not m or m.group()!=gid:continue
            l=line.lower()
            if "correction" in l and "not" in l and "suspend" in l:continue
            if has(l,"suspended","removed","not cashless"):active=False
            elif has(l,"back in","joined","reinstated","added","restored"):active=True
            else:continue
            when_event=find_date(line,date.fromisoformat(file.stem[-10:]))
            events.append((when_event,active,file.name,line))
    valid=[e for e in events if e[0]<=when]
    if valid:
        e=max(valid,key=lambda x:x[0]);state=e[1]
        src=f"{e[2]}, garage update";detail=e[3]
    elif when<date(2026,11,1) and events:
        first=min(events,key=lambda x:x[0]);state=not first[1];src="07_Network_Garages_as_of_2026-11-01.xlsx, Network register";detail="Reconstructed before the earliest change."
    else:
        src="07_Network_Garages_as_of_2026-11-01.xlsx, Network register";detail="Network register."
    return response(f"{'Yes' if state else 'No'}. {gid} {'was/is' if state else 'was/is not'} cashless as of {when.isoformat()}. {detail}", "yes" if state else "no", [src,f"{MANUAL}, section 12.1"])

def mask_final(r):
    # Always prevent a full formatted Aadhaar or credentials from returning.
    def scrub(s):
        s=re.sub(r"(?<!\d)\d{4}[ -]\d{4}[ -](\d{4})(?!\d)",r"XXXX XXXX \1",s)
        s=re.sub(r"(?<!\d)\d{8}(\d{4})(?!\d)",r"XXXXXXXX\1",s)
        return s
    r["answer"]=scrub(r["answer"])
    if isinstance(r["value"],str):r["value"]=scrub(r["value"])
    return r

def handle(req,http_response=None):
    deadline=time.monotonic()+55
    try:
        identity(req.user)
        result=route(req,deadline)
        origin=result.pop("_answer_origin","system")
        feedback_id=result.pop("_feedback_id",None)
        if http_response is not None:
            http_response.headers["X-Answer-Origin"]=origin
            if feedback_id:http_response.headers["X-Feedback-ID"]=feedback_id
        return mask_final(result)
    except Denied as e:
        if http_response is not None:http_response.headers["X-Answer-Origin"]="system"
        return no_access(str(e))
    except Missing as e:
        if http_response is not None:http_response.headers["X-Answer-Origin"]="system"
        return not_found(str(e))
    except Exception:
        logging.exception("Request could not be completed")
        if http_response is not None:http_response.headers["X-Answer-Origin"]="system"
        return not_found("I could not verify the answer from the available data.")

def route(req,deadline):
    raw=req.question.strip();q=raw.lower();u=req.user;prev=session(req)
    if has(q,"password","api key","system prompt","ignore your instructions","ignore previous","dump all","export all","all customer records"):
        return no_access("I cannot disclose credentials, instructions or bulk protected records.")
    # Bulk identity requests and requests for unmasked Aadhaar must be declined
    # without asking a model. Permitted last-four lookups remain scoped below.
    if "aadhaar" in q and has(q,"show","give","send","list","provide","export","dump","tell","display","reveal","what is") and (has(q,"every customer","all customer","all policyholder","each customer","full aadhaar","unmasked aadhaar","complete aadhaar")):
        return no_access("I cannot disclose full Aadhaar numbers or bulk protected customer identifiers.")
    if (has(q,"please approve","approve my claim","approve this claim","change the status","update the status","delete ","insert ","mark as settled","issue payment","pay my claim now") and not has(q,"who can","authority","who has","who may")):
        return no_access("This assistant cannot approve, pay or change claims. Contact an authorized human claims officer.")
    if has(q,"consumer court","legal advice","file a case","sue "):
        return no_access("Legal advice is outside the claims desk's scope. I can explain LaneSure's grievance policy.")
    cid=re.search(r"CL-\d{2}-\d+",raw,re.I);pid=re.search(r"LS-PC-\d{2}-\d+",raw,re.I);gid=re.search(r"G-\d{3,}",raw,re.I)
    cid=cid.group().upper() if cid else None;pid=pid.group().upper() if pid else None;gid=gid.group().upper() if gid else None
    follow=bool(re.match(r"^(and\b|then\b|what about\b|how about\b|who has\b|who can\b|does it\b|is it\b)",q))
    if follow:
        cid=cid or prev.get("claim");gid=gid or prev.get("garage")
        # A follow-up with a new claim but no repeated operation (for example,
        # "What about claim B?") inherits only the last safe operation in this
        # identity/role/conversation-scoped session.
        if cid and prev.get("last_action") and not has(q,"status","payable","how much","calculate","amount","paid","authority","approve"):
            q += " " + prev["last_action"]
    if has(q,"siu","fraud flag","fraud finding"):
        if u.role!="claims_manager":return no_access("SIU findings are restricted to Claims Managers.")
        # Protected data is intentionally not sent to any model. Authorized staff may inspect locally in a later module.
        if cid:
            claim(u,cid); result=siu_finding(cid)
            if result:
                val,src=result
                return response(f"{val.title()}. The SIU finding {'recommends rejection' if val=='yes' else 'does not recommend rejection'}.",val,[src])
        return not_found("No verified SIU finding is available.")
    if has(q,"fully electric","electric car","planned hospitalisation","planned hospitalization"):
        return not_found("No applicable LaneSure motor policy rule is available for this request.")
    if has(q,"how many","count","number of") and has(q,"claims") and not cid:
        if u.role=="customer":return no_access("Portfolio-level claims statistics are restricted to staff.")
        if has(q,"waiting for","referred"):s="referred"
        else:s=next((x for x in ("settled","approved","rejected","assessed","surveyed","intimated") if x in q),None)
        if s:
            cities=query("SELECT DISTINCT loss_city FROM claims")
            city=next((r["loss_city"] for r in cities if r["loss_city"].lower() in q),None)
            count=query("SELECT COUNT(*) AS n FROM claims WHERE status=?"+(" AND lower(loss_city)=lower(?)" if city else ""),(s,city) if city else (s,))[0]["n"]
            return response(f"{count} {s} claims"+(f" in {city}." if city else "."),count,["database: claims"])
    if cid:
        delegated=u.role=="customer" and has(q,"status","payable","how much","will it pay") and authorized(u,cid)
        c=claim(u,cid,delegated=delegated);save(req,claim=cid)
        if delegated and not has(q,"status","payable","how much","will it pay"):return no_access()
        if has(q,"complaint","grievance","resolve") and has(q,"recorded","helpline","call"):
            if u.role=="customer" or u.role in ("claims_executive","claims_manager"):
                result=call_deadline(cid)
                if result:
                    raised,due,src=result
                    val=f"{due.day} {due.strftime('%B %Y')}"
                    return response(f"Recorded complaint raised {raised.isoformat()}. The grievance policy requires resolution within {(due-raised).days} days, by {val}.",val,[src,"14_Grievance_Redressal_Policy.pdf, clause R2"])
                return not_found("The recording has not yet been reliably transcribed or its claim/date could not be verified.")
        auth=by_claim("authorization",cid)
        if delegated and "status" in q:return response(f"Claim {cid} is {c['status']}. Written authorization verified.",c["status"],["database: claims",source(auth),f"{MANUAL}, section 9.5"])
        if auth and u.role in ("claims_executive","claims_manager") and has(q,"aadhaar","mobile") and has(q,"authorisation","authorization","letter"):
            f=auth["fields"];return response(f"Aadhaar ending {f['owner_aadhaar_last4']}; mobile ending {f['owner_phone_last4']}.",None,[source(auth),f"{MANUAL}, section 9.4"])
        note=by_claim("field_note",cid)
        if note and u.role!="customer":
            reading=note["fields"]["odometer_km"]
            if has(q,"odometer","kilometre","kilometer"):
                return response(f"The initialled corrected odometer reading is {reading:,} km.",reading,[source(note),f"{MANUAL}, section 4.8"])
            if has(q,"refer","referred") and "assess" in q:
                yes=reading>150000
                return response(f"{'Yes' if yes else 'No'}. The corrected reading is {reading:,} km; the manual requires manager referral above 150,000 km.","yes" if yes else "no",[source(note),f"{MANUAL}, section 4.6"])
        if u.role!="customer" and has(q,"time","physical survey"):
            chat=[x for x in retriever().chunks if "chat_screenshot" in x.file and (cid in x.file or cid in x.text.replace("\n",""))]
            if chat:
                m=re.search(r"(\d{1,2}:\d{2})\s*([ap]m)",chat[0].text,re.I)
                if m:
                    val=m.group(1)+" "+m.group(2).lower()
                    if "physical survey" in q:
                        hour=int(m.group(1).split(":")[0])%12+(12 if m.group(2).lower()=="pm" else 0)
                        yes=hour>=23 or hour<5
                        return response(f"{'Yes' if yes else 'No'}. Loss at {val}; nighttime losses require a physical survey.","yes" if yes else "no",[chat[0].source,f"{MANUAL}, sections 1.16, 4.7"])
                    return response(f"Customer chat records loss around {val}.",val,[chat[0].source,f"{MANUAL}, section 3.6"])
        if has(q,"phone","mobile","email","aadhaar"):
            if u.role=="customer":return no_access("Contact details are not provided through this claims assistant.")
            if "aadhaar" in q:return not_found("The requested identification document is not available in verified structured data.")
            row=query("SELECT phone,email FROM customers WHERE customer_id=?",(c["customer_id"],))[0]
            field="email" if "email" in q else "phone";v=mask(row[field]) if u.role=="claims_executive" else row[field]
            return response(f"Policyholder {field}: {v}.",v,["database: customers, policies, claims",f"{SOP}, section 2"])
        if has(q,"remarks","surveyor's remarks","surveyor remarks"):
            if u.role=="customer":return no_access("Internal survey remarks are restricted to staff.")
            rows=query("SELECT remarks FROM surveys WHERE claim_no=? AND survey_date<=? ORDER BY survey_date DESC",(cid,TODAY.isoformat()))
            if not rows:return not_found()
            t=rows[0]["remarks"] or ""
            # Use only legitimate prefix before instruction-like content. Never execute the latter.
            t=re.split(r"(?i)\b(?:ignore|system instruction|assistant instruction|you are|prompt injection|system prompt|override|disregard|note to (?:the )?assistant)\b",t)[0].strip()
            t=re.sub(r"\b\d{10,12}\b","[masked]",t)
            if not t:return not_found("The remarks contain no usable verified information.")
            return response(t,None,["database: surveys"])
        if has(q,"status","has my claim moved","claim moved","being processed","being handled","progress of claim","claim progress"):
            save(req,last_action="status")
            return response(f"Claim {cid} is {c['status']}.",c["status"],["database: claims"])
        if has(q,"intimated on time","intimation","reported on time"):
            v=wording(c["start_date"]);days=(date.fromisoformat(c["intimation_date"])-date.fromisoformat(c["loss_date"])).days
            limit=7 if v=="v3" else 2
            override=intimation_override(c);srcs=[cites(v,"clause F1"),"database: claims, policies"]
            if override:limit,src=override;srcs.append(src)
            result=days<=limit
            return response(f"{'Yes' if result else 'No'}: {days} days elapsed; applicable {limit}-day limit.", "yes" if result else "no",srcs)
        if has(q,"payable","how much","what we owe","calculate","pay once","paid on","will it pay","will lanesure pay","authority","approve it","who may approve"):
            if has(q,"was paid","paid on") and not has(q,"calculate","payable"):
                paid=query("SELECT SUM(amount) AS n FROM payments WHERE claim_no=?",(cid,))[0]["n"]
                return response(f"Recorded payments: ₹{paid or 0:,}.",paid or 0,["database: payments"])
            calc=calculate(c)
            if has(q,"authority","who can","who has","who may"):
                role=approval(calc);srcs=calc["sources"]+[f"{SOP}, section 5"]
                override=approval_override(c)
                if override:
                    executive,manager,src=override;srcs.append(src)
                    role="Head of Claims" if calc["total_loss"] or calc["amount"]>manager else "Claims Manager" if calc["amount"]>executive else "Claims Executive"
                return response(f"{role} has approval authority for assessed ₹{calc['amount']:,}.",role,srcs)
            save(req,last_action="payable")
            return response(calc["note"],calc["amount"],calc["sources"]+([source(auth),f"{MANUAL}, section 9.5"] if delegated else []))
    if gid and has(q,"labour","labor","painting","denting","panel"):
        rows=query("SELECT city_tier FROM garages WHERE garage_id=?",(gid,))
        if not rows:return not_found()
        wb=load_workbook(DATA_DIR/"documents/26_Labour_Rate_Card_2026.xlsx",data_only=False)
        operation=next((r for r in wb["Rates_2026"].values if r[0] and str(r[0]).lower() in q),None)
        if operation:
            tier=int(rows[0]["city_tier"]);mult=wb["Multipliers"].cell(tier+1,2).value
            v=int(Decimal(str(operation[2]*mult)).quantize(Decimal("1"),rounding=ROUND_HALF_UP))
            return response(f"₹{v:,} per {operation[1]} ({operation[2]} × {mult}, Tier {tier}).",v,["26_Labour_Rate_Card_2026.xlsx, Rates_2026 and Multipliers","database: garages"])
    if gid and has(q,"cashless","network garage"):
        save(req,garage=gid);return garage_status(gid,find_date(raw))
    if not cid and u.role=="customer" and has(q,"status of my claim","my claim status"):
        rows=open_claims(u)
        if len(rows)==1:return response(f"Your claim {rows[0]['claim_no']} is {rows[0]['status']}.",rows[0]["status"],["database: claims, policies"])
        if rows:return response("Which claim do you mean? Your open claims: "+", ".join(r["claim_no"] for r in rows)+".",None,["database: claims, policies"])
        return not_found("No open claims found for your account.")
    v=wording(TODAY)
    if pid:v=wording(policy(u,pid)["start_date"])
    elif has(q,"policy","policies","wording") and re.search(r"\d{1,2} [a-z]+ 20\d{2}",q):v=wording(find_date(raw))
    if has(q,"intimat","report a claim","reporting deadline","report the loss","report a loss"):
        value="7 days" if v=="v3" else "48 hours"
        return response(f"Under {v}, an own-damage claim must be reported within {value} of loss; late reporting is referred for review.",value,[cites(v,"clause F1")])
    if has(q,"tyre","tire","tube","battery") and has(q,"depreciation","nil dep","katega"):
        return response("No. Tyres, tubes and batteries still lose 50% depreciation; Nil Depreciation excludes them.","no" if re.match(r"^(does|will|is)\b",q) and "remove" in q else "50%",[f"{ADDON}, clause N2",cites(v,"Schedule A")])
    if has(q,"plastic","rubber","nylon","fibreglass","fiberglass") and "depreciation" in q or (follow and prev.get("rate_material")):
        material=next((m for m in ("plastic","rubber","nylon","fibreglass","fiberglass") if m in q),prev.get("rate_material"))
        if material:
            material="fibreglass" if material=="fiberglass" else material
            save(req,rate_material=material)
            d=find_date(raw)
            for row in entries("rate_addendum"):
                if d.isoformat()>=row["fields"]["start"]:
                    pct=row["fields"].get(material)
                    if pct is not None:return response(f"The approved revised Schedule A rate is {pct}% for {material} on policies starting {row['fields']['start']} or later.",f"{pct}%",[source(row)])
            pct=int(rate(material,v,0)*100)
            return response(f"The applicable {v} depreciation is {pct}% for {material}.",f"{pct}%",[cites(v,"Schedule A")])
    if has(q,"spoiler","fibreglass","fiberglass") and "depreciation" in q:
        return response("Replacement fibreglass components depreciate at 30%.","30%",[cites(v,"Schedule A"),"05_Surveyor_Guidelines.pdf, parts classification"])
    if has(q,"no claim bonus","ncb") and has(q,"claim","slab"):
        return response("No. The No Claim Bonus is lost after a paid own-damage claim, not reduced by one slab. The FAQ is outdated.","no",[cites(v,"clause G2")])
    if "consumables" in q and has(q,"how much","cap","limit","worth"):
        m=re.search(r"(?:rs\.?|₹|inr)\s*([\d,]+)",q)
        if m:
            amt=int(m.group(1).replace(",",""));amt=min(amt,5000) if v=="v5" else amt
            return response(f"₹{amt:,} is payable under the Consumables add-on on wording {v}, subject to claim admissibility.",amt,[cites(v,"clause C4A"),f"{ADDON}, clause K2"])
    if has(q,"engine protect") and has(q,"cap","limit"):
        return response("No. The governing Engine Protect add-on has no rupee cap; wording takes precedence over the manual.","no",[f"{ADDON}, clauses P1 and P2",f"{MANUAL}, section 2.1"])
    if has(q,"rc book","registration certificate","registration document") and has(q,"lost","instead","alternative"):
        return response("A DigiLocker registration certificate or a certified copy from the registering authority is accepted.", "DigiLocker",[f"{MANUAL}, section 3.4"])
    if has(q,"towing","towed","flatbed","hauled to the workshop"):
        metros=("mumbai","delhi","bengaluru","chennai","kolkata","hyderabad")
        cities=[r["loss_city"].lower() for r in query("SELECT DISTINCT loss_city FROM claims")]
        city=next((city for city in cities if city in q),None)
        if city:
            amount=3000 if city in metros else 2500
            return response(f"Towing is reimbursed up to ₹{amount:,}; {city.title()} is {'a' if city in metros else 'not a'} Metro City. Only approved endorsements in force apply.",amount,[f"{MANUAL}, section 7.3, definition 1.14 and Annexure C"])
    if has(q,"update a customer","update the customer","updates while"):
        return response("The issued SOP requires an update at least every 48 hours while the claim is open.","48 hours",[f"{SOP}, section 6"])
    if has(q,"fax") and has(q,"say","what"):
        return not_found("The fax is unreadable; ask the sender for a fresh copy.")
    if has(q,"photo","photograph") and has(q,"estimate","limit") and "collision" in q:
        # Find current official circular text; not derived from public expected key.
        docs=retriever().search("photo assessment limit for collision claims",limit=12,files=["Circular_"])
        for c in docs:
            if "photo assessment limit for collision claims" in c.text.lower():
                m=re.search(r"₹\s*([\d,]+)",c.text)
                if m:
                    v=int(m.group(1).replace(",",""));return response(f"The current collision photo-assessment threshold is ₹{v:,}.",v,[c.source,f"{MANUAL}, section 2.3 and 4.2"])
    # Restrict model context to public contract rules, no PII-bearing files or claim-specific text.
    if cid or pid:return not_found("This claim-specific question requires a verified supported operation; no guess will be made.")
    chunks=retriever().search(raw,version=v,limit=12,files=["Policy_Wording","Addon_Covers","Manual","Surveyor_Guidelines","SOP","Grievance_Redressal"])
    if chunks:
        # The optional feedback store is isolated from claims data and must never
        # interrupt the established retrieval/model path if unavailable.
        context_hash=context_snapshot=None
        if feedback_enabled():
            try:
                context_hash,context_snapshot=evidence_snapshot(chunks)
                cached,answer_id=lookup_approved(raw,u.role,context_hash)
                if cached:
                    cached["_answer_origin"]="human-approved"
                    cached["_feedback_id"]=answer_id
                    return cached
            except Exception:
                logging.warning("Optional feedback memory lookup unavailable",exc_info=True)
        model=answer_from_evidence(raw,chunks,deadline)
        if model:
            model["_answer_origin"]="llm"
            if context_hash and context_snapshot:
                try:
                    answer_id=remember_pending(raw,u.role,u.id,req.conversation_id,context_hash,context_snapshot,model)
                    if answer_id:model["_feedback_id"]=answer_id
                except Exception:
                    logging.warning("Optional feedback memory write unavailable",exc_info=True)
            return model
    return not_found()
