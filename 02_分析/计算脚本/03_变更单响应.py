# -*- coding: utf-8 -*-
"""
题目E：上市公司财务风险预警与可解释记分卡
步骤3：变更单响应（CR-E-01）
作者：202364006 傅一恒
随机种子：20261015

变更一：新增 20 家公司（E081-E100，含新行业"新能源"）
变更二：标签口径微调（连续两年被警示只计首次年度为 1）

本脚本完成：
  1) 合并增量数据，量化新行业影响（含/剔除新行业两版对比）
  2) 按新口径重算标签，报告受影响样本数
  3) 输出 v1/v2 性能对照与应对方案
"""
import os
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import roc_auc_score, precision_score, recall_score, f1_score, confusion_matrix
from sklearn.preprocessing import StandardScaler

SEED = 20261015
np.random.seed(SEED)

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CLEANED = os.path.join(BASE, "01_数据", "清洗后数据", "cleaned_panel.csv")
RAW_EXT_DIR = os.path.join(BASE, "..", "materials")
OUT = os.path.join(BASE, "02_分析", "中间结果")
os.makedirs(OUT, exist_ok=True)

FEATURES = [
    "资产负债率", "流动比率", "权益乘数", "产权比率",
    "毛利率", "净利率", "总资产报酬率ROA", "净资产收益率ROE", "EBIT利润率",
    "总资产周转率", "存货周转率", "应收账款周转率",
    "营收增长率", "净利润增长率",
    "利息保障倍数", "经营现金流/负债", "经营现金流/净利润", "现金比率",
    "审计意见非标", "股权质押比例",
]
TARGET = "risk_label"
COST_FN, COST_FP = 5, 1

def find_threshold(y_true, y_prob):
    best_t, best_cost = 0.5, np.inf
    for t in np.unique(np.round(y_prob, 4)):
        y_pred = (y_prob >= t).astype(int)
        tn, fp, fn, tp = confusion_matrix(y_true, y_pred).ravel()
        cost = COST_FN * fn + COST_FP * fp
        if cost < best_cost:
            best_cost, best_t = cost, t
    return best_t

def metrics(y_true, y_prob, t):
    y_pred = (y_prob >= t).astype(int)
    return dict(
        AUC=round(roc_auc_score(y_true, y_prob), 4),
        Recall=round(recall_score(y_true, y_pred), 4),
        Precision=round(precision_score(y_true, y_pred), 4),
        F1=round(f1_score(y_true, y_pred), 4),
        阈值=round(t, 4),
    )

# ---------------- 读入并合并增量数据 ----------------
df = pd.read_csv(CLEANED, encoding="utf-8-sig")

# 用原始面板+增量重算，保证口径一致。这里复用清洗后的主面板，再追加增量公司。
# 增量公司数据需要用同一套清洗逻辑处理，简化为直接读取并构造特征（增量数据无缺失标记问题）
ext_info = pd.read_csv(os.path.join(RAW_EXT_DIR, "company_info_ext.csv"), encoding="utf-8-sig")
ext_panel = pd.read_csv(os.path.join(RAW_EXT_DIR, "financial_panel_ext.csv"), encoding="utf-8-sig")

ext = ext_panel.merge(ext_info[["company_id", "industry"]], on="company_id", how="left")

# 构造与主面板一致的特征
ext["资产负债率"] = ext["total_liabilities"] / ext["total_assets"]
ext["流动比率"] = ext["current_assets"] / ext["current_liabilities"]
ext["权益乘数"] = ext["total_assets"] / ext["equity"]
ext["产权比率"] = ext["total_liabilities"] / ext["equity"]
ext["毛利率"] = ext["gross_profit"] / ext["revenue"]
ext["净利率"] = ext["net_profit"] / ext["revenue"]
ext["总资产报酬率ROA"] = ext["net_profit"] / ext["total_assets"]
ext["净资产收益率ROE"] = ext["net_profit"] / ext["equity"]
ext["EBIT利润率"] = ext["ebit"] / ext["revenue"]
ext["总资产周转率"] = ext["revenue"] / ext["total_assets"]
ext["存货周转率"] = ext["revenue"] / ext["inventory"]
ext["应收账款周转率"] = ext["revenue"] / ext["receivables"]
ext["营收增长率"] = (ext["revenue"] - ext["revenue_prev"]) / ext["revenue_prev"]
ext["净利润增长率"] = (ext["net_profit"] - ext["net_profit_prev"]) / ext["net_profit_prev"]
ext["利息保障倍数"] = ext["ebit"] / ext["interest_expense"]
ext["经营现金流/负债"] = ext["operating_cash_flow"] / ext["total_liabilities"]
ext["经营现金流/净利润"] = ext["operating_cash_flow"] / ext["net_profit"]
ext["现金比率"] = ext["cash"] / ext["current_liabilities"]
ext["审计意见非标"] = ext["audit_opinion"]
ext["股权质押比例"] = ext["pledge_ratio"]
ext = ext.replace([np.inf, -np.inf], np.nan)
for c in FEATURES:
    ext[c] = ext[c].fillna(ext[c].median())

industry_dummies = pd.get_dummies(ext["industry"], prefix="ind")
# 对齐主面板的行业哑变量列
base_ind_cols = [c for c in df.columns if c.startswith("ind_")]
for c in base_ind_cols:
    if c not in industry_dummies.columns:
        industry_dummies[c] = 0
industry_dummies = industry_dummies[base_ind_cols]
ext = pd.concat([ext, industry_dummies], axis=1)

# 合并主面板 + 增量
full = pd.concat([df, ext[[c for c in df.columns if c in ext.columns]]], ignore_index=True)
print("=" * 60)
print(f"合并后样本量: {len(full)}（原 240 + 增量 {len(ext)}）")
print(f"新行业'新能源'公司数: {len(ext_info[ext_info['industry']=='新能源'])}")

# ---------------- 变更二：标签口径微调 ----------------
# 新口径：同一公司连续两年被警示，只计首次年度为 1
def relabel(df):
    d = df.sort_values(["company_id", "year"]).copy()
    d["risk_label_new"] = 0
    for cid, g in d.groupby("company_id"):
        prev_label = 0
        for idx, row in g.iterrows():
            if row[TARGET] == 1 and prev_label == 0:
                d.at[idx, "risk_label_new"] = 1
            elif row[TARGET] == 1 and prev_label == 1:
                d.at[idx, "risk_label_new"] = 0  # 连续第二年警示，只计首次
            prev_label = row[TARGET]
    return d

full = relabel(full)
affected = (full["risk_label"] != full["risk_label_new"]).sum()
print(f"标签口径微调受影响样本数: {affected}")
print(f"原口径正类: {full['risk_label'].sum()}, 新口径正类: {full['risk_label_new'].sum()}")

# ---------------- 变更一：新行业影响（含/剔除新行业） ----------------
def run_experiment(sub, tag_col, ind_cols):
    train = sub[sub["year"].isin([2023, 2024])]
    test = sub[sub["year"] == 2025]
    Xtr = train[ind_cols].astype(float).values
    Xte = test[ind_cols].astype(float).values
    ytr = train[tag_col].values
    yte = test[tag_col].values
    # 行业标准化
    sc = StandardScaler().fit(Xtr)
    Xtr, Xte = sc.transform(Xtr), sc.transform(Xte)
    out = {}
    for name, m in [("逻辑回归", LogisticRegression(max_iter=2000, random_state=SEED)),
                    ("随机森林", RandomForestClassifier(n_estimators=300, random_state=SEED,
                                                        max_depth=6, min_samples_leaf=5))]:
        m.fit(Xtr, ytr)
        yp = m.predict_proba(Xte)[:, 1]
        t = find_threshold(yte, yp)
        out[name] = metrics(yte, yp, t)
    return out

ind_cols = FEATURES + base_ind_cols

print("\n" + "=" * 60)
print("【v1 基线】原 80 家公司 + 原标签口径")
# 原 80 家 = company_id 在 E001~E080（即不在增量 E081~E100 中）
orig_ids = set(df["company_id"].unique())  # 清洗后主面板仅含 E001~E080
v1 = run_experiment(full[full["company_id"].isin(orig_ids)].copy(), TARGET, ind_cols)
print(pd.DataFrame(v1).T.to_string())

print("\n【v2 含新行业】合并 100 家 + 新标签口径")
v2_with = run_experiment(full, "risk_label_new", ind_cols)
print(pd.DataFrame(v2_with).T.to_string())

print("\n【v2 剔除新行业】100 家中剔除新能源 + 新标签口径")
v2_without = run_experiment(full[full["industry"] != "新能源"], "risk_label_new", ind_cols)
print(pd.DataFrame(v2_without).T.to_string())

# 保存对照表
compare = pd.DataFrame({
    "实验": ["v1基线(80家,原口径)", "v2含新行业(100家,新口径)", "v2剔除新行业(100家,新口径)"],
    "逻辑回归_AUC": [v1["逻辑回归"]["AUC"], v2_with["逻辑回归"]["AUC"], v2_without["逻辑回归"]["AUC"]],
    "逻辑回归_Recall": [v1["逻辑回归"]["Recall"], v2_with["逻辑回归"]["Recall"], v2_without["逻辑回归"]["Recall"]],
    "随机森林_AUC": [v1["随机森林"]["AUC"], v2_with["随机森林"]["AUC"], v2_without["随机森林"]["AUC"]],
    "随机森林_Recall": [v1["随机森林"]["Recall"], v2_with["随机森林"]["Recall"], v2_without["随机森林"]["Recall"]],
})
compare.to_csv(os.path.join(OUT, "变更响应对照表.csv"), index=False, encoding="utf-8-sig")
full.to_csv(os.path.join(OUT, "合并后数据.csv"), index=False, encoding="utf-8-sig")
print("\n变更响应对照表已输出。完成。")
