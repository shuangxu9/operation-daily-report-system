# -*- coding: utf-8 -*-
"""
运营日报生成系统入口。

用法:
    python main.py                          # 自动使用最新数据文件
    python main.py --date 2026-07-05        # 指定日期
"""

import argparse
import sys
from pathlib import Path

from data_reader import read_daily_data, find_latest_data_file, find_data_file_by_date
from analysis import analyze
from generator import (
    build_report_data,
    generate_html,
    generate_pdf,
    save_html,
)

REPORT_DIR = Path("运营日报")


def main():
    parser = argparse.ArgumentParser(description="运营日报生成系统")
    parser.add_argument("--date", type=str, default=None,
                        help="日期，格式 yyyy-MM-dd（缺省使用最新数据）")
    args = parser.parse_args()

    # 1. 定位数据文件
    if args.date:
        file_path = find_data_file_by_date(args.date)
    else:
        latest = find_latest_data_file()
        if latest is None:
            print("错误：运营数据目录中没有找到 Excel 文件。")
            sys.exit(1)
        file_path = latest

    print(f"数据文件: {file_path}")

    # 2. 读取 Excel
    try:
        data = read_daily_data(file_path)
    except (FileNotFoundError, ValueError) as e:
        print(f"错误：{e}")
        sys.exit(1)

    print(f"日期: {data['date']}")
    print(f"   指标数: {len(data['core_indicators'])}")
    print(f"   商品数: {len(data['products'])}")

    # 3. 分析数据
    print("分析数据...")
    analysis = analyze(data)
    summary = analysis["summary"]
    print(f"   总销售额: {summary['total_sales']:,.2f} 元")
    print(f"   总成本:   {summary['total_cost']:,.2f} 元")
    print(f"   总利润:   {summary['total_profit']:,.2f} 元")
    print(f"   总销量:   {summary['total_sold_qty']} 杯")
    print(f"   订单数:   {summary['total_orders']} 单")

    # 4. 构建报告数据
    build_report_data(data, analysis)

    # 5. 生成报告
    date_str = data["date"]
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    # HTML
    html_path = REPORT_DIR / f"{date_str}日报.html"
    html = generate_html(data, analysis)
    save_html(html, html_path)
    print(f"HTML: {html_path}")

    # PDF
    pdf_path = REPORT_DIR / f"{date_str}日报.pdf"
    generate_pdf(data, analysis, pdf_path)
    print(f"PDF:  {pdf_path}")

    # 6. 输出建议
    print(f"\n明日行动建议:")
    for i, s in enumerate(analysis["suggestions"], 1):
        print(f"   {i}. {s}")

    print("\n日报生成完毕！")


if __name__ == "__main__":
    main()
    print(f"   商品数: {len(data['products'])}")
