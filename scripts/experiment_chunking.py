#scripts/experiment_chunking.py
"""切块策略对比实验：对比不同参数，输出统计 + 直方图"""

import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import pathlib

import matplotlib.pyplot as plt
# 解决中文显示：让 matplotlib 使用系统中文字体
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False

from src.loader import load_document
from src.chunker import chunk_paragraph,chunk_fixed

#1.抽样5份不同文件，凑出多样本
sample_files = ["F0001.txt","F0002.docx","F0048.pdf","F0010.docx","F0020.docx"]
texts = {}
for name in sample_files:
    path = pathlib.Path("data\\raw")/name
    if path.exists():
        texts[name] = load_document(path)
        print(f"已加载{name}:{len(texts[name])} 字")
    else:
        print(f"跳过{name}:文件不存在")

#2.用不同策略切块，统计块长分布
strategies = {
    "固定500字": lambda text: chunk_fixed(text,chunk_size=500,overlap=0),
    "固定500字+重叠50": lambda text: chunk_fixed(text,chunk_size=500,overlap=50),
    "固定800字": lambda text: chunk_fixed(text, chunk_size=800, overlap=0),
    "按段落": chunk_paragraph
}

all_lengths = {}
for name ,strat in strategies.items():
    lens=[]
    for text in texts.values():
        lens += [len(c) for c in strat(text)]
    all_lengths[name] = lens
    print(f"{name}:总块数={len(lens)}, 平均块长={sum(lens)/len(lens):.0f}, 最长={max(lens)}, 最短={min(lens)}")

#3.画直方图：4中策略块长分布对比
fig, axes = plt.subplots(2,2,figsize=(12,8))
for ax,(name,lens) in zip(axes.flatten(),all_lengths.items()):
    ax.hist(lens,bins=30,alpha=0.7,color="steelblue")
    ax.set_title(f"{name}(块数={len(lens)})")
    ax.set_xlabel("块长度(字符)")
    ax.set_ylabel("块数")
plt.tight_layout()
plt.savefig("reports/chunking_comparison.png",dpi=500)
print("直方图已保存到 reports/chunking_comparison.png")




















