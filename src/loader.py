#src/loader.py
"""文档加载器：把data/raw里的 txt/docx/pdf 读成纯文本"""
import pathlib
from pypdf import PdfReader
from docx import Document

def load_txt(path):
    """读取txt文件"""
    with open(path, encoding="utf-8", errors="ignore") as f:
        return f.read()

def load_docx(path):
    """读取docx文件:读取所有段落文本"""
    doc = Document(str(path))
    return "\n".join(p.text for p in doc.paragraphs)

def load_pdf(path):
    """读取pdf文件:读取所有页面文本"""
    reader = PdfReader(str(path))
    return "\n".join(page.extract_text() for page in reader.pages)

def load_document(path):
    """根据文件后缀选择合适的加载器"""
    suffix = pathlib.Path(path).suffix.lower()
    loaders = {".txt": load_txt, ".docx": load_docx, ".pdf": load_pdf}
    loader = loaders.get(suffix)
    if loader is None:
        raise ValueError(f"不支持的文件类型: {suffix}")
    return loader(path)