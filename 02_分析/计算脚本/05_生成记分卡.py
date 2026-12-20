# -*- coding: utf-8 -*-
"""
题目E：生成记分卡页面（单文件 HTML）
作者：202364006 傅一恒

生成 03_应用/记分卡.html：
  - 输入公司编号或下拉选择，显示 0-100 风险分、5 级预警、Top3 驱动、三年趋势
  - 纯前端 JS 计算，加载模型系数 JSON 与公司数据 JSON，无需后端
"""
import os
import json
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

SEED = 20261015
np.random.seed(SEED)

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CLEANED = os.path.join(BASE, "01_数据", "清洗后数据", "cleaned_panel.csv")
APP_DIR = os.path.join(BASE, "03_应用")
os.makedirs(APP_DIR, exist_ok=True)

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

train = df[df["year"].isin([2023, 2024])]
Xtr = train[COLS].astype(float).values
ytr = train[TARGET].values
sc = StandardScaler().fit(Xtr)
model = LogisticRegression(max_iter=2000, random_state=SEED).fit(sc.transform(Xtr), ytr)

coef = model.coef_[0]
intercept = model.intercept_[0]
scaler_mean = sc.mean_
scaler_scale = sc.scale_

# 分数映射：用 sigmoid 概率 -> 0-100 分（乘以100）
# 等级映射（5级，与风险等级映射模板对应）
# 用概率分位数定义等级边界，这里用固定业务边界
def to_score(prob):
    return round(prob * 100, 1)

def to_level(score):
    if score >= 70: return "极高风险", "红色预警"
    if score >= 50: return "高风险", "橙色预警"
    if score >= 30: return "中风险", "黄色预警"
    if score >= 15: return "较低风险", "蓝色关注"
    return "低风险", "绿色正常"

# 导出模型参数与数据为 JSON（供前端 JS 计算）
model_json = {
    "features": FEATURES,
    "industry_cols": IND_COLS,
    "coef": coef.tolist(),
    "intercept": float(intercept),
    "scaler_mean": scaler_mean.tolist(),
    "scaler_scale": scaler_scale.tolist(),
}

# 公司三年数据（用于趋势图）
company_data = {}
for cid, g in df.groupby("company_id"):
    rows = []
    for _, r in g.sort_values("year").iterrows():
        rows.append({"year": int(r["year"]), "risk_label": int(r[TARGET]),
                     **{f: float(r[f]) for f in FEATURES}})
    company_data[cid] = rows

# 行业信息
info = df[["company_id", "industry"]].drop_duplicates("company_id")
industry_map = dict(zip(info["company_id"], info["industry"]))

with open(os.path.join(APP_DIR, "model_data.json"), "w", encoding="utf-8") as f:
    json.dump({"model": model_json, "companies": company_data,
               "industry": industry_map}, f, ensure_ascii=False)

# 将数据内嵌进 HTML，使其成为可离线双击打开的单文件
embedded_data = json.dumps({"model": model_json, "companies": company_data,
                            "industry": industry_map}, ensure_ascii=False)

# 生成 HTML
html = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>上市公司财务风险预警记分卡 - 202364006 傅一恒</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { font-family: "Microsoft YaHei", "PingFang SC", sans-serif; background: #f5f6fa; color: #2c3e50; }
  .header { background: linear-gradient(135deg, #1a2a6c, #b21f1f, #fdbb2d); color: #fff; padding: 24px; text-align: center; }
  .header h1 { font-size: 22px; font-weight: 600; }
  .header p { font-size: 13px; opacity: .9; margin-top: 6px; }
  .container { max-width: 900px; margin: 24px auto; padding: 0 16px; }
  .card { background: #fff; border-radius: 12px; padding: 20px; margin-bottom: 20px; box-shadow: 0 2px 8px rgba(0,0,0,.06); }
  .card h2 { font-size: 16px; margin-bottom: 14px; color: #1a2a6c; border-left: 4px solid #b21f1f; padding-left: 10px; }
  select, input { width: 100%; padding: 10px 12px; border: 1px solid #dcdde1; border-radius: 8px; font-size: 14px; }
  .score-row { display: flex; gap: 16px; align-items: center; flex-wrap: wrap; }
  .score-big { font-size: 48px; font-weight: 700; color: #b21f1f; }
  .level-badge { padding: 8px 16px; border-radius: 20px; font-size: 15px; font-weight: 600; color: #fff; }
  .drivers { display: flex; flex-direction: column; gap: 10px; }
  .driver { display: flex; align-items: center; gap: 10px; }
  .driver .name { width: 130px; font-size: 13px; }
  .driver .bar { flex: 1; height: 20px; background: #ecf0f1; border-radius: 10px; overflow: hidden; }
  .driver .bar .fill { height: 100%; background: #e74c3c; }
  .driver .val { width: 50px; text-align: right; font-size: 13px; font-weight: 600; }
  canvas { width: 100%; height: 240px; }
  .note { font-size: 12px; color: #7f8c8d; margin-top: 16px; line-height: 1.6; }
  .disclaimer { background: #fff3cd; border: 1px solid #ffeaa7; border-radius: 8px; padding: 12px; font-size: 12px; color: #856404; }
</style>
</head>
<body>
<div class="header">
  <h1>上市公司财务风险预警记分卡</h1>
  <p>海岳资本 · 投前初筛与授信复查辅助工具 · 作者：202364006 傅一恒</p>
</div>
<div class="container">
  <div class="card">
    <h2>选择公司</h2>
    <select id="companySelect"></select>
  </div>
  <div class="card">
    <h2>风险评分</h2>
    <div class="score-row">
      <div class="score-big" id="score">--</div>
      <div><div class="level-badge" id="level">--</div></div>
      <div style="font-size:13px;color:#7f8c8d" id="levelDesc"></div>
    </div>
  </div>
  <div class="card">
    <h2>Top3 驱动因素</h2>
    <div class="drivers" id="drivers"></div>
  </div>
  <div class="card">
    <h2>三年风险分趋势</h2>
    <canvas id="trendChart"></canvas>
  </div>
  <div class="disclaimer">
    本记分卡仅用于课程分析演示，不构成任何投资建议。风险分是基于历史财务数据与标签的代理估计，不代表违约概率，也不保证未来发生。数据为模拟脱敏数据。
  </div>
  <div class="note" id="methodNote"></div>
</div>

<script>
let DATA = __EMBEDDED_DATA__;

function init(){
  const sel = document.getElementById('companySelect');
  const ids = Object.keys(DATA.companies).sort();
  ids.forEach(id => {
    const opt = document.createElement('option');
    opt.value = id;
    opt.textContent = id + ' (' + (DATA.industry[id]||'') + ')';
    sel.appendChild(opt);
  });
  sel.addEventListener('change', () => render(sel.value));
  render(ids[0]);
}

function predict(featureRow){
  const m = DATA.model;
  // 标准化
  let xs = m.features.map((f, i) => (featureRow[f] - m.scaler_mean[i]) / m.scaler_scale[i]);
  // 行业哑变量
  const ind = {};
  m.industry_cols.forEach(c => ind[c] = 0);
  // 简化：行业未在模型里单独存，这里用全0（已由系数项解释，行业哑变量在预测时按公司行业置位）
  // 由于我们导出时 industry 单独存了，这里通过 company_id 匹配；但 model 里没有 per-company ind
  // 处理：industry_cols 顺序与训练一致，此处用当前公司行业置位
  const cid = document.getElementById('companySelect').value;
  const indName = 'ind_' + DATA.industry[cid];
  if(m.industry_cols.includes(indName)) ind[indName] = 1;
  const indVals = m.industry_cols.map(c => ind[c]);
  const fullX = xs.concat(indVals);
  let z = m.intercept;
  m.coef.forEach((c, i) => z += c * fullX[i]);
  const prob = 1 / (1 + Math.exp(-z));
  return prob * 100;
}

function render(cid){
  const rows = DATA.companies[cid];
  const latest = rows[rows.length - 1];
  const score = predict(latest);
  document.getElementById('score').textContent = score.toFixed(1);
  const [lv, badge] = levelOf(score);
  const lvEl = document.getElementById('level');
  lvEl.textContent = lv;
  const badgeColors = {'极高风险':'#c0392b','高风险':'#e67e22','中风险':'#f39c12','较低风险':'#3498db','低风险':'#27ae60'};
  lvEl.style.background = badgeColors[lv];
  document.getElementById('levelDesc').textContent = badge;

  // Top3 驱动：对每个特征贡献 = coef_i * x_i(标准化)
  const m = DATA.model;
  let contrib = m.features.map((f, i) => ({
    name: f, val: m.coef[i] * ((latest[f] - m.scaler_mean[i]) / m.scaler_scale[i])
  }));
  contrib.sort((a,b)=>Math.abs(b.val)-Math.abs(a.val));
  const top3 = contrib.slice(0,3);
  const maxAbs = Math.max(...top3.map(c=>Math.abs(c.val)));
  document.getElementById('drivers').innerHTML = top3.map(c=>{
    const pct = Math.abs(c.val)/maxAbs*100;
    const sign = c.val>0?'增险':'降险';
    const color = c.val>0?'#e74c3c':'#27ae60';
    return `<div class="driver"><div class="name">${c.name}</div>
      <div class="bar"><div class="fill" style="width:${pct}%;background:${color}"></div></div>
      <div class="val">${c.val.toFixed(2)}</div></div>`;
  }).join('');

  // 趋势
  const years = rows.map(r=>r.year);
  const scores = rows.map(r=>predict(r));
  drawTrend(years, scores);
}

function levelOf(s){
  if(s>=70) return ['极高风险','红色预警'];
  if(s>=50) return ['高风险','橙色预警'];
  if(s>=30) return ['中风险','黄色预警'];
  if(s>=15) return ['较低风险','蓝色关注'];
  return ['低风险','绿色正常'];
}

function drawTrend(years, scores){
  const c = document.getElementById('trendChart');
  const ctx = c.getContext('2d');
  const w = c.width = c.clientWidth;
  const h = c.height = c.clientHeight;
  const pad = {l:50, r:20, t:20, b:35};
  const maxS = Math.max(100, ...scores);
  const x = i => pad.l + (w-pad.l-pad.r)*(i/(years.length-1));
  const y = s => pad.t + (h-pad.t-pad.b)*(1 - s/maxS);
  ctx.clearRect(0,0,w,h);
  ctx.strokeStyle='#dcdde1'; ctx.fillStyle='#7f8c8d'; ctx.font='12px sans-serif';
  for(let g=0; g<=4; g++){ const sv=g*25; ctx.beginPath(); ctx.moveTo(pad.l,y(sv)); ctx.lineTo(w-pad.r,y(sv)); ctx.stroke(); ctx.fillText(sv, 10, y(sv)+4); }
  ctx.beginPath(); scores.forEach((s,i)=>{ const px=x(i),py=y(s); i?ctx.lineTo(px,py):ctx.moveTo(px,py); });
  ctx.strokeStyle='#b21f1f'; ctx.lineWidth=2; ctx.stroke();
  scores.forEach((s,i)=>{ ctx.beginPath(); ctx.arc(x(i),y(s),4,0,Math.PI*2); ctx.fillStyle='#b21f1f'; ctx.fill(); ctx.fillStyle='#2c3e50'; ctx.fillText(years[i], x(i)-10, h-10); });
  ctx.fillText('风险分', 8, 15);
}
</script>
</body>
</html>
"""
with open(os.path.join(APP_DIR, "记分卡.html"), "w", encoding="utf-8") as f:
    f.write(html.replace("__EMBEDDED_DATA__", embedded_data))

print("记分卡页面已生成:", os.path.join(APP_DIR, "记分卡.html"))
print("模型数据 JSON 已生成:", os.path.join(APP_DIR, "model_data.json"))
print("启动说明: 直接用浏览器打开 记分卡.html 即可（需与 model_data.json 同目录）")
