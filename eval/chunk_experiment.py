# eval/chunk_experiment.py
"""切块参数实验：抽样 golden 涉及文件，控制变量扫描 chunk 参数"""
import sys, pathlib, json, re
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import faiss, numpy as np
from src.config import GOLDEN_FILE, RAW_DIR
from src.loader import load_document
from src.chunker import chunk_fixed
from src.embedder import embed_texts, get_model

# 1. 收集 golden 题涉及的文件（实验语料）
golden = json.loads(GOLDEN_FILE.read_text(encoding="utf-8"))
files = set()
for item in golden:
    src = item.get("source_file", "")
    if src:
        p = RAW_DIR / pathlib.Path(src).name
        if p.exists():
            files.add(p)
print(f"实验语料: {len(files)} 个文件")
texts_by_file = {f: load_document(f) for f in files}

def evaluate_with_params(chunk_size, overlap, min_len):
    """用指定切块参数构建临时索引并评估命中率"""
    # 切块
    all_chunks = []
    for f, text in texts_by_file.items():
        chunks = chunk_fixed(text, chunk_size, overlap, min_len)
        for i, c in enumerate(chunks):
            all_chunks.append({"text": c, "source": str(f), "chunk_index": i})
    # 嵌入 + 建临时 FAISS 索引
    vectors = embed_texts([c["text"] for c in all_chunks])
    matrix = np.array(vectors, dtype="float32")
    index = faiss.IndexFlatIP(len(matrix[0]))
    index.add(matrix)
    print(f"  [{chunk_size}/{overlap}/{min_len}] 嵌入 {len(all_chunks)} 块...")

    # 评估（与正式评估一致的判定逻辑）
    hits = 0
    for item in golden:
        q = item["question"]
        qv = np.array([embed_texts([q])[0]], dtype="float32")
        scores, ids = index.search(qv, 10)
        context = " ".join(all_chunks[i]["text"] for i in ids[0] if i >= 0)
        nums = re.findall(r"\d+\.?\d*", item["golden_answer"])
        if nums:
            hit = any(n in context for n in nums)
        else:
            kws = item.get("keywords", [])
            hit = any(kw[:6] in context for kw in kws) if kws else False
        hits += hit
    return hits / len(golden)

# # 2. 第一轮：扫 CHUNK_SIZE（固定 overlap=50, min=50）
# print("\n=== 第一轮: CHUNK_SIZE ===")
# for cs in [300, 500, 800, 1000]:
#     rate = evaluate_with_params(cs, 50, 50)
#     print(f"  chunk_size={cs}: 命中率 {rate:.1%}")

# print("\n=== 第二轮: OVERLAP (chunk=800) ===")
# for ov in [0, 50, 100]:
#     rate = evaluate_with_params(800, ov, 50)
#     print(f"  overlap={ov}: 命中率 {rate:.1%}")

print("\n=== 第三轮: MIN_CHUNK_LEN (chunk=800, overlap=50) ===")
for ml in [30, 50, 80]:
    rate = evaluate_with_params(800, 50, ml)
    print(f"  min_chunk_len={ml}: 命中率 {rate:.1%}")