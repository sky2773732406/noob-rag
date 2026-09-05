# eval/add_keywords.py
"""给 golden_qa.json 的每题自动生成检索关键词"""
import json, pathlib, re

path = pathlib.Path(__file__).resolve().parents[1] / "eval" / "golden_qa.json"
data = json.loads(path.read_text(encoding="utf-8"))

def extract_keywords(answer):
    """从答案里提取 2-3 个关键词（数字 + 长词组）"""
    # 提取数字（如 8.59万亿元）
    numbers = re.findall(r"\d+(?:\.\d+)?\s*[万亿]?元?", answer)
    # 提取中文长词组（4-10字）
    phrases = re.findall(r"[\u4e00-\u9fff]{4,10}", answer)
    # 合并，取前3个
    kws = numbers[:1] + phrases[:2]
    return kws or [answer[:8]]

for item in data:
    if "keywords" not in item:
        item["keywords"] = extract_keywords(item["golden_answer"])

path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"已为 {len(data)} 题生成关键词，示例：")
for item in data[:3]:
    print(f"  {item['question'][:30]} -> {item['keywords']}")