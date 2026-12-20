# -*- coding: utf-8 -*-
"""
题目E：生成代码截图（代码1—代码9，均附姓名学号注释）
作者：202364006 傅一恒

把交付包里的 Python 脚本开头（含姓名学号注释）与核心逻辑片段渲染为高清图片，
供报告「代码截图索引」使用。每张图顶部显示脚本名与作者行。
"""
import os
import textwrap
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

# 代码含中文注释，用支持中文的字体（等宽西文 + 中文回退）
MONO = "Microsoft YaHei"

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCRIPT_DIRS = [
    os.path.join(BASE, "01_数据", "清洗脚本"),
    os.path.join(BASE, "02_分析", "计算脚本"),
]
CODE_DIR = os.path.join(BASE, "02_分析", "中间结果", "代码截图")
os.makedirs(CODE_DIR, exist_ok=True)

# 脚本列表（按顺序，代码1-代码9）
scripts = [
    "01_数据清洗与特征工程.py",
    "02_建模与滚动验证.py",
    "03_变更单响应.py",
    "04_可视化.py",
    "05_生成记分卡.py",
    "06_生成报告PDF.py",
    "07_生成摘要PDF.py",
    "08_升级建模与记分卡.py",
    "09_生成图表.py",
]

def render_code(idx, filename, lines, outpath):
    """把代码行渲染成图片，带标题栏（代码编号+作者）。"""
    # 标题栏
    title = f"代码{idx}  {filename}"
    author = "作者：202364006 傅一恒（随机种子 20261015）"
    # 限制行数，取前 40 行（含 docstring 姓名学号）
    body = lines[:42]
    fig_h = max(6, len(body) * 0.26 + 1.8)
    fig, ax = plt.subplots(figsize=(10, fig_h), dpi=150)
    ax.axis("off")
    # 标题栏
    ax.text(0.01, 0.98, title, transform=ax.transAxes, fontsize=11,
            fontweight="bold", family=MONO, va="top", color="#1a2a6c")
    ax.text(0.01, 0.945, author, transform=ax.transAxes, fontsize=9,
            family=MONO, va="top", color="#c0392b")
    # 代码主体
    code_text = "\n".join(body)
    ax.text(0.01, 0.90, code_text, transform=ax.transAxes, fontsize=7.5,
            family=MONO, va="top", ha="left", color="#2c3e50",
            linespacing=1.35)
    fig.savefig(outpath, bbox_inches="tight", facecolor="white")
    plt.close(fig)

idx = 1
for d in SCRIPT_DIRS:
    for fn in sorted(os.listdir(d)):
        if not fn.endswith(".py"):
            continue
        # 只截取在 scripts 列表中的
        if fn not in scripts:
            continue
        path = os.path.join(d, fn)
        lines = open(path, encoding="utf-8").read().splitlines()
        # 确保第一行后紧跟 docstring 姓名学号；若无，提示
        outpath = os.path.join(CODE_DIR, f"代码{idx}_{fn.replace('.py', '')}.png")
        render_code(idx, fn, lines, outpath)
        print(f"代码{idx} 已生成: {os.path.basename(outpath)}")
        idx += 1

print("\n代码截图生成完成，共", idx - 1, "张")
