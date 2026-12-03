# -*- coding: utf-8 -*-
"""P1 批次3：web 组规则深度用例
- https：开关切换 + toast 提示 + 刷新回读 + 恢复基线（重启生效，当前会话不受影响）
- webPort：修改端口非法值拦截（1023/65536）+ 当前端口显示非空（合法修改会断连故不提交）
"""
import json, io, os

CASE_DIR = os.path.join(os.path.dirname(__file__), '..', 'qcoder-web-autotest-agent', 'operators', 'intl', 'cases', 'real', 'new_ui')
WEB_JSON = os.path.join(CASE_DIR, 'web.json')

PRECOND = "设备已上电，管理员可正常登录，INTL 基线运营商"


def tags(kind, capa):
    return ["suite:regression", "type:" + kind, "module:security", "专项:" + capa]


def login_steps(route):
    return [
        {"action": "real.navigate", "path": "/login.html", "desc": "访问登录页"},
        {"action": "real.login", "desc": "管理员登录"},
        {"action": "real.navigate_spa", "route": route, "desc": "直达目标页面"},
        {"action": "real.wait", "ms": "1500", "desc": "等待页面加载"},
    ]


def err(form_item_sel):
    return 'div.el-form-item:has(' + form_item_sel + ') .el-form-item__error'


cases = []

# ============ https ============
R_HTTPS = '/security/web/https'

cases.append({
    "id": "INTL-WEB-002", "title": "HTTPS 开关切换回读并恢复基线",
    "priority": "P1", "tags": tags("positive", "persist"),
    "precondition": PRECOND + "；出厂基线为 HTTPS Disable（若否请先手工置为 Disable）；切换需重启生效，当前会话不受影响",
    "steps": login_steps(R_HTTPS) + [
        {"action": "real.click", "selector": "#fhId_firewall_enable", "desc": "选择 Enable 开启 HTTPS"},
        {"action": "real.click", "selector": "#fhId_onEnableApply", "desc": "点击 Apply 应用"},
        {"action": "real.wait", "ms": "2000", "desc": "等待提交生效"},
        {"action": "real.assert_text_contains", "selector": "body", "text": "takes effect after restarting", "desc": "重启生效提示可见"},
        {"action": "real.assert_checked", "selector": "#fhId_firewall_enable", "desc": "回读断言 Enable 已生效"},
        {"action": "real.navigate_spa", "route": R_HTTPS, "desc": "刷新页面"},
        {"action": "real.wait", "ms": "1500", "desc": "等待页面加载"},
        {"action": "real.assert_checked", "selector": "#fhId_firewall_enable", "desc": "刷新后回读断言 Enable 保持"},
        {"action": "real.click", "selector": "#fhId_firewall_disable", "desc": "切回 Disable 恢复基线"},
        {"action": "real.click", "selector": "#fhId_onEnableApply", "desc": "点击 Apply 应用"},
        {"action": "real.wait", "ms": "2000", "desc": "等待提交生效"},
        {"action": "real.assert_checked", "selector": "#fhId_firewall_disable", "desc": "回读断言 Disable 已恢复"},
        {"action": "real.screenshot", "name": "INTL-WEB-002_https_toggle", "desc": "截图留证"},
    ],
})

# ============ webPort ============
R_PORT = '/security/web/webPort'

cases.append({
    "id": "INTL-WEB-003", "title": "Web 服务端口修改 1023 越界被前端拦截",
    "priority": "P1", "tags": tags("negative", "limit"),
    "precondition": PRECOND + "；本用例不提交合法端口修改（修改 Web 端口会立即断开当前会话）",
    "steps": login_steps(R_PORT) + [
        {"action": "real.fill", "selector": "#fhId_WebServicePortModify", "value": "1023", "desc": "输入越界端口 1023"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_WebServicePortModify'), "text": "Please enter an integer between 1024 and 65535 or 80.", "desc": "端口越界提示可见"},
        {"action": "real.screenshot", "name": "INTL-WEB-003_webport_1023", "desc": "截图留证"},
    ],
})

cases.append({
    "id": "INTL-WEB-004", "title": "Web 服务端口修改 65536 越界被前端拦截",
    "priority": "P1", "tags": tags("negative", "limit"),
    "precondition": PRECOND + "；本用例不提交合法端口修改",
    "steps": login_steps(R_PORT) + [
        {"action": "real.fill", "selector": "#fhId_WebServicePortModify", "value": "65536", "desc": "输入越界端口 65536"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_WebServicePortModify'), "text": "Please enter an integer between 1024 and 65535 or 80.", "desc": "端口越界提示可见"},
        {"action": "real.screenshot", "name": "INTL-WEB-004_webport_65536", "desc": "截图留证"},
    ],
})

cases.append({
    "id": "INTL-WEB-005", "title": "Web 服务端口当前值正确回显",
    "priority": "P1", "tags": tags("positive", "query"),
    "precondition": PRECOND,
    "steps": login_steps(R_PORT) + [
        {"action": "real.assert_input_value_not", "selector": "#fhId_WebServicePort", "value": "", "desc": "当前端口回显非空"},
        {"action": "real.screenshot", "name": "INTL-WEB-005_webport_display", "desc": "截图留证"},
    ],
})

# ---------- 合并写回 ----------
existing = json.load(io.open(WEB_JSON, encoding='utf-8'))
by_id = {c['id']: c for c in existing}
for c in cases:
    by_id[c['id']] = c
new_ids = {c['id'] for c in cases}
out = [c for c in existing if c['id'] not in new_ids] + cases
io.open(WEB_JSON, 'w', encoding='utf-8').write(json.dumps(out, ensure_ascii=False, indent=2))
print('web.json 写入 %d 条（新增/覆盖 %d 条）' % (len(out), len(cases)))
