"""生成器：把检索到的块 + 用户问题 交给 Deepseek，生成带引用的答案"""
import sys, pathlib,os

from src.config import LLM_MODEL, LLM_TEMPERATURE

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from dotenv import load_dotenv
load_dotenv()  # 加载 .env 文件中的环境变量

from langchain_openai import ChatOpenAI

# DeepSeek 是 OpenAI 兼容接口，改 base_url 即可
_llm = None

def get_llm():
    global _llm
    if _llm is None:
        _llm = ChatOpenAI(
            model=LLM_MODEL,
            api_key=os.getenv("DEEPSEEK_API_KEY"),
            base_url="https://api.deepseek.com",
            temperature=LLM_TEMPERATURE,
        )
    return _llm

def generate_answer(question, retrieved_chunks):
    """根据检索结果生成回答，并返回引用来源"""
    # 上下文压缩：大块只保留与问题相关的片段，减少生成噪声
    # chunks = _compress_context(question, retrieved_chunks)
    chunks = retrieved_chunks
    context = "\n\n".join(f"[片段{i+1} 来自 {c['source']}]\n{c['text']}" for i, c in enumerate(chunks))

    prompt = f"""你是一个政务知识库问答助手。请根据以下资料回答问题。
资料:
{context}

问题: {question}

要求：
1.只根据资料回答，资料中没有的信息不要编造。
2.回答中请标注引用来源，格式如 [1]、[2]
3.如果资料无法回答，明确说"资料中未找到相关信息"

回答："""

    llm = get_llm()
    answer = llm.invoke(prompt)  # 用新 API：invoke 替代 predict
    return answer.content


def _compress_context(question, chunks, max_chars=500):
    """上下文压缩：每个块只保留含问题关键词的句子，控制噪声。

    原理：检索返回的是大块（chunk=800），其中含大量与问题无关的内容。
    生成前先按问题关键词过滤句子，只留相关片段，提升忠实度。
    """
    import re
    # 提取问题关键词：数字 + 2字以上词组
    q_nums = re.findall(r"\d+", question)
    q_phrases = re.findall(r"[\u4e00-\u9fff]{2,6}", question)

    compressed = []
    for c in chunks:
        text = c["text"]
        # 按句子切分
        sentences = re.split(r"[。！？!?\n]", text)
        kept = []
        for s in sentences:
            s = s.strip()
            if not s:
                continue
            # 保留规则：含问题数字 或 含问题词组 或 句子较长（可能含答案）
            if any(n in s for n in q_nums) or any(p in s for p in q_phrases) or len(s) >= 40:
                kept.append(s)
        c_text = "".join(kept)[:max_chars]
        if c_text:
            compressed.append({**c, "text": c_text})
    return compressed if compressed else chunks  # 全被过滤则退回原块













































