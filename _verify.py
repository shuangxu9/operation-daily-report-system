# -*- coding: utf-8 -*-
import os

html_path = "D:/运营日报系统/运营日报/2026-07-05日报.html"
with open(html_path, "r", encoding="utf-8") as f:
    html = f.read()

print("=== HTML ===")
checks = [
    ("Title", "2026-07-05 运营日报" in html),
    ("Conclusion", "结论" in html),
    ("Zongshuju", "总数据" in html),
    ("Sales 12,865", "12,865.50" in html),
    ("Cost 3,859", "3,859.65" in html),
    ("Profit 9,005", "9,005.85" in html),
    ("Qty 428", "428 杯" in html),
    ("Orders 428", "428 单" in html),
    ("Core indicators", "核心指标概览" in html),
    ("Time periods", "时段销售分析" in html),
    ("Zhenzhu tean", "招牌珍珠奶茶" in html),
    ("Inventory", "库存状态" in html),
    ("Marketing", "营销活动效果" in html),
    ("Suggestions", "明日行动建议" in html),
    ("Closing tag", html.strip().endswith("</html>")),
]
for name, ok in checks:
    print(f"  {name}: {'PASS' if ok else 'FAIL'}")
print(f"  Size: {len(html)} chars")

print()
print("=== PDF ===")
pdf_path = "D:/运营日报系统/运营日报/2026-07-05日报.pdf"
with open(pdf_path, "rb") as f:
    pdf = f.read()

print(f"  Size: {len(pdf)} bytes")
print(f"  Header: {pdf[:8]}")
pages = pdf.count(b"/Type /Page") - pdf.count(b"/Type /Pages")
print(f"  Pages: {pages}")
print(f"  SimHei: {b'SimHei' in pdf}")
print(f"  Chinese: {b'\\xe8\\xbf\\x90\\xe8\\x90\\xa5' in pdf}")
print(f"  Advice: {b'\\xe5\\xbb\\xba\\xe8\\xae\\xae' in pdf}")

os.remove(__file__)
print()
print("OK")
os.remove(__file__)
