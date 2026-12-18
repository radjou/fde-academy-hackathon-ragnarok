"""Local Faster-Whisper evidence preparation. Models are never downloaded per request."""
from datetime import date, timedelta
from pathlib import Path
import hashlib, json, os, re
from domain import DATA_DIR, TODAY

def cache_dir():
    return Path(os.environ.get("AUDIO_CACHE",Path(__file__).resolve().parent.parent/".cache"/"audio"))

def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def transcribe(path, model_dir):
    from faster_whisper import WhisperModel
    model=WhisperModel(str(model_dir),device="cpu",compute_type="int8",local_files_only=True)
    segments,info=model.transcribe(str(path),beam_size=5,vad_filter=True)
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

def call_deadline(claim_no, policy_days=14):
    """Extract only an explicitly dated recording referring to the authorized claim."""
    month_names="January February March April May June July August September October November December".lower().split()
    for p in (DATA_DIR/"documents").rglob("*.wav"):
        tr=read_transcript(p)
        if not tr:continue
        t=" ".join(s["text"] for s in tr["segments"])
        # Recognize claim number spoken with spacing/punctuation, but not an unrelated recording.
        normalized=re.sub(r"[^a-z0-9]","",t.lower())
        wanted=re.sub(r"[^a-z0-9]","",claim_no.lower())
        if wanted not in normalized:continue
        m=re.search(r"\b(\d{1,2})(?:st|nd|rd|th)?\s+(?:of\s+)?("+"|".join(month_names)+r")\s*,?\s*(20\d\d)\b",t,re.I)
        alt=re.search(r"\b("+"|".join(month_names)+r")\s+(\d{1,2})(?:st|nd|rd|th)?\s*,?\s*(20\d\d)\b",t,re.I)
        try:
            d=date(int(m[3]),month_names.index(m[2].lower())+1,int(m[1])) if m else date(int(alt[3]),month_names.index(alt[1].lower())+1,int(alt[2])) if alt else None
        except ValueError:continue
        if not d or d>TODAY:continue
        return d,d+timedelta(days=policy_days),f"{p.name}, recorded call transcript (locally generated, hash verified)"
    return None

if __name__=="__main__":
    import argparse
    a=argparse.ArgumentParser();a.add_argument("--model-dir",required=True);args=a.parse_args()
    for p in sorted((DATA_DIR/"documents").rglob("*.wav")):
        print("Prepared:",transcribe(p,args.model_dir).name)
