""""向量化入库：把chunks.json里的块全部嵌入，写入Chrome向量库"""
import json
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))

import chromadb
from src.embedder import  embed_texts
from src.config import CHROMA_DIR, CHUNKS_FILE, SPLIT_DIR

#1.加载块
chunks = json.loads(CHUNKS_FILE.read_text(encoding="utf-8"))
print(f"已加载 {len(chunks)} 块")

# 自动分片：把 chunks.json 拆成小文件，避免一次全载入内存
def ensure_split(chunks, size=2000):
    if SPLIT_DIR.exists() and list(SPLIT_DIR.glob("part_*.json")):
        print("分片已存在，跳过拆分")
        return
    SPLIT_DIR.mkdir(parents=True, exist_ok=True)
    for i in range(0, len(chunks), size):
        part = chunks[i:i+size]
        (SPLIT_DIR / f"part_{i//size:03d}.json").write_text(
            json.dumps(part, ensure_ascii=False), encoding="utf-8")
    print(f"已拆分 {len(chunks)} 块 → {len(list(SPLIT_DIR.glob('part_*.json')))} 个分片")

ensure_split(chunks)

#2.分批向量化 + 入库 （避免内存爆炸）
BATCH_SIZE = 128
client = chromadb.PersistentClient(path=str(CHROMA_DIR))
collection = client.get_or_create_collection(name="gov_reports",metadata={"hnsw:space":"cosine"})#余弦相似度

parts = sorted(SPLIT_DIR.glob("part_*.json"))
print(f"发现 {len(parts)} 个分片文件")

for part_file in parts:
    chunks = json.loads(part_file.read_text(encoding="utf-8"))   # 每次只载入一个分片
    print(f"处理 {part_file.name}: {len(chunks)} 块")
    for i in range(0, len(chunks), BATCH_SIZE):
        batch = chunks[i:i + BATCH_SIZE]
        texts = [c["text"] for c in batch]
        ids = [f"chunk_{c['chunk_index']}_{part_file.stem}_{i + j}" for j, c in enumerate(batch)]
        metadatas = [{"source": c["source"], "chunk_index": c["chunk_index"]} for c in batch]
        vectors = embed_texts(texts)
        collection.add(ids=ids, embeddings=vectors, metadatas=metadatas, documents=texts)
    del chunks   # 处理完释放内存
    import gc; gc.collect()

print(f"完成:{collection.count()}条向量已入库，保存于 {CHROMA_DIR}")














