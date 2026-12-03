# -*- coding: utf-8 -*-
import io, re, glob, os
langdir = r'\\10.96.166.72\zhangbin2311\product_common\product_common_intl\netmgr\web\web\UI\INTL\fiberweb\html_new_ui\lang\en'
keys = ['Packetization_Period_err', 'Coding_mode_repeat', 'enter_1024_65535_null', 'enter_96_127_0',
        'enter_1_254', 'enter_1_43200', 'enter_30_3600', 'enter_90_2500', 'multiple_of_10',
        'maximum_less_than_minimum']
for f in glob.glob(os.path.join(langdir, '*.js')):
    t = io.open(f, encoding='utf-8').read()
    if 'Packetization_Period_err' in t:
        print('lang file:', os.path.basename(f))
        for k in keys:
            m = re.search(r'"%s"\s*:\s*"([^"]*)"' % k, t)
            print(' ', k, '=>', m.group(1) if m else 'NOT FOUND')
        break
