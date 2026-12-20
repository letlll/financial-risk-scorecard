# -*- coding: utf-8 -*-
"""
题目E：上市公司财务风险预警与可解释记分卡
可视化：阈值-代价曲线、ROC/PR 曲线、Top5 驱动因素
作者：202364006 傅一恒

输出 3 张图（>=150dpi，宽度>=1200px）：
  图1_阈值代价曲线.png
  图2_ROC与PR曲线.png
  图3_Top5驱动因素.png
"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import rcParams
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_curve, auc, precision_recall_curve, average_precision_score, confusion_matrix
from sklearn.preprocessing import StandardScaler

# 中文字体
rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "SimSun", "DejaVu Sans"]
rcParams["axes.unicode_minus"] = False

SEED = 20261015
np.random.seed(SEED)

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CLEANED = os.path.join(BASE, "01_数据", "清洗后数据", "cleaned_panel.csv")
FIG_DIR = os.path.join(BASE, "02_分析", "中间结果")
os.makedirs(FIG_DIR, exist_ok=True)

df = pd.read_csv(CLEANED, encoding="utf-8-sig")
FEATURES = [
    "资产负债率", "流动比率", "权益乘数", "产权比率",
    "毛利率", "净利率", "总资产报酬率ROA", "净资产收益率ROE", "EBIT利润率",
    "总资产周转率", "存货周转率", "应收账款周转率",
    "营收增长率", "净利润增长率",
    "利息保障倍数", "经营现金流/负债", "经营现金流/净利润", "现金比率",
    "审计意见非标", "股权质押比例",
]
IND_COLS = [c for c in df.columns if c.startswith("ind_")]
COLS = FEATURES + IND_COLS
TARGET = "risk_label"
COST_FN, COST_FP = 5, 1

train = df[df["year"].isin([2023, 2024])]
test = df[df["year"] == 2025]
Xtr, Xte = train[COLS].astype(float).values, test[COLS].astype(float).values
ytr, yte = train[TARGET].values, test[TARGET].values
sc = StandardScaler().fit(Xtr)
Xtr, Xte = sc.transform(Xtr), sc.transform(Xte)

model = LogisticRegression(max_iter=2000, random_state=SEED).fit(Xtr, ytr)
y_prob = model.predict_proba(Xte)[:, 1]

# ---------- 图1 阈值-代价曲线 ----------
thresholds = np.unique(np.round(y_prob, 4))
costs, fns, fps = [], [], []
for t in thresholds:
    yp = (y_prob >= t).astype(int)
    tn, fp, fn, tp = confusion_matrix(yte, yp).ravel()
    costs.append(COST_FN * fn + COST_FP * fp)
    fns.append(fn); fps.append(fp)
best_i = int(np.argmin(costs))
best_t = thresholds[best_i]

fig, ax1 = plt.subplots(figsize=(8, 5))
ax1.plot(thresholds, costs, color="#C0392B", lw=2, label="总代价(5×漏判 + 1×误判)")
ax1.axvline(best_t, color="#2E86C1", ls="--", lw=1.5,
            label=f"最优阈值={best_t:.4f}")
ax1.set_xlabel("分类阈值 (概率)")
ax1.set_ylabel("期望总代价")
ax1.set_title("图1 阈值-代价曲线（代价比 漏判:误判 = 5:1，验证期 2025）")
ax1.legend(loc="upper left")
ax1.grid(alpha=0.3)
ax2 = ax1.twinx()
ax2.plot(thresholds, fns, color="#E67E22", ls=":", lw=1.2, label="漏判数 FN")
ax2.plot(thresholds, fps, color="#16A085", ls=":", lw=1.2, label="误判数 FP")
ax2.set_ylabel("样本数")
ax2.legend(loc="upper right")
fig.tight_layout()
fig.savefig(os.path.join(FIG_DIR, "图1_阈值代价曲线.png"), dpi=150, bbox_inches="tight")
plt.close(fig)

# ---------- 图2 ROC 与 PR 曲线 ----------
fpr, tpr, _ = roc_curve(yte, y_prob)
roc_auc = auc(fpr, tpr)
prec, rec, _ = precision_recall_curve(yte, y_prob)
pr_auc = average_precision_score(yte, y_prob)

fig, axes = plt.subplots(1, 2, figsize=(12, 5))
axes[0].plot(fpr, tpr, color="#C0392B", lw=2, label=f"ROC (AUC={roc_auc:.4f})")
axes[0].plot([0, 1], [0, 1], color="gray", ls="--", lw=1)
axes[0].set_xlabel("假正率 FPR")
axes[0].set_ylabel("真正率 TPR (Recall)")
axes[0].set_title("ROC 曲线（验证期 2025）")
axes[0].legend(loc="lower right")
axes[0].grid(alpha=0.3)

axes[1].plot(rec, prec, color="#2E86C1", lw=2, label=f"PR (AP={pr_auc:.4f})")
axes[1].axhline(yte.mean(), color="gray", ls="--", lw=1, label=f"基线(正类率={yte.mean():.3f})")
axes[1].set_xlabel("召回率 Recall")
axes[1].set_ylabel("精确率 Precision")
axes[1].set_title("PR 曲线（验证期 2025）")
axes[1].legend(loc="upper right")
axes[1].grid(alpha=0.3)
fig.tight_layout()
fig.savefig(os.path.join(FIG_DIR, "图2_ROC与PR曲线.png"), dpi=150, bbox_inches="tight")
plt.close(fig)

# ---------- 图3 Top5 驱动因素 ----------
coef = pd.Series(model.coef_[0], index=COLS)
num_coef = coef[FEATURES].abs().sort_values(ascending=True).tail(5)
fig, ax = plt.subplots(figsize=(8, 5))
colors = ["#C0392B" if coef[c] > 0 else "#16A085" for c in num_coef.index]
ax.barh(num_coef.index, num_coef.values, color=colors)
ax.set_xlabel("|回归系数|（逻辑回归，标准化后）")
ax.set_title("图3 Top5 全局驱动因素（验证期模型）")
for i, (c, v) in enumerate(zip(num_coef.index, num_coef.values)):
    sign = "+" if coef[c] > 0 else "-"
    ax.text(v + 0.02, i, f"{sign} {v:.3f}", va="center")
ax.grid(alpha=0.3, axis="x")
fig.tight_layout()
fig.savefig(os.path.join(FIG_DIR, "图3_Top5驱动因素.png"), dpi=150, bbox_inches="tight")
plt.close(fig)

print("3 张图已输出到", FIG_DIR)
print(f"最优阈值={best_t:.4f}, ROC AUC={roc_auc:.4f}, PR AP={pr_auc:.4f}")
print("Top5 驱动:", list(num_coef.index[::-1]))
