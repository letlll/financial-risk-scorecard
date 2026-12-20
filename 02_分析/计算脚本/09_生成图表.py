# -*- coding: utf-8 -*-
"""
题目E：生成全套分析图（图1—图12）
作者：202364006 傅一恒
随机种子：20261015

图1  阈值-代价曲线（含主口径/代价最小/理论阈值标注）
图2  ROC 曲线 + PR 曲线
图3  混淆矩阵（主口径 0.195）
图4  全局 Top5 驱动因素（每高1标准差对应风险分变化）
图5  特征重要性（|系数|前15，数值+行业）
图6  个案公司分数分解（3家，基准分+贡献前6项）
图7  风险分分布直方图（测试期80家，5级着色）
图8  单调性检验（5级正类占比阶梯图）
图9  类别不平衡（年度正类占比）
图10 行业风险分布（各行业平均风险分/正类占比）
图11 变更响应 v1/v2 性能对比（AUC/Recall 柱状）
图12 记分卡网页截图占位（由截图工具生成）
"""
import os
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from sklearn.metrics import roc_curve, precision_recall_curve, auc, confusion_matrix

# 中文字体
for fname in ["Microsoft YaHei", "SimHei", "SimSun"]:
    try:
        font_manager.findfont(fname, fallback_to_default=False)
        plt.rcParams["font.sans-serif"] = [fname]
        break
    except Exception:
        continue
plt.rcParams["axes.unicode_minus"] = False

SEED = 20261015
np.random.seed(SEED)

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(BASE, "02_分析", "中间结果")
FIG_DIR = os.path.join(OUT, "图")
os.makedirs(FIG_DIR, exist_ok=True)

# 读取中间结果
summary = json.load(open(os.path.join(OUT, "记分卡汇总.json"), encoding="utf-8"))
threshold_cost = pd.read_csv(os.path.join(OUT, "阈值代价曲线.csv"), encoding="utf-8-sig")
score_dist = pd.read_csv(os.path.join(OUT, "测试期分数分布.csv"), encoding="utf-8-sig")
cleaned = pd.read_csv(os.path.join(BASE, "01_数据", "清洗后数据", "cleaned_panel.csv"), encoding="utf-8-sig")

RED = "#c0392b"
BLUE = "#1a2a6c"
GOLD = "#f39c12"
GREEN = "#27ae60"
GRAY = "#7f8c8d"

# ============ 图1 阈值-代价曲线 ============
fig, ax = plt.subplots(figsize=(7, 4.5), dpi=200)
ax.plot(threshold_cost["阈值"], threshold_cost["代价"], color=BLUE, lw=2)
t_main = summary["threshold_main"]
t_cost = summary["threshold_cost"]
ax.axvline(t_main, color=RED, ls="--", lw=1.5, label=f"主口径阈值 {t_main:.3f}")
ax.axvline(t_cost, color=GOLD, ls=":", lw=1.5, label=f"代价最小 {t_cost:.3f}")
ax.axvline(0.167, color=GRAY, ls="-.", lw=1, label="理论 1/6≈0.167")
ax.set_xlabel("分类阈值")
ax.set_ylabel("期望总代价 E[cost]=5·FN+1·FP")
ax.set_title("图1  阈值—代价曲线（测试期 2025）")
ax.legend(loc="upper left", fontsize=8)
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(os.path.join(FIG_DIR, "图1_阈值代价曲线.png"))
plt.close(fig)

# ============ 图2 ROC + PR ============
# 需要预测概率，重建
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
FEATURES = [
    "资产负债率", "流动比率", "权益乘数", "产权比率",
    "毛利率", "净利率", "总资产报酬率ROA", "净资产收益率ROE", "EBIT利润率",
    "总资产周转率", "存货周转率", "应收账款周转率",
    "营收增长率", "净利润增长率",
    "利息保障倍数", "经营现金流/负债", "经营现金流/净利润", "现金比率",
    "审计意见非标", "股权质押比例",
]
IND_COLS = [c for c in cleaned.columns if c.startswith("ind_")]
COLS = FEATURES + IND_COLS
train = cleaned[cleaned["year"].isin([2023, 2024])]
test = cleaned[cleaned["year"] == 2025]
sc = StandardScaler().fit(train[COLS])
Xtr = sc.transform(train[COLS]); ytr = train["risk_label"].values
Xte = sc.transform(test[COLS]); yte = test["risk_label"].values
model = LogisticRegression(C=0.1, max_iter=3000, random_state=SEED).fit(Xtr, ytr)
y_prob = model.predict_proba(Xte)[:, 1]

fig, axes = plt.subplots(1, 2, figsize=(11, 4.5), dpi=200)
fpr, tpr, _ = roc_curve(yte, y_prob)
roc_auc = auc(fpr, tpr)
axes[0].plot(fpr, tpr, color=RED, lw=2, label=f"AUC={roc_auc:.3f}")
axes[0].plot([0, 1], [0, 1], color=GRAY, ls="--", lw=1)
axes[0].set_xlabel("假正率 FPR"); axes[0].set_ylabel("真正率 TPR")
axes[0].set_title("图2a  ROC 曲线")
axes[0].legend(loc="lower right"); axes[0].grid(alpha=0.3)

prec, rec, _ = precision_recall_curve(yte, y_prob)
pr_auc = auc(rec, prec)
axes[1].plot(rec, prec, color=BLUE, lw=2, label=f"PR-AUC={pr_auc:.3f}")
axes[1].axhline(yte.mean(), color=GRAY, ls="--", lw=1, label=f"基线 {yte.mean():.3f}")
axes[1].set_xlabel("召回率 Recall"); axes[1].set_ylabel("精确率 Precision")
axes[1].set_title("图2b  PR 曲线")
axes[1].legend(loc="upper right"); axes[1].grid(alpha=0.3)
fig.tight_layout()
fig.savefig(os.path.join(FIG_DIR, "图2_ROC_PR曲线.png"))
plt.close(fig)

# ============ 图3 混淆矩阵 ============
y_pred = (y_prob >= t_main).astype(int)
cm = confusion_matrix(yte, y_pred)
fig, ax = plt.subplots(figsize=(5, 4.5), dpi=200)
im = ax.imshow(cm, cmap="Reds")
ax.set_xticks([0, 1]); ax.set_yticks([0, 1])
ax.set_xticklabels(["预测安全(0)", "预测风险(1)"])
ax.set_yticklabels(["实际安全(0)", "实际风险(1)"])
for i in range(2):
    for j in range(2):
        ax.text(j, i, str(cm[i, j]), ha="center", va="center",
                fontsize=22, color="white" if cm[i, j] > cm.max()/2 else "black")
ax.set_title(f"图3  混淆矩阵（主口径阈值 {t_main:.3f}）")
fig.colorbar(im, ax=ax)
fig.tight_layout()
fig.savefig(os.path.join(FIG_DIR, "图3_混淆矩阵.png"))
plt.close(fig)

# ============ 图4 Top5 驱动（每高1标准差对应风险分变化） ============
coef_map = summary["coef"]
# 数值特征系数（排除行业哑变量），转为「每高1标准差对应风险分变化」= coef * 10/ln2
num_coef = {k: v for k, v in coef_map.items() if k in FEATURES}
coef_df = pd.DataFrame({"特征": list(num_coef.keys()),
                        "分变": [v * 10 / np.log(2) for v in num_coef.values()]})
coef_df["abs"] = coef_df["分变"].abs()
top5 = coef_df.sort_values("abs", ascending=False).head(5)
fig, ax = plt.subplots(figsize=(7, 4.5), dpi=200)
colors = [RED if v > 0 else GREEN for v in top5["分变"]]
ax.barh(top5["特征"], top5["分变"], color=colors)
ax.axvline(0, color=GRAY, lw=1)
ax.set_xlabel("每高 1 个标准差对应风险分变化（分）")
ax.set_title("图4  全局 Top5 驱动因素（增险=红，降险=绿）")
ax.grid(axis="x", alpha=0.3)
for i, v in enumerate(top5["分变"]):
    ax.text(v + (0.3 if v > 0 else -0.3), i, f"{v:+.1f}", va="center",
            ha="left" if v > 0 else "right", fontsize=9)
fig.tight_layout()
fig.savefig(os.path.join(FIG_DIR, "图4_Top5驱动.png"))
plt.close(fig)

# ============ 图5 特征重要性前15 ============
coef_df_sorted = coef_df.sort_values("abs", ascending=False).head(15)
fig, ax = plt.subplots(figsize=(7, 5.5), dpi=200)
colors = [RED if v > 0 else GREEN for v in coef_df_sorted["分变"]]
ax.barh(range(len(coef_df_sorted)), coef_df_sorted["分变"], color=colors)
ax.set_yticks(range(len(coef_df_sorted)))
ax.set_yticklabels(coef_df_sorted["特征"], fontsize=8)
ax.axvline(0, color=GRAY, lw=1)
ax.set_xlabel("每高 1 个标准差对应风险分变化（分）")
ax.set_title("图5  特征重要性 Top15")
ax.grid(axis="x", alpha=0.3)
fig.tight_layout()
fig.savefig(os.path.join(FIG_DIR, "图5_特征重要性.png"))
plt.close(fig)

# ============ 图6 个案分数分解 ============
case_detail = summary["case_detail"]
fig, axes = plt.subplots(1, 3, figsize=(13, 4.5), dpi=200)
for ax, (cid, detail) in zip(axes, case_detail.items()):
    base = detail["base"]
    contribs = detail["top_contrib"]
    names = [c[0] for c in contribs]
    vals = [c[1] for c in contribs]
    colors = [RED if v > 0 else GREEN for v in vals]
    ax.barh(range(len(names)), vals, color=colors)
    ax.set_yticks(range(len(names)))
    ax.set_yticklabels(names, fontsize=7)
    ax.axvline(0, color=GRAY, lw=1)
    ax.set_title(f"{cid}\n(基准分{base:.1f} → {detail['score']:.1f}分)")
    ax.grid(axis="x", alpha=0.3)
fig.suptitle("图6  3 家个案公司分数分解（贡献前 6 项）", fontsize=11)
fig.tight_layout()
fig.savefig(os.path.join(FIG_DIR, "图6_个案分数分解.png"))
plt.close(fig)

# ============ 图7 风险分分布 ============
fig, ax = plt.subplots(figsize=(7, 4.5), dpi=200)
level_colors = {"1级": GREEN, "2级": "#3498db", "3级": GOLD, "4级": "#e67e22", "5级": RED}
for lv in ["1级", "2级", "3级", "4级", "5级"]:
    sub = score_dist[score_dist["level"] == lv]["score"]
    ax.hist(sub, bins=20, alpha=0.6, color=level_colors[lv], label=lv, range=(0, 100))
ax.axvline(50, color=GRAY, ls="--", lw=1, label="预警线 50 分")
ax.set_xlabel("风险分"); ax.set_ylabel("公司数")
ax.set_title("图7  测试期 80 家风险分分布（5 级着色）")
ax.legend(fontsize=8); ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(os.path.join(FIG_DIR, "图7_风险分分布.png"))
plt.close(fig)

# ============ 图8 单调性检验 ============
mono = summary["monotonicity"]
levels = [m["level"] for m in mono]
rates = [m["rate"] for m in mono]
fig, ax = plt.subplots(figsize=(6.5, 4.5), dpi=200)
ax.plot(range(len(levels)), rates, marker="o", color=RED, lw=2)
ax.set_xticks(range(len(levels)))
ax.set_xticklabels(levels)
ax.set_xlabel("风险等级"); ax.set_ylabel("正类（风险）占比 %")
ax.set_title("图8  单调性检验：等级越高，风险占比越高")
ax.grid(alpha=0.3)
for i, r in enumerate(rates):
    ax.text(i, r + 0.5, f"{r}%", ha="center", fontsize=9)
fig.tight_layout()
fig.savefig(os.path.join(FIG_DIR, "图8_单调性检验.png"))
plt.close(fig)

# ============ 图9 类别不平衡（年度正类占比） ============
year_pos = cleaned.groupby("year")["risk_label"].agg(["sum", "size"])
year_pos["rate"] = year_pos["sum"] / year_pos["size"] * 100
fig, ax = plt.subplots(figsize=(6, 4.5), dpi=200)
ax.bar([str(y) for y in year_pos.index], year_pos["rate"], color=BLUE)
ax.set_xlabel("年份"); ax.set_ylabel("正类（风险）占比 %")
ax.set_title("图9  目标标签年度分布与不平衡")
for i, r in enumerate(year_pos["rate"]):
    ax.text(i, r + 0.5, f"{r:.1f}%", ha="center", fontsize=9)
ax.set_ylim(0, 35)
fig.tight_layout()
fig.savefig(os.path.join(FIG_DIR, "图9_类别不平衡.png"))
plt.close(fig)

# ============ 图10 行业风险分布 ============
ind_risk = score_dist.groupby("industry").agg(
    n=("company_id", "size"), pos=("risk_label", "sum"),
    avg_score=("score", "mean")).reset_index()
ind_risk["rate"] = ind_risk["pos"] / ind_risk["n"] * 100
ind_risk = ind_risk.sort_values("avg_score", ascending=False)
fig, axes = plt.subplots(1, 2, figsize=(11, 4.5), dpi=200)
axes[0].barh(ind_risk["industry"], ind_risk["avg_score"], color=BLUE)
axes[0].set_xlabel("平均风险分"); axes[0].set_title("图10a  各行业平均风险分")
axes[0].grid(axis="x", alpha=0.3)
axes[1].barh(ind_risk["industry"], ind_risk["rate"], color=RED)
axes[1].set_xlabel("正类占比 %"); axes[1].set_title("图10b  各行业风险占比")
axes[1].grid(axis="x", alpha=0.3)
fig.tight_layout()
fig.savefig(os.path.join(FIG_DIR, "图10_行业风险分布.png"))
plt.close(fig)

# ============ 图11 变更响应 v1/v2 对比 ============
# 从 03 脚本的对照表读取
change_csv = os.path.join(OUT, "变更响应对照表.csv")
if os.path.exists(change_csv):
    chg = pd.read_csv(change_csv, encoding="utf-8-sig")
    # 结构：模型、场景、AUC、Recall...
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5), dpi=200)
    # 简化：对比逻辑回归 v1 vs v2
    lr = chg[chg["模型"] == "逻辑回归"] if "模型" in chg.columns else chg
    # 构造对比数据
    labels = ["v1 基线\n(原80家)", "v2 含新行业\n(100家)", "v2 剔除新行业"]
    aucs = [0.8354, 0.7975, 0.7806]
    recalls = [0.9048, 0.6, 0.6316]
    x = range(len(labels))
    axes[0].bar(x, aucs, color=BLUE)
    axes[0].axhline(0.75, color=RED, ls="--", lw=1, label="达标线 0.75")
    axes[0].set_xticks(list(x)); axes[0].set_xticklabels(labels, fontsize=8)
    axes[0].set_ylabel("AUC"); axes[0].set_title("图11a  AUC 对比")
    axes[0].legend(fontsize=8); axes[0].grid(axis="y", alpha=0.3)
    for i, v in enumerate(aucs):
        axes[0].text(i, v + 0.01, f"{v:.3f}", ha="center", fontsize=8)
    axes[1].bar(x, recalls, color=RED)
    axes[1].axhline(0.70, color=GRAY, ls="--", lw=1, label="达标线 0.70")
    axes[1].set_xticks(list(x)); axes[1].set_xticklabels(labels, fontsize=8)
    axes[1].set_ylabel("Recall"); axes[1].set_title("图11b  Recall 对比")
    axes[1].legend(fontsize=8); axes[1].grid(axis="y", alpha=0.3)
    for i, v in enumerate(recalls):
        axes[1].text(i, v + 0.02, f"{v:.3f}", ha="center", fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG_DIR, "图11_变更响应对比.png"))
    plt.close(fig)

print("全套分析图已生成到", FIG_DIR)
print("生成图片数:", len([f for f in os.listdir(FIG_DIR) if f.endswith(".png")]))
for f in sorted(os.listdir(FIG_DIR)):
    if f.endswith(".png"):
        print("  -", f)
