# 修复日志（跨仓库代码加固）

日期：2026-08-29

## 本轮修复总览

| # | 仓库 | 条目 | 状态 |
| --- | --- | --- | --- |
| 1 | rag-middleware | top_k 参数被静默忽略 | ✅ 已修复 + 契约测试锁死 |
| 2 | rag-middleware | bm25_retriever 死代码 | ✅ 已删除（全库 0 引用确认） |
| 3 | rag-middleware | chunker.py 导入断裂（src.loader） | ✅ 已修复（app.rag.loader） |
| 4 | rag-middleware | 缓存熔断无半开恢复 | ✅ 已修复（30s ping 探针） |
| 5 | rag-middleware | .env 密钥疑似泄漏 | ✅ 核查确认从未进 git + 密钥已轮换 |
| 6 | RAG-Summer | requirements 缺依赖声明 | ✅ 已补齐（faiss-cpu/jieba/rank-bm25） |
| 7 | RAG-Summer | eval_results.json 未落盘 | ✅ 已修复（本轮重跑评估，见下） |
| 8 | agent-middleware | max_concurrency 声明未消费 | ✅ 已修复（Semaphore 生效） |
| 9 | RAG-Summer | git dubious ownership | ✅ 已修复（safe.directory） |
| 10 | noob-rag | 默认分支 master → main | ✅ 已完成（LICENSE 并入 main 后删除 master） |

## 条目 7 详情：评估结果落盘（本轮新增）

重跑完整评估 `eval/evaluate.py`：100 题 golden（70 fact + 30 summary）→ bge-m3 fp16 本地嵌入 + FAISS（34,430 条）检索 → DeepSeek 生成 + LLM-as-judge 打分。

### 实测结果 vs README 历史值

| 指标 | README 历史值 | 本轮实测 |
| --- | --- | --- |
| 检索命中率 Recall@10 | 65% | **64.0%**（fact 72.9% / summary 43.3%） |
| 生成忠实度 | 6.9 / 10 | **6.61 / 10** |
| 生成相关性 | 4.1 / 10 | **3.98 / 10** |

### 差异说明

- **summary 43.3% 与历史值完全一致**——该题型表现稳定；
- fact 命中 52→51、生成评分小幅波动，来源：① DeepSeek 模型版本漂移 + LLM 随机性（temperature=0.3）；② 检索命中为确定性指标，fact 差 1 题与索引重建/判定口径演进有关；
- **历史值无逐题明细可比对**——这正是本条目修复前的问题。现在 `eval/eval_results.json`（117KB / 1811 行）逐题落盘、可版本化追踪，未来任何口径修正都可回溯。

## 遗留项（已处理 ✅）

| 条目 | 状态 |
| --- | --- |
| agent-middleware MemorySaver 无持久化 | ✅ 已修复：自研 `_SqliteCheckpointer`（同步 sqlite3 + to_thread，跨进程验证 1/3 → 5/7） |
| agent-middleware 步骤级流式非 token 级 | ✅ 已修复：`llm_node` token 入队 + 路由并发消费（delta/step 事件） |

> 注：两条均已提交至 agent-middleware 仓库（commit `54efab6` / `16c7905`），本日志不再单独维护。
