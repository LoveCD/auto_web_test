# -*- coding: utf-8 -*-
import json, glob, os, re

base = r'd:\zhangbin2311\Desktop\web自动化基线\auto_web_test_repo\qcoder-web-autotest-agent\operators\intl\cases\real\new_ui'
keys = set()
for f in glob.glob(os.path.join(base, '*.json')):
    t = open(f, encoding='utf-8').read()
    for m in re.findall(r'[A-Z][A-Z0-9_]{2,11}(?:_[A-Z0-9_]{2,11})?', t):
        keys.add(m)
# 过滤出可能的运营商名
ops = [k for k in keys if re.match(r'^[A-Z]{2,3}_[A-Z]{2,12}$|^[A-Z]{2,12}$', k)]
print(sorted(ops))
