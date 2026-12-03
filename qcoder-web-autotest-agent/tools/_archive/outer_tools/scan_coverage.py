# -*- coding: utf-8 -*-
"""扫描 new_ui 全部用例文件，输出每文件用例 ID+标题，供覆盖矩阵分析。"""
import json, glob, os

CASES_DIR = r'd:\zhangbin2311\Desktop\web自动化基线\auto_web_test_repo\qcoder-web-autotest-agent\operators\intl\cases\real\new_ui'

for f in sorted(glob.glob(os.path.join(CASES_DIR, '*.json'))):
    data = json.load(open(f, encoding='utf-8'))
    name = os.path.basename(f)[:-5]
    print(f'===== {name} ({len(data)}) =====')
    for c in data:
        print(f"  {c['id']} | {c['priority']} | {c['title']}")
    print()
