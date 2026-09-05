"""文本清洗：去除BOM、不间断空格等噪声字符"""
import re

def clean_text(text):
    """清洗文本中的常见噪声字符"""
    text = text.replace("\ufeff","")
    text = text.replace("\xa0","")
    text = re.sub(r"[ \t]+"," ",text)
    text = re.sub(r"\n{3,}","\n\n",text)
    return text.strip()