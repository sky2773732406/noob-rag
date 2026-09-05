"""评估脚本：对 golden 问答集跑检索 + 生成，计算两层指标

第1层 检索评估：关键词命中率（Recall@k）—— 判断"找得对不对"
第2层 生成评估：LLM-as-judge 打忠实度/相关性分 —— 判断"答得好不好"
"""
import sys, pathlib, json
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from src.retriever_faiss import retrieve
# from src.hybrid_retriever import retrieve_hybrid as retrieve
from src.generator import generate_answer
from src.config import TOP_K, GOLDEN_FILE,EVAL_RESULTS_FILE


def load_golden():
    """加载 golden 问答集"""
    return json.loads(GOLDEN_FILE.read_text(encoding="utf-8"))


# ---------- 第1层：检索评估 ----------

def evaluate_retrieval(golden, top_k=TOP_K):
    """对每题检索，判断答案信息是否出现在检索上下文（拼接后）"""
    results = []
    for item in golden:
        q = item["question"]
        chunks = retrieve(q, top_k=top_k)
        # 关键修复1：把 top-k 块拼接成"检索上下文"再匹配（解决跨块问题）
        context = " ".join(c["text"] for c in chunks)

        # 关键修复2：用"答案里的数字"做宽松匹配（解决格式/单位不一致）
        import re
        ans = item["golden_answer"]
        nums = re.findall(r"\d+\.?\d*", ans)
        if nums:
            # fact 题：数字子串匹配
            hit = any(n in context for n in nums)
        else:
            # summary 题：关键词宽松匹配（任一关键词前6字出现在上下文）
            kws = item.get("keywords", [])
            hit = any(kw[:6] in context for kw in kws) if kws else False

        results.append({
            "question": q,
            "type": item["type"],
            "hit": hit,
            "top_sources": [c["source"] for c in chunks[:3]],
        })
    return results

# ---------- 第2层：生成评估（LLM-as-judge） ----------

def judge_answer(question, golden_answer, generated, chunks):
    """让 DeepSeek 当裁判，给回答打忠实度/相关性分（0-10）"""
    context = "\n".join(c["text"][:200] for c in chunks[:3])
    prompt = f"""你是严格的评分员。请根据给定资料，给 AI 回答打分（0-10 分整数）。

【忠实度 faithfulness】回答是否只基于资料、无编造？
【相关性 relevance】回答是否切题并完整回答用户问题？

资料片段：
{context}

用户问题：{question}
标准答案参考：{golden_answer}

AI 回答：
{generated}

只输出 JSON：{{"faithfulness": 分数, "relevance": 分数, "reason": "一句话理由"}}"""

    from src.generator import get_llm
    llm = get_llm()
    resp = llm.invoke(prompt).content
    # 解析 JSON（可能带 ```json 包裹）
    resp = resp.strip().strip("`")
    if resp.startswith("json"):
        resp = resp[4:]
    import json as _json
    try:
        return _json.loads(resp)
    except Exception:
        return {"faithfulness": 0, "relevance": 0, "reason": f"解析失败: {resp[:50]}"}


def evaluate_generation(golden, retrieval_results=None, top_k=TOP_K):
    """对每题生成回答 + 打分"""
    results = []
    for item in golden:   # 不再 zip 外部结果
        q = item["question"]
        chunks = retrieve(q, top_k=top_k)
        try:
            answer = generate_answer(q, chunks)
        except Exception as e:
            answer = f"[生成失败] {e}"
        scores = judge_answer(q, item["golden_answer"], answer, chunks)
        results.append({
            "question": q,
            "type": item["type"],
            "answer": answer,
            "faithfulness": scores.get("faithfulness", 0),
            "relevance": scores.get("relevance", 0),
            "reason": scores.get("reason", ""),
        })
    return results

if __name__ == "__main__":
    golden = load_golden()
    print(f"加载 golden 集：{len(golden)} 题\n")

    print("== 第1层：检索评估 ==")
    ret_results = evaluate_retrieval(golden)
    hit_count = sum(r["hit"] for r in ret_results)
    print(f"检索命中率 (Recall@{TOP_K}): {hit_count}/{len(golden)} = {hit_count/len(golden):.1%}")
    # 分题型
    for t in ["fact", "summary"]:
        sub = [r for r in ret_results if r["type"] == t]
        if sub:
            h = sum(r["hit"] for r in sub)
            print(f"  [{t}] {h}/{len(sub)} = {h/len(sub):.1%}")

    print("\n== 第2层：生成评估（LLM-as-judge）==")
    gen_results = evaluate_generation(golden, ret_results)
    avg_f = sum(r["faithfulness"] for r in gen_results) / len(gen_results)
    avg_r = sum(r["relevance"] for r in gen_results) / len(gen_results)
    print(f"平均忠实度: {avg_f:.2f}/10")
    print(f"平均相关性: {avg_r:.2f}/10")

    # 保存结果
    output = {"retrieval": ret_results, "generation": gen_results,
              "summary": {"hit_rate": hit_count/len(golden), "avg_faithfulness": avg_f, "avg_relevance": avg_r}}
    EVAL_RESULTS_FILE.write_text(json.dumps(output, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\n结果已保存: {EVAL_RESULTS_FILE}")
