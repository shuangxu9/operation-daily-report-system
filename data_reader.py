# -*- coding: utf-8 -*-
"""
读取运营数据 Excel 文件，返回结构化数据。
"""

import re
from pathlib import Path

import openpyxl

DATA_DIR = Path("运营数据")


def _find_data_rows(ws, section_title):
    """找到章节标题行后的数据行，直到下一个章节标题或表尾。"""
    start = None
    for i, row in enumerate(ws.iter_rows(values_only=True)):
        if row[0] and section_title in str(row[0]):
            start = i + 1  # 跳过标题行
            break
    if start is None:
        return []
    # 跳过表头行
    start += 1
    result = []
    for i in range(start, ws.max_row + 1):
        row = [ws.cell(row=i + 1, column=c + 1).value for c in range(ws.max_column)]
        if row[0] is None:
            break
        result.append(row)
    return result


def _safe_float(v):
    if v is None:
        return 0.0
    try:
        return float(v)
    except (ValueError, TypeError):
        return 0.0


def read_daily_data(file_path: str | Path) -> dict:
    """
    读取日运营数据 Excel 文件。

    返回结构:
    {
        "date": "2026-07-05",
        "core_indicators": [...],
        "time_periods": [...],
        "products": [...],
        "materials": [...],
        "members": [...],
        "marketing": [...]
    }
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"数据文件不存在: {path}")

    wb = openpyxl.load_workbook(path, data_only=True)

    # 找奶茶店运营日报 sheet（名称类似 "2026-07-05"）
    sheet_name = None
    for name in wb.sheetnames:
        if re.match(r"\d{4}-\d{2}-\d{2}", name):
            sheet_name = name
            break
    if sheet_name is None:
        raise ValueError(f"未找到日期命名的 sheet（格式 yyyy-MM-dd），可用: {wb.sheetnames}")

    ws = wb[sheet_name]

    # 解析日期
    date_str = str(ws.cell(row=1, column=1).value or "")[:10]
    date_match = re.search(r"(\d{4}-\d{2}-\d{2})", date_str)
    date_val = date_match.group(1) if date_match else sheet_name

    # 一、核心经营指标概览 (row 4 开始)
    core_rows = _find_data_rows(ws, "核心经营指标概览")
    core_indicators = []
    for row in core_rows:
        core_indicators.append({
            "name": str(row[0] or ""),
            "value": _safe_float(row[1]),
            "yesterday": _safe_float(row[2]),
            "change": row[3] if row[3] is not None else 0.0,
            "monthly_target": _safe_float(row[4]),
            "completion_rate": row[5] if row[5] is not None else 0.0,
            "remark": str(row[6] or ""),
        })

    if not core_indicators:
        raise ValueError("未找到核心经营指标数据")

    # 二、时段销售明细
    tp_rows = _find_data_rows(ws, "时段销售明细")
    time_periods = []
    for row in tp_rows:
        time_periods.append({
            "period": str(row[0] or ""),
            "orders": int(_safe_float(row[1])),
            "sales": _safe_float(row[2]),
            "ratio": _safe_float(row[3]),
            "peak": str(row[4] or ""),
        })

    # 三、产品销售TOP10排行
    prod_rows = _find_data_rows(ws, "产品销售TOP10")
    products = []
    for row in prod_rows:
        products.append({
            "rank": int(_safe_float(row[0])),
            "name": str(row[1] or ""),
            "sales_qty": int(_safe_float(row[2])),
            "sales_amount": _safe_float(row[3]),
            "sales_ratio": _safe_float(row[4]),
            "margin": _safe_float(row[5]),
        })

    # 四、原料消耗与库存预警
    mat_rows = _find_data_rows(ws, "原料消耗与库存预警")
    materials = []
    for row in mat_rows:
        materials.append({
            "name": str(row[0] or ""),
            "unit": str(row[1] or ""),
            "daily_usage": _safe_float(row[2]),
            "remaining": _safe_float(row[3]),
            "safety_stock": _safe_float(row[4]),
            "status": str(row[5] or ""),
        })

    # 五、会员运营数据
    mem_rows = _find_data_rows(ws, "会员运营数据")
    members = []
    for row in mem_rows:
        members.append({
            "type": str(row[0] or ""),
            "new_reg": int(_safe_float(row[1])),
            "order_count": int(_safe_float(row[2])),
            "amount": _safe_float(row[3]),
            "stored": _safe_float(row[4]),
            "ratio": _safe_float(row[5]),
        })

    # 六、营销活动效果
    mkt_rows = _find_data_rows(ws, "营销活动效果")
    marketing = []
    for row in mkt_rows:
        marketing.append({
            "name": str(row[0] or ""),
            "visitors": int(_safe_float(row[1])),
            "orders": int(_safe_float(row[2])),
            "amount": _safe_float(row[3]),
            "cost": _safe_float(row[4]),
            "roi": _safe_float(row[5]),
        })

    return {
        "date": date_val,
        "core_indicators": core_indicators,
        "time_periods": time_periods,
        "products": products,
        "materials": materials,
        "members": members,
        "marketing": marketing,
    }


def find_latest_data_file() -> Path | None:
    """在运营数据目录中找到日期最新的 Excel 文件。"""
    files = sorted(DATA_DIR.glob("*.xlsx"))
    return files[-1] if files else None


def find_data_file_by_date(date_str: str) -> Path:
    """按日期（yyyy-MM-dd）查找数据文件。"""
    path = DATA_DIR / f"{date_str}.xlsx"
    if not path.exists():
        raise FileNotFoundError(f"未找到 {date_str} 的数据文件: {path}")
    return path
