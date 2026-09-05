# eval/find_keyword_mismatch.py
"""找出"检索命中但关键词判定 miss"的题——关键词需要校正"""
import sys, pathlib, json, re
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from src.config import GOLDEN_FILE
from src.hybrid_retriever import retrieve_hybrid

data = json.loads(GOLDEN_FILE.read_text(encoding="utf-8"))

for item in data:
    q = item["question"]
    chunks = retrieve_hybrid(q, top_k=10)
    joined = " ".join(c["text"] for c in chunks)
    # 检查答案里的关键数字是否在检索结果里
    nums = re.findall(r"[\d.]+[万亿]?", item["golden_answer"])
    hit_by_num = any(n in joined for n in nums)
    # 检查原 keywords 是否命中
    hit_by_kw = any(kw in joined for kw in item.get("keywords", []))
    if hit_by_num and not hit_by_kw:
        print(f"❌ 关键词需校正: {q[:35]}")
        print(f"   答案数字: {nums}  (检索结果里有, 但 keywords 没判中)")
        print(f"   当前keywords: {item['keywords']}")
        print()