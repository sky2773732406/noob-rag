"""统一路径配置：所有模块从这里取路径，避免相对路径坑"""
import pathlib

#项目根目录(config.py的上一级)
PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[1]

DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
CHROMA_DIR = DATA_DIR / "chroma_db"
CHUNKS_FILE = PROCESSED_DIR / "chunks.json"
SPLIT_DIR = PROCESSED_DIR / "chunks_split"
MODELS_DIR = PROJECT_ROOT / "models"
REPORTS_DIR = PROJECT_ROOT / "reports"
EVAL_DIR = PROJECT_ROOT / "eval"
GOLDEN_FILE = EVAL_DIR / "golden_qa.json"
FAISS_INDEX_FILE = PROCESSED_DIR / "vectors.index"
META_FILE = PROCESSED_DIR / "vectors_meta.pkl"
EVAL_RESULTS_FILE = EVAL_DIR / "eval_results.json"

# ---- 检索/生成参数 ----
TOP_K = 10               # 检索返回块数
EMBED_BATCH_SIZE = 32    # 嵌入批次（4GB 显存最优）

# ---- 混合检索参数 ----
SEMANTIC_WEIGHT = 2.0   # 语义检索权重
BM25_WEIGHT = 1.0       # BM25 检索权重

# ---- 切块参数 ----
CHUNK_SIZE = 500         # 固定切块长度
OVERLAP = 0              # 重叠
MIN_CHUNK_LEN = 50       # 最短块长（不足并入前块）

# ---- LLM 参数 ----
LLM_MODEL = "deepseek-chat"
LLM_TEMPERATURE = 0.3

#———— 生产时真正使用到的参数————
PROD_CHUNK_SIZE = 500
PROD_OVERLAP = 50   # 生产切块用 50 重叠（比默认 0 更好，保留上下文）
PROD_MIN_CHUNK_LEN = 50