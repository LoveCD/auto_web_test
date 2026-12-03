# -*- coding: utf-8 -*-
import io, re, glob, os
langdir = r'\\10.96.166.72\zhangbin2311\product_common\product_common_intl\netmgr\web\web\UI\INTL\fiberweb\html_new_ui\lang\en'
groups = {
    'manage': ['enter_Old_Password', 'enter_8_32_char', 'enter_noch_char', 'enter_3_types', 'enter_same_again',
               'change_pwd_fail', 'change_pwd_fail2', 'restore_confirm', 'enter_1_32_char', 'enter_alphanumeric',
               'enter_1_8_char', 'File_exceed_5', 'enter_Old_LAN_Password', 'enter_3_types2', 'change_pwd_success'],
    'application': ['enter_1_99999', 'enter_legal_address', 'wan_tip', 'ddns_username_tip', 'ddns_pwd_tip',
                    'ddns_hostname_tip', 'option_tip', 'upnp_enable_title'],
    'olt': ['username_tip', 'userid_tip', 'passkey_tip', 'loid_no_ch_tip', 'logic_pwd_no_ch_tip',
            'pass_key_no_ch_tip', 'pass_key_illegal'],
}
found = {}
for f in glob.glob(os.path.join(langdir, '*.js')):
    t = io.open(f, encoding='utf-8').read()
    for g, keys in groups.items():
        if g in found:
            continue
        if any(('"%s"' % k) in t for k in keys):
            found[g] = os.path.basename(f)
            for k in keys:
                m = re.search(r'"%s"\s*:\s*"([^"]*)"' % k, t)
                print('[%s] %s => %s' % (os.path.basename(f), k, m.group(1) if m else 'NOT FOUND'))
for g in groups:
    if g not in found:
        print(g, 'language file not found')
