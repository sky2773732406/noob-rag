# eval/plot_comparison.py
"""绘制优化前后对比图（供报告存档与 README 引用）"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import matplotlib.pyplot as plt
from src.config import REPORTS_DIR

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False

# 优化旅程数据（最终版）
stages = ["基线\n纯语义top5", "top_k调优\n5→10", "混合检索\n实验", "评估标准\n修正", "最终\nchunk调优回退"]
hit_rates = [52, 58, 59, 65, 65]
# 标注哪些是"用于生产"的最终点
colors = ["#999", "#6ba", "#8a8", "#3a7", "#2a6"]

fig, ax = plt.subplots(figsize=(11, 6))
bars = ax.bar(stages, hit_rates, color=colors)
ax.set_ylim(0, 80)
ax.set_ylabel("检索命中率 (%)")
ax.set_title("RAG 知识库系统 · 检索命中率优化历程")
for bar, v in zip(bars, hit_rates):
    ax.text(bar.get_x() + bar.get_width()/2, v + 1, f"{v}%", ha="center", fontsize=12, fontweight="bold")
# 标注最终值
ax.axhline(65, color="red", linestyle="--", alpha=0.6)
ax.text(4.3, 66.5, "最终 65%", color="red", fontsize=11)
ax.text(4.3, 59, "生成质量: 忠实 6.9 / 相关 4.1", fontsize=9, color="#666")
plt.tight_layout()
out = REPORTS_DIR / "optimization_comparison.png"
plt.savefig(out, dpi=150)
print(f"对比图已保存: {out}")