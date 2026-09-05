# eval/check_retrieval_hits.py
"""检查指定题目的检索结果里是否包含答案数字"""
import sys, pathlib, json, re
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from src.config import PROJECT_ROOT
from src.retriever_faiss import retrieve

data = json.loads((PROJECT_ROOT / "eval" / "golden_qa.json").read_text(encoding="utf-8"))
TARGETS = ["B题数据集说明", "2020年辽宁省粮食产量", "2007年山东省全省生产总值"]

for item in data:
    if not any(t in item["question"] for t in TARGETS):
        continue
    q = item["question"]
    ans = item["golden_answer"]
    nums = re.findall(r"[\d.]+", ans)
    chunks = retrieve(q, top_k=5)
    print(f"问题: {q[:40]}")
    print(f"  答案数字: {nums}")
    for i, c in enumerate(chunks):
        hit = any(n in c["text"] for n in nums)
        print(f"  块{i+1}: {'✅命中' if hit else '   '} {c['source']}")
    print()