# -*- coding: utf-8 -*-
import re

path = "D:\\运营日报系统\\main.py"
with open(path, "r", encoding="utf-8") as f:
    content = f.read()

# Replace all non-ASCII emoji characters with empty string
content = re.sub(r"[\U0001F300-\U0001FFFF\u2700-\u27BF\u2B50]", "", content)
content = re.sub(r"\u00a5", "¥", content)

with open(path, "w", encoding="utf-8") as f:
    f.write(content)

print("Fixed")
import os; os.remove(__file__)
