# -*- coding: utf-8 -*-
import io, re, os
langdir = r'\\10.96.166.72\zhangbin2311\product_common\product_common_intl\netmgr\web\web\UI\INTL\fiberweb\html_new_ui\lang\en'
t = io.open(os.path.join(langdir, 'manage_res.js'), encoding='utf-8').read()
for m in re.findall(r'"([^"]*change_pwd[^"]*)"\s*:\s*"([^"]*)"', t):
    print(' ', m[0], '=>', m[1])
for m in re.findall(r'"([^"]*Upgrades_begin[^"]*)"\s*:\s*"([^"]*)"', t):
    print(' ', m[0], '=>', m[1])
