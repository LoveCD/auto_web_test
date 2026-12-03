# -*- coding: utf-8 -*-
"""终审精查：每个可见叶子是否有 navigate_spa 精确直达用例"""
import io, os, json

TOOLS = os.path.dirname(os.path.abspath(__file__))
CASE_DIR = os.path.join(TOOLS, '..', 'qcoder-web-autotest-agent', 'operators', 'intl', 'cases', 'real', 'new_ui')
TREE = os.path.join(TOOLS, 'newui_menu_tree.txt')

leaves = []
for line in io.open(TREE, encoding='utf-16'):
    parts = line.rstrip('\n').split('\t')
    if len(parts) < 5 or parts[4] == '---':
        continue
    leaves.append({'comp': parts[4], 'path': parts[3], 'direct': []})

for fn in sorted(os.listdir(CASE_DIR)):
    if not fn.endswith('.json'):
        continue
    cases = json.load(io.open(os.path.join(CASE_DIR, fn), encoding='utf-8'))
    for c in cases:
        routes = set()
        for s in c.get('steps', []):
            if s.get('action') == 'real.navigate_spa' and s.get('route'):
                routes.add(s['route'])
            elif s.get('action') == 'real.navigate' and s.get('path', '').startswith('/main.html#'):
                routes.add(s['path'][len('/main.html#'):])
        for leaf in leaves:
            if leaf['path'] in routes:
                leaf['direct'].append(fn.replace('.json', '') + ':' + c['id'])

print('== 无 navigate_spa 精确直达用例的叶子 ==')
miss = [l for l in leaves if not l['direct']]
if not miss:
    print('  （无，全部叶子均有精确直达用例）')
for l in miss:
    print(' ', l['comp'], l['path'])
print()
print('== 各叶子精确直达用例数 ==')
for l in leaves:
    print('  %-28s %-42s %d' % (l['comp'], l['path'], len(l['direct'])))
