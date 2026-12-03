# -*- coding: utf-8 -*-
"""把 new_ui 用例按 L3 叶子页面拆分为独立 json 文件（对齐老 UI html/ 的页面粒度）。

规则：
  1. 页面归属判定（优先级）：
     a. real.navigate_spa.route 末段
     b. real.navigate.path 的 hash 末段（home 除外）
     c. real.click_menu 带 l3 -> fhId_{title}_L3 -> 叶子 title -> 路由末段
     d. real.click_menu 仅 l1/l2 -> 该 L2 的默认首叶子（children[0]）
     e. real.assert_url_contains.substring 模糊匹配
  2. 文件名 = 路由末段 camelCase -> snake_case + .json
  3. help 例外：help L1 下全部叶子（FAQs/userManual 系）合并为 help.json
  4. login 例外：无导航步骤的 login/security 用例（登录页用例）归 login.json
  5. 运营商管控例外：路由末段不在 INTL 基线可见叶子集（newui_menu_tree.json）
     的用例（如 stunServer/iotServer）→ 排除不拆分，内容保留在备份目录

用法：
  python tools/split_newui_by_page.py           # dry-run，打印分组计划
  python tools/split_newui_by_page.py --apply   # 备份旧目录后执行拆分
"""
import glob
import json
import os
import re
import shutil
import sys
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CASES_DIR = os.path.join(ROOT, 'operators', 'intl', 'cases', 'real', 'new_ui')
MENU_JSON = os.path.join(ROOT, 'tools', 'newui_menu_tree.json')

# help L1 下全部叶子 -> 合并为 help.json
HELP_LEAVES = {'FAQs', 'productIntroduction', 'interfaceAndIndicators',
               'wirelessOperationDescription'}
# 登录页用例（无页面导航，仅在 login.html 上操作）
LOGIN_FALLBACK = 'login.json'


def snake(name):
    s = re.sub(r'([a-z0-9])([A-Z])', r'\1_\2', name)
    s = re.sub(r'([A-Z]+)([A-Z][a-z])', r'\1_\2', s)
    return s.lower()


def build_maps():
    menu = json.load(open(MENU_JSON, encoding='utf-8'))
    end2info = {}
    title2end = {}
    for x in menu:
        p = x.get('path') or ''
        if not p or p == '/':
            continue
        end = p.rstrip('/').split('/')[-1]
        end2info[end] = {'path': p, 'l2': x.get('l2'), 'isFirst': x.get('isFirst')}
        if x.get('leaf'):
            title2end[x['leaf']] = end
    l2first = {}
    for end, info in end2info.items():
        if info['isFirst'] and info['l2']:
            l2first.setdefault(info['l2'], end)
    return end2info, title2end, l2first


def file_of_end(end):
    return snake(end) + '.json'


def assign_page(c, end2info, title2end, l2first):
    """返回 (路由末段, 信号) 或 (None, 信号)。"""
    for s in c.get('steps', []):
        a = s.get('action', '')
        if a == 'real.navigate_spa' and s.get('route'):
            end = s['route'].rstrip('/').split('/')[-1]
            return end, 'navigate_spa:' + s['route']
        if a == 'real.navigate' and '#' in s.get('path', ''):
            h = s['path'].split('#', 1)[1].split('?', 1)[0]
            seg = h.rstrip('/').split('/')[-1]
            if seg and seg != 'home':
                return seg, 'navigate:' + h
    for s in c.get('steps', []):
        if s.get('action') == 'real.click_menu' and s.get('l3'):
            title = re.sub(r'^fhId_|_L3$', '', s['l3'])
            if title in title2end:
                return title2end[title], 'click_menu_l3:' + s['l3']
    for s in c.get('steps', []):
        if s.get('action') == 'real.click_menu' and s.get('l2'):
            title = re.sub(r'^fhId_|_L2$', '', s['l2'])
            if title in l2first:
                return l2first[title], 'click_menu_l2:' + s['l2'] + '->first'
    for s in c.get('steps', []):
        if s.get('action') == 'real.assert_url_contains' and s.get('substring'):
            sub = s['substring']
            for e in end2info:
                if e.lower() in sub.lower():
                    return e, 'assert_url:' + sub
    return None, ''


def main():
    apply = '--apply' in sys.argv
    end2info, title2end, l2first = build_maps()

    groups = {}    # 新文件名 -> [(原文件, 用例, 信号)]
    unresolved = []  # 无法判定页面的用例
    excluded = []    # 运营商管控叶子用例（先不算，保留在备份）
    for f in sorted(glob.glob(os.path.join(CASES_DIR, '*.json'))):
        src = os.path.basename(f)
        for c in json.load(open(f, encoding='utf-8')):
            end, signal = assign_page(c, end2info, title2end, l2first)
            if end is None:
                unresolved.append((src, c))
                continue
            if end in HELP_LEAVES:
                # help 例外：help L1 下叶子全部合并为 help.json
                fname = 'help.json'
            elif end in end2info:
                fname = file_of_end(end)
            else:
                # 路由末段不在 INTL 基线可见叶子集：运营商管控专属页面，先不算
                excluded.append((src, c, end, signal))
                continue
            groups.setdefault(fname, []).append((src, c, signal))

    # login 例外：无导航的 login/security 用例 -> login.json
    for src, c in unresolved:
        if src in ('login.json', 'security.json'):
            groups.setdefault(LOGIN_FALLBACK, []).append((src, c, 'login_fallback'))
        else:
            print('!! 未判定:', src, c['id'], c.get('title', ''))

    total = sum(len(v) for v in groups.values())
    print('=== 拆分计划（%s） ===' % ('APPLY' if apply else 'DRY-RUN'))
    for fname in sorted(groups):
        items = groups[fname]
        ids = [c['id'] for _, c, _ in items]
        print('%-30s %3d 条  %s..%s' % (fname, len(items), ids[0], ids[-1]))
    print('共 %d 个文件，%d 条用例' % (len(groups), total))
    print()
    print('=== 运营商管控排除（先不算，保留在备份） === %d 条' % len(excluded))
    for src, c, end, signal in excluded:
        print('  %-14s %-14s %-30s %s' % (src, c['id'], c.get('title', ''), end + '/' + signal))

    if not apply:
        return

    # 备份旧目录后执行
    bak = CASES_DIR + '.bak_' + datetime.now().strftime('%Y%m%d_%H%M%S')
    shutil.copytree(CASES_DIR, bak)
    print('已备份旧目录 ->', bak)

    # 运营商管控用例落一份清单到 tools 便于追溯（完整内容保留在备份目录）
    if excluded:
        out_excl = os.path.join(ROOT, 'tools', 'newui_excluded_operator.json')
        with open(out_excl, 'w', encoding='utf-8') as fp:
            json.dump([c for _, c, _, _ in excluded], fp, ensure_ascii=False, indent=2)
            fp.write('\n')
        print('运营商管控用例清单 ->', out_excl)

    # 清空旧 json 文件
    for f in glob.glob(os.path.join(CASES_DIR, '*.json')):
        os.remove(f)
    # 写出新文件
    for fname, items in groups.items():
        cases = []
        for _, c, _ in items:
            d = {k: v for k, v in c.items() if not k.startswith('_')}
            cases.append(d)
        with open(os.path.join(CASES_DIR, fname), 'w', encoding='utf-8') as fp:
            json.dump(cases, fp, ensure_ascii=False, indent=2)
            fp.write('\n')
    print('拆分完成：%d 个文件' % len(groups))


if __name__ == '__main__':
    main()
