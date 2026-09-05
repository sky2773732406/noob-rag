# eval/run_eval_retrieval.py
"""跑检索评估：100 题 golden，计算命中率"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from eval.evaluate import load_golden, evaluate_retrieval
from src.config import TOP_K

def main():
    golden = load_golden()
    print(f"加载 golden 集: {len(golden)} 题")
    results = evaluate_retrieval(golden)

    hit = sum(r["hit"] for r in results)
    total = len(results)
    print(f"\n检索命中率 (Recall@{TOP_K}): {hit}/{total} = {hit/total:.1%}")

    # 分题型
    for t in ["fact", "summary"]:
        sub = [r for r in results if r["type"] == t]
        if sub:
            h = sum(r["hit"] for r in sub)
            print(f"  [{t}] {h}/{len(sub)} = {h/len(sub):.1%}")

    # 打印未命中的题（供分析）
    print("\n未命中示例（前10题）：")
    misses = [r for r in results if not r["hit"]][:10]
    for r in misses:
        print(f"  ❌ {r['question'][:40]}")

if __name__ == "__main__":
    main()