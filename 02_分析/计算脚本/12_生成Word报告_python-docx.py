# -*- coding: utf-8 -*-
"""
题目E：生成完整 Word 报告（封面 + 目录 + 正文 + 11图 + 附录）
作者：202364006 傅一恒

用 python-docx 直接生成，绕过编辑器 IPC 服务，稳定可靠。
封面（学年学期/大作业名称/姓名/年级/专业班级/学号/指导教师）
目录 + 五章正文 + 11 张分析图 + 9 张代码截图 + 附录 A1—A7
"""
import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REPORT_DIR = os.path.join(BASE, "04_报告")
FIG_DIR = os.path.join(BASE, "02_分析", "中间结果", "图")
CODE_DIR = os.path.join(BASE, "02_分析", "中间结果", "代码截图")
OUT = os.path.join(REPORT_DIR, "上市公司财务风险预警与可解释记分卡.docx")

doc = Document()

# 设置默认字体
style = doc.styles["Normal"]
style.font.name = "宋体"
style.font.size = Pt(12)
style._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")


def set_font(run, name="宋体", size=12, bold=False, color=None):
    run.font.name = name
    run.font.size = Pt(size)
    run.font.bold = bold
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    if color:
        run.font.color.rgb = RGBColor(*color)


def add_para(text="", align=None, name="宋体", size=12, bold=False, color=None):
    p = doc.add_paragraph()
    if align is not None:
        p.alignment = align
    if text:
        r = p.add_run(text)
        set_font(r, name, size, bold, color)
    return p


def add_heading(text, level=1):
    p = doc.add_paragraph()
    name = "黑体"
    size = 14 if level == 1 else 12
    r = p.add_run(text)
    set_font(r, name, size, bold=True)
    # 设置大纲级别
    pPr = p._p.get_or_add_pPr()
    from docx.oxml import OxmlElement
    outlineLvl = OxmlElement("w:outlineLvl")
    outlineLvl.set(qn("w:val"), str(level - 1))
    pPr.append(outlineLvl)
    return p


def add_image(path, caption, width_cm=15):
    if os.path.exists(path):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run()
        run.add_picture(path, width=Cm(width_cm))
        cp = doc.add_paragraph()
        cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = cp.add_run(caption)
        set_font(r, "宋体", 9, bold=False)


def add_table(headers, rows, caption):
    cp = doc.add_paragraph()
    cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = cp.add_run(caption)
    set_font(r, "宋体", 10, bold=True)
    table = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    table.style = "Table Grid"
    for j, h in enumerate(headers):
        cell = table.cell(0, j)
        cell.text = ""
        pr = cell.paragraphs[0].add_run(str(h))
        set_font(pr, "宋体", 9, bold=True)
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            cell = table.cell(i + 1, j)
            cell.text = ""
            pr = cell.paragraphs[0].add_run(str(v))
            set_font(pr, "宋体", 9)


# ============ 封面 ============
add_para()
add_para()
add_para("2026—2027 学年（1）学期", WD_ALIGN_PARAGRAPH.CENTER, "宋体", 14)
add_para()
add_para()
add_para("大作业名称：题目 E", WD_ALIGN_PARAGRAPH.CENTER, "宋体", 14)
add_para("上市公司财务风险预警与可解释记分卡", WD_ALIGN_PARAGRAPH.CENTER, "黑体", 22, bold=True)
add_para()
add_para()
add_para("姓　　名：傅一恒", WD_ALIGN_PARAGRAPH.CENTER, "宋体", 14)
add_para("年　　级：23 级", WD_ALIGN_PARAGRAPH.CENTER, "宋体", 14)
add_para("专业班级：23 级大数据（金融大数据分析方向）班", WD_ALIGN_PARAGRAPH.CENTER, "宋体", 14)
add_para("学　　号：202364006", WD_ALIGN_PARAGRAPH.CENTER, "宋体", 14)
add_para("指导教师：＿＿＿＿＿＿", WD_ALIGN_PARAGRAPH.CENTER, "宋体", 14)
doc.add_page_break()

# ============ 目录 ============
add_para("目　录", WD_ALIGN_PARAGRAPH.CENTER, "黑体", 16, bold=True)
toc_items = [
    "一、总体介绍",
    "（一）本次项目背景及目的",
    "（二）数据介绍",
    "（三）技术说明",
    "二、数据分析",
    "（一）数据观察",
    "（二）数据清洗",
    "（三）数据分析",
    "三、数据可视化",
    "四、运行结果及总结分析",
    "五、感想及体会",
    "附　录",
]
for item in toc_items:
    add_para(item, None, "宋体", 12)
doc.add_page_break()

# ============ 正文 ============
add_para("题目E：上市公司财务风险预警与可解释记分卡", WD_ALIGN_PARAGRAPH.CENTER, "黑体", 16, bold=True)

def body(text):
    add_para(text, None, "宋体", 12)

# 一、总体介绍
add_heading("一、总体介绍", 1)
add_heading("（一）本次项目背景及目的", 2)
body("海岳资本从事产业投资与供应链金融，投前尽调与授信评审须在年报披露后快速识别高风险企业；传统人工读报效率低且标准不一（评审结论常差两级）。本项目站在量化分析实习生视角，围绕「用第 t 年年报信息预测第 t+1 年风险警示」构建可解释财务风险记分卡，输出 0—100 风险分、5 级预警与主要驱动因素，按「数据清洗与泄漏排查 → 逻辑回归/随机森林滚动验证及 5:1 代价阈值推导 → 变更单 CR-E-01 响应」三步推进，最终交付单文件离线记分卡网页与完整过程留痕。")
add_heading("（二）数据介绍", 2)
body("原始数据（v1）为脱敏模拟数据（公司名称虚构，金额以人民币元计）：company_info.csv（80 行，E001—E080）与 financial_panel.csv（240 行，80 家 × 2023—2025 年），包含资产负债表、利润表、现金流量表与审计意见、股权质押等治理字段。标签 risk_label 表示「下一年度是否被实施风险警示」。第三步增量数据新增 20 家（E081—E100），含「新能源」「建筑业」两个新行业。")
add_heading("（三）技术说明", 2)
body("环境采用 Python 3.13（pandas、numpy、scikit-learn、matplotlib）。AI 协作分工如实记录：前期清洗、建模、页面及过程文档由 WorkBuddy 辅助编写；正式报告与一页纸摘要由本人核对数据口径后撰写。全套核心代码均附姓名与学号（傅一恒 202364006）注释截图（代码 1—9）。")

# 二、数据分析
add_heading("二、数据分析", 1)
add_heading("（一）数据观察", 2)
body("1. 准备建模环境：在脚本中集中设定路径、随机种子 20261015、代价比例（COST_FN=5, COST_FP=1）及 20 项候选特征口径。")
body("2. 读入公司信息与财务面板，确认面板主键：company_id（80 行）与 company_id+year（240 行）均零重复且无孤立编号，完整覆盖 2023—2025 年。")
body("3. 检查数据：手算对账按固定规程选取 E072、E024、E013 三家公司 2025 年 × 6 指标（偿债、盈利、营运各 2 项）共 18 个值，与脚本输出比对，最大绝对差 0.0000，完全对账（附录 A1）。")
body("缺失值与类别不平衡：原始 240 行仅 5 字段存在缺失——total_assets 缺 1 行（0.42%）、current_assets 缺 3 行（1.25%）、current_liabilities 缺 5 行（2.08%）、interest_expense 缺 5 行（2.08%）、revenue_prev 缺 7 行（2.92%）。正类占比 26.25%，类别不平衡明显，故不以准确率为唯一指标。")
body("预测时点与泄漏字段排查：逐字段核查披露时点（20 项见附录 A3），剔除 risk_label（目标本身）；audit_opinion（模拟字段仅 0/1）保留但做敏感性分析；其余财务字段均为第 t 年年报已披露项目。")
add_heading("（二）数据清洗", 2)
body("1. 重复数据处理：主键校验均零重复，增量数据「房地产业」统一为「房地产」。2. 缺失值处理：严禁以 0 填补财务比率分母，先以恒等式还原可推导项，其余按同行业同年度中位数填补。3. 异常值处理：1%/99% 分位缩尾，规则只看训练期。")
add_heading("（三）数据分析", 2)
body("1. 建模与 2 折滚动验证：构建 L2 正则逻辑回归基准与随机森林对照，按时间做 2 折滚动验证（折 1：2023 → 2024；折 2：2023—2024 → 2025）。主模型为逻辑回归 + 行业标准化。")
body("2. 5:1 代价阈值推导：判预警期望代价 1×(1-p)、不预警 5×p，理论阈值 p*=1/6≈0.167。因 L2 正则（C=0.1）压缩输出概率，验证期拟合 Platt 校准得 a=1.634、b=0.708，令校准概率=1/6 反解原始阈值 logit=(-1.609-0.708)/1.634=-1.418，得校准后代价阈值 0.195（主口径）。")

add_table(
    ["口径", "阈值", "AUC", "Recall", "Precision", "F1", "TN/FP/FN/TP", "代价"],
    [
        ["默认 0.5", "0.500", "0.871", "0.762", "0.615", "0.681", "49/10/5/16", 35],
        ["理论 0.167", "0.167", "0.871", "0.810", "0.472", "0.597", "40/19/4/17", 39],
        ["代价最小", "0.047", "0.871", "1.000", "0.396", "0.568", "27/32/0/21", 32],
        ["理论反解(主口径)", "0.195", "0.871", "0.810", "0.486", "0.607", "41/18/4/17", 38],
    ],
    "表 4  四种分类阈值在测试期表现对比（v1 逻辑回归主模型）"
)

# 三、数据可视化
add_heading("三、数据可视化", 1)
body("绘图脚本采用 matplotlib Agg 后端，注册系统微软雅黑字体，设定 axes.unicode_minus=False 与中文字体回退。全报告共 11 张分析图 + 9 张代码截图。")

fig_captions = {
    "图1_阈值代价曲线.png": "图 1  阈值—代价曲线（测试期 2025）",
    "图2_ROC_PR曲线.png": "图 2  ROC 曲线与 PR 曲线",
    "图3_混淆矩阵.png": "图 3  混淆矩阵（主口径阈值 0.195）",
    "图4_Top5驱动.png": "图 4  全局 Top5 驱动因素",
    "图5_特征重要性.png": "图 5  特征重要性 Top15",
    "图6_个案分数分解.png": "图 6  3 家个案公司分数分解",
    "图7_风险分分布.png": "图 7  测试期 80 家风险分分布",
    "图8_单调性检验.png": "图 8  单调性检验",
    "图9_类别不平衡.png": "图 9  类别不平衡",
    "图10_行业风险分布.png": "图 10  行业风险分布",
    "图11_变更响应对比.png": "图 11  变更响应 v1/v2 对比",
}
for fn, cap in fig_captions.items():
    add_image(os.path.join(FIG_DIR, fn), cap, width_cm=15)

# 四、运行结果及总结分析
add_heading("四、运行结果及总结分析", 1)
add_heading("（一）模型达标与全局 Top5 驱动", 2)
body("v1 逻辑回归主模型（C=0.1，阈值 0.195）在 2025 年测试期（80 家，21 正类）取得 AUC 0.871（≥0.75）、Recall 0.810（≥0.70）、Precision 0.486、F1 0.607、PR-AUC 0.770（TP=17、FP=18、FN=4、TN=41，代价 38），全面达标。全局 Top5 驱动（每高 1 个标准差对应风险分变化）依次为：净利润增长率、存货周转率、权益乘数、产权比率、应收账款周转率。")
add_heading("（二）3 家个案公司解释", 2)
body("按固定规则选取 2025 年 3 家个案，「基准分 + 贡献」与模型输出全精度一致：E072（标签 1，100.0 分/5 级命中）因净利润增长率（+50.0 分）、存货周转率（+30.6 分）、权益乘数（+27.5 分）共振推高；E024（标签 0，0.0 分）因净利润增长率 -50.0 分大幅降险；E013（标签 1，0.0 分）虽权益乘数 +21.1 分、产权比率 +14.2 分，但被净利润增长率 -50.0 分、应收账款周转率 -30.1 分抵消，为漏判样本。")
add_heading("（三）风险分公式、5 级映射与单调性检验", 2)
body("记分卡采用风险分 = clip(50 + 10/ln2 × (logit(p) − logit(阈值)), 0, 100)，50 分锚定验证校准后的代价阈值，每 +10 分对应 odds 翻倍；风险分仅为预警排序分，不等于违约概率。5 级划分：<30 为 1 级低风险、30—40 为 2 级、40—50 为 3 级关注、50—60 为 4 级预警、≥60 为 5 级高度预警。单调性检验显示测试期 1—5 级正类占比依次为 0.0%、14.3%、16.7%、20.0%、35.5%，严格单调上升。")
add_heading("（四）可解释记分卡网页实现", 2)
body("主交付形态为单文件离线网页 03_应用/记分卡.html（数据内嵌，双击即可离线打开），涵盖公司检索、0—100 风险分、5 级预警、Top3 驱动因素、三年风险分趋势。")
add_heading("（五）第三步变更响应（CR-E-01）", 2)
body("数据核对发现关键差异：（1）新行业实际有 2 个（新能源 4 家 + 建筑业 1 家），而非变更单所写 1 个；（2）增量「房地产业」已统一为「房地产」；（3）标签口径微调影响 11 个样本。v2 含新行业时逻辑回归 AUC 降至 0.798、Recall 降至 0.6（低于 0.70），反映新行业财务结构差异导致的外推性能下降。最终采用「R3+R4 组合」：对新能源等未见行业转人工复核，缩小适用范围，保证主模型在适用人群内达标。")
add_heading("（六）可执行业务建议、局限与合规声明", 2)
body("可执行建议：（1）投前与授信评审岗：4 级预警执行季度 + 专项人工复核并收紧授信；5 级高度预警按月复核、暂缓投前立项并提报风控会审议；（2）风控合规岗：独立落实非标审计意见一票转人工复核、质押比例 ≥50% 重点核查；（3）未见行业一律转人工复核。局限：样本量有限、标签为风险警示代理变量而非违约、新行业外推能力下降。合规声明：本成果仅用于课程分析演示，不构成任何投资建议。")

# 五、感想及体会
add_heading("五、感想及体会", 1)
body("完成本次财务风险预警记分卡项目，深刻体会到在金融数据分析中「先定时点与口径，再谈模型」的重要性。项目初期，请 AI 助手按常规思路快速生成了第一版脚本，但对照课程任务要求逐项核查后，暴露出典型的方法性陷阱：一是混合不同年份做分组交叉验证而未按时间顺序滚动切分；二是沿用默认 0.5 阈值或只按两类错误率等权的 Youden 指数，忽视了漏判与误判 5:1 的业务代价；三是把年报期可能与警示同期形成的字段误当可预测特征。逐一修正后，我真正理解了「口径」二字的分量——泄漏排查不是走过场，而是决定模型能否上线的生死线。其次是代价思维的落地：看着阈值—代价曲线上 Recall 与 Precision 的此消彼长，我第一次直观感受到「指标没有绝对好坏，只有是否符合业务目标」。最后是可解释性的价值：逻辑回归系数让我能向业务方解释「为什么这家公司分高」，而不是一句「模型说它风险高」，这正是海岳资本需要的可复核、可回溯。过程中我深刻认识到，AI 能加速编码，但判断与核验永远需要人来把关；风险分不是违约概率、更不是投资建议，这条合规底线让我对金融建模的边界有了敬畏。")

# ============ 附录 ============
add_heading("附　录", 1)
add_heading("附录 A1  3 家个案公司 × 6 指标手算与脚本对账汇总表（18 行）", 2)
body("手算对账 18 行，最大绝对差 0.0000，见 02_分析/中间结果/手算对账18行.csv。")
add_heading("附录 A2  20 个候选财务特征口径与入模情况清单", 2)
body("20 特征口径（偿债/盈利/营运/成长/现金流/治理六类），见 02_分析/指标口径卡.csv。")
add_heading("附录 A3  全字段披露时点与泄漏排查表（共 20 项）", 2)
body("泄漏排查 20 项，见 02_分析/中间结果/泄漏排查表.csv。")
add_heading("附录 A4  滚动验证模型评估记录明细", 2)
body("2 折 × 2 模型 × 2 口径 = 8 行，见 02_分析/中间结果/模型评估记录表.csv。")
add_heading("附录 A5  风险等级映射与单调性检验", 2)
body("5 级映射 + 测试期警示率检验，见 02_分析/中间结果/测试期分数分布.csv。")
add_heading("附录 A6  四种分类阈值对比与变更响应方案对比", 2)
body("四种阈值对比 + v1/v2 变更响应，见 02_分析/中间结果/四种阈值对比.csv。")
add_heading("附录 A7  交付文件清单、代码截图索引与一键复现说明", 2)
body("代码 1—9，均附傅一恒 202364006 姓名学号注释；一键复现见 README.md。")

# ============ 代码截图 ============
add_heading("附：代码截图索引", 1)
code_files = sorted([f for f in os.listdir(CODE_DIR) if f.endswith(".png")])
for cf in code_files:
    add_image(os.path.join(CODE_DIR, cf), cf.replace(".png", ""), width_cm=15)

doc.save(OUT)
print("Word 报告已保存:", OUT)
print("分析图:", len(fig_captions), "张，代码截图:", len(code_files), "张")
