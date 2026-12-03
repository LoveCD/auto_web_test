# -*- coding: utf-8 -*-
import re, io, os, json

MENU = r'\\10.96.166.72\zhangbin2311\product_common\product_common_intl\netmgr\web\web\UI\INTL\fiberweb\html_new_ui\src\menu\menudata.js'
CASE_DIR = os.path.join(os.path.dirname(__file__), '..', 'qcoder-web-autotest-agent', 'operators', 'intl', 'cases', 'real', 'new_ui')

# 1. menudata.js 全部 path 路由
t = io.open(MENU, encoding='utf-8').read()
all_routes = sorted(set(re.findall(r"path\s*:\s*'([^']+)'", t)))
print('== menudata.js 全部 path 路由: %d ==' % len(all_routes))

# 2. 用例中访问的路由（navigate_spa route / navigate path）
used = set()
total = 0
for fn in sorted(os.listdir(CASE_DIR)):
    if not fn.endswith('.json'):
        continue
    cases = json.load(io.open(os.path.join(CASE_DIR, fn), encoding='utf-8'))
    total += len(cases)
    for c in cases:
        for s in c.get('steps', []):
            if s.get('action') == 'real.navigate_spa' and s.get('route'):
                used.add(s['route'])
            if s.get('action') == 'real.navigate' and s.get('path', '').startswith('/main.html#'):
                used.add(s['path'][len('/main.html#'):])
print('== 用例总条数: %d ==' % total)
print('== 用例访问路由数: %d ==' % len(used))

# 3. 未覆盖的 path（排除重定向类 path：function 表达式/三元表达式）
uncovered = []
for r in all_routes:
    if r in used:
        continue
    if '(' in r or '?' in r or ':' in r:
        continue  # 动态表达式路由，另行人工判断
    uncovered.append(r)
print()
print('== 静态 path 中未被用例访问的: %d ==' % len(uncovered))
for r in uncovered:
    print(' ', r)

# 4. 用例访问但 menudata 无静态 path 的（动态路由，人工核对）
extra = sorted(r for r in used if r not in all_routes)
print()
print('== 用例访问的动�态路由（不在静态 path 清单）: %d ==' % len(extra))
for r in extra:
    print(' ', r)
