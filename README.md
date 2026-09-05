# RAG 知识库问答系统

基于2026年第十一届数维杯大学生数学建模挑战赛 B 题数据集（857+ 份政府工作报告）构建的 RAG 知识库问答系统，支持语义检索 + 生成式问答 + 引用溯源 + 科学评估。

## 技术栈

| 组件 | 选型 | 说明 |
| --- | --- | --- |
| 核心链路（加载/切块/嵌入/检索/评估） | **自定义实现**（AI 辅助编码，本人负责设计/Review） | 可控、可评估、可优化，便于参数实验 |
| LLM 调用 | **LangChain (ChatOpenAI)** + DeepSeek API | 仅用 LangChain 的 LLM 封装，接入 deepseek-chat |
| 向量库 | **FAISS** (IndexFlatIP) | 工业标准，稳定性优于 Chroma（曾遇 HNSW 写入 bug） |
| 嵌入模型 | **bge-m3** (本地, fp16) | ModelScope 下载，RTX 3050 上 fp16 提速 3.5 倍 |
| UI | **Streamlit** | 聊天 + 引用溯源 |
| 评估 | golden 问答集 + LLM-as-judge | 检索命中率 + 忠实度/相关性评分 |

## 数据管线

```
data/raw (857+ 文件) → 切块 (chunker.py) → chunks.json (34,430 块)
    → 嵌入 (embedder.py, bge-m3 fp16) → FAISS 索引 (vectors.index)
    → 检索 (retriever_faiss.py) → 生成 (generator.py, DeepSeek) → Streamlit UI
```

## ⚠️ 项目规范（必须遵守）

1. **路径一律从 `src/config.py` 引用**，禁止在脚本里写相对路径或硬编码路径。所有路径常量集中在 config.py。
2. **超过一行的 Python 一律写成 `.py` 文件运行**，不要塞进命令行（避免引号转义地狱）。
3. **竞赛数据不进 git**（`data/raw`、`data/processed` 已 gitignore），README 注明数据来源即可。
4. **API Key 只放 `.env`**，绝不允许进 git。

## 快速开始

```bash
# 1. 创建环境并安装依赖
python -m venv rag-summer
rag-summer\Scripts\activate
pip install -r requirements.txt
# torch 需手动装 CUDA 版（见 requirements.txt 注释）

# 2. 配置密钥
cp .env.example .env  # 填入 DEEPSEEK_API_KEY

# 3. 准备数据（放到 data/raw/，格式: txt/docx/pdf）
python scripts/chunk_all.py        # 切块 → data/processed/chunks.json
python scripts/build_index_faiss.py # 嵌入 → FAISS 索引

# 4. 启动聊天界面
python -m streamlit run dashboard/app.py
```

## 评估

```bash
python eval/run_eval_retrieval.py   # 检索命中率 (Recall@k)
python eval/run_eval_generation.py  # 生成评估 (LLM-as-judge)
```

## 评估结果

```markdown
| 指标 | 数值 |
| --- | --- |
| 检索命中率 Recall@10 | **64.0%**（fact 72.9% / summary 43.3%）· 2026-08-29 重跑，见 `FIX_LOG.md` 对比 |
| 生成质量（LLM-as-judge） | 忠实度 **6.61**/10 · 相关性 **3.98**/10 · 同日重跑 |
| 语料规模 | 857 份文件 → 34,430 切片 |

### 优化历程
52% → 58%（top_k 5→10）→ 59%（混合检索实验）→ 65%（评估标准修正）
最终生产配置：chunk=500 / overlap=50 / 纯语义 FAISS（混合检索与上下文压缩经实验验证后未采用）
```

> 注：上表为本轮重跑实测（逐题明细已落盘 `eval/eval_results.json`；历史值与差异分析见 `FIX_LOG.md`）。

## 踩坑记录（问题与解法）

- **Chroma HNSW 在 Windows 上写入不稳定**（`Error loading hnsw index`）→ 换 FAISS 根治
- **bge-m3 fp32 在 4GB 显存上吞吐仅 15 条/秒** → fp16 + batch=32 提升到 54 条/秒
- **base 环境 python 进程抢占 GPU** → 用 tasklist/wmic 排查残留进程
- **相对路径导致找不到文件** → 统一用 `src/config.py` 的绝对路径
- **评估结果未落盘**（只有 README 汇总数，无逐题明细）→ 重跑评估并将 `eval/eval_results.json` 入库（见 `FIX_LOG.md`）

## 数据来源

2026年第十一届数维杯大学生数学建模挑战赛（春季赛）B 题官方数据集（政府工作报告等）。竞赛数据不随仓库分发。