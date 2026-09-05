
import sys; sys.path.insert(0,'.')
from src.hybrid_retriever import retrieve_hybrid
from eval.evaluate import load_golden
g = load_golden()
for sw, bw in [(2,1), (3,1), (1,2), (1,3)]:
    hits = 0
    for item in g:
        chunks = retrieve_hybrid(item['question'], top_k=10, semantic_weight=sw, bm25_weight=bw)
        kws = item.get('keywords', [item['golden_answer'][:10]])
        if any(kw in c['text'] for kw in kws for c in chunks):
            hits += 1
    print(f'sem={sw} bm25={bw}: {hits}/100 = {hits}/{len(g)}')
