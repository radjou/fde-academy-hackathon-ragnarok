"""Clause-scoped lexical + character n-gram hybrid retrieval; optional embeddings."""
import math,re,os
from collections import Counter
from ingestion import load_index
from domain import WORDING
STOP=set("a an the of to for is in on and what how will can my i am from it does or be with that".split())
def tokens(t):return [s for s in re.findall(r"[a-z0-9]+",t.lower()) if s not in STOP]
class Retriever:
    def __init__(self):
        self.chunks=load_index()
        self.freq=[Counter(tokens(c.text+" "+c.file+" "+c.locator)) for c in self.chunks]
        self.lengths=[sum(f.values()) for f in self.freq]
        self.avg=sum(self.lengths)/max(1,len(self.lengths))
        self.df=Counter(k for f in self.freq for k in f)
        try:
            from sklearn.feature_extraction.text import TfidfVectorizer
            self.vectorizer=TfidfVectorizer(analyzer="char_wb",ngram_range=(3,5),min_df=2)
            self.matrix=self.vectorizer.fit_transform([c.text for c in self.chunks])
        except (ImportError,ValueError):self.vectorizer=None
        self.encoder=None
        if os.getenv("BGE_ONNX_DIR"):
            try:
                from embedding import BGEEncoder,cached_embeddings
                self.encoder=BGEEncoder(os.environ["BGE_ONNX_DIR"])
                self.embeddings=cached_embeddings(self.encoder,os.environ["BGE_ONNX_DIR"],self.chunks)
            except Exception:self.encoder=None
        elif os.getenv("EMBEDDING_MODEL_DIR"):
            try:
                from sentence_transformers import SentenceTransformer
                self.encoder=SentenceTransformer(os.environ["EMBEDDING_MODEL_DIR"],local_files_only=True,device="cpu")
                self.embeddings=self.encoder.encode([c.text for c in self.chunks],normalize_embeddings=True,show_progress_bar=False)
            except Exception:self.encoder=None
    def search(self,q,version=None,limit=6,files=None,hybrid=True,dense_enabled=True):
        terms=tokens(q);n=len(self.chunks)
        def bm(i):
            f=self.freq[i];return sum(math.log(1+(n-self.df[t]+.5)/(self.df[t]+.5))*f[t]*2.2/(f[t]+1.2*(.25+.75*self.lengths[i]/max(1,self.avg))) for t in set(terms) if f[t])
        valid=[i for i,c in enumerate(self.chunks) if not c.restricted and (not version or not c.version or c.version==version) and (not files or any(f in c.file for f in files))]
        ranks=sorted(valid,key=bm,reverse=True)
        if not hybrid or not self.vectorizer:return [self.chunks[i] for i in ranks[:limit] if bm(i)>0]
        sim=(self.matrix @ self.vectorizer.transform([q]).T).toarray().ravel()
        r2=sorted(valid,key=lambda i:sim[i],reverse=True)
        scores=Counter()
        routes=[ranks[:50],r2[:50]]
        if self.encoder is not None and dense_enabled:
            query_text=("Represent this sentence for searching relevant passages: "+q) if os.getenv("BGE_ONNX_DIR") else q
            dense=self.embeddings @ self.encoder.encode([query_text],normalize_embeddings=True)[0]
            routes.append(sorted(valid,key=lambda i:dense[i],reverse=True)[:50])
        for r in routes:
            for pos,i in enumerate(r):scores[i]+=1/(60+pos+1)
        ranked=sorted(scores,key=lambda i:(scores[i],self.chunks[i].authority),reverse=True)
        return [self.chunks[i] for i in ranked[:limit] if bm(i)>0 or sim[i]>.05 or (self.encoder is not None and dense_enabled and dense[i]>.35)]
