# -*- coding: utf-8 -*-
import re, io, os, json

MENU = r'\\10.96.166.72\zhangbin2311\product_common\product_common_intl\netmgr\web\web\UI\INTL\fiberweb\html_new_ui\src\menu\menudata.js'
CASE_DIR = os.path.join(os.path.dirname(__file__), '..', 'qcoder-web-autotest-agent', 'operators', 'intl', 'cases', 'real', 'new_ui')

t = io.open(MENU, encoding='utf-8').read()
pages = sorted(set(re.findall(r"getRoute\('content/pages/(\w+)'", t)))
print('== menudata.js 页面组件数: %d ==' % len(pages))
for p in pages:
    print(' ', p)

print()
print('== 用例库覆盖统计 ==')
total = 0
by_mod = {}
for fn in sorted(os.listdir(CASE_DIR)):
    if not fn.endswith('.json'):
        continue
    cases = json.load(io.open(os.path.join(CASE_DIR, fn), encoding='utf-8'))
    total += len(cases)
    mods = {}
    for c in cases:
        for tg in c.get('tags', []):
            if tg.startswith('module:'):
                mods[tg[7:]] = mods.get(tg[7:], 0) + 1
    by_mod[fn] = mods
    print('%-14s %3d 条  %s' % (fn, len(cases), mods))
print('== 合计 %d 条 ==' % total)
