"""BM25 关键词检索器：精确匹配“省/年/数字”，弥补语义检索短板"""
import sys,pathlib,json,pickle
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))

import jieba
from rank_bm25 import BM25Okapi
from src.config import  TOP_K, CHUNKS_FILE,PROCESSED_DIR

import os
mtime = os.path.getmtime(CHUNKS_FILE)
BM25_CACHE = PROCESSED_DIR / f"bm25_cache_{int(mtime)}.pkl"#持久化

_bm25 = None
_corpus = None

def _tokenize(text):
    """中文分词（jieba精确模式）"""
    return list(jieba.cut(text))

def load_bm25():
    """加载 BM25 索引：优先从磁盘缓存，否则构建并保存"""
    global _bm25, _corpus
    if _bm25 is None:
        if BM25_CACHE.exists():
            print("加载 BM25 缓存...")
            with open(BM25_CACHE, "rb") as f:
                _bm25, _corpus = pickle.load(f)
            print(f"BM25 缓存加载完成: {len(_corpus)} 块")
        else:
            print("构建 BM25 索引...")
            chunks = json.loads(CHUNKS_FILE.read_text(encoding="utf-8"))
            _corpus = [(c["text"], c["source"], c["chunk_index"]) for c in chunks]
            tokenized = [_tokenize(t) for t, _, _ in _corpus]
            _bm25 = BM25Okapi(tokenized)
            with open(BM25_CACHE, "wb") as f:
                pickle.dump((_bm25, _corpus), f)
            print(f"BM25 索引构建完成并缓存: {len(_corpus)} 块")
    return _bm25, _corpus

def retrieve_bm25(query,top_k=TOP_K):
    """BM25检索：返回top-k块（带来源+分数转距离）"""
    bm25,corpus = load_bm25()
    scores = bm25.get_scores(_tokenize(query))
    top_indices = sorted(range(len(scores)),key=lambda i:scores[i],reverse=True)[:top_k]
    results = []
    for idx in top_indices:
        text,source,chunk_index = corpus[idx]
        results.append({
            "text":text,
            "source":source,
            "chunk_index":chunk_index,
            "distance":1.0 / (scores[idx]+1e-6)
        })
    return results





























