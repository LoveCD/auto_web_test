# -*- coding: utf-8 -*-
import io, re, os
langdir = r'\\10.96.166.72\zhangbin2311\product_common\product_common_intl\netmgr\web\web\UI\INTL\fiberweb\html_new_ui\lang\en'
for name in ['manage_res.js', 'sncfg_res.js']:
    t = io.open(os.path.join(langdir, name), encoding='utf-8').read()
    print('==========', name)
    for m in re.findall(r'"([^"]*(?:assword|enter_|restore|File_exceed|char|types|tweet|illegal|_tip)[^"]*)"\s*:\s*"([^"]*)"', t):
        print(' ', m[0], '=>', m[1])
