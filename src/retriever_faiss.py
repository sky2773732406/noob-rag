# src/retriever_faiss.py
"""FAISS 检索器：加载索引，查询返回 top-k + 来源"""
import sys, pathlib, pickle
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import faiss
import numpy as np
from src.embedder import embed_query
from src.config import PROCESSED_DIR

FAISS_INDEX_FILE = PROCESSED_DIR / "vectors.index"
META_FILE = PROCESSED_DIR / "vectors_meta.pkl"
from src.config import TOP_K


_index = None
_meta = None

def load_index():
    global _index, _meta
    if _index is None:
        # FAISS 对中文路径支持差：先复制到英文临时路径再读
        import tempfile, shutil
        tmp = pathlib.Path(tempfile.gettempdir()) / "vectors_index_tmp"
        shutil.copy(str(FAISS_INDEX_FILE), str(tmp))
        _index = faiss.read_index(str(tmp))
        with open(META_FILE, "rb") as f:
            _meta = pickle.load(f)
        print(f"已加载 FAISS 索引: {_index.ntotal} 条向量")
    return _index, _meta

def retrieve(query, top_k=TOP_K):
    """查询返回 top-k 块（带来源）"""
    index, meta = load_index()
    query_vec = np.array([embed_query(query)], dtype="float32")
    scores, ids = index.search(query_vec, top_k)
    results = []
    for score, idx in zip(scores[0], ids[0]):
        m = meta[idx]
        results.append({
            "text": m["text"],  # 元数据里没有原文，需要另查（见下）
            "source": m["source"],
            "chunk_index": m["chunk_index"],
            "distance": float(1 - score),  # 余弦距离 = 1 - 内积（归一化后）
        })
    return results