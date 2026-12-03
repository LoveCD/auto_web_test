# -*- coding: utf-8 -*-
import io, re, glob, os
langdir = r'\\10.96.166.72\zhangbin2311\product_common\product_common_intl\netmgr\web\web\UI\INTL\fiberweb\html_new_ui\lang\en'
keys = ['63_characters_max', 'enter__0_10', 'enter__12_6', 'enter_1_10', 'enter_1_120', 'enter_4_20', 'enter_120_65535', 'Dig_Map_illegal']
# 先找 voip 语言文件名
for f in glob.glob(os.path.join(langdir, '*.js')):
    t = io.open(f, encoding='utf-8').read()
    if 'Dig_Map_illegal' in t:
        print('lang file:', os.path.basename(f))
        for k in keys:
            m = re.search(r'"%s"\s*:\s*"([^"]*)"' % k, t)
            print(' ', k, '=>', m.group(1) if m else 'NOT FOUND')
        break
