"""混合检索：语义检索（FAISS）+关键词检索（BM25）结果合并"""
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))

from src.config import TOP_K,SEMANTIC_WEIGHT,BM25_WEIGHT
from src.retriever_faiss import retrieve as retrieve_semantic
from src.bm25_retriever import retrieve_bm25

def _merge(dedup_key,*lists):
    """合并多个结果列表，按来源查重，保留首次出现顺序"""
    seen = set()
    merged = []
    for lst in lists:
        for item in lst:
            key = dedup_key
            if key not in seen:
                seen.add(key)
                merged.append(item)
    return merged

def retrieve_hybrid(query, top_k=TOP_K, semantic_weight=SEMANTIC_WEIGHT, bm25_weight=BM25_WEIGHT):
    """
    混合检索：语义 + BM25 结果加权融合排序。
    """
    sem_results = retrieve_semantic(query, top_k=max(top_k * 2, 20))   # 多取一些候选
    bm25_results = retrieve_bm25(query, top_k=max(top_k * 2, 20))

    # 用 (source, chunk_index) 合并，记录每个块的两种分数
    scores = {}  # key -> {"sem": 距离, "bm25": 分数, "item": 块}
    for r in sem_results:
        key = (r["source"], r["chunk_index"])
        scores[key] = {"sem": r["distance"], "bm25": None, "item": r}
    for r in bm25_results:
        key = (r["source"], r["chunk_index"])
        if key in scores:
            scores[key]["bm25"] = r["distance"]
        else:
            scores[key] = {"sem": None, "bm25": r["distance"], "item": r}

    # 归一化融合：两边的 distance 都是"越小越相关"，取加权最小值
    # 只有一种分数的块，用另一种的默认大值（惩罚）
    PENALTY = 10.0
    fused = []
    for key, v in scores.items():
        sem_d = v["sem"] if v["sem"] is not None else PENALTY
        bm25_d = v["bm25"] if v["bm25"] is not None else PENALTY
        fused_score = (semantic_weight * sem_d + bm25_weight * bm25_d) / (semantic_weight + bm25_weight)
        fused.append((fused_score, v["item"]))

    # 按融合分数升序（越小越相关）
    fused.sort(key=lambda x: x[0])
    return [item for _, item in fused[:top_k]]