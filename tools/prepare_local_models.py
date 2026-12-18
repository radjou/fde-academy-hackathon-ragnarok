"""Fetch public model weights only; no participant material is uploaded."""
import argparse
from pathlib import Path

def main():
    from huggingface_hub import snapshot_download
    p=argparse.ArgumentParser()
    p.add_argument("--root",type=Path,default=Path("models"))
    p.add_argument("--asr",action="store_true")
    p.add_argument("--dense",action="store_true")
    p.add_argument("--llm",action="store_true")
    a=p.parse_args()
    if not any((a.asr,a.dense,a.llm)):p.error("Select --asr, --dense or --llm")
    if a.asr:
        snapshot_download(repo_id="Systran/faster-whisper-base.en",local_dir=a.root/"whisper-base-en",
            allow_patterns=["config.json","tokenizer.json","vocabulary.txt","model.bin"])
    if a.dense:
        # The local encoder expects model.onnx at the root.
        d=a.root/"bge-small-en"
        snapshot_download(repo_id="BAAI/bge-small-en-v1.5",local_dir=d,
            allow_patterns=["onnx/model.onnx","tokenizer.json"])
        (d/"onnx/model.onnx").replace(d/"model.onnx")
    if a.llm:
        snapshot_download(repo_id="jncraton/Qwen2.5-0.5B-Instruct-ct2-int8",local_dir=a.root/"qwen-0.5b-ct2",
            allow_patterns=["config.json","generation_config.json","tokenizer.json","tokenizer_config.json","vocabulary.json","model.bin"])
if __name__=="__main__":main()
