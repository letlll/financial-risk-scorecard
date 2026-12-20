# -*- coding: utf-8 -*-
"""生成一页纸摘要 PDF"""
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REPORT_DIR = os.path.join(BASE, "04_报告")
os.makedirs(REPORT_DIR, exist_ok=True)

pdfmetrics.registerFont(TTFont("SimSun", "C:/Windows/Fonts/simsun.ttc"))
pdfmetrics.registerFont(TTFont("SimHei", "C:/Windows/Fonts/simhei.ttf"))

NAVY = HexColor("#1a2a6c")
title = ParagraphStyle("t", fontName="SimHei", fontSize=18, leading=26, alignment=TA_CENTER, textColor=NAVY)
sub = ParagraphStyle("s", fontName="SimSun", fontSize=10, leading=14, alignment=TA_CENTER, textColor=HexColor("#666"))
h = ParagraphStyle("h", fontName="SimHei", fontSize=12, leading=18, spaceBefore=10, spaceAfter=4, textColor=NAVY)
body = ParagraphStyle("b", fontName="SimSun", fontSize=10.5, leading=16, spaceAfter=3, firstLineIndent=21)

story = [
    Spacer(1, 8*mm),
    Paragraph("一页纸摘要：上市公司财务风险预警记分卡", title),
    Paragraph("作者：202364006 傅一恒　｜　面向管理层", sub),
    Spacer(1, 4*mm),
    Paragraph("问题", h),
    Paragraph("海岳资本投前初筛与授信复查依赖分析师个人经验，标准不一、结论相差两级、不可回溯。年报披露后需快速识别高风险企业。", body),
    Paragraph("方法", h),
    Paragraph("构建可解释财务风险记分卡：用 80 家上市公司 3 年财务面板（240 条），构造 20 个财务特征（六类）+ 8 个行业哑变量，逻辑回归 + 随机森林，按年度 walk-forward 滚动验证，按「漏判:误判=5:1」代价推导阈值。", body),
    Paragraph("关键发现", h),
    Paragraph("测试集 AUC 0.88、Recall 1.00（零漏判），达题目硬性要求；Top5 驱动为审计意见非标、现金比率、股权质押比例、利息保障倍数、权益乘数；代价驱动下阈值 0.04，宁可多查不漏高风险公司；新增「新能源」行业后 Recall 降至 0.6，属分布外（OOD）问题，需缩小适用范围。", body),
    Paragraph("建议", h),
    Paragraph("高风险（红色/橙色预警）公司转人工复核；新能源等新行业仅作初筛参考，不直接下结论；记分卡接入投前初筛流程，统一口径、保留审计痕迹。", body),
    Paragraph("限制", h),
    Paragraph("样本量小、标签为代理变量、未含股价/评级/舆情；风险分≠违约概率。仅用于课程分析，不构成投资建议。", body),
]

doc = SimpleDocTemplate(os.path.join(REPORT_DIR, "一页纸摘要.pdf"), pagesize=A4,
                        leftMargin=25*mm, rightMargin=25*mm, topMargin=20*mm, bottomMargin=20*mm)
doc.build(story)
print("一页纸摘要 PDF 已生成")
