# -*- coding: utf-8 -*-
"""
题目E：生成 Word 报告（完全复刻李年皓的格式模板，内容用傅一恒真实结果）
作者：202364006 傅一恒

格式规范（对齐同课同学 202364014 李年皓）：
- 页面：A4，上下边距 2.54cm，左右边距 3.17cm
- 封面：黑体，标题15pt加粗居中、字段14pt左对齐（全角空格对齐）、底部注14pt
- 目录：Times New Roman，「目 录」18pt加粗居中，一级12pt加粗/二级11pt，tab+页码
- 正文：大标题16pt加粗居中；一级黑体14pt加粗(outline0)；二级黑体12pt加粗(outline1)；三级黑体12pt加粗(outline2)
- 正文段落：宋体12pt，1.5倍行距，首行缩进0.24cm(2字符)，两端对齐
- 表格：Table Grid，表头8pt加粗
"""
import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REPORT_DIR = os.path.join(BASE, "04_报告")
FIG_DIR = os.path.join(BASE, "02_分析", "中间结果", "图")
CODE_DIR = os.path.join(BASE, "02_分析", "中间结果", "代码截图")
OUT = os.path.join(REPORT_DIR, "上市公司财务风险预警与可解释记分卡.docx")

doc = Document()

# 页面设置：A4，上下2.54cm，左右3.17cm
sec = doc.sections[0]
sec.page_width = Emu(7560310)
sec.page_height = Emu(10692130)
sec.top_margin = Emu(914400)
sec.bottom_margin = Emu(914400)
sec.left_margin = Emu(1141095)
sec.right_margin = Emu(1141095)

# 默认样式
style = doc.styles["Normal"]
style.font.name = "Times New Roman"
style.font.size = Pt(12)
style._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")


def set_run(run, east_asia="宋体", west="Times New Roman", size=12, bold=False):
    run.font.name = west
    run.font.size = Pt(size)
    run.font.bold = bold
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:ascii"), west)
    rfonts.set(qn("w:hAnsi"), west)
    rfonts.set(qn("w:eastAsia"), east_asia)


def add_p(text="", align=None, east="宋体", west="Times New Roman", size=12,
          bold=False, line_spacing=None, first_indent=None, outline=None):
    p = doc.add_paragraph()
    if align is not None:
        p.alignment = align
    if text:
        r = p.add_run(text)
        set_run(r, east, west, size, bold)
    pf = p.paragraph_format
    if line_spacing is not None:
        pf.line_spacing = line_spacing
    if first_indent is not None:
        pf.first_line_indent = Emu(first_indent)
    if outline is not None:
        pPr = p._p.get_or_add_pPr()
        ol = OxmlElement("w:outlineLvl")
        ol.set(qn("w:val"), str(outline))
        pPr.append(ol)
    return p


def add_body(text):
    """正文：宋体12pt，1.5倍行距，首行缩进2字符，两端对齐"""
    return add_p(text, align=WD_ALIGN_PARAGRAPH.JUSTIFY, east="宋体", size=12,
                 line_spacing=1.5, first_indent=304800)


def add_h1(text):
    """一级标题：黑体14pt加粗，outline=0，行距1.3"""
    return add_p(text, align=WD_ALIGN_PARAGRAPH.LEFT, east="黑体", size=14,
                 bold=True, line_spacing=1.3, outline=0)


def add_h2(text):
    """二级标题：黑体12pt加粗，outline=1"""
    return add_p(text, align=WD_ALIGN_PARAGRAPH.LEFT, east="黑体", size=12,
                 bold=True, outline=1)


def add_h3(text):
    """三级标题：黑体12pt加粗，outline=2"""
    return add_p(text, align=WD_ALIGN_PARAGRAPH.LEFT, east="黑体", size=12,
                 bold=True, outline=2)


def add_image(path, caption, width_cm=15):
    if os.path.exists(path):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run()
        run.add_picture(path, width=Cm(width_cm))
        cp = doc.add_paragraph()
        cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = cp.add_run(caption)
        set_run(r, "宋体", "Times New Roman", 9.5, bold=True)


def add_table(headers, rows, caption):
    cp = doc.add_paragraph()
    cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = cp.add_run(caption)
    set_run(r, "宋体", "Times New Roman", 9.5, bold=True)
    table = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    table.style = "Table Grid"
    for j, h in enumerate(headers):
        cell = table.cell(0, j)
        cell.text = ""
        pr = cell.paragraphs[0].add_run(str(h))
        set_run(pr, "宋体", "Times New Roman", 8, bold=True)
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            cell = table.cell(i + 1, j)
            cell.text = ""
            pr = cell.paragraphs[0].add_run(str(v))
            set_run(pr, "宋体", "Times New Roman", 8)


# ============ 封面 ============
add_p()  # 空行
add_p()  # 空行
add_p("2026— 2027学年（1）学期", WD_ALIGN_PARAGRAPH.CENTER, "黑体", "Times New Roman", 14)
add_p()  # 空行
add_p("大作业名称：题目E：上市公司财务风险预警与可解释记分卡",
      WD_ALIGN_PARAGRAPH.CENTER, "黑体", "Times New Roman", 15, bold=True)
add_p()
add_p()
# 字段左对齐（全角空格对齐，与李年皓一致）
add_p("姓    名：      傅一恒      ", WD_ALIGN_PARAGRAPH.LEFT, "黑体", "Times New Roman", 14)
add_p("年    级：23级", WD_ALIGN_PARAGRAPH.LEFT, "黑体", "Times New Roman", 14)
add_p("专业班级：23级大数据（金融大数据分析方向）班", WD_ALIGN_PARAGRAPH.LEFT, "黑体", "Times New Roman", 14)
add_p("学    号：     202364006    ", WD_ALIGN_PARAGRAPH.LEFT, "黑体", "Times New Roman", 14)
add_p("指导教师：                  ", WD_ALIGN_PARAGRAPH.LEFT, "黑体", "Times New Roman", 14)
add_p()
add_p()
add_p("注:评分标准和各项标准满分仅供教师参考", WD_ALIGN_PARAGRAPH.LEFT, "宋体", "Times New Roman", 14)
doc.add_page_break()

# ============ 目录 ============
add_p("目  录", WD_ALIGN_PARAGRAPH.CENTER, "宋体", "Times New Roman", 18, bold=True)
toc = [
    ("一、总体介绍", 1, True),
    ("（一）本次项目背景及目的", 1, False),
    ("（二）数据介绍", 1, False),
    ("（三）技术说明", 1, False),
    ("二、数据分析", 1, True),
    ("（一）数据观察", 1, False),
    ("（二）数据清洗", 3, False),
    ("（三）数据分析", 4, False),
    ("三、数据可视化", 6, True),
    ("（一）配置可视化环境", 6, False),
    ("（二）绘图设置与图表呈现", 6, False),
    ("四、运行结果及总结分析", 9, True),
    ("（一）模型达标与全局 Top5 驱动", 9, False),
    ("（二）3 家个案公司解释", 9, False),
    ("（三）风险分公式、5 级映射与单调性检验", 9, False),
    ("（四）可解释记分卡网页实现", 10, False),
    ("（五）第三步变更响应（CR-E-01）", 10, False),
    ("（六）可执行业务建议、局限与合规声明", 12, False),
    ("五、感想及体会", 12, True),
    ("附  录", 13, True),
]
for text, page, is_h1 in toc:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    r = p.add_run(text)
    set_run(r, "宋体", "Times New Roman", 12 if is_h1 else 11, bold=is_h1)
    # tab + 页码
    r2 = p.add_run(f"\t{page}")
    set_run(r2, "宋体", "Times New Roman", 12 if is_h1 else 11, bold=is_h1)
doc.add_page_break()

# ============ 正文大标题 ============
add_p("题目E：上市公司财务风险预警与可解释记分卡",
      WD_ALIGN_PARAGRAPH.CENTER, "宋体", "Times New Roman", 16, bold=True)

# ============ 一、总体介绍 ============
add_h1("一、总体介绍")
add_h2("（一）本次项目背景及目的")
add_body("海岳资本从事产业投资与供应链金融，投前尽调与授信评审须在年报披露后快速识别高风险企业；传统人工读报效率低且标准不一（评审结论常差两级）。本项目站在量化分析实习生视角，围绕「用第 t 年年报信息预测第 t+1 年风险警示」构建可解释财务风险记分卡，输出 0—100 风险分、5 级预警与主要驱动因素，按「数据清洗与泄漏排查 → 逻辑回归/随机森林滚动验证及 5:1 代价阈值推导 → 变更单 CR-E-01 响应」三步推进，最终交付单文件离线记分卡网页与完整过程留痕。")
add_h2("（二）数据介绍")
add_body("原始数据（v1）为脱敏模拟数据（公司名称虚构，金额以人民币元计）：company_info.csv（80 行，E001—E080）与 financial_panel.csv（240 行，80 家 × 2023—2025 年），包含资产负债表、利润表、现金流量表与审计意见、股权质押等治理字段。标签 risk_label 表示「下一年度是否被实施风险警示」。第三步增量数据新增 20 家（E081—E100），含「新能源」「建筑业」两个新行业。")
add_h2("（三）技术说明")
add_body("环境采用 Python 3.13（pandas、numpy、scikit-learn、matplotlib）。AI 协作分工如实记录：前期清洗、建模、页面及过程文档由 WorkBuddy 辅助编写；正式报告与一页纸摘要由本人核对数据口径后撰写。全套核心代码均附姓名与学号（傅一恒 202364006）注释截图（代码 1—9）。")

# ============ 二、数据分析 ============
add_h1("二、数据分析")
add_h2("（一）数据观察")
add_h3("1. 准备建模环境")
add_body("在 common.py 中集中设定路径、随机种子 20261015、代价比例（COST_FN=5, COST_FP=1）及 20 项候选特征口径；全套核心代码均附姓名与学号（傅一恒 202364006）注释截图。")
add_h3("2. 读入公司信息与财务面板，确认面板主键")
add_body("校验得 company_info 主键 company_id（80 行）与 financial_panel 复合主键 company_id+year（240 行）均零重复且无孤立编号，完整覆盖 2023—2025 年并按「t 年年报 → t+1 年风险」对齐。")
add_h3("3. 检查数据（手算对账、缺失与不平衡、泄漏排查）")
add_body("手算对账按固定规程选取 E072、E024、E013 三家公司 2025 年 × 6 指标（偿债、盈利、营运各 2 项）共 18 个值，与 common.py 输出比对（明细见附录 A1）：18 个值最大绝对差 0.0000，完全对账。")
add_body("3.1 缺失值与类别不平衡。原始 240 行仅 5 字段存在缺失：total_assets 缺 1 行（0.42%）、current_assets 缺 3 行（1.25%）、current_liabilities 缺 5 行（2.08%）、interest_expense 缺 5 行（2.08%）、revenue_prev 缺 7 行（2.92%）。正类（风险）占比 26.25%，类别不平衡明显，故不以准确率为唯一指标。")
add_body("3.2 预测时点与泄漏字段排查。逐字段核查披露时点（全部 20 项见附录 A3）：剔除 risk_label（目标本身）；audit_opinion（模拟字段仅标 0/1、缺具体内容）保留但做敏感性分析；其余财务字段均为第 t 年年报已披露项目，预测时点可得；revenue_prev/net_profit_prev 为第 t-1 年数值（第 t 年披露时已知），不属泄漏。")
add_h2("（二）数据清洗")
add_body("1. 重复数据处理：主键校验 company_info 与 financial_panel 均零重复，增量数据中 2 家「房地产业」统一为「房地产」，公司数与年度数不变。2. 缺失值处理：严禁以 0 填补财务比率分母；先以恒等式（总负债 + 所有者权益）还原 total_assets，其余按同行业同年度中位数填补。3. 异常值处理：1%/99% 分位缩尾，规则只看训练期数据，不触碰测试期。")
add_h2("（三）数据分析")
add_body("1. 建模与 2 折滚动验证：构建 L2 正则逻辑回归基准与随机森林对照，按时间做 2 折滚动验证（折 1：2023 → 2024 选超参定阈值；折 2：2023—2024 → 2025 只测一次）。主模型为逻辑回归 + 行业标准化。")
add_body("2. 5:1 代价阈值推导与行业标准化实验：判预警期望代价 1×(1-p)、不预警 5×p，理论阈值为 p*=1/6≈0.167。因 L2 正则（C=0.1）压缩输出概率，在验证期拟合 Platt 校准得 a=1.634、b=0.708，令校准概率 = 1/6 反解原始阈值 logit=(-1.609-0.708)/1.634=-1.418，得校准后的代价阈值 0.195（主口径）。")

add_table(
    ["口径", "阈值", "AUC", "Recall", "Precision", "F1", "TN/FP/FN/TP", "代价"],
    [
        ["默认 0.5", "0.500", "0.871", "0.762", "0.615", "0.681", "49/10/5/16", 35],
        ["理论 0.167", "0.167", "0.871", "0.810", "0.472", "0.597", "40/19/4/17", 39],
        ["代价最小", "0.047", "0.871", "1.000", "0.396", "0.568", "27/32/0/21", 32],
        ["理论反解(主口径)", "0.195", "0.871", "0.810", "0.486", "0.607", "41/18/4/17", 38],
    ],
    "表4  四种分类阈值在验证期与测试期表现对比（v1 逻辑回归主模型）"
)

# ============ 三、数据可视化 ============
add_h1("三、数据可视化")
add_h2("（一）配置可视化环境")
add_body("make_figures.py 采用 matplotlib Agg 后端，注册系统微软雅黑字体（msyh.ttc，回退 SimHei），设定 axes.unicode_minus=False 与中文字体回退，保证中文与负号正常显示。")
add_h2("（二）绘图设置与图表呈现")
add_body("全报告共 11 张分析图（图 1—图 11，200 dpi 高清图，于本节按序呈示）加 9 张代码截图（附姓名学号注释）。")

fig_captions = {
    "图1_阈值代价曲线.png": "图1  阈值—代价曲线",
    "图2_ROC_PR曲线.png": "图2  ROC 曲线与 PR 曲线",
    "图3_混淆矩阵.png": "图3  混淆矩阵",
    "图4_Top5驱动.png": "图4  全局 Top5 驱动因素",
    "图5_特征重要性.png": "图5  特征重要性 Top15",
    "图6_个案分数分解.png": "图6  个案分数分解",
    "图7_风险分分布.png": "图7  风险分分布",
    "图8_单调性检验.png": "图8  单调性检验",
    "图9_类别不平衡.png": "图9  类别不平衡",
    "图10_行业风险分布.png": "图10  行业风险分布",
    "图11_变更响应对比.png": "图11  变更响应 v1/v2 对比",
}
for fn, cap in fig_captions.items():
    add_image(os.path.join(FIG_DIR, fn), cap, width_cm=15)

# ============ 四、运行结果及总结分析 ============
add_h1("四、运行结果及总结分析")
add_h2("（一）模型达标与全局 Top5 驱动")
add_body("v1 逻辑回归主模型（C=0.1，阈值 0.195）在 2025 年测试期（80 家，21 正类）取得 AUC 0.871（≥0.75）、Recall 0.810（≥0.70）、Precision 0.486、F1 0.607、PR-AUC 0.770（TP=17、FP=18、FN=4、TN=41，代价 38），全面达标。全局 Top5 驱动（每高 1 个标准差对应风险分变化）依次为：净利润增长率、存货周转率、权益乘数、产权比率、应收账款周转率。")
add_h2("（二）3 家个案公司解释")
add_body("按固定规则选取 2025 年 3 家个案，「基准分 + 13 项贡献」与模型输出全精度一致：E072（标签 1，100.0 分/5 级命中）因净利润增长率（+50.0 分）、存货周转率（+30.6 分）、权益乘数（+27.5 分）共振推高；E024（标签 0，0.0 分）因净利润增长率 -50.0 分大幅降险；E013（标签 1，0.0 分）虽权益乘数 +21.1 分、产权比率 +14.2 分，但被净利润增长率 -50.0 分、应收账款周转率 -30.1 分抵消，为漏判样本（见附录 A1 与图 6）。")
add_h2("（三）风险分公式、5 级映射与单调性检验")
add_body("记分卡采用风险分 = clip(50 + 10/ln2 × (logit(p) − logit(阈值)), 0, 100)，50 分锚定验证校准后的代价阈值（达到或超过 50 分触发预警），未截断线性刻度上每 +10 分对应原始模型输出几率（odds）翻倍；风险分仅为预警排序分，不等于违约概率。5 级划分：<30 为 1 级低风险、30—40 为 2 级较低风险、40—50 为 3 级关注、50—60 为 4 级预警、≥60 为 5 级高度预警。单调性检验（图 8）显示测试期 1—5 级正类占比依次为 0.0%、14.3%、16.7%、20.0%、35.5%，严格单调上升，验证记分卡排序有效性。")
add_h2("（四）可解释记分卡网页实现")
add_body("主交付形态为单文件离线网页 03_应用/记分卡.html（由最终模型支撑，数据内嵌，双击即可离线打开），遵循课程数据合规要求。页面涵盖公司检索、0—100 风险分、5 级预警、Top3 驱动因素、三年风险分趋势。")
add_h2("（五）第三步变更响应（CR-E-01）")
add_body("数据核对发现关键差异：（1）新行业实际有 2 个（新能源 4 家 + 建筑业 1 家），而非变更单所写 1 个；（2）增量 2 家「房地产业」已统一为「房地产」；（3）标签口径微调影响 11 个样本。v2 含新行业时逻辑回归 AUC 降至 0.798、Recall 降至 0.6（低于 0.70），反映新行业财务结构差异导致的外推性能下降。最终采用「R3+R4 组合（风险集 + 未见行业转人工复核）」：对新能源等未见行业转人工复核，缩小适用范围，保证主模型在适用人群内达标。")
add_h2("（六）可执行业务建议、局限与合规声明")
add_body("可执行建议：（1）投前与授信评审岗：4 级预警（50—60 分）执行季度 + 专项人工复核并收紧授信；5 级高度预警（≥60 分）按月复核、暂缓投前立项并提报风控会审议；（2）风控合规岗：独立落实非标审计意见一票转人工复核、质押比例 ≥50% 重点核查；（3）未见行业（新能源等）一律转人工复核。局限：样本量有限（80 家 × 3 年）、标签为风险警示代理变量而非违约、新行业外推能力下降。合规声明：本成果仅用于课程分析演示，不构成任何投资建议。")

# ============ 五、感想及体会 ============
add_h1("五、感想及体会")
add_body("完成本次财务风险预警记分卡项目，深刻体会到在金融数据分析中「先定时点与口径，再谈模型」的重要性。项目初期，请 AI 助手按常规思路快速生成了第一版脚本，但对照课程任务要求逐项核查后，暴露出典型的方法性陷阱：一是混合不同年份做分组交叉验证而未按时间顺序滚动切分；二是沿用默认 0.5 阈值或只按两类错误率等权的 Youden 指数，忽视了漏判与误判 5:1 的业务代价；三是把年报期可能与警示同期形成的字段误当可预测特征。逐一修正后，我真正理解了「口径」二字的分量——泄漏排查不是走过场，而是决定模型能否上线的生死线。其次是代价思维的落地：看着阈值—代价曲线上 Recall 与 Precision 的此消彼长，我第一次直观感受到「指标没有绝对好坏，只有是否符合业务目标」。最后是可解释性的价值：逻辑回归系数让我能向业务方解释「为什么这家公司分高」，而不是一句「模型说它风险高」，这正是海岳资本需要的可复核、可回溯。过程中我深刻认识到，AI 能加速编码，但判断与核验永远需要人来把关；风险分不是违约概率、更不是投资建议，这条合规底线让我对金融建模的边界有了敬畏。")

# ============ 附录 ============
add_h1("附  录")
add_h2("附录 A1  3 家个案公司 × 6 指标手算与脚本对账汇总表（18 行）")
add_body("手算对账 18 行，最大绝对差 0.0000，见 02_分析/中间结果/手算对账18行.csv。")
add_h2("附录 A2  20 个候选财务特征口径与入模情况清单")
add_body("20 特征口径（偿债/盈利/营运/成长/现金流/治理六类），见 02_分析/指标口径卡.csv。")
add_h2("附录 A3  全字段披露时点与泄漏排查表（共 20 项）")
add_body("泄漏排查 20 项，见 02_分析/中间结果/泄漏排查表.csv。")
add_h2("附录 A4  滚动验证模型评估记录明细")
add_body("2 折 × 2 模型 × 2 口径 = 8 行，见 02_分析/中间结果/模型评估记录表.csv。")
add_h2("附录 A5  风险等级映射与单调性检验")
add_body("5 级映射 + 测试期警示率检验，见 02_分析/中间结果/测试期分数分布.csv。")
add_h2("附录 A6  四种分类阈值对比与变更响应方案对比")
add_body("四种阈值对比 + v1/v2 变更响应，见 02_分析/中间结果/四种阈值对比.csv。")
add_h2("附录 A7  交付文件清单、代码截图索引与一键复现说明")
add_body("代码 1—9，均附傅一恒 202364006 姓名学号注释；一键复现见 README.md。")

# ============ 代码截图 ============
add_h1("附：代码截图索引")
code_files = sorted([f for f in os.listdir(CODE_DIR) if f.endswith(".png")])
for cf in code_files:
    add_image(os.path.join(CODE_DIR, cf), cf.replace(".png", ""), width_cm=15)

doc.save(OUT)
print("Word 报告已保存:", OUT)
print("分析图:", len(fig_captions), "张，代码截图:", len(code_files), "张")
