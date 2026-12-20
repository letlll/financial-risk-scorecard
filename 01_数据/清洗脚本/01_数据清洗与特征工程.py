# -*- coding: utf-8 -*-
"""
题目E：上市公司财务风险预警与可解释记分卡
步骤1：数据清洗与特征工程
作者：202364006 傅一恒
随机种子：20261015

本脚本完成：
  1) 面板主键校验 (company_id, year) 唯一性
  2) 缺失值 / 异常值 / 类别不平衡统计
  3) 泄漏字段排查（按 "第 t 年年报披露后预测第 t+1 年风险" 的时点）
  4) 特征构造（15+ 个，覆盖六类）与特征说明表输出
  5) 清洗后数据落盘
"""
import os
import pandas as pd
import numpy as np

SEED = 20261015
np.random.seed(SEED)

# 脚本位于 <交付包>/01_数据/清洗脚本/ 下，往上三级为交付包根目录
BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# 原始数据：素材包与交付包同在工作区根目录，往上一级再进 materials/E
RAW_DIR = os.environ.get("RAW_DIR", os.path.join(BASE, "..", "materials", "E"))
OUT_DIR = os.path.join(BASE, "01_数据", "清洗后数据")
ANALYSIS_DIR = os.path.join(BASE, "02_分析", "中间结果")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(ANALYSIS_DIR, exist_ok=True)

# ---------------- 1. 读入 ----------------
company = pd.read_csv(os.path.join(RAW_DIR, "company_info.csv"), encoding="utf-8-sig")
panel = pd.read_csv(os.path.join(RAW_DIR, "financial_panel.csv"), encoding="utf-8-sig")

# ---------------- 2. 主键校验 ----------------
print("=" * 60)
print("面板主键 (company_id, year) 唯一性校验")
dup = panel.duplicated(subset=["company_id", "year"]).sum()
print(f"  面板记录数: {len(panel)}")
print(f"  重复主键数: {dup}")
print(f"  公司数: {panel['company_id'].nunique()}, 年度范围: {panel['year'].min()}~{panel['year'].max()}")
print(f"  每家公司的年度记录数分布:\n{panel.groupby('company_id')['year'].count().value_counts().to_dict()}")
assert dup == 0, "存在重复主键，需处理"

# ---------------- 3. 缺失值统计 ----------------
print("=" * 60)
print("缺失值统计（缺失率）")
miss = panel.isnull().sum()
miss_rate = (miss / len(panel) * 100).round(2)
miss_df = pd.DataFrame({"缺失数": miss, "缺失率%": miss_rate})
print(miss_df[miss_df["缺失数"] > 0].to_string())

# ---------------- 4. 类别不平衡 ----------------
print("=" * 60)
print("标签类别不平衡")
vc = panel["risk_label"].value_counts()
print(vc.to_string())
print(f"  正类占比: {vc.get(1, 0) / len(panel):.2%}")

# ---------------- 5. 泄漏字段排查 ----------------
# 预测时点：第 t 年年报（次年4月底前披露）之后，预测第 t+1 年是否被风险警示。
# 可得的字段：全部第 t 年已披露报表项目（含 t 年审计意见、t 年质押比例）。
# 不可得/泄漏字段：risk_label 本身（预测目标）及任何用到 t+1 年信息的变量。
# 注意：revenue_prev / net_profit_prev 是"上年数"，即第 t-1 年数值，在第 t 年披露时已可得，不算泄漏。
leak_fields = ["risk_label"]  # 标签本身不作为特征
print("=" * 60)
print(f"泄漏字段（剔除）: {leak_fields}")
print("说明：其余字段均为第 t 年年报已披露项目，预测时点可得；")
print("      revenue_prev/net_profit_prev 为第 t-1 年数（第 t 年披露时已知），可用。")

# ---------------- 6. 合并与特征构造 ----------------
df = panel.merge(company[["company_id", "industry"]], on="company_id", how="left")

# 6.1 六类财务指标（偿债、盈利、营运、成长、现金流、其他/治理）
df["资产负债率"] = df["total_liabilities"] / df["total_assets"]
df["流动比率"] = df["current_assets"] / df["current_liabilities"]
df["权益乘数"] = df["total_assets"] / df["equity"]
df["产权比率"] = df["total_liabilities"] / df["equity"]

df["毛利率"] = df["gross_profit"] / df["revenue"]
df["净利率"] = df["net_profit"] / df["revenue"]
df["总资产报酬率ROA"] = df["net_profit"] / df["total_assets"]
df["净资产收益率ROE"] = df["net_profit"] / df["equity"]
df["EBIT利润率"] = df["ebit"] / df["revenue"]

df["总资产周转率"] = df["revenue"] / df["total_assets"]
df["存货周转率"] = df["revenue"] / df["inventory"]
df["应收账款周转率"] = df["revenue"] / df["receivables"]

df["营收增长率"] = (df["revenue"] - df["revenue_prev"]) / df["revenue_prev"]
df["净利润增长率"] = (df["net_profit"] - df["net_profit_prev"]) / df["net_profit_prev"]

df["利息保障倍数"] = df["ebit"] / df["interest_expense"]
df["经营现金流/负债"] = df["operating_cash_flow"] / df["total_liabilities"]
df["经营现金流/净利润"] = df["operating_cash_flow"] / df["net_profit"]
df["现金比率"] = df["cash"] / df["current_liabilities"]

# 治理/其他（原始字段，直接可用）
df["审计意见非标"] = df["audit_opinion"]
df["股权质押比例"] = df["pledge_ratio"]

# 行业编码（one-hot 用于模型；原始 industry 保留用于标准化）
industry_dummies = pd.get_dummies(df["industry"], prefix="ind")
df = pd.concat([df, industry_dummies], axis=1)

# ---------------- 7. 缺失值处理 ----------------
# 缺失主要集中在 total_assets、current_assets、current_liabilities、interest_expense、revenue_prev
# 策略：比率类字段缺失 -> 用同公司同年份可推导则推导，否则按同行业同年中位数填补（非0）
# 本数据量小，采用：数值类用同行业同年中位数填补；比率类在分子分母齐全时重算
num_cols = ["total_assets", "current_assets", "current_liabilities",
            "interest_expense", "revenue_prev", "net_profit_prev"]
before = len(df)
for c in num_cols:
    if df[c].isnull().sum() > 0:
        df[c] = df.groupby(["industry", "year"])[c].transform(
            lambda s: s.fillna(s.median()))
        # 若仍有缺失（某行业某年全缺），用整体中位数
        df[c] = df[c].fillna(df[c].median())

# 重算受缺失影响的比率
for c in ["资产负债率", "流动比率", "权益乘数", "产权比率", "总资产报酬率ROA",
          "净资产收益率ROE", "总资产周转率", "存货周转率", "应收账款周转率",
          "经营现金流/负债", "利息保障倍数", "现金比率"]:
    df[c] = df[c].replace([np.inf, -np.inf], np.nan)
    df[c] = df[c].fillna(df[c].median())

# 兜底：彻底清除任何残留的 inf / NaN（除数为 0 等边界情况）
df = df.replace([np.inf, -np.inf], np.nan)
num_feat_all = ["资产负债率", "流动比率", "权益乘数", "产权比率", "毛利率", "净利率",
                "总资产报酬率ROA", "净资产收益率ROE", "EBIT利润率", "总资产周转率",
                "存货周转率", "应收账款周转率", "营收增长率", "净利润增长率",
                "利息保障倍数", "经营现金流/负债", "经营现金流/净利润", "现金比率",
                "审计意见非标", "股权质押比例"]
for c in num_feat_all:
    if df[c].isnull().any():
        df[c] = df[c].fillna(df[c].median())
assert df[num_feat_all].isnull().sum().sum() == 0, "仍存在 NaN"

print("=" * 60)
print(f"缺失处理后样本量: {len(df)}（处理前 {before}，无删行）")

# ---------------- 8. 异常值处理（缩尾） ----------------
# 对连续比率特征做 1%/99% 分位缩尾，规则只看训练期数据（本步骤仅对全量描述性处理，建模时按折内训练集计算）
ratio_cols = ["资产负债率", "流动比率", "权益乘数", "产权比率", "毛利率", "净利率",
              "总资产报酬率ROA", "净资产收益率ROE", "EBIT利润率", "总资产周转率",
              "存货周转率", "应收账款周转率", "营收增长率", "净利润增长率",
              "利息保障倍数", "经营现金流/负债", "经营现金流/净利润", "现金比率"]
for c in ratio_cols:
    lo, hi = df[c].quantile(0.01), df[c].quantile(0.99)
    df[c] = df[c].clip(lo, hi)

# ---------------- 9. 输出 ----------------
feature_cols = [
    # 偿债能力
    "资产负债率", "流动比率", "权益乘数", "产权比率",
    # 盈利能力
    "毛利率", "净利率", "总资产报酬率ROA", "净资产收益率ROE", "EBIT利润率",
    # 营运能力
    "总资产周转率", "存货周转率", "应收账款周转率",
    # 成长能力
    "营收增长率", "净利润增长率",
    # 现金流
    "利息保障倍数", "经营现金流/负债", "经营现金流/净利润", "现金比率",
    # 治理/其他
    "审计意见非标", "股权质押比例",
]
# 特征清单（15+，含行业 one-hot 时更多）
industry_cols = [c for c in df.columns if c.startswith("ind_")]

df.to_csv(os.path.join(OUT_DIR, "cleaned_panel.csv"), index=False, encoding="utf-8-sig")

# 特征说明表
feat_desc = {
    "资产负债率": ("偿债", "总负债/总资产", "-", "越高风险越高"),
    "流动比率": ("偿债", "流动资产/流动负债", "+", "越高偿债能力越强"),
    "权益乘数": ("偿债", "总资产/所有者权益", "-", "杠杆越高风险越高"),
    "产权比率": ("偿债", "总负债/所有者权益", "-", "越高风险越高"),
    "毛利率": ("盈利", "毛利/营业收入", "+", "越高盈利质量越好"),
    "净利率": ("盈利", "净利润/营业收入", "+", "越高盈利能力越强"),
    "总资产报酬率ROA": ("盈利", "净利润/总资产", "+", "越高资产效率越好"),
    "净资产收益率ROE": ("盈利", "净利润/所有者权益", "+", "越高股东回报越好"),
    "EBIT利润率": ("盈利", "息税前利润/营业收入", "+", "越高经营盈利越强"),
    "总资产周转率": ("营运", "营业收入/总资产", "+", "越高运营效率越高"),
    "存货周转率": ("营运", "营业收入/存货", "+", "越高存货周转越快"),
    "应收账款周转率": ("营运", "营业收入/应收账款", "+", "越高回款越快"),
    "营收增长率": ("成长", "(营收-上年营收)/上年营收", "+", "越高成长越好"),
    "净利润增长率": ("成长", "(净利润-上年净利润)/上年净利润", "+", "越高成长越好"),
    "利息保障倍数": ("现金流", "EBIT/利息费用", "+", "越高偿息能力越强"),
    "经营现金流/负债": ("现金流", "经营现金流净额/总负债", "+", "越高现金流越健康"),
    "经营现金流/净利润": ("现金流", "经营现金流净额/净利润", "+", "越接近1盈利质量越高"),
    "现金比率": ("现金流", "货币资金/流动负债", "+", "越高短期偿债能力越强"),
    "审计意见非标": ("治理", "审计意见(1=非标)", "-", "非标意见风险更高"),
    "股权质押比例": ("治理", "控股股东质押比例", "-", "越高风险越高"),
}
feat_df = pd.DataFrame([
    {"特征名": k, "类别": v[0], "定义": v[1], "预期方向": v[2], "说明": v[3]}
    for k, v in feat_desc.items()
])
feat_df.to_csv(os.path.join(ANALYSIS_DIR, "特征说明表.csv"), index=False, encoding="utf-8-sig")

print("=" * 60)
print(f"特征清单共 {len(feature_cols)} 个数值特征 + {len(industry_cols)} 个行业哑变量")
print(f"清洗后数据已输出: {os.path.join(OUT_DIR, 'cleaned_panel.csv')}")
print(f"特征说明表已输出: {os.path.join(ANALYSIS_DIR, '特征说明表.csv')}")
print("完成。")
