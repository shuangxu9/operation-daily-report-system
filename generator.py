# -*- coding: utf-8 -*-
"""
双输出生成模块：HTML（Jinja2）+ PDF（ReportLab）。
"""

from pathlib import Path

from jinja2 import Template
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm, cm
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer,
                                 Table, TableStyle, PageBreak)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# === 注册中文字体 ===
_FONT_PATH = "C:\\Windows\\Fonts\\simhei.ttf"
pdfmetrics.registerFont(TTFont("SimHei", _FONT_PATH))

REPORT_DIR = Path("运营日报")

# ────────────────────────── Jinja2 HTML 模板 ──────────────────────────

_HTML_TEMPLATE = Template("""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>{{ date }} 运营日报</title>
<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
body { font-family: "Microsoft YaHei", "SimHei", sans-serif; background: #f5f5f5; padding: 20px; color: #222; }
.container { max-width: 800px; margin: 0 auto; background: #fff; padding: 30px 35px; border-radius: 6px; box-shadow: 0 1px 6px rgba(0,0,0,0.08); }
h1 { font-size: 22px; text-align: center; color: #1a1a2e; margin-bottom: 20px; padding-bottom: 12px; border-bottom: 2px solid #e8a87c; }
.conclusion { background: #fef6f0; border-left: 4px solid #e8a87c; padding: 14px 18px; margin-bottom: 24px; border-radius: 4px; }
.conclusion p { font-size: 15px; line-height: 1.7; }
.section-title { font-size: 17px; font-weight: bold; color: #1a1a2e; margin: 24px 0 12px 0; padding-left: 10px; border-left: 3px solid #e8a87c; }
.summary-grid { display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 20px; }
.summary-card { flex: 1; min-width: 130px; background: #fafafa; border: 1px solid #eee; border-radius: 6px; padding: 12px 14px; text-align: center; }
.summary-card .label { font-size: 12px; color: #888; margin-bottom: 4px; }
.summary-card .value { font-size: 20px; font-weight: bold; color: #1a1a2e; }
.summary-card .value.green { color: #27ae60; }
.summary-card .value.red { color: #e74c3c; }
table { width: 100%; border-collapse: collapse; margin-bottom: 20px; font-size: 13px; }
th { background: #1a1a2e; color: #fff; padding: 8px 10px; text-align: center; font-weight: normal; }
td { padding: 7px 10px; border-bottom: 1px solid #eee; text-align: center; }
tr:nth-child(even) td { background: #fafafa; }
.hot { color: #27ae60; font-weight: bold; }
.slow { color: #e74c3c; }
.warn { color: #e67e22; }
.suggestion-item { background: #f0f9ff; border-left: 3px solid #3498db; padding: 10px 14px; margin: 8px 0; border-radius: 3px; font-size: 14px; line-height: 1.6; }
.tag { display: inline-block; font-size: 11px; padding: 1px 8px; border-radius: 10px; margin-left: 4px; }
.tag.green { background: #e8f8f0; color: #27ae60; }
.tag.red { background: #fde8e8; color: #e74c3c; }
.tag.orange { background: #fef3e2; color: #e67e22; }
.footer { text-align: center; font-size: 11px; color: #aaa; margin-top: 24px; padding-top: 12px; border-top: 1px solid #eee; }
@media (max-width: 600px) {
  .container { padding: 15px; }
  .summary-card { min-width: 100px; }
  table { font-size: 12px; }
}
</style>
</head>
<body>
<div class="container">
  <h1>{{ date }} 运营日报</h1>

  <!-- 一、核心结论 -->
  <div class="section-title">结论</div>
  <div class="conclusion">
    <p>{{ conclusion }}</p>
  </div>

  <!-- 二、总数据 -->
  <div class="section-title">总数据</div>
  <div class="summary-grid">
    <div class="summary-card">
      <div class="label">总销售额</div>
      <div class="value green">¥{{ "{:,.2f}".format(summary.total_sales) }}</div>
    </div>
    <div class="summary-card">
      <div class="label">总成本</div>
      <div class="value red">¥{{ "{:,.2f}".format(summary.total_cost) }}</div>
    </div>
    <div class="summary-card">
      <div class="label">总利润</div>
      <div class="value green">¥{{ "{:,.2f}".format(summary.total_profit) }}</div>
    </div>
    <div class="summary-card">
      <div class="label">总销量</div>
      <div class="value">{{ summary.total_sold_qty }} 杯</div>
    </div>
    <div class="summary-card">
      <div class="label">订单数</div>
      <div class="value">{{ summary.total_orders }} 单</div>
    </div>
  </div>

  <!-- 三、核心指标概览 -->
  <div class="section-title">核心指标概览</div>
  <table>
    <tr><th>指标</th><th>当日</th><th>昨日</th><th>环比</th><th>备注</th></tr>
    {% for ind in core_table %}
    <tr>
      <td>{{ ind.name }}</td>
      <td>{{ ind.value }}</td>
      <td>{{ ind.yesterday }}</td>
      <td>{{ ind.change }}</td>
      <td>{% if ind.remark %}<span class="tag orange">{{ ind.remark }}</span>{% endif %}</td>
    </tr>
    {% endfor %}
  </table>

  <!-- 四、时段销售分析 -->
  <div class="section-title">时段销售分析</div>
  <table>
    <tr><th>时段</th><th>订单量</th><th>销售额</th><th>占比</th><th>标识</th></tr>
    {% for tp in time_periods %}
    <tr>
      <td>{{ tp.period }}</td>
      <td>{{ tp.orders }}</td>
      <td>¥{{ "{:,.0f}".format(tp.sales) }}</td>
      <td>{{ "{:.1%}".format(tp.ratio) }}</td>
      <td>{% if '高峰' in tp.peak %}<span class="tag green">{{ tp.peak }}</span>{% else %}{{ tp.peak }}{% endif %}</td>
    </tr>
    {% endfor %}
  </table>

  <!-- 五、热销与滞销商品 -->
  <div class="section-title">热销与滞销商品</div>
  <table>
    <tr><th>排名</th><th>商品</th><th>销量</th><th>销售额</th><th>毛利率</th></tr>
    {% for p in products %}
    <tr>
      <td>{{ p.rank }}</td>
      <td>{{ p.name }}</td>
      <td>{{ p.sales_qty }}</td>
      <td>¥{{ "{:,.1f}".format(p.sales_amount) }}</td>
      <td>{{ "{:.0%}".format(p.margin) }}</td>
    </tr>
    {% endfor %}
  </table>

  <!-- 六、库存状态 -->
  <div class="section-title">库存状态</div>
  {% if warnings %}
  <table>
    <tr><th>原料</th><th>单位</th><th>剩余</th><th>安全线</th><th>状态</th></tr>
    {% for m in warnings %}
    <tr>
      <td>{{ m.name }}</td>
      <td>{{ m.unit }}</td>
      <td>{{ m.remaining }}</td>
      <td>{{ m.safety_stock }}</td>
      <td><span class="tag red">{{ m.status }}</span></td>
    </tr>
    {% endfor %}
  </table>
  {% else %}
  <p style="color: #27ae60; font-size: 14px; margin-bottom: 16px;">所有原料库存均正常，暂无预警。</p>
  {% endif %}

  <!-- 七、营销活动效果 -->
  <div class="section-title">营销活动效果</div>
  <table>
    <tr><th>活动</th><th>引流人数</th><th>转化订单</th><th>转化金额</th><th>成本</th><th>ROI</th></tr>
    {% for m in marketing %}
    <tr>
      <td>{{ m.name }}</td>
      <td>{{ m.visitors }}</td>
      <td>{{ m.orders }}</td>
      <td>¥{{ m.amount }}</td>
      <td>¥{{ m.cost }}</td>
      <td>{{ m.roi }}</td>
    </tr>
    {% endfor %}
  </table>

  <!-- 八、明日行动建议 -->
  <div class="section-title">明日行动建议</div>
  {% for s in suggestions %}
  <div class="suggestion-item">{{ loop.index }}. {{ s }}</div>
  {% endfor %}

  <div class="footer">自动生成 | {{ date }}</div>
</div>
</body>
</html>
""")

# ──────────────────────── PDF 生成（ReportLab）─────────────────────────

_STYLES = getSampleStyleSheet()


def _make_title_style():
    return ParagraphStyle(
        "TitleCN", fontName="SimHei", fontSize=16, alignment=1,
        spaceAfter=16, spaceBefore=6,
    )


def _make_h2_style():
    return ParagraphStyle(
        "H2CN", fontName="SimHei", fontSize=12, spaceBefore=14,
        spaceAfter=6, leading=16,
    )


def _make_body_style():
    return ParagraphStyle(
        "BodyCN", fontName="SimHei", fontSize=9, leading=14,
        spaceAfter=6,
    )


def _make_small_style():
    return ParagraphStyle(
        "SmallCN", fontName="SimHei", fontSize=8, leading=12,
        spaceAfter=4,
    )


def _make_conclusion_style():
    return ParagraphStyle(
        "ConclusionCN", fontName="SimHei", fontSize=10,
        leading=16, spaceAfter=10,
        backColor=colors.Color(0.996, 0.965, 0.941),
        borderPadding=(6, 8, 6, 10),
        borderWidth=0, leftIndent=0,
    )


def _build_pdf_story(data: dict, analysis: dict) -> list:
    """构建 PDF 的故事流（段落 + 表格）。"""
    story = []
    ts = _make_title_style()
    h2 = _make_h2_style()
    body = _make_body_style()
    conclusion = _make_conclusion_style()

    # 标题
    story.append(Paragraph(f"{data['date']} 运营日报", ts))
    story.append(Spacer(1, 4))

    # 一、核心结论
    story.append(Paragraph("结论", h2))
    story.append(Paragraph(analysis["conclusion_text"], conclusion))
    story.append(Spacer(1, 4))

    # 二、总数据 - 5 卡片用表格展示
    story.append(Paragraph("总数据", h2))
    summary = analysis["summary"]
    summary_data = [
        ["总销售额", "总成本", "总利润", "总销量", "订单数"],
        [
            f"¥{summary['total_sales']:,.2f}",
            f"¥{summary['total_cost']:,.2f}",
            f"¥{summary['total_profit']:,.2f}",
            f"{summary['total_sold_qty']} 杯",
            f"{summary['total_orders']} 单",
        ],
    ]
    col_widths = [120, 120, 120, 80, 80]
    t = Table(summary_data, colWidths=col_widths)
    t.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), "SimHei"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("FONTSIZE", (0, 0), (-1, 0), 8),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1a1a2e")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cccccc")),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(t)
    story.append(Spacer(1, 8))

    # 三、核心指标概览
    story.append(Paragraph("核心指标概览", h2))
    core_table_data = [["指标", "当日", "昨日", "环比", "备注"]]
    for ind in analysis["core_table"]:
        core_table_data.append([
            ind["name"], ind["value"], ind["yesterday"],
            ind["change"], ind.get("remark", ""),
        ])
    t = Table(core_table_data, colWidths=[100, 70, 70, 60, 80])
    t.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), "SimHei"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1a1a2e")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cccccc")),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(t)
    story.append(Spacer(1, 8))

    # 四、时段销售分析
    story.append(Paragraph("时段销售分析", h2))
    tp_data = [["时段", "订单量", "销售额", "占比", "标识"]]
    for tp in data["time_periods"]:
        tp_data.append([
            tp["period"], str(tp["orders"]),
            f"¥{tp['sales']:,.0f}",
            f"{tp['ratio']:.1%}",
            tp["peak"],
        ])
    t = Table(tp_data, colWidths=[115, 60, 70, 60, 60])
    t.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), "SimHei"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1a1a2e")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cccccc")),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(t)
    story.append(Spacer(1, 8))

    # 五、热销与滞销商品
    story.append(Paragraph("热销与滞销商品", h2))
    prod_data = [["排名", "商品", "销量", "销售额", "毛利率"]]
    for p in data["products"]:
        prod_data.append([
            str(p["rank"]), p["name"], str(p["sales_qty"]),
            f"¥{p['sales_amount']:,.1f}", f"{p['margin']:.0%}",
        ])
    t = Table(prod_data, colWidths=[35, 130, 50, 70, 50])
    t.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), "SimHei"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1a1a2e")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cccccc")),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(t)
    story.append(Spacer(1, 8))

    # 六、库存状态
    story.append(Paragraph("库存状态", h2))
    warnings = [m for m in data["materials"] if m["status"] != "正常"]
    if warnings:
        mat_data = [["原料", "单位", "剩余", "安全线", "状态"]]
        for m in warnings:
            mat_data.append([
                m["name"], m["unit"],
                str(m["remaining"]), str(m["safety_stock"]),
                m["status"],
            ])
        t = Table(mat_data, colWidths=[80, 50, 60, 60, 60])
        t.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (-1, -1), "SimHei"),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1a1a2e")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cccccc")),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        story.append(t)
    else:
        story.append(Paragraph("所有原料库存均正常，暂无预警。", body))
    story.append(Spacer(1, 8))

    # 七、营销活动效果
    story.append(Paragraph("营销活动效果", h2))
    mkt_data = [["活动", "引流人数", "转化订单", "转化金额", "成本", "ROI"]]
    for m in data["marketing"]:
        mkt_data.append([
            m["name"], str(m["visitors"]), str(m["orders"]),
            f"¥{m['amount']}", f"¥{m['cost']}", f"{m['roi']:.1f}",
        ])
    t = Table(mkt_data, colWidths=[85, 65, 65, 65, 45, 40])
    t.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), "SimHei"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1a1a2e")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cccccc")),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(t)
    story.append(Spacer(1, 8))

    # 八、明日行动建议
    story.append(Paragraph("明日行动建议", h2))
    for i, s in enumerate(analysis["suggestions"], 1):
        story.append(Paragraph(f"{i}. {s}", body))
        story.append(Spacer(1, 2))

    story.append(Spacer(1, 12))
    story.append(Paragraph(f"自动生成 | {data['date']}", _make_small_style()))

    return story


# ──────────────────────── 对外接口 ──────────────────────────


def generate_html(data: dict, analysis: dict) -> str:
    """生成 HTML 报告字符串。"""
    # 构建核心结论文本
    conclusion_text = analysis.get("conclusion_text", "")

    # 核心指标表（取关键行）
    core_table = analysis["core_table"]

    # 库存预警
    warnings = [m for m in data["materials"] if m["status"] != "正常"]

    html = _HTML_TEMPLATE.render(
        date=data["date"],
        conclusion=conclusion_text,
        summary=analysis["summary"],
        core_table=core_table,
        time_periods=data["time_periods"],
        products=data["products"],
        warnings=warnings,
        marketing=data["marketing"],
        suggestions=analysis["suggestions"],
    )
    return html


def generate_pdf(data: dict, analysis: dict, output_path: str | Path) -> str:
    """生成 PDF 报告，返回文件路径。"""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    doc = SimpleDocTemplate(
        str(path), pagesize=A4,
        topMargin=20 * mm, bottomMargin=20 * mm,
        leftMargin=20 * mm, rightMargin=20 * mm,
    )

    story = _build_pdf_story(data, analysis)
    doc.build(story)
    return str(path)


def save_html(html: str, output_path: str | Path) -> str:
    """保存 HTML 到文件，返回文件路径。"""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(html, encoding="utf-8")
    return str(path)


def _build_core_table(data: dict) -> list[dict]:
    """提取核心指标中最重要的几行做概览表。"""
    names = ["当日营收", "订单总量", "客单价", "毛利率", "会员消费占比",
             "复购率", "平均等待时长"]
    result = []
    for ind in data["core_indicators"]:
        if ind["name"] in names:
            val = ind["value"]
            yest = ind["yesterday"]
            change = ind["change"]
            # 格式化展示
            if ind["name"] == "毛利率":
                v = f"{val:.1%}"
                y = f"{yest:.1%}"
            elif ind["name"] == "会员消费占比":
                v = f"{val:.1%}"
                y = f"{yest:.1%}"
            elif ind["name"] == "复购率":
                v = f"{val:.1%}"
                y = f"{yest:.1%}"
            elif ind["name"] in ("当日营收",):
                v = f"¥{val:,.1f}"
                y = f"¥{yest:,.1f}"
            else:
                v = f"{val:.1f}"
                y = f"{yest:.1f}"

            if isinstance(change, (int, float)):
                c = f"{change:+.1%}"
            else:
                c = str(change)

            result.append({
                "name": ind["name"],
                "value": v,
                "yesterday": y,
                "change": c,
                "remark": ind.get("remark", ""),
            })
    return result


def _build_conclusion(data: dict, analysis: dict) -> str:
    """生成核心结论段落。先说结论，再说原因。"""
    summary = analysis["summary"]
    margin = summary["gross_margin"]
    total_sales = summary["total_sales"]
    total_profit = summary["total_profit"]
    total_orders = summary["total_orders"]

    # 找当日营收环比
    rev = next((i for i in data["core_indicators"] if i["name"] == "当日营收"), None)
    rev_change = rev["change"] if rev and isinstance(rev["change"], (int, float)) else 0

    parts = [
        f"今日营收 ¥{total_sales:,.2f}，环比 {rev_change:+.1%}，"
        f"整体经营稳中向好。"
    ]

    if margin >= 0.7:
        parts.append(f"毛利率 {margin:.0%}，毛利水平不错，利润空间健康。")
    elif margin >= 0.6:
        parts.append(f"毛利率 {margin:.0%}，处于合理区间，仍有提升空间。")
    else:
        parts.append(f"毛利率 {margin:.0%}，利润偏薄，建议检查成本控制和定价。")

    # 热销集中度
    if analysis["hot_products"]:
        hot_names = "、".join(p["name"] for p in analysis["hot_products"][:2])
        hot_ratio = sum(p["sales_ratio"] for p in analysis["hot_products"])
        parts.append(
            f"热销前两名（{hot_names}）占总销售额 {hot_ratio:.0%}，"
            f"爆款集中度高，需关注原料备货。"
        )

    # 月目标进度
    parts.append(
        f"本月已完成目标的 {rev['completion_rate']:.1%}" if rev else ""
    )

    return "".join(parts)


def build_report_data(data: dict, analysis: dict) -> tuple:
    """构建报告所需的完整数据结构，返回 (html_data, pdf_data)。"""
    core_table = _build_core_table(data)
    conclusion_text = _build_conclusion(data, analysis)

    analysis["core_table"] = core_table
    analysis["conclusion_text"] = conclusion_text

    return analysis
