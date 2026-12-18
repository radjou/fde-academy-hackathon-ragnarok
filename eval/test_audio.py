"""Tests on invented utterances, not participant scenario answers."""
import sys, unittest, tempfile, json
from pathlib import Path
from datetime import date
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"app"))
import audio

class AudioTest(unittest.TestCase):
    def test_explicit_date(self):
        self.assertEqual(audio.spoken_date("I registered the complaint on 7 February 2026."),date(2026,2,7))
    def test_missing_year_with_weekday(self):
        self.assertEqual(audio.spoken_date("I've logged your complaint on Friday, the 2nd of October."),date(2026,10,2))
    def test_reject_unsupported_dates(self):
        for text in ("The collision happened on 7 February 2026.", "I registered your complaint on 7 February.", "I registered your complaint on Tuesday 7 February 2026."):
            self.assertIsNone(audio.spoken_date(text))
    def test_hash_and_claim_binding(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            source=root/"documents"/"recording.wav"
            source.parent.mkdir()
            source.write_bytes(b"unit test audio placeholder")
            cache=root/"cache";cache.mkdir()
            sha=audio.digest(source)
            transcript={"source":source.name,"sha256":sha,"segments":[{"text":"Claim number CL 26-9999999. I registered your complaint on 7 February 2026."}]}
            (cache/f"{sha}.json").write_text(json.dumps(transcript))
            with patch.object(audio,"DATA_DIR",root),patch.object(audio,"cache_dir",return_value=cache):
                self.assertEqual(audio.call_deadline("CL-26-9999999",14)[:2],(date(2026,2,7),date(2026,2,21)))
                self.assertIsNone(audio.call_deadline("CL-26-9999998",14))
                source.write_bytes(b"changed")
                self.assertIsNone(audio.call_deadline("CL-26-9999999",14))

if __name__=="__main__":unittest.main()
