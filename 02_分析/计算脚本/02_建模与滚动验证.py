# -*- coding: utf-8 -*-
"""
题目E：上市公司财务风险预警与可解释记分卡
步骤2：建模与滚动验证
作者：202364006 傅一恒
随机种子：20261015

本脚本完成：
  1) 逻辑回归基准 + 随机森林树模型
  2) walk-forward 滚动验证（按年份切分，>=2 折，时间边界清晰）
  3) 代价比例 漏判:误判 = 5:1 推导分类阈值
  4) 行业标准化对照实验
  5) 输出模型评估记录表、Top5 驱动因素、阈值-代价曲线数据
"""
import os
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (roc_auc_score, precision_score, recall_score,
                             f1_score, confusion_matrix, roc_curve)
from sklearn.preprocessing import StandardScaler

SEED = 20261015
np.random.seed(SEED)

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CLEANED = os.path.join(BASE, "01_数据", "清洗后数据", "cleaned_panel.csv")
OUT = os.path.join(BASE, "02_分析", "中间结果")
os.makedirs(OUT, exist_ok=True)

df = pd.read_csv(CLEANED, encoding="utf-8-sig")

FEATURES = [
    "资产负债率", "流动比率", "权益乘数", "产权比率",
    "毛利率", "净利率", "总资产报酬率ROA", "净资产收益率ROE", "EBIT利润率",
    "总资产周转率", "存货周转率", "应收账款周转率",
    "营收增长率", "净利润增长率",
    "利息保障倍数", "经营现金流/负债", "经营现金流/净利润", "现金比率",
    "审计意见非标", "股权质押比例",
]
INDUSTRY_COLS = [c for c in df.columns if c.startswith("ind_")]
TARGET = "risk_label"

# ---------------- 代价与阈值推导 ----------------
# 代价：漏判(把风险公司判为安全) : 误判(把安全公司判为风险) = 5 : 1
# 期望总代价 E[cost] = 5 * FN + 1 * FP，在验证集上扫描阈值使 E[cost] 最小。
COST_FN, COST_FP = 5, 1

def build_features(X, industry_cols=None, standardize=False, scaler=None):
    """构造特征矩阵，可选行业标准化（对行业哑变量不做标准化）。"""
    cols = FEATURES.copy()
    if industry_cols is not None:
        cols = cols + list(industry_cols)
    Xf = X[cols].copy().astype(float)
    if standardize:
        num_cols = FEATURES
        if scaler is None:
            scaler = StandardScaler().fit(Xf[num_cols])
        Xf[num_cols] = scaler.transform(Xf[num_cols])
    return Xf, scaler

def find_threshold(y_true, y_prob, cost_fn=COST_FN, cost_fp=COST_FP):
    """在给定代价下扫描阈值，返回最优阈值、最小代价、混淆矩阵与曲线数据。"""
    thresholds = np.unique(np.round(y_prob, 4))
    best_t, best_cost = 0.5, np.inf
    best_cm = None
    curve = []
    for t in thresholds:
        y_pred = (y_prob >= t).astype(int)
        tn, fp, fn, tp = confusion_matrix(y_true, y_pred).ravel()
        cost = cost_fn * fn + cost_fp * fp
        curve.append((t, cost, tn, fp, fn, tp))
        if cost < best_cost:
            best_cost, best_t, best_cm = cost, t, (tn, fp, fn, tp)
    return best_t, best_cost, best_cm, np.array(curve)

# ---------------- 滚动验证 (walk-forward by year) ----------------
years = sorted(df["year"].unique())  # [2023, 2024, 2025]
print("=" * 60)
print(f"滚动验证时间边界：按年度 walk-forward，年份 = {years}")

results = []
for i in range(1, len(years)):
    train_years = years[:i]
    test_year = years[i]
    train = df[df["year"].isin(train_years)]
    test = df[df["year"] == test_year]
    print(f"\n--- 折 {i}: 训练 {train_years} (n={len(train)}) | 测试 {test_year} (n={len(test)}) ---")

    for use_ind in [True, False]:
        Xtr, _ = build_features(train, INDUSTRY_COLS if use_ind else None)
        Xte, _ = build_features(test, INDUSTRY_COLS if use_ind else None)
        ytr, yte = train[TARGET].values, test[TARGET].values

        for name, model in [
            ("逻辑回归", LogisticRegression(max_iter=2000, random_state=SEED)),
            ("随机森林", RandomForestClassifier(n_estimators=300, random_state=SEED,
                                                max_depth=6, min_samples_leaf=5)),
        ]:
            model.fit(Xtr, ytr)
            y_prob = model.predict_proba(Xte)[:, 1]
            auc = roc_auc_score(yte, y_prob)
            t, cost, cm, curve = find_threshold(yte, y_prob)
            y_pred = (y_prob >= t).astype(int)
            prec = precision_score(yte, y_pred)
            rec = recall_score(yte, y_pred)
            f1 = f1_score(yte, y_pred)
            results.append({
                "折": i, "训练区间": "-".join(map(str, train_years)), "测试年": test_year,
                "行业哑变量": use_ind, "模型": name, "AUC": round(auc, 4),
                "Recall": round(rec, 4), "Precision": round(prec, 4), "F1": round(f1, 4),
                "阈值": round(t, 4), "代价": round(cost, 4),
                "混淆矩阵": f"TN{cm[0]} FP{cm[1]} FN{cm[2]} TP{cm[3]}",
            })
            print(f"  [{name} | ind={use_ind}] AUC={auc:.4f} Recall={rec:.4f} "
                  f"Precision={prec:.4f} F1={f1:.4f} 阈值={t:.4f}")

res_df = pd.DataFrame(results)
res_df.to_csv(os.path.join(OUT, "模型评估记录表.csv"), index=False, encoding="utf-8-sig")
print("\n模型评估记录表已输出。")

# ---------------- 最终模型（全量训练，用于记分卡与可解释性） ----------------
# 用最后一年(2025)作为留出测试集，之前作为训练，与滚动验证口径一致
train = df[df["year"].isin([2023, 2024])]
test = df[df["year"] == 2025]
Xtr, scaler = build_features(train, INDUSTRY_COLS, standardize=True)
Xte, _ = build_features(test, INDUSTRY_COLS, standardize=True, scaler=scaler)
ytr, yte = train[TARGET].values, test[TARGET].values

best_model = LogisticRegression(max_iter=2000, random_state=SEED)
best_model.fit(Xtr, ytr)
y_prob_test = best_model.predict_proba(Xte)[:, 1]
t_final, cost_final, cm_final, curve_final = find_threshold(yte, y_prob_test)
y_pred_test = (y_prob_test >= t_final).astype(int)

final_metrics = {
    "AUC": round(roc_auc_score(yte, y_prob_test), 4),
    "Recall": round(recall_score(yte, y_pred_test), 4),
    "Precision": round(precision_score(yte, y_pred_test), 4),
    "F1": round(f1_score(yte, y_pred_test), 4),
    "阈值": round(t_final, 4),
    "混淆矩阵": f"TN{cm_final[0]} FP{cm_final[1]} FN{cm_final[2]} TP{cm_final[3]}",
}
print("=" * 60)
print("最终模型（训练 2023-2024，测试 2025，逻辑回归 + 行业标准化）")
print(final_metrics)
pd.DataFrame([final_metrics]).to_csv(os.path.join(OUT, "最终模型指标.csv"),
                                     index=False, encoding="utf-8-sig")

# ---------------- Top5 全局驱动因素 ----------------
coef = pd.Series(best_model.coef_[0], index=Xtr.columns)
# 只看数值特征（排除行业哑变量），按绝对值排序
num_coef = coef[FEATURES].abs().sort_values(ascending=False)
print("\nTop5 全局驱动因素（|系数|降序）:")
print(num_coef.head(5).to_string())
pd.DataFrame({"特征": num_coef.index, "|系数|": num_coef.values}).to_csv(
    os.path.join(OUT, "Top5驱动因素.csv"), index=False, encoding="utf-8-sig")

# 保存系数与阈值供记分卡使用
pd.DataFrame({"特征": coef.index, "系数": coef.values}).to_csv(
    os.path.join(OUT, "模型系数.csv"), index=False, encoding="utf-8-sig")
np.save(os.path.join(OUT, "scaler_mean.npy"), scaler.mean_)
np.save(os.path.join(OUT, "scaler_scale.npy"), scaler.scale_)
np.save(os.path.join(OUT, "threshold.npy"), np.array([t_final]))
print("\n模型系数、scaler、阈值已保存。完成。")
