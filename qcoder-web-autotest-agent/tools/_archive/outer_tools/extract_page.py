# -*- coding: utf-8 -*-
"""批量提取页面 JS 的 setItemId 元素、checkData 校验规则、提示文案键。
用法: python extract_page.py <page1.js> <page2.js> ...
"""
import re, sys, io

SRC_DIR = r'\\10.96.166.72\zhangbin2311\product_common\product_common_intl\netmgr\web\web\UI\INTL\fiberweb\html_new_ui\src\content\pages'


def extract(path):
    text = io.open(path, encoding='utf-8').read()
    name = path.split('\\')[-1]
    print('=' * 20, name, '=' * 20)
    ids = re.findall(r"setItemId\(\s*\\?['\"]([^'\\\"]+)\\?['\"]", text)
    print('setItemId:', sorted(set(ids)))
    # checkData 块
    m = re.search(r'checkData\s*:\s*\{(.*?)\n\s*\}\s*\n\s*\}', text, re.S)
    if m:
        block = m.group(1)
        keys = re.findall(r'\n\s*(\w+)\s*:\s*\[', block)
        print('checkData keys:', keys)
        # validator 内的 t 提示键
        tips = sorted(set(re.findall(r"\$t\(\s*[\"']([^\"']+)[\"']", block)))
        print('validator $t keys:', tips)
    # 提交/删除/确认函数里的提示键
    funcs = re.findall(r'\$t\(["\']([^"\']+)["\']\)', text)
    from collections import Counter
    cnt = Counter(funcs)
    tip_keys = [k for k, v in cnt.items() if k.endswith('_tip') or k.endswith('_alert') or k.endswith('_illegal') or 'prompt' in k]
    print('tip keys:', sorted(set(tip_keys)))


for p in sys.argv[1:]:
    extract(SRC_DIR + '\\' + p)
