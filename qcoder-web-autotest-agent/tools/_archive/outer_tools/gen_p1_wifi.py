# -*- coding: utf-8 -*-
"""P1 批次5：wifi 组规则深度用例
- wifiRadio：2.4G/5G 射频开关切换回读恢复 + 2.4G Network Mode 切换回读恢复
- bandSteering：总开关切换 + SSID 中文拦截 + 密码 7 字符拦截 + RekeyingInterval 越界
- wps：使能开关切换回读恢复 + PIN 非法值拦截
注意：切换射频/网络模式会短暂影响无线，测试 PC 需用有线连接设备；所有用例末尾恢复基线。
"""
import json, io, os

CASE_DIR = os.path.join(os.path.dirname(__file__), '..', 'qcoder-web-autotest-agent', 'operators', 'intl', 'cases', 'real', 'new_ui')
WIFI_JSON = os.path.join(CASE_DIR, 'wifi.json')

PRECOND = "设备已上电，管理员可正常登录，INTL 基线运营商；测试 PC 需通过有线连接设备（用例会短暂切换射频/网络模式）"

SAVE_MODE = ("(() => { var input = document.querySelector('#fhId_OperatingStandards input'); "
             "if (!input) return false; window.__savedMode = input.value; return true; })()")
PICK_OTHER_MODE = ("(() => { var sel = document.querySelector('#fhId_OperatingStandards'); if (!sel) return false; "
                   "sel.click(); var items = document.querySelectorAll('.el-select-dropdown__item'); var pick = null; "
                   "for (var i = 0; i < items.length; i++) { var t = items[i].innerText.trim(); "
                   "if (t !== window.__savedMode) { pick = items[i]; break; } } "
                   "if (!pick) return false; pick.click(); window.__newMode = pick.innerText.trim(); return true; })()")
CHECK_NEW_MODE = ("(() => { var input = document.querySelector('#fhId_OperatingStandards input'); "
                  "return input && input.value === window.__newMode; })()")
RESTORE_MODE = ("(() => { var sel = document.querySelector('#fhId_OperatingStandards'); if (!sel) return false; "
                "sel.click(); var items = document.querySelectorAll('.el-select-dropdown__item'); "
                "for (var i = 0; i < items.length; i++) { if (items[i].innerText.trim() === window.__savedMode) "
                "{ items[i].click(); return true; } } return false; })()")
CHECK_RESTORED = ("(() => { var input = document.querySelector('#fhId_OperatingStandards input'); "
                  "return input && input.value === window.__savedMode; })()")


def tags(kind, capa):
    return ["suite:regression", "type:" + kind, "module:wifi", "专项:" + capa]


def login_steps(route):
    return [
        {"action": "real.navigate", "path": "/login.html", "desc": "访问登录页"},
        {"action": "real.login", "desc": "管理员登录"},
        {"action": "real.navigate_spa", "route": route, "desc": "直达目标页面"},
        {"action": "real.wait", "ms": "1500", "desc": "等待页面加载"},
    ]


def err(form_item_sel):
    return 'div.el-form-item:has(' + form_item_sel + ') .el-form-item__error'


def radio_toggle_steps():
    return [
        {"action": "real.click", "selector": "#fhId_Disable", "desc": "选择 Off 关闭射频"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 应用"},
        {"action": "real.wait", "ms": "3000", "desc": "等待射频切换生效"},
        {"action": "real.assert_checked", "selector": "#fhId_Disable", "desc": "回读断言 Off 已生效"},
        {"action": "real.click", "selector": "#fhId_Enable", "desc": "切回 On 恢复基线"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 应用"},
        {"action": "real.wait", "ms": "3000", "desc": "等待射频恢复"},
        {"action": "real.assert_checked", "selector": "#fhId_Enable", "desc": "回读断言 On 已恢复"},
    ]


cases = []

# ============ wifiRadio ============
R_RADIO = '/network/wifiSettings/wifiRadio'

cases.append({
    "id": "INTL-WIFI-020", "title": "2.4G 射频开关切换回读并恢复基线",
    "priority": "P1", "tags": tags("positive", "persist"),
    "precondition": PRECOND + "；出厂基线为 2.4G 射频 On",
    "steps": login_steps(R_RADIO) + radio_toggle_steps() + [
        {"action": "real.screenshot", "name": "INTL-WIFI-020_radio_2g_toggle", "desc": "截图留证"},
    ],
})

cases.append({
    "id": "INTL-WIFI-021", "title": "5G 射频开关切换回读并恢复基线",
    "priority": "P1", "tags": tags("positive", "persist"),
    "precondition": PRECOND + "；出厂基线为 5G 射频 On，设备具备 5G 能力",
    "steps": login_steps(R_RADIO) + [
        {"action": "real.click", "selector": "#fhId_5G", "desc": "切换到 5G 页签"},
        {"action": "real.wait", "ms": "1200", "desc": "等待 5G 表单加载"},
    ] + radio_toggle_steps() + [
        {"action": "real.screenshot", "name": "INTL-WIFI-021_radio_5g_toggle", "desc": "截图留证"},
    ],
})

cases.append({
    "id": "INTL-WIFI-022", "title": "2.4G 网络模式切换回读并恢复基线",
    "priority": "P1", "tags": tags("positive", "persist"),
    "precondition": PRECOND + "；2.4G Network Mode 需存在至少 2 个可选模式",
    "steps": login_steps(R_RADIO) + [
        {"action": "real.evaluate", "script": SAVE_MODE, "desc": "记录当前网络模式"},
        {"action": "real.evaluate", "script": PICK_OTHER_MODE, "desc": "选择另一个网络模式"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 应用"},
        {"action": "real.wait", "ms": "3000", "desc": "等待模式切换生效"},
        {"action": "real.evaluate", "script": CHECK_NEW_MODE, "desc": "回读断言新模式已生效"},
        {"action": "real.evaluate", "script": RESTORE_MODE, "desc": "选择原模式恢复基线"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 应用"},
        {"action": "real.wait", "ms": "3000", "desc": "等待模式恢复"},
        {"action": "real.evaluate", "script": CHECK_RESTORED, "desc": "回读断言基线已恢复"},
        {"action": "real.screenshot", "name": "INTL-WIFI-022_radio_mode", "desc": "截图留证"},
    ],
})

# ============ bandSteering ============
R_BS = '/network/wifiSettings/bandSteering'

cases.append({
    "id": "INTL-WIFI-023", "title": "Band Steering 开关切换回读并恢复基线",
    "priority": "P1", "tags": tags("positive", "persist"),
    "precondition": PRECOND + "；出厂基线为 Band Steering Disable",
    "steps": login_steps(R_BS) + [
        {"action": "real.click", "selector": "#fhId_Enable", "desc": "选择 Enable 开启 Band Steering"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 应用"},
        {"action": "real.wait", "ms": "2500", "desc": "等待生效"},
        {"action": "real.assert_checked", "selector": "#fhId_Enable", "desc": "回读断言 Enable 已生效"},
        {"action": "real.click", "selector": "#fhId_Disable", "desc": "切回 Disable 恢复基线"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 应用"},
        {"action": "real.wait", "ms": "2500", "desc": "等待生效"},
        {"action": "real.assert_checked", "selector": "#fhId_Disable", "desc": "回读断言 Disable 已恢复"},
        {"action": "real.screenshot", "name": "INTL-WIFI-023_bs_toggle", "desc": "截图留证"},
    ],
})

cases.append({
    "id": "INTL-WIFI-024", "title": "Band Steering SSID 中文非法值被前端拦截",
    "priority": "P1", "tags": tags("negative", "invalid"),
    "precondition": PRECOND,
    "steps": login_steps(R_BS) + [
        {"action": "real.fill", "selector": "#fhId_SSID", "value": "测试中文", "desc": "输入中文 SSID"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_SSID'), "text": "Please do not enter chinese character.", "desc": "中文非法提示可见"},
        {"action": "real.screenshot", "name": "INTL-WIFI-024_bs_ssid_cn", "desc": "截图留证"},
    ],
})

cases.append({
    "id": "INTL-WIFI-025", "title": "Band Steering 密码 7 字符被前端拦截",
    "priority": "P1", "tags": tags("negative", "limit"),
    "precondition": PRECOND,
    "steps": login_steps(R_BS) + [
        {"action": "real.fill", "selector": "#fhId_PreSharedKey", "value": "1234567", "desc": "输入 7 字符密码"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_PreSharedKey'), "text": "Please enter 8-63 characters.", "desc": "密码长度提示可见"},
        {"action": "real.screenshot", "name": "INTL-WIFI-025_bs_pwd_short", "desc": "截图留证"},
    ],
})

cases.append({
    "id": "INTL-WIFI-026", "title": "Band Steering RekeyingInterval 86401 越界被前端拦截",
    "priority": "P1", "tags": tags("negative", "limit"),
    "precondition": PRECOND,
    "steps": login_steps(R_BS) + [
        {"action": "real.fill", "selector": "#fhId_RekeyingInterval", "value": "86401", "desc": "输入越界重钥间隔 86401"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_RekeyingInterval'), "text": "Please enter an integer between 0 and 86400.", "desc": "重钥间隔越界提示可见"},
        {"action": "real.screenshot", "name": "INTL-WIFI-026_bs_rekey", "desc": "截图留证"},
    ],
})

# ============ wps ============
R_WPS = '/network/wifiSettings/wps'

cases.append({
    "id": "INTL-WIFI-027", "title": "WPS 使能开关切换回读并恢复基线",
    "priority": "P1", "tags": tags("positive", "persist"),
    "precondition": PRECOND + "；出厂基线为 WPS Enable 勾选",
    "steps": login_steps(R_WPS) + [
        {"action": "real.uncheck", "selector": "#fhId_Enable", "desc": "取消勾选 WPS 使能"},
        {"action": "real.click", "selector": "#fhId_onApplyEnable", "desc": "点击 Apply 应用"},
        {"action": "real.wait", "ms": "2000", "desc": "等待生效"},
        {"action": "real.assert_unchecked", "selector": "#fhId_Enable", "desc": "回读断言已去使能"},
        {"action": "real.check", "selector": "#fhId_Enable", "desc": "重新勾选恢复基线"},
        {"action": "real.click", "selector": "#fhId_onApplyEnable", "desc": "点击 Apply 应用"},
        {"action": "real.wait", "ms": "2000", "desc": "等待生效"},
        {"action": "real.assert_checked", "selector": "#fhId_Enable", "desc": "回读断言已恢复使能"},
        {"action": "real.screenshot", "name": "INTL-WIFI-027_wps_toggle", "desc": "截图留证"},
    ],
})

cases.append({
    "id": "INTL-WIFI-028", "title": "WPS PIN 码非法值被前端拦截",
    "priority": "P1", "tags": tags("negative", "invalid"),
    "precondition": PRECOND + "；用例仅在 PIN 模式下做非法值校验，不提交合法 PIN 变更",
    "steps": login_steps(R_WPS) + [
        {"action": "real.click", "selector": "#fhId_WPSPIN", "desc": "切换到 PIN 方法"},
        {"action": "real.wait", "ms": "800", "desc": "等待 PIN 输入框显示"},
        {"action": "real.fill", "selector": "#fhId_WPSPINCode", "value": "123", "desc": "输入非法短 PIN"},
        {"action": "real.click", "selector": "body", "desc": "点击空白处触发 blur 校验"},
        {"action": "real.wait", "ms": "1200", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": "body", "text": "PIN code is illegal!", "desc": "PIN 非法提示可见"},
        {"action": "real.screenshot", "name": "INTL-WIFI-028_wps_pin_illegal", "desc": "截图留证"},
    ],
})

# ---------- 合并写回 ----------
existing = json.load(io.open(WIFI_JSON, encoding='utf-8'))
by_id = {c['id']: c for c in existing}
for c in cases:
    by_id[c['id']] = c
new_ids = {c['id'] for c in cases}
out = [c for c in existing if c['id'] not in new_ids] + cases
io.open(WIFI_JSON, 'w', encoding='utf-8').write(json.dumps(out, ensure_ascii=False, indent=2))
print('wifi.json 写入 %d 条（新增/覆盖 %d 条）' % (len(out), len(cases)))
