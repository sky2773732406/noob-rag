"""全量切块：把data/raw里的所有txt/docx/pdf切块后存到data/processed"""
import pathlib,sys,json
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))

from src.chunker import chunk_document
from src.config import PROD_CHUNK_SIZE, PROD_OVERLAP, PROD_MIN_CHUNK_LEN, RAW_DIR, PROCESSED_DIR, CHUNKS_FILE

PROCESSED_DIR.mkdir(parents=True,exist_ok=True)


#收集所有支持的文件
files = sorted([p for p in RAW_DIR.iterdir() if p.suffix.lower() in {".txt",".docx",".pdf"}])
print(f"发现 {len(files)} 个文件，开始切块...")

all_chunks = []
for f in files:
    try:
        chunks = chunk_document(f, strategy="fixed", chunk_size=PROD_CHUNK_SIZE, overlap=PROD_OVERLAP,
                                min_chunk_len=PROD_MIN_CHUNK_LEN)
        all_chunks.extend(chunks)
        print(f"{f.name}:{len(chunks)} 块")
    except Exception as e:
        print(f"{f.name}:失败 - {e}")

# 保存前清洗：去掉所有非法 surrogate 字符
def clean_text(s):
    return s.encode("utf-8", errors="ignore").decode("utf-8")

for chunk in all_chunks:
    chunk["text"] = clean_text(chunk["text"])

# 保存
with open(CHUNKS_FILE, "w", encoding="utf-8") as fp:
    json.dump(all_chunks, fp, ensure_ascii=False, indent=1)


