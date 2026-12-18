"""CPU-only local BGE ONNX encoder; no private content is transmitted."""
from pathlib import Path
import hashlib, os
import numpy as np

class BGEEncoder:
    def __init__(self, model_dir):
        import onnxruntime as ort
        from tokenizers import Tokenizer
        root=Path(model_dir)
        opts=ort.SessionOptions()
        opts.intra_op_num_threads=4
        opts.inter_op_num_threads=1
        self.session=ort.InferenceSession(str(root/"model.onnx"),sess_options=opts,providers=["CPUExecutionProvider"])
        self.names={x.name for x in self.session.get_inputs()}
        self.tokenizer=Tokenizer.from_file(str(root/"tokenizer.json"))
        self.tokenizer.enable_truncation(max_length=256)
        self.tokenizer.enable_padding()
    def encode(self, texts, normalize_embeddings=True, show_progress_bar=False):
        if not texts:return np.empty((0,384),dtype=np.float32)
        result=[]
        for start in range(0,len(texts),16):
            batch=self.tokenizer.encode_batch(texts[start:start+16])
            values={"input_ids":np.array([x.ids for x in batch],dtype=np.int64),
                    "attention_mask":np.array([x.attention_mask for x in batch],dtype=np.int64),
                    "token_type_ids":np.array([x.type_ids for x in batch],dtype=np.int64)}
            output=self.session.run(None,{k:v for k,v in values.items() if k in self.names})[0]
            pooled=output[:,0,:] if output.ndim==3 else output
            if normalize_embeddings:pooled=pooled/np.maximum(np.linalg.norm(pooled,axis=1,keepdims=True),1e-12)
            result.append(pooled)
        return np.concatenate(result)

def cached_embeddings(encoder,model_dir,chunks):
    """Cache only local embeddings against the actual model and source texts."""
    root=Path(model_dir)
    h=hashlib.sha256(b"lanesure-bge-cls-v1")
    for p in (root/"model.onnx",root/"tokenizer.json"):
        with p.open("rb") as f:
            for block in iter(lambda:f.read(1024*1024),b""):h.update(block)
    for c in chunks:
        h.update(c.source.encode())
        h.update(c.text.encode())
        h.update(b"\x00")
    base=Path(os.getenv("INDEX_CACHE",Path(__file__).resolve().parent.parent/".cache"))
    base.mkdir(parents=True,exist_ok=True)
    dest=base/(h.hexdigest()+".npy")
    try:
        arr=np.load(dest,allow_pickle=False)
        if arr.shape==(len(chunks),384) and np.isfinite(arr).all():return arr
    except (OSError,ValueError):pass
    arr=encoder.encode([c.text for c in chunks])
    tmp=dest.with_name(dest.name+f".{os.getpid()}.tmp")
    with tmp.open("wb") as f:np.save(f,arr,allow_pickle=False)
    tmp.replace(dest)
    return arr
