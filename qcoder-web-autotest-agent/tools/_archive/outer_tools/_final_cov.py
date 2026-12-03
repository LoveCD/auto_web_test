# -*- coding: utf-8 -*-
"""终审覆盖矩阵：INTL 基线可见菜单叶子 x 用例访问证据"""
import io, os, json

TOOLS = os.path.dirname(os.path.abspath(__file__))
CASE_DIR = os.path.join(TOOLS, '..', 'qcoder-web-autotest-agent', 'operators', 'intl', 'cases', 'real', 'new_ui')
TREE = os.path.join(TOOLS, 'newui_menu_tree.txt')

# 1. 菜单树：只保留有组件的叶子行（L1, L2, title, path, component）
leaves = []
for line in io.open(TREE, encoding='utf-16'):
    parts = line.rstrip('\n').split('\t')
    if len(parts) < 5 or parts[4] == '---':
        continue
    l1, l2, title, path, comp = parts[0], parts[1], parts[2], parts[3], parts[4]
    leaves.append({'l1': l1, 'l2': l2, 'title': title, 'path': path, 'comp': comp, 'hits': []})

# 2. 用例证据
def hit_note(fn, cid, how):
    return '%s/%s(%s)' % (fn, cid, how)

for fn in sorted(os.listdir(CASE_DIR)):
    if not fn.endswith('.json'):
        continue
    cases = json.load(io.open(os.path.join(CASE_DIR, fn), encoding='utf-8'))
    for c in cases:
        routes, subs, menus = [], [], []
        for s in c.get('steps', []):
            a = s.get('action')
            if a == 'real.navigate_spa' and s.get('route'):
                routes.append(s['route'])
            elif a == 'real.navigate' and s.get('path', '').startswith('/main.html#'):
                routes.append(s['path'][len('/main.html#'):])
            elif a == 'real.assert_url_contains' and s.get('substring'):
                subs.append(s['substring'])
            elif a == 'real.click_menu':
                menus.append(s.get('l2', '') + s.get('l3', ''))
        for leaf in leaves:
            hit = False
            if leaf['path'] in routes:
                hit = True
            if not hit:
                seg = leaf['path'].split('/')[-1]
                for sub in subs:
                    if seg.lower() in sub.lower():
                        hit = True
            if not hit:
                for m in menus:
                    if leaf['l2'] and ('fhId_' + leaf['l2'] + '_L2') in m:
                        hit = True
                    if leaf['title'] and ('fhId_' + leaf['title'] + '_L3') in m:
                        hit = True
            if hit:
                leaf['hits'].append('%s:%s' % (fn.replace('.json', ''), c['id']))

# 3. 输出矩阵
print('== INTL 基线可见叶子覆盖矩阵 ==')
total_leaves = 0
covered = 0
for leaf in leaves:
    total_leaves += 1
    n = len(leaf['hits'])
    if n > 0:
        covered += 1
    mark = 'OK ' if n > 0 else '**MISS**'
    print('%-6s %-28s %-38s %s 命中 %d' % (mark, leaf['comp'], leaf['path'], leaf['l2'] + '/' + leaf['title'], n))
print()
print('== 可见叶子 %d / 已覆盖 %d / 未覆盖 %d ==' % (total_leaves, covered, total_leaves - covered))
print()
print('== 未覆盖叶子明细 ==')
for leaf in leaves:
    if not leaf['hits']:
        print(' ', leaf['comp'], leaf['path'], '(l1=%s l2=%s)' % (leaf['l1'], leaf['l2']))
