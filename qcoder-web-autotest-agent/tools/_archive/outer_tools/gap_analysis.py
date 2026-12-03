# -*- coding: utf-8 -*-
"""差距分析：源码菜单全景 vs 现有用例覆盖；提取缺口页面的核心元素 id。"""
import json, glob, os, re

REPO = r'd:\zhangbin2311\Desktop\web自动化基线\auto_web_test_repo\qcoder-web-autotest-agent'
UI = r'\\10.96.166.72\zhangbin2311\product_common\product_common_intl\netmgr\web\web\UI\INTL\fiberweb\html_new_ui'

# 1. 从菜单树文件解析 L2 -> [(L3 title, path, component), ...]
tree = {}
with open(os.path.join(REPO, '..', 'tools', 'newui_menu_tree.txt'), encoding='utf-8-sig') as f:
    for line in f:
        parts = line.rstrip('\n').split('\t')
        if len(parts) != 5:
            continue
        l1, l2, title, path, comp = parts
        if comp == '---' or comp == '':
            continue
        if path in ('/', '/home'):
            continue
        key = (l1.strip(), l2.strip()) if l2.strip() else (l1.strip(), '')
        tree.setdefault(key, []).append((title.strip(), path.strip(), comp.strip()))

print('=== 菜单全景 L2 分组 ===')
for k in sorted(tree):
    print(k[0], '/', k[1], '=>', len(tree[k]), '叶子:', ', '.join(t for t, p, c in tree[k]))

# 2. 现有用例实际进入的 L2（click_menu）
cases_dir = os.path.join(REPO, 'operators', 'intl', 'cases', 'real', 'new_ui')
covered_l2 = set()
for f in glob.glob(os.path.join(cases_dir, '*.json')):
    data = json.load(open(f, encoding='utf-8'))
    for c in data:
        for s in c.get('steps', []):
            if s.get('action') == 'real.click_menu':
                l1 = s.get('l1', '')
                l2 = s.get('l2', '')
                if l1.startswith('fhId_'):
                    l1 = l1[5:-3]
                if l2.startswith('fhId_'):
                    l2 = l2[5:-3]
                covered_l2.add((l1, l2))
            if s.get('action') == 'real.navigate_spa':
                # navigate_spa 直达路由：反查路由对应叶子
                pass

print()
print('=== 现有用例覆盖的 L2 ===')
for k in sorted(covered_l2):
    print(k)

print()
print('=== 未覆盖 L2 及叶子 ===')
missing = []
for k in sorted(tree):
    if k not in covered_l2:
        missing.append(k)
        print('MISSING L2:', k[0], '/', k[1], '=>', ', '.join(t for t, p, c in tree[k]))

# 3. 提取缺口页面的核心元素 id（页面 js 第一个 setItemId）
print()
print('=== 缺口页面核心元素 ===')
def first_item_ids(comp, n=2):
    p = os.path.join(UI, 'src', 'content', 'pages', comp + '.js')
    if not os.path.exists(p):
        return ['<page-js-not-found>']
    text = open(p, encoding='utf-8').read()
    ids = re.findall(r"setItemId\(\s*['\"]([^'\"]+)['\"]", text)
    return ids[:n] if ids else ['<no-setItemId>']

for k in missing:
    for title, path, comp in tree[k]:
        ids = first_item_ids(comp)
        print(f"{k[0]}/{k[1]} | {title} | {path} | {comp} | {ids}")
