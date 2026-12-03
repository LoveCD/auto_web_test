# -*- coding: utf-8 -*-
"""修正 P0 smoke 用例的 module tag 为受控词表值。"""
import json, os

CASES_DIR = r'd:\zhangbin2311\Desktop\web自动化基线\auto_web_test_repo\qcoder-web-autotest-agent\operators\intl\cases\real\new_ui'

# 文件名 -> 受控 module 值
MOD_MAP = {
    'account': 'system',      # 账户管理属于系统管理
    'diag': 'application',    # 诊断属于应用
    'reboot': 'system',       # 设备管理属于系统管理
    'voip': 'network',        # VoIP 属于网络
    'web': 'security',        # Web 服务属于安全
}

for fname, mod in MOD_MAP.items():
    path = os.path.join(CASES_DIR, fname + '.json')
    data = json.load(open(path, encoding='utf-8'))
    changed = 0
    for c in data:
        if '-SMK-' in c.get('id', ''):
            tags = []
            for t in c['tags']:
                if t == f'module:{fname}':
                    tags.append(f'module:{mod}')
                    changed += 1
                else:
                    tags.append(t)
            c['tags'] = tags
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\n')
    print(f"{fname}.json: 修正 {changed} 处 module tag -> {mod}")
