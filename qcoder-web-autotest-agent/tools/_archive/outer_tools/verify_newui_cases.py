# -*- coding: utf-8 -*-
"""new_ui 用例全量校验：JSON 合法 / ID 全局唯一 / action 原语合法 / tags 受控词表。"""
import json, glob, os

CASES_DIR = r'd:\zhangbin2311\Desktop\web自动化基线\auto_web_test_repo\qcoder-web-autotest-agent\operators\intl\cases\real\new_ui'

ACTION_MAP = {
    "real.navigate", "real.navigate_spa", "real.login", "real.logout", "real.fill",
    "real.click", "real.wait", "real.click_menu", "real.assert_visible",
    "real.assert_hidden", "real.assert_url_contains", "real.assert_input_value",
    "real.assert_input_value_not", "real.assert_text_contains",
    "real.assert_text_not_contains", "real.assert_login_error",
    "real.assert_login_stays", "real.assert_page", "real.assert_element",
    "real.select_option", "real.assert_option_present", "real.assert_confirm_visible",
    "real.click_confirm", "real.assert_confirm_hidden", "real.close_dialog",
    "real.close_boxes", "real.delete_wan_row", "real.evaluate", "real.screenshot",
    "real.no_dialog", "real.assert_unauthorized", "real.assert_unauth_redirect",
    "real.check", "real.uncheck", "real.assert_checked", "real.assert_unchecked",
    "real.cleanup_wan",
}

TAG_MODULE = {"application", "firewall", "help", "lan", "login", "nat", "network",
              "security", "status", "system", "wan", "wifi"}
TAG_SUITE = {"regression", "smoke"}
TAG_TYPE = {"positive", "negative", "boundary", "security"}
TAG_SPECIAL = {"auth", "capacity", "crud", "invalid", "limit", "persist", "query",
               "security", "xss"}
TAG_BIZ = {"tr069", "tr069_internet", "voip"}

ids = {}
errors = []
total = 0
for f in sorted(glob.glob(os.path.join(CASES_DIR, '*.json'))):
    try:
        data = json.load(open(f, encoding='utf-8'))
    except Exception as e:
        errors.append(f"{os.path.basename(f)}: JSON 非法: {e}")
        continue
    for c in data:
        total += 1
        cid = c.get('id', '')
        if cid in ids:
            errors.append(f"ID 重复: {cid} in {ids[cid]} and {os.path.basename(f)}")
        ids[cid] = os.path.basename(f)
        if not cid.startswith('INTL-'):
            errors.append(f"ID 前缀异常: {cid}")
        # tags 词表
        for t in c.get('tags', []):
            ok = False
            if t.startswith('module:') and t[7:] in TAG_MODULE:
                ok = True
            elif t.startswith('suite:') and t[6:] in TAG_SUITE:
                ok = True
            elif t.startswith('type:') and t[5:] in TAG_TYPE:
                ok = True
            elif t.startswith('\u4e13\u9879:') and t[3:] in TAG_SPECIAL:
                ok = True
            elif t.startswith('\u4e1a\u52a1:') and t[3:] in TAG_BIZ:
                ok = True
            if not ok:
                errors.append(f"{cid}: tag 不在受控词表: {t}")
        # actions
        for s in c.get('steps', []):
            a = s.get('action', '')
            if a not in ACTION_MAP:
                errors.append(f"{cid}: action 不在 ACTION_MAP: {a}")
        # 必需字段
        for key in ('id', 'title', 'priority', 'tags', 'precondition', 'steps'):
            if key not in c:
                errors.append(f"{cid}: 缺字段 {key}")
        if not isinstance(c.get('steps'), list) or not c['steps']:
            errors.append(f"{cid}: steps 为空")

print(f"文件 {len(glob.glob(os.path.join(CASES_DIR, '*.json')))} 个，用例 {total} 条，ID 唯一数 {len(ids)}")
if errors:
    print(f"\n{len(errors)} 个问题:")
    for e in errors[:50]:
        print(" -", e)
else:
    print("全部校验通过")
