"""切块策略：固定长度/重叠滑动/按段落"""

import sys, pathlib

from src.config import CHUNK_SIZE, OVERLAP, MIN_CHUNK_LEN

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

def chunk_fixed(text, chunk_size=CHUNK_SIZE, overlap=OVERLAP, min_chunk_len=MIN_CHUNK_LEN):
    """固定长度切块，每 chunk_size 个字符为一块，可加 overlap 重叠。

    参数:
        text: 输入文本
        chunk_size: 每块目标长度（字符数）
        overlap: 相邻块重叠长度，必须 < chunk_size
        min_chunk_len: 最短块长度，尾部不足该长度的块并入前一块
    返回:
        chunks: 字符串列表
    """
    if chunk_size <= 0:
        raise ValueError(f"chunk_size 必须大于 0，当前={chunk_size}")
    if overlap >= chunk_size:
        raise ValueError(f"overlap({overlap}) 必须小于 chunk_size({chunk_size})")
    if min_chunk_len < 0:
        raise ValueError(f"min_chunk_len 不能为负，当前={min_chunk_len}")

    chunks = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        # 尾部碎片块（太短、无信息量）并入前一块：不丢信息，也不产生噪声块
        if end - start < min_chunk_len and chunks:
            chunks[-1] += text[start:end]
            break
        chunks.append(text[start:end])
        # 已切到文本末尾必须退出：overlap 模式下 end 被截断会导致 start 倒退，死循环
        if end == len(text):
            break
        if overlap <= 0:
            start = end
        else:
            start = end - overlap
    return chunks


def chunk_paragraph(text, min_chunk_len=MIN_CHUNK_LEN):
    """按段落切块，以换行为界，每段一块。太短的段落丢弃。"""
    if min_chunk_len < 0:
        raise ValueError(f"min_chunk_len 不能为负，当前={min_chunk_len}")
    paragraphs = [p.strip() for p in text.split("\n") if p.strip()]
    return [p for p in paragraphs if len(p) >= min_chunk_len]

def chunk_document(filepath,strategy="fixed",chunk_size=CHUNK_SIZE,overlap=OVERLAP,min_chunk_len=MIN_CHUNK_LEN):
    """切分一个文档，返回带来源标签的块列表。
    每个块：{“text":文本,"source":文件路径,"chunk_index":块序号}
    """
    from src.loader import load_document
    text = load_document(filepath)
    if strategy == "fixed":
        chunks =chunk_fixed(text,chunk_size,overlap,min_chunk_len)
    elif strategy == "paragraph":
        chunks = chunk_paragraph(text,min_chunk_len)
    else:
        raise ValueError(f"未知切块策略: {strategy}")

    return[
        {"text": c, "source": str(filepath), "chunk_index": i}
        for i, c in enumerate(chunks)
    ]






























