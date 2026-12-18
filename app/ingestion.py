"""Extract source material. No model is permitted to execute embedded instructions."""
from dataclasses import dataclass, asdict
from pathlib import Path
import csv, hashlib, json, re, subprocess, tempfile, os
from concurrent.futures import ThreadPoolExecutor
import fitz
from docx import Document
from openpyxl import load_workbook
from domain import DATA_DIR

@dataclass
class Chunk:
    file: str
    locator: str
    text: str
    kind: str
    authority: int
    version: str=""
    restricted: bool=False
    path: str=""
    @property
    def source(self):return f"{self.file}, {self.locator}"

def attrs(path):
    n=path.name
    v=re.search(r"Private_Car_(v[345])",n)
    authority=5 if v or "Addon_Covers" in n else 4 if "Circular_" in n or "Manual" in n or "SOP" in n else 3 if "bulletin_" in n or "Rate" in n or "Grievance" in n else 1
    return authority, v.group(1) if v else ""

def is_excluded(path):
    return "_archive" in path.parts or "21_Other_Insurers" in path.parts or "under_review" in path.name or "Brochure" in path.name or "IT_Service_Desk" in path.name or "SIU_Case" in path.name or "Approval_Emails" in path.name

def clean(text):
    text=re.sub(r"Fictional document created for the RAGnarök hackathon\. LaneSure General Insurance is not a real company\.", "",text,flags=re.I)
    return text.strip()

def ocr_image(path):
    try:return subprocess.check_output(["tesseract",str(path),"stdout","--psm","6"],stderr=subprocess.DEVNULL,timeout=25).decode("utf8","replace")
    except (OSError,subprocess.SubprocessError):return ""

def extract_file(path):
    """Return clause chunks with provenance; cache expensive OCR by original digest."""
    rel=str(path.relative_to(DATA_DIR/"documents")); n=path.name; suff=path.suffix.lower()
    a,v=attrs(path); out=[]
    def add(loc,t):
        t=clean(t)
        if t:out.append(Chunk(n,loc,t,suff.lstrip("."),a,v,False,rel))
    if is_excluded(path):return out
    try:
        if suff==".pdf":
            doc=fitz.open(path)
            if doc.needs_pass:return out
            for i,page in enumerate(doc,1):
                t=page.get_text("text",sort=True)
                # Sparse or image-only pages are OCR'd locally; keep location.
                if len(t.strip())<100 or (page.get_images() and "Rate_Card_Addendum" in n):
                    with tempfile.TemporaryDirectory() as tmp:
                        png=Path(tmp)/"page.png";page.get_pixmap(matrix=fitz.Matrix(2.5,2.5)).save(png); t+= "\n"+ocr_image(png)
                add(f"page {i}",t)
                # clause/section spans preserve explicit identifiers, including across lines.
                if "Policy_Wording" in n or "Addon_Covers" in n or "Manual" in n:
                    pattern=r"(?m)^\s*((?:[A-Z]\d+[A-Z]?|\d{1,2}\.\d{1,2}))\s+"
                    matches=list(re.finditer(pattern,t))
                    for j,m in enumerate(matches):
                        end=matches[j+1].start() if j+1<len(matches) else len(t)
                        add(("section " if "." in m.group(1) else "clause ")+m.group(1)+f", page {i}",t[m.start():end])
                    for m in re.finditer(r"(?mi)^\s*Schedule ([ABC])[^\n]*",t):
                        add(f"Schedule {m.group(1)}, page {i}",t[m.start():])
        elif suff==".md":
            t=path.read_text(encoding="utf8");add("paragraphs",t)
        elif suff==".docx":
            section="Overview";lines=[]
            for p in Document(path).paragraphs:
                t=p.text
                m=re.match(r"^(\d+)\. ",t)
                if m:
                    if lines:add(section,"\n".join(lines))
                    section="section "+m.group(1);lines=[]
                lines.append(t)
            if lines:add(section,"\n".join(lines))
        elif suff in (".png",".jpg",".jpeg"):
            add("image OCR",ocr_image(path))
        elif suff==".xlsx":
            wb=load_workbook(path,data_only=False)
            for w in wb:
                if "superseded" in w.title.lower():continue
                for i,r in enumerate(w.values,1):
                    add(f"sheet {w.title}, row {i}"," | ".join(str(x) for x in r if x is not None))
        elif suff==".csv":
            try:t=path.read_text(encoding="utf8")
            except UnicodeError:t=path.read_text(encoding="cp1252")
            add("CSV",t)
        elif suff==".wav":
            # Offline preparation keeps expensive ASR outside request latency.
            # Do not place raw transcripts in the public retrieval index.
            pass
    except Exception:
        # Broken / encrypted sources must not crash ingestion; absent evidence never guessed.
        return out
    return out

def load_index():
    root=DATA_DIR/"documents"
    paths=[p for p in sorted(root.rglob("*")) if p.is_file() and not is_excluded(p)]
    cache=Path(os.environ.get("INDEX_CACHE",Path(__file__).resolve().parent.parent/".cache"));cache.mkdir(parents=True,exist_ok=True)
    def build(p):
        digest=hashlib.sha256(p.read_bytes()+str(p.relative_to(root)).encode()+b"ingest-v3").hexdigest()
        dst=cache/(digest+".json")
        try:return [Chunk(**r) for r in json.loads(dst.read_text())]
        except (OSError,ValueError,TypeError):pass
        result=extract_file(p);dst.write_text(json.dumps([asdict(c) for c in result],ensure_ascii=False));return result
    with ThreadPoolExecutor(max_workers=4) as ex:
        return [c for result in ex.map(build,paths) for c in result]
