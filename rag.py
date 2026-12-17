"""BM25 retrieval over Kurinji Tiffin Service policy documents."""
import math, re, sys
from pathlib import Path

STOPWORDS = {"a", "an", "the", "is", "are", "was", "to", "of", "and", "or", "in", "on", "for", "my", "i", "me", "you", "your", "we", "our", "it", "this", "that", "do", "does", "what", "how", "can", "with", "be", "if", "at", "by", "from"}

def tokenize(text):
    return [w for w in re.findall(r"[a-z0-9]+", str(text).lower()) if w not in STOPWORDS]

def load_chunks(docs_dir="docs"):
    chunks=[]
    for path in sorted(Path(docs_dir).glob("*.md"), key=lambda p:p.name):
        text=path.read_text(encoding="utf-8")
        number=0
        for block in re.split(r"\n\s*\n", text):
            block=block.strip()
            if not block or block.startswith("#"):
                continue
            number+=1
            chunks.append({"id":f"{path.name}#{number}","source":path.name,"text":block})
    return chunks

class PolicySearch:
    def __init__(self, docs_dir="docs"):
        self.chunks=load_chunks(docs_dir)
        self.words=[tokenize(c['text']) for c in self.chunks]
        self.avgdl=(sum(map(len,self.words))/len(self.words)) if self.words else 0
    def search(self, query, k=3):
        q=list(dict.fromkeys(tokenize(query)))
        N=len(self.chunks); scored=[]
        if not N or not self.avgdl or k<=0: return []
        for chunk, words in zip(self.chunks,self.words):
            dl=len(words); score=0.0
            for w in q:
                tf=words.count(w)
                if not tf: continue
                df=sum(1 for doc in self.words if w in doc)
                idf=math.log(1+(N-df+0.5)/(df+0.5))
                score += idf*tf*(1.5+1)/(tf+1.5*(1-0.75+0.75*dl/self.avgdl))
            if score>0:
                scored.append({**chunk,"score":round(score,3)})
        scored.sort(key=lambda x:(-x['score'],x['id']))
        return scored[:k]

def main(argv=None):
    args=sys.argv[1:] if argv is None else argv
    if not args:
        print('Usage: python rag.py "<question>"',file=sys.stderr); return 1
    for hit in PolicySearch().search(" ".join(args)):
        print(f"{hit['score']:.3f} {hit['id']} {hit['text'][:70]}")
    return 0
if __name__=='__main__': raise SystemExit(main())
