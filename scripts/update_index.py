"""增量入库：只把新增文档的块加入现有向量库（不用全量重建）"""

import sys,pathlib,json
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import chromadb
from src.embedder import embed_texts
from src.chunker import chunk_document
from src.config import CHROMA_DIR

COLLECTION_NAME = "gov_reports"

#要新增的文件
NEW_FILES = [
    pathlib.Path("data/raw/2026年第十一届数维杯大学生数学建模挑战赛（春季赛）B题.pdf"),
    pathlib.Path("data/raw/2026年第十一届数维杯大学生数学建模挑战赛（春季赛）B题数据集说明.pdf"),
]

client = chromadb.PersistentClient(path=str(CHROMA_DIR))
collection = client.get_collection(COLLECTION_NAME)
print(f"当前向量数：{collection.count()}")

for f in NEW_FILES:
    if not f.exists():
        print(f"跳过（不存在）:{f.name}")
        continue
    chunks = chunk_document(f,strategy="fixed",chunk_size=500,overlap=50)
    #用文件编号做ID前缀，避免与现有ID冲突
    texts = [c["text"]for c in chunks]
    ids = [f"new_{f.stem}_{c['chunk_index']}"for c in chunks]
    metadatas = [{"source":str(c["source"]),"chunk_index":c["chunk_index"]}for c in chunks]
    vectors = embed_texts(texts)
    collection.add(ids=ids,embeddings=vectors,documents=texts,metadatas=metadatas)
    print(f"已加入{f.name}:{len(chunks)}块")

print(f"更新后向量数:{collection.count()}")



























