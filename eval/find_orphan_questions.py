# eval/find_orphan_questions.py
"""找出语料中找不到答案的 golden 题（评估噪声）"""
import sys, pathlib, json
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from src.config import PROJECT_ROOT
from src.loader import load_document

data = json.loads((PROJECT_ROOT / "eval" / "golden_qa.json").read_text(encoding="utf-8"))
RAW = PROJECT_ROOT / "data" / "raw"

print("加载全部语料...")
corpus = {}
for f in RAW.glob("*.txt"):
    corpus[f.name] = load_document(f)
for f in RAW.glob("*.docx"):
    corpus[f.name] = load_document(f)
for f in RAW.glob("*.pdf"):
    corpus[f.name] = load_document(f)
print(f"已加载 {len(corpus)} 个文件")

orphans = []
for item in data:
    found = False
    for kw in item.get("keywords", []):
        if any(kw in text for text in corpus.values()):
            found = True
            break
    if not found:
        orphans.append(item["question"])

print(f"\n找不到答案的题: {len(orphans)}/{len(data)}")
for q in orphans:
    print(f"  ❌ {q}")