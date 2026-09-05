"""检查golden问答集的结构"""
import json,pathlib

data = json.loads(pathlib.Path("eval/golden_qa.json").read_text(encoding="utf-8"))
print(f"题目数：{len(data)}")
for i ,item in enumerate(data[:5]):
    print(f"{i+1}.[{item['type']}]{item['question'][:40]}")
print(f"\n类型分布:")
types={}
for item in data:
    types[item["type"]] = types.get(item["type"],0) + 1

for t,n in types.items():
    print(f"{t}:{n}题")