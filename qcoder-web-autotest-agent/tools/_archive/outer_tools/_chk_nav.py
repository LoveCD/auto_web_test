# -*- coding: utf-8 -*-
import io, os, json

d = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'qcoder-web-autotest-agent', 'operators', 'intl', 'cases', 'real', 'new_ui')
for fn in ['status.json', 'help.json', 'diag.json', 'firewall.json', 'wan.json', 'voip.json']:
    cases = json.load(io.open(os.path.join(d, fn), encoding='utf-8'))
    print('==', fn, '(%d cases) ==' % len(cases))
    for c in cases[:3]:
        menus = [s for s in c['steps'] if s.get('action') == 'real.click_menu']
        routes = [s for s in c['steps'] if s.get('action') == 'real.navigate_spa']
        print(' ', c['id'], '| click_menu:', [(m.get('l1'), m.get('l2'), m.get('l3')) for m in menus],
              '| spa:', [r.get('route') for r in routes])
