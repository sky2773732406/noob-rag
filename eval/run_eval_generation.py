# eval/run_eval_generation.py
"""生成评估试跑：前 20 题，LLM-as-judge 打分"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from eval.evaluate import load_golden, evaluate_generation

def main():
    golden = load_golden()
    print(f"生成评估试跑：前 {len(golden)} 题")
    results = evaluate_generation(golden)

    for x in results:
        print(f"  {x['question'][:35]}")
        print(f"    忠实度: {x['faithfulness']}/10  相关性: {x['relevance']}/10  理由: {x['reason'][:40]}")

    avg_f = sum(x["faithfulness"] for x in results) / len(results)
    avg_r = sum(x["relevance"] for x in results) / len(results)
    print(f"\n平均: 忠实度 {avg_f:.1f}  相关性 {avg_r:.1f}")

if __name__ == "__main__":
    main()