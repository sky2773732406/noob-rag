"""嵌入器：使用本地bge-m3模型把文本转换为向量"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from sentence_transformers import SentenceTransformer
from src.config import MODELS_DIR, EMBED_BATCH_SIZE

# 模型路径：从 config 引用（绝对路径，避免相对路径坑）
MODEL_PATH = MODELS_DIR / "models" / "BAAI--bge-m3" / "snapshots" / "master"

# 防止 sentence-transformers 派生多余的 python 子进程（会误用 base 环境）
import os
os.environ["TOKENIZERS_PARALLELISM"] = "false"

_model = None

def get_model():
    global _model
    if _model is None:
        print("加载 bge-m3 模型 (fp16)...")
        _model = SentenceTransformer(str(MODEL_PATH), device="cuda",
                                     model_kwargs={"dtype": "float16"})
    return _model

def embed_texts(text):
    """把一批文本转换成向量列表"""
    model = get_model()
    vectors = model.encode(text, normalize_embeddings=True, batch_size=EMBED_BATCH_SIZE)
    return vectors.tolist()  # 转成列表，方便json序列化

def embed_query(text):
    """把单个查询文本转换为向量"""
    model = get_model()
    vector = model.encode([text], normalize_embeddings=True)
    return vector[0].tolist()  # 返回单个向量























