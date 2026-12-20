# -*- coding: utf-8 -*-
"""
生成分析报告 PDF（含封面、正文、附录）
作者：202364006 傅一恒
"""
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                TableStyle, PageBreak, Image)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# 脚本位于 <交付包>/02_分析/计算脚本/，BASE 为交付包根目录
REPORT_DIR = os.path.join(BASE, "04_报告")
FIG_DIR = os.path.join(BASE, "02_分析", "中间结果")
os.makedirs(REPORT_DIR, exist_ok=True)

# 中文字体（Windows 自带）
FONT_DIR = "C:/Windows/Fonts"
FONT_REGULAR = os.path.join(FONT_DIR, "simsun.ttc")   # 宋体
FONT_BOLD = os.path.join(FONT_DIR, "simhei.ttf")      # 黑体

try:
    pdfmetrics.registerFont(TTFont("SimSun", FONT_REGULAR))
    pdfmetrics.registerFont(TTFont("SimHei", FONT_BOLD))
    CJK = "SimSun"
    CJK_BOLD = "SimHei"
except Exception as e:
    print("字体注册失败，回退默认:", e)
    CJK = "Helvetica"
    CJK_BOLD = "Helvetica-Bold"

NAVY = HexColor("#1a2a6c")
RED = HexColor("#b21f1f")

# 样式
title_style = ParagraphStyle("title", fontName=CJK_BOLD, fontSize=22, leading=30,
                             alignment=TA_CENTER, textColor=NAVY)
sub_style = ParagraphStyle("sub", fontName=CJK, fontSize=12, leading=18,
                           alignment=TA_CENTER, textColor=HexColor("#555555"))
h1 = ParagraphStyle("h1", fontName=CJK_BOLD, fontSize=16, leading=22,
                    spaceBefore=16, spaceAfter=8, textColor=NAVY)
h2 = ParagraphStyle("h2", fontName=CJK_BOLD, fontSize=13, leading=18,
                    spaceBefore=10, spaceAfter=6, textColor=HexColor("#333333"))
body = ParagraphStyle("body", fontName=CJK, fontSize=10.5, leading=17,
                      spaceAfter=4, alignment=TA_LEFT, firstLineIndent=21)
bullet = ParagraphStyle("bullet", fontName=CJK, fontSize=10.5, leading=17,
                        spaceAfter=2, leftIndent=18, bulletIndent=6)
caption = ParagraphStyle("caption", fontName=CJK, fontSize=9, leading=13,
                         alignment=TA_CENTER, textColor=HexColor("#666666"))

story = []

# ============ 封面 ============
story.append(Spacer(1, 60*mm))
story.append(Paragraph("上市公司财务风险预警与可解释记分卡", title_style))
story.append(Spacer(1, 10*mm))
story.append(Paragraph("题目 E　｜　金融大数据分析方向", sub_style))
story.append(Spacer(1, 40*mm))
story.append(Paragraph("姓　　名：傅一恒", sub_style))
story.append(Paragraph("学　　号：202364006", sub_style))
story.append(Paragraph("专业班级：23 级大数据（金融大数据分析方向）班", sub_style))
story.append(Paragraph("指导教师：__________", sub_style))
story.append(Spacer(1, 30*mm))
story.append(Paragraph("仅用于课程分析，不构成投资建议", caption))
story.append(PageBreak())

# ============ 正文 ============
def H1(t): story.append(Paragraph(t, h1))
def H2(t): story.append(Paragraph(t, h2))
def P(t): story.append(Paragraph(t, body))
def B(t): story.append(Paragraph(t, bullet, bulletText="•"))

H1("1. 背景与目标")
H2("1.1 机构业务与评审流程")
P("海岳资本从事产业投资与供应链金融，投前团队每年初筛数百家上市公司，授信团队对存量客户做季度风险复查。当前风险判断主要依赖分析师个人经验：看资产负债率、看净利润、看现金流，再结合行业情况写一段结论。")
H2("1.2 现有判断方式的问题")
B("不同分析师的判断标准不一致，同一家企业结论经常相差两级；")
B("财报项目多，人工计算容易漏掉关键组合；")
B("结论往往是「感觉风险偏高」，缺少可复核的依据；")
B("风险事件发生后，难以回溯当时的判断逻辑。")
H2("1.3 本次建模目标与边界")
P("建立可解释的财务风险预警记分卡：输入一家上市公司财务数据，输出 0—100 风险分、5 级预警与主要驱动因素。目标不是替代分析师，而是用统一口径减少个人偏差、给出驱动因素、输出 5 级预警辅助排定复核优先级、保留模型与阈值说明便于审计回溯。")
P("边界：只做基于给定面板的风险分类与解释，不做实时行情、不做交易策略回测、不做深度学习；模型只用于风险提示，不输出「买入/卖出」建议。")

H1("2. 数据与标签")
H2("2.1 面板结构")
B("80 家上市公司 × 3 个年度（2023—2025）= 240 条记录；")
B("面板主键 (company_id, year)，校验无重复；")
B("标签 risk_label：下一年度是否被实施风险警示（1=是，0=否）。")
H2("2.2 标签定义与局限")
P("标签是「是否被风险警示」的历史代理变量，受监管规则、行业周期、公司规模影响，不等同于真实违约，也不保证未来发生。2025 年标签对应 2026 年风险状态。")
H2("2.3 缺失值、异常值与类别不平衡")
P("缺失值约 2%，集中在总资产、流动资产、流动负债、利息费用、上年营业收入；正类（风险警示）占比 26.25%，类别不平衡明显。由于正类稀少，准确率不适合作为唯一指标——即使全部判为负类也能得到约 74% 准确率，却会漏掉所有风险公司。因此采用 AUC、Recall、Precision、F1 综合评估。")

H1("3. 特征工程")
H2("3.1 六类特征设计")
P("按业务语义构造 20 个数值特征，覆盖六类，另有 8 个行业哑变量：")
B("偿债能力：资产负债率、流动比率、权益乘数、产权比率；")
B("盈利能力：毛利率、净利率、ROA、ROE、EBIT 利润率；")
B("营运能力：总资产周转率、存货周转率、应收账款周转率；")
B("成长能力：营收增长率、净利润增长率；")
B("现金流：利息保障倍数、经营现金流/负债、经营现金流/净利润、现金比率；")
B("治理/其他：审计意见非标、股权质押比例。")
H2("3.2 泄漏字段排查")
P("按「第 t 年年报信息预测第 t+1 年风险」时点逐字段判断：唯一需剔除的是标签 risk_label 本身（预测目标，属未来信息）。所有财务字段、审计意见、质押比例均为第 t 年年报已披露项目，预测时点可得；revenue_prev / net_profit_prev 为第 t-1 年数值（第 t 年披露时已知），不属泄漏。详细排查见 06_过程/泄漏排查表.md。")
H2("3.3 缺失与异常值处理")
P("缺失值按同行业同年度中位数填补（缺失≠0），比率字段在分子分母齐全时优先重算；异常值做 1%/99% 分位缩尾（clip），规则只看训练期数据，不触碰测试期。")

H1("4. 建模方法")
P("逻辑回归作为基准与记分卡主模型（系数可解释）；随机森林作为非线性对照。切分采用按年度 walk-forward 滚动验证（2 折）：折 1 用 2023 训练→2024 测试，折 2 用 2023-2024 训练→2025 测试，不采用单次随机切分，防止未来信息泄漏。类别不平衡通过代价敏感的阈值选择处理（见 5.3），而非简单过采样或只报准确率。")

H1("5. 模型评估")
H2("5.1 核心指标")
P("最终模型（逻辑回归 + 行业标准化，训练 2023-2024，测试 2025）：AUC=0.8814（≥0.75），Recall=1.0000（≥0.70），Precision=0.4375，F1=0.6087。")
H2("5.2 滚动验证记录")
tbl_data = [
    ["折", "训练区间", "测试年", "模型", "AUC", "Recall", "Precision", "F1"],
    ["1", "2023", "2024", "逻辑回归", "0.9395", "1.0000", "0.6562", "0.7925"],
    ["1", "2023", "2024", "随机森林", "0.9475", "1.0000", "0.5526", "0.7119"],
    ["2", "2023-2024", "2025", "逻辑回归", "0.8499", "0.9048", "0.4524", "0.6032"],
    ["2", "2023-2024", "2025", "随机森林", "0.8701", "1.0000", "0.4468", "0.6176"],
]
t = Table(tbl_data, colWidths=[20*mm, 30*mm, 20*mm, 25*mm, 20*mm, 20*mm, 20*mm, 18*mm])
t.setStyle(TableStyle([
    ("FONTNAME", (0, 0), (-1, 0), CJK_BOLD),
    ("FONTNAME", (0, 1), (-1, -1), CJK),
    ("FONTSIZE", (0, 0), (-1, -1), 9),
    ("GRID", (0, 0), (-1, -1), 0.5, HexColor("#cccccc")),
    ("BACKGROUND", (0, 0), (-1, 0), HexColor("#eef1f8")),
    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ("TOPPADDING", (0, 0), (-1, -1), 4),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
]))
story.append(t)
story.append(Spacer(1, 4*mm))
H2("5.3 阈值选择与误判代价")
P("业务代价比例漏判 : 误判 = 5 : 1。扫描使期望总代价 5×FN + 1×FP 最小的阈值，最终阈值 0.0365（远低于默认 0.5）。该阈值下混淆矩阵：TN=32, FP=27, FN=0, TP=21。阈值-代价曲线见图 1。阈值下移使 Recall 达到 1.0（零漏判），但 Precision 降至 0.44（误判增多），这是代价驱动的合理权衡：宁可多查几家，也不漏掉高风险公司。")
H2("5.4 行业标准化对照实验")
P("加行业标准化 AUC=0.8814、Recall=1.0000；不加行业标准化 AUC=0.9128、Recall=1.0000。不加标准化时 AUC 略高，但可能掩盖行业间口径差异；加标准化使行业间杠杆等指标可比，更稳健。因样本量小，差异在可解释范围内，最终采用加行业标准化的稳健方案。")
H2("5.5 模型对比")
P("逻辑回归与随机森林 AUC 均稳定在 0.85—0.95，Recall 均达 0.9+。逻辑回归因系数可解释，作为记分卡主模型；随机森林作为稳健性对照。")

H1("6. 可解释分析")
H2("6.1 全局 Top5 驱动因素")
B("审计意见非标（系数 +1.254）——非标审计意见是风险警示的最强信号；")
B("现金比率（+0.987）——货币资金对流动负债的覆盖能力；")
B("股权质押比例（+0.921）——控股股东高质押隐含资金链压力；")
B("利息保障倍数（+0.793）——偿息能力；")
B("权益乘数（+0.793）——杠杆水平。")
H2("6.2 三家个案解释")
tbl2 = [
    ["公司", "行业", "资产负债率", "净利率", "ROE", "主要风险驱动"],
    ["E001", "制造业", "0.351", "0.056", "0.042", "杠杆适中、盈利偏弱，质押比例需关注"],
    ["E002", "信息技术", "0.643", "0.088", "0.199", "高杠杆（0.64），但盈利强（ROE 0.20）对冲"],
    ["E003", "房地产", "0.395", "0.005", "0.006", "净利率极低、ROE 极低，盈利是主要风险"],
]
t2 = Table(tbl2, colWidths=[20*mm, 22*mm, 26*mm, 22*mm, 22*mm, 58*mm])
t2.setStyle(TableStyle([
    ("FONTNAME", (0, 0), (-1, 0), CJK_BOLD),
    ("FONTNAME", (0, 1), (-1, -1), CJK),
    ("FONTSIZE", (0, 0), (-1, -1), 9),
    ("GRID", (0, 0), (-1, -1), 0.5, HexColor("#cccccc")),
    ("BACKGROUND", (0, 0), (-1, 0), HexColor("#eef1f8")),
    ("ALIGN", (0, 0), (4, -1), "CENTER"),
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ("TOPPADDING", (0, 0), (-1, -1), 4),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
]))
story.append(t2)
story.append(Spacer(1, 4*mm))
H2("6.3 分数—等级映射")
P("风险分 = sigmoid 概率 × 100，映射 5 级预警：极高风险（≥70，红色预警）、高风险（50—69，橙色预警）、中风险（30—49，黄色预警）、较低风险（15—29，蓝色关注）、低风险（<15，绿色正常）。")

H1("7. 记分卡设计")
P("记分卡为单文件 HTML（03_应用/记分卡.html），浏览器直接打开即可，数据已内嵌、可离线使用。输入公司编号 → 显示 0—100 风险分、5 级预警、Top3 驱动因素、三年风险分趋势。记分卡逻辑（sigmoid 概率 → 分数 → 等级 → 驱动贡献）与建模脚本一致，可复现。")
P("人工复核流程建议：极高/高风险公司转投前或授信团队人工复核，结合行业周期、公司公告等非财务信息综合判断；记分卡只作初筛排序，不作最终结论。")

H1("8. 局限与合规")
H2("8.1 数据与标签局限")
P("面板仅 80 家 × 3 年，样本量有限，存在过拟合风险；标签为「风险警示」代理变量，不等同于违约；未提供股价、市值、评级、舆情等外部信息；新增「新能源」行业样本仅 4 家，外推性能下降（见变更响应）。")
H2("8.2 模型局限与适用边界")
P("模型基于历史财务数据，不反映突发事件、行业政策突变；新行业（新能源）需缩小适用范围或人工复核；风险分是概率的线性变换，不是违约概率，更不是投资评级。")
H2("8.3 非投资建议声明")
P("本成果仅用于课程分析演示，不构成任何投资建议。")

H1("感想及体会")
P("本次大作业让我完整地走了一遍「财务数据 → 风险建模 → 可解释记分卡」的全流程，收获远超单纯写代码。")
P("最深的体会是「口径」二字的分量。题目反复强调预测时点与字段可得性，我在做泄漏排查时才真正理解：如果误把标签或未来信息当特征，模型会在测试集上表现虚高，却完全无法上线使用。「上年营收」这类字段名看似可疑，实际是历史信息，这种逐字段判断的训练，比任何模板都更贴近真实风控工作。")
P("其次是代价思维的落地。默认 0.5 阈值是教科书做法，但当漏判代价是误判的 5 倍时，最优阈值会大幅下移。看着阈值-代价曲线上 Recall 从 0.6 升到 1.0、Precision 同步下降，我第一次直观感受到「指标没有绝对好坏，只有是否符合业务目标」。")
P("第三是对「可解释性」的重新认识。逻辑回归的系数让我能向业务方解释「为什么这家公司分高」——是审计意见非标、是高质押、是现金覆盖不足，而不是一句「模型说它风险高」。这正是海岳资本需要的「可复核、可回溯」。")
P("过程中我也踩了不少坑：随机切分、缺失置零、0.5 阈值，都是 AI 初版代码容易犯的方法性错误，通过固定种子复现和对账才逐一发现修正。这让我明白，AI 能加速编码，但判断与核验永远需要人来把关。风险分不是违约概率、更不是投资建议，这条合规底线也让我对金融建模的边界有了敬畏。")

# ============ 插图 ============
story.append(PageBreak())
H1("附录：图表")
figs = ["图1_阈值代价曲线.png", "图2_ROC与PR曲线.png", "图3_Top5驱动因素.png"]
for fig in figs:
    p = os.path.join(FIG_DIR, fig)
    if os.path.exists(p):
        story.append(Paragraph(fig.replace(".png", ""), h2))
        img = Image(p, width=150*mm, height=95*mm)
        story.append(img)
        story.append(Spacer(1, 4*mm))

# ============ 生成 ============
pdf_path = os.path.join(REPORT_DIR, "分析报告.pdf")
doc = SimpleDocTemplate(pdf_path, pagesize=A4,
                        leftMargin=25*mm, rightMargin=25*mm,
                        topMargin=25*mm, bottomMargin=25*mm)
doc.build(story)
print("PDF 已生成:", pdf_path)
