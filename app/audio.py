"""Local Faster-Whisper evidence preparation. Models are never downloaded per request."""
from datetime import date, timedelta
import calendar
from pathlib import Path
import hashlib, json, os, re, subprocess
from domain import DATA_DIR, TODAY

def cache_dir():
    return Path(os.environ.get("AUDIO_CACHE",Path(__file__).resolve().parent.parent/".cache"/"audio"))

def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def transcribe(path, model_dir):
    from faster_whisper import WhisperModel
    model=WhisperModel(str(model_dir),device="cpu",compute_type="int8",local_files_only=True)
    # Use a fixed-rate PCM stream to avoid PyAV API/version incompatibilities.
    import numpy as np
    pcm=subprocess.check_output(["ffmpeg","-v","error","-i",str(path),"-f","f32le","-ac","1","-ar","16000","-"],timeout=120)
    samples=np.frombuffer(pcm,dtype="<f4")
    segments,info=model.transcribe(samples,beam_size=5,vad_filter=True,language="en")
    result={"source":path.name,"sha256":digest(path),"language":info.language,
            "segments":[{"start":s.start,"end":s.end,"text":s.text.strip()} for s in segments]}
    if not result["segments"]:raise ValueError("No speech detected")
    dest=cache_dir()/f"{result['sha256']}.json";dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf8")
    return dest

def read_transcript(path):
    try:
        d=digest(path); row=json.loads((cache_dir()/f"{d}.json").read_text(encoding="utf8"))
        return row if row.get("sha256")==d and row.get("source")==path.name else None
    except (OSError,ValueError):return None

def spoken_date(text, as_of=TODAY):
    """Parse a date in complaint-registration context, requiring weekday evidence
    to infer a missing year. No fallback to file name or expected answer."""
    months="January February March April May June July August September October November December".lower().split()
    # Only use the date tied to registering/raising the complaint, not the loss date.
    marker=re.search(r"(?:register(?:ed|ing)?|rais(?:ed|ing)|logg(?:ed|ing))\s+(?:your\s+|the\s+|a\s+)?complaint",text,re.I)
    if not marker:return None
    t=text[marker.start():marker.end()+180]
    m=re.search(r"\b(\d{1,2})(?:st|nd|rd|th)?\s+(?:of\s+)?("+"|".join(months)+r")(?:\s*,?\s*(20\d\d))?\b",t,re.I)
    alt=re.search(r"\b("+"|".join(months)+r")\s+(\d{1,2})(?:st|nd|rd|th)?(?:\s*,?\s*(20\d\d))?\b",t,re.I)
    if not (m or alt):return None
    match=m or alt
    day,month,year=(m[1],m[2],m[3]) if m else (alt[2],alt[1],alt[3])
    w=re.search(r"\b("+"|".join(calendar.day_name)+r")\b",t[:match.start()],re.I)
    if not year and not w:return None
    try:
        d=date(int(year) if year else as_of.year,months.index(month.lower())+1,int(day))
        if year is None and d>as_of:
            d=d.replace(year=d.year-1)
    except ValueError:return None
    if d>as_of or (w and d.strftime("%A").lower()!=w[1].lower()):return None
    return d

def grievance_days():
    """Read the issuing grievance policy; fail closed if resolution wording is missing."""
    import fitz
    path=DATA_DIR/"documents"/"14_Grievance_Redressal_Policy.pdf"
    try:
        with fitz.open(path) as doc:t=" ".join(p.get_text() for p in doc)
        m=re.search(r"resolves?\s+(?:it|the grievance)\s+within\s+(\d+)\s+days",t,re.I)
        return int(m[1]) if m else None
    except (OSError,RuntimeError):return None

def call_deadline(claim_no, policy_days=None):
    """Extract only a dated recording referring to the authorized claim."""
    if policy_days is None:policy_days=grievance_days()
    if policy_days is None:return None
    for p in (DATA_DIR/"documents").rglob("*.wav"):
        tr=read_transcript(p)
        if not tr:continue
        t=" ".join(s["text"] for s in tr["segments"])
        # Match the spoken claim ID rather than unrelated strings or substrings.
        refs=re.findall(r"\bCL[\s-]*(\d{2})[\s-]*(\d{7})\b",t,re.I)
        if claim_no.upper() not in {f"CL-{a}-{b}" for a,b in refs}:continue
        d=spoken_date(t)
        if not d:continue
        return d,d+timedelta(days=policy_days),f"{p.name}, recorded call transcript (locally generated, hash verified)"
    return None

if __name__=="__main__":
    import argparse
    a=argparse.ArgumentParser();a.add_argument("--model-dir",required=True);args=a.parse_args()
    for p in sorted((DATA_DIR/"documents").rglob("*.wav")):
        print("Prepared:",transcribe(p,args.model_dir).name)
