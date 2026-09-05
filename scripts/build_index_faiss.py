# scripts/build_index_faiss.py
"""FAISS 向量化入库：把 chunks.json 嵌入，存成 FAISS 索引 + 元数据"""
import sys, pathlib, json, pickle
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import faiss
import numpy as np
from src.embedder import embed_texts
from src.config import PROCESSED_DIR,CHUNKS_FILE,FAISS_INDEX_FILE,META_FILE


BATCH_SIZE = 128

# 1. 加载块
chunks = json.loads(CHUNKS_FILE.read_text(encoding="utf-8"))
print(f"已加载 {len(chunks)} 块")

# 2. 分批嵌入
all_vectors = []
all_meta = []  # 每个向量对应的 (source, chunk_index)
for i in range(0, len(chunks), BATCH_SIZE):
    batch = chunks[i:i + BATCH_SIZE]
    texts = [c["text"] for c in batch]
    vectors = embed_texts(texts)  # 每批 128 条
    all_vectors.extend(vectors)
    all_meta.extend([{"source": c["source"], "chunk_index": c["chunk_index"], "text": c["text"]} for c in batch])
    if (i // BATCH_SIZE + 1) % 10 == 0:
        print(f"已嵌入 {i + len(batch)} / {len(chunks)}")

# 3. 建 FAISS 索引（IndexFlatIP = 内积，配合归一化=余弦相似度）
dim = len(all_vectors[0])
matrix = np.array(all_vectors, dtype="float32")
index = faiss.IndexFlatIP(dim)
index.add(matrix)  # 全部向量加入
print(f"索引构建完成: {index.ntotal} 条向量, 维度 {dim}")

# 4.保存索引 + 元数据（FAISS 对中文路径支持差，先写英文临时路径再移动）
import tempfile, shutil
tmp_dir = pathlib.Path(tempfile.gettempdir())  # C:\Users\...\AppData\Local\Temp
tmp_index = tmp_dir / "vectors.index"
tmp_meta = tmp_dir / "vectors_meta.pkl"

faiss.write_index(index, str(tmp_index))
with open(tmp_meta, "wb") as f:
    pickle.dump(all_meta, f)

# 移动到项目目录
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
shutil.move(str(tmp_index), str(FAISS_INDEX_FILE))
shutil.move(str(tmp_meta), str(META_FILE))
print(f"已保存: {FAISS_INDEX_FILE.name} + {META_FILE.name}")