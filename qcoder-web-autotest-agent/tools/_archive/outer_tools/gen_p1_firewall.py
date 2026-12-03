# -*- coding: utf-8 -*-
"""P1 批次1：firewall 组剩余 5 页规则深度用例
- dhcpFilter：模式开关 + MAC CRUD + 非法/重复拦截（mac_tip/mac_exist）
- urlFilter：模式开关 + URL CRUD（含 Time range）+ 非法协议头（url_tip）/重复（url_exist）/Time 必填（time_required）
- portScan：总开关切换 + 刷新/跨会话回读恢复
- macFilter：MAC CRUD（含 Time）+ 非法/重复拦截 + 模式开关
- aclSettings：IPv4 CRUD + 非法 IP/范围/起空止非空 + IPv6 非法拦截
删除确认文案统一为 security_res.delete_alert。
"""
import json, io, os

CASE_DIR = os.path.join(os.path.dirname(__file__), '..', 'qcoder-web-autotest-agent', 'operators', 'intl', 'cases', 'real', 'new_ui')
FW_JSON = os.path.join(CASE_DIR, 'firewall.json')

PRECOND = "设备已上电，管理员可正常登录，INTL 基线运营商，对应过滤规则列表为出厂空状态（如有历史规则请先手工清空）"

DELETE_ALERT = "Are you sure you want to delete the selected rule?"

TIME_FILL = ("(() => { var box = document.querySelector('#fhId_Time') || document.querySelector('#fhId_TotalTime'); "
             "if (!box) return false; var ins = box.querySelectorAll('input'); if (!ins.length) return false; "
             "ins[0].value = '08:00'; ins[0].dispatchEvent(new Event('input', {bubbles: true})); "
             "if (ins.length > 1) { ins[1].value = '20:00'; ins[1].dispatchEvent(new Event('input', {bubbles: true})); } "
             "ins[ins.length - 1].dispatchEvent(new Event('change', {bubbles: true})); return true; })()")


def tags(kind, capa):
    return ["suite:regression", "type:" + kind, "module:firewall", "专项:" + capa]


def login_steps(route):
    return [
        {"action": "real.navigate", "path": "/login.html", "desc": "访问登录页"},
        {"action": "real.login", "desc": "管理员登录"},
        {"action": "real.navigate_spa", "route": route, "desc": "直达目标页面"},
        {"action": "real.wait", "ms": "1500", "desc": "等待页面加载"},
    ]


def err(form_item_sel):
    """el-form-item 校验错误提示定位（:has 唯一化）"""
    return 'div.el-form-item:has(' + form_item_sel + ') .el-form-item__error'


def pick_enable(table):
    """编辑第一行（点操作列 .edit_icon 的父 div）"""
    return "(() => { var img = document.querySelector('" + table + " .edit_icon'); if(!img) return false; img.parentElement.click(); return true; })()"


def row_check(table):
    return table + ' tbody tr:nth-child(1) .el-checkbox'


def delete_first(table):
    return [
        {"action": "real.check", "selector": row_check(table), "desc": "勾选第一行规则"},
        {"action": "real.click", "selector": "#fhId_Delete", "desc": "点击 Delete"},
        {"action": "real.assert_confirm_visible", "keyword": DELETE_ALERT, "desc": "删除确认弹窗可见"},
        {"action": "real.click_confirm", "desc": "点击确认删除"},
        {"action": "real.wait", "ms": "2000", "desc": "等待删除生效"},
    ]


def close_drawer():
    return [
        {"action": "real.close_dialog", "desc": "关闭抽屉"},
        {"action": "real.wait", "ms": "1000", "desc": "等待抽屉关闭"},
    ]


def mode_toggle_steps():
    """切换 Disable 回读 -> 恢复 Enable 回读（基线假设 Enable）"""
    return [
        {"action": "real.click", "selector": "#fhId_firewall_disable", "desc": "选择 Disable 模式"},
        {"action": "real.click", "selector": "#fhId_onModeApply", "desc": "点击 Apply 应用模式"},
        {"action": "real.wait", "ms": "2000", "desc": "等待模式生效"},
        {"action": "real.assert_checked", "selector": "#fhId_firewall_disable", "desc": "回读断言 Disable 模式已生效"},
        {"action": "real.click", "selector": "#fhId_firewall_enable", "desc": "切回 Enable 模式恢复基线"},
        {"action": "real.click", "selector": "#fhId_onModeApply", "desc": "点击 Apply 应用模式"},
        {"action": "real.wait", "ms": "2000", "desc": "等待模式生效"},
        {"action": "real.assert_checked", "selector": "#fhId_firewall_enable", "desc": "回读断言 Enable 模式已恢复"},
    ]


cases = []

# ============ dhcpFilter ============
R_DHCP = '/security/firewall/dhcpFilter'
T_DHCP = '#fhId_DHCPFilterLists'

cases.append({
    "id": "INTL-FIREWALL-020", "title": "DHCP 过滤模式开关切换回读并恢复基线",
    "priority": "P1", "tags": tags("positive", "persist"),
    "precondition": PRECOND + "；设备出厂基线为 DHCP 过滤 Enable 模式（若否请先手工置为 Enable）",
    "steps": login_steps(R_DHCP) + mode_toggle_steps() + [
        {"action": "real.screenshot", "name": "INTL-FIREWALL-020_dhcp_mode", "desc": "截图留证"},
    ],
})

cases.append({
    "id": "INTL-FIREWALL-021", "title": "DHCP 过滤规则新增修改删除完整链路回读",
    "priority": "P1", "tags": tags("positive", "crud"),
    "precondition": PRECOND,
    "steps": login_steps(R_DHCP) + [
        {"action": "real.click", "selector": "#fhId_Add", "desc": "点击 Add 打开新增抽屉"},
        {"action": "real.fill", "selector": "#fhId_MAC", "value": "AA:BB:CC:DD:EE:01", "desc": "填写 MAC 地址"},
        {"action": "real.select_option", "selector": "#fhId_Enable", "option_text": "Enable", "desc": "选择 Enable"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 提交"},
        {"action": "real.wait", "ms": "2000", "desc": "等待提交生效"},
        {"action": "real.assert_text_contains", "selector": T_DHCP, "text": "AA:BB:CC:DD:EE:01", "desc": "回读验证新规则已生成"},
        {"action": "real.evaluate", "script": pick_enable(T_DHCP), "desc": "点击第一行编辑图标"},
        {"action": "real.wait", "ms": "800", "desc": "等待抽屉展开"},
        {"action": "real.fill", "selector": "#fhId_MAC", "value": "AA:BB:CC:DD:EE:02", "desc": "修改 MAC 地址"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 提交修改"},
        {"action": "real.wait", "ms": "2000", "desc": "等待修改生效"},
        {"action": "real.assert_text_contains", "selector": T_DHCP, "text": "AA:BB:CC:DD:EE:02", "desc": "回读验证修改已生效"},
        {"action": "real.assert_text_not_contains", "selector": T_DHCP, "text": "AA:BB:CC:DD:EE:01", "desc": "回读验证旧值已消失"},
    ] + delete_first(T_DHCP) + [
        {"action": "real.assert_text_not_contains", "selector": T_DHCP, "text": "AA:BB:CC:DD:EE:02", "desc": "删除后规则无残留"},
        {"action": "real.screenshot", "name": "INTL-FIREWALL-021_dhcp_crud", "desc": "截图留证"},
    ],
})

cases.append({
    "id": "INTL-FIREWALL-022", "title": "DHCP 过滤非法 MAC 地址被前端拦截",
    "priority": "P1", "tags": tags("negative", "invalid"),
    "precondition": PRECOND,
    "steps": login_steps(R_DHCP) + [
        {"action": "real.click", "selector": "#fhId_Add", "desc": "点击 Add 打开新增抽屉"},
        {"action": "real.fill", "selector": "#fhId_MAC", "value": "AA:BB:CC", "desc": "输入非法短 MAC"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_MAC'), "text": "Please enter a valid MAC address.", "desc": "MAC 格式错误提示可见"},
    ] + close_drawer() + [
        {"action": "real.assert_text_not_contains", "selector": T_DHCP, "text": "AA:BB:CC", "desc": "非法规则未生成"},
        {"action": "real.screenshot", "name": "INTL-FIREWALL-022_dhcp_mac_illegal", "desc": "截图留证"},
    ],
})

cases.append({
    "id": "INTL-FIREWALL-023", "title": "DHCP 过滤重复 MAC 地址被前端拦截",
    "priority": "P1", "tags": tags("negative", "invalid"),
    "precondition": PRECOND,
    "steps": login_steps(R_DHCP) + [
        {"action": "real.click", "selector": "#fhId_Add", "desc": "点击 Add 打开新增抽屉"},
        {"action": "real.fill", "selector": "#fhId_MAC", "value": "AA:BB:CC:DD:EE:03", "desc": "填写 MAC 地址"},
        {"action": "real.select_option", "selector": "#fhId_Enable", "option_text": "Enable", "desc": "选择 Enable"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 提交"},
        {"action": "real.wait", "ms": "2000", "desc": "等待提交生效"},
        {"action": "real.assert_text_contains", "selector": T_DHCP, "text": "AA:BB:CC:DD:EE:03", "desc": "回读验证首条规则已生成"},
        {"action": "real.click", "selector": "#fhId_Add", "desc": "再次点击 Add 新增"},
        {"action": "real.fill", "selector": "#fhId_MAC", "value": "AA:BB:CC:DD:EE:03", "desc": "填写重复 MAC 地址"},
        {"action": "real.select_option", "selector": "#fhId_Enable", "option_text": "Enable", "desc": "选择 Enable"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发查重校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_MAC'), "text": "The MAC address already exists.", "desc": "重复 MAC 提示可见"},
    ] + close_drawer() + delete_first(T_DHCP) + [
        {"action": "real.assert_text_not_contains", "selector": T_DHCP, "text": "AA:BB:CC:DD:EE:03", "desc": "清理后无残留"},
        {"action": "real.screenshot", "name": "INTL-FIREWALL-023_dhcp_mac_dup", "desc": "截图留证"},
    ],
})

# ============ urlFilter ============
R_URL = '/security/firewall/urlFilter'
T_URL = '#fhId_URLFilterLists'

cases.append({
    "id": "INTL-FIREWALL-024", "title": "URL 过滤模式开关切换回读并恢复基线",
    "priority": "P1", "tags": tags("positive", "persist"),
    "precondition": PRECOND + "；设备出厂基线为 URL 过滤 Enable+White List 模式（若否请先手工恢复）",
    "steps": login_steps(R_URL) + mode_toggle_steps() + [
        {"action": "real.click", "selector": "#fhId_firewall_black", "desc": "切换到 Black List 模式"},
        {"action": "real.click", "selector": "#fhId_onModeApply", "desc": "点击 Apply 应用模式"},
        {"action": "real.wait", "ms": "2000", "desc": "等待模式生效"},
        {"action": "real.assert_checked", "selector": "#fhId_firewall_black", "desc": "回读断言 Black List 已生效"},
        {"action": "real.click", "selector": "#fhId_firewall_white", "desc": "切回 White List 恢复基线"},
        {"action": "real.click", "selector": "#fhId_onModeApply", "desc": "点击 Apply 应用模式"},
        {"action": "real.wait", "ms": "2000", "desc": "等待模式生效"},
        {"action": "real.assert_checked", "selector": "#fhId_firewall_white", "desc": "回读断言 White List 已恢复"},
        {"action": "real.screenshot", "name": "INTL-FIREWALL-024_url_mode", "desc": "截图留证"},
    ],
})

cases.append({
    "id": "INTL-FIREWALL-025", "title": "URL 过滤规则新增修改删除完整链路回读",
    "priority": "P1", "tags": tags("positive", "crud"),
    "precondition": PRECOND + "；若页面当前为 TimeLimit 模式请先切回非限时模式",
    "steps": login_steps(R_URL) + [
        {"action": "real.click", "selector": "#fhId_Add", "desc": "点击 Add 打开新增抽屉"},
        {"action": "real.fill", "selector": "#fhId_URL", "value": "www.testfilter.com", "desc": "填写 URL 地址"},
        {"action": "real.evaluate", "script": TIME_FILL, "desc": "填写生效时间段 08:00-20:00"},
        {"action": "real.select_option", "selector": "#fhId_Enable", "option_text": "Enable", "desc": "选择 Enable"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 提交"},
        {"action": "real.wait", "ms": "2000", "desc": "等待提交生效"},
        {"action": "real.assert_text_contains", "selector": T_URL, "text": "www.testfilter.com", "desc": "回读验证新规则已生成"},
        {"action": "real.evaluate", "script": pick_enable(T_URL), "desc": "点击第一行编辑图标"},
        {"action": "real.wait", "ms": "800", "desc": "等待抽屉展开"},
        {"action": "real.fill", "selector": "#fhId_URL", "value": "www.testfilter2.com", "desc": "修改 URL 地址"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 提交修改"},
        {"action": "real.wait", "ms": "2000", "desc": "等待修改生效"},
        {"action": "real.assert_text_contains", "selector": T_URL, "text": "www.testfilter2.com", "desc": "回读验证修改已生效"},
        {"action": "real.assert_text_not_contains", "selector": T_URL, "text": "www.testfilter.com", "desc": "回读验证旧值已消失"},
    ] + delete_first(T_URL) + [
        {"action": "real.assert_text_not_contains", "selector": T_URL, "text": "www.testfilter2.com", "desc": "删除后规则无残留"},
        {"action": "real.screenshot", "name": "INTL-FIREWALL-025_url_crud", "desc": "截图留证"},
    ],
})

cases.append({
    "id": "INTL-FIREWALL-026", "title": "URL 过滤非法协议头地址被前端拦截",
    "priority": "P1", "tags": tags("negative", "invalid"),
    "precondition": PRECOND,
    "steps": login_steps(R_URL) + [
        {"action": "real.click", "selector": "#fhId_Add", "desc": "点击 Add 打开新增抽屉"},
        {"action": "real.fill", "selector": "#fhId_URL", "value": "rtsp://www.test.com", "desc": "输入非法协议头 URL"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_URL'), "text": "Please enter a valid URL address.", "desc": "URL 非法提示可见"},
    ] + close_drawer() + [
        {"action": "real.assert_text_not_contains", "selector": T_URL, "text": "rtsp://", "desc": "非法规则未生成"},
        {"action": "real.screenshot", "name": "INTL-FIREWALL-026_url_illegal", "desc": "截图留证"},
    ],
})

cases.append({
    "id": "INTL-FIREWALL-027", "title": "URL 过滤重复地址被前端拦截",
    "priority": "P1", "tags": tags("negative", "invalid"),
    "precondition": PRECOND + "；若页面当前为 TimeLimit 模式请先切回非限时模式",
    "steps": login_steps(R_URL) + [
        {"action": "real.click", "selector": "#fhId_Add", "desc": "点击 Add 打开新增抽屉"},
        {"action": "real.fill", "selector": "#fhId_URL", "value": "www.dupurl.com", "desc": "填写 URL 地址"},
        {"action": "real.evaluate", "script": TIME_FILL, "desc": "填写生效时间段"},
        {"action": "real.select_option", "selector": "#fhId_Enable", "option_text": "Enable", "desc": "选择 Enable"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 提交"},
        {"action": "real.wait", "ms": "2000", "desc": "等待提交生效"},
        {"action": "real.assert_text_contains", "selector": T_URL, "text": "www.dupurl.com", "desc": "回读验证首条规则已生成"},
        {"action": "real.click", "selector": "#fhId_Add", "desc": "再次点击 Add 新增"},
        {"action": "real.fill", "selector": "#fhId_URL", "value": "www.dupurl.com", "desc": "填写重复 URL 地址"},
        {"action": "real.select_option", "selector": "#fhId_Enable", "option_text": "Enable", "desc": "选择 Enable"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发查重校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_URL'), "text": "The URL address already exists.", "desc": "重复 URL 提示可见"},
    ] + close_drawer() + delete_first(T_URL) + [
        {"action": "real.assert_text_not_contains", "selector": T_URL, "text": "www.dupurl.com", "desc": "清理后无残留"},
        {"action": "real.screenshot", "name": "INTL-FIREWALL-027_url_dup", "desc": "截图留证"},
    ],
})

cases.append({
    "id": "INTL-FIREWALL-028", "title": "URL 过滤生效时间未选择提交被拦截",
    "priority": "P1", "tags": tags("negative", "invalid"),
    "precondition": PRECOND + "；若页面当前为 TimeLimit 模式请先切回非限时模式",
    "steps": login_steps(R_URL) + [
        {"action": "real.click", "selector": "#fhId_Add", "desc": "点击 Add 打开新增抽屉"},
        {"action": "real.fill", "selector": "#fhId_URL", "value": "www.notime.com", "desc": "填写 URL 地址"},
        {"action": "real.select_option", "selector": "#fhId_Enable", "option_text": "Enable", "desc": "选择 Enable"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发必填校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_Time'), "text": "Please select time.", "desc": "时间必填提示可见"},
    ] + close_drawer() + [
        {"action": "real.assert_text_not_contains", "selector": T_URL, "text": "www.notime.com", "desc": "未填时间规则未生成"},
        {"action": "real.screenshot", "name": "INTL-FIREWALL-028_url_time_required", "desc": "截图留证"},
    ],
})

# ============ portScan ============
R_SCAN = '/security/firewall/portScan'

cases.append({
    "id": "INTL-FIREWALL-029", "title": "防端口扫描开关切换回读并恢复基线",
    "priority": "P1", "tags": tags("positive", "persist"),
    "precondition": "设备已上电，管理员可正常登录，INTL 基线运营商；出厂基线为防端口扫描 Disable（若否请先手工置为 Disable）",
    "steps": login_steps(R_SCAN) + [
        {"action": "real.assert_text_contains", "selector": "body", "text": "You can configure Anti Port Scan enable or disable here.", "desc": "页面说明文案可见"},
        {"action": "real.click", "selector": "#fhId_anti_port_scan_enable", "desc": "选择 Enable 开启防端口扫描"},
        {"action": "real.click", "selector": "#fhId_onEnableApply", "desc": "点击 Apply 应用"},
        {"action": "real.wait", "ms": "2000", "desc": "等待生效"},
        {"action": "real.assert_checked", "selector": "#fhId_anti_port_scan_enable", "desc": "回读断言 Enable 已生效"},
        {"action": "real.navigate_spa", "route": R_SCAN, "desc": "刷新页面验证持久化"},
        {"action": "real.wait", "ms": "1500", "desc": "等待页面加载"},
        {"action": "real.assert_checked", "selector": "#fhId_anti_port_scan_enable", "desc": "刷新后回读断言 Enable 保持"},
        {"action": "real.click", "selector": "#fhId_anti_port_scan_disable", "desc": "切回 Disable 恢复基线"},
        {"action": "real.click", "selector": "#fhId_onEnableApply", "desc": "点击 Apply 应用"},
        {"action": "real.wait", "ms": "2000", "desc": "等待生效"},
        {"action": "real.assert_checked", "selector": "#fhId_anti_port_scan_disable", "desc": "回读断言 Disable 已恢复"},
        {"action": "real.screenshot", "name": "INTL-FIREWALL-029_portscan_toggle", "desc": "截图留证"},
    ],
})

cases.append({
    "id": "INTL-FIREWALL-030", "title": "防端口扫描开启后跨会话回读一致",
    "priority": "P1", "tags": tags("positive", "persist"),
    "precondition": "设备已上电，管理员可正常登录，INTL 基线运营商；出厂基线为防端口扫描 Disable（若否请先手工置为 Disable）",
    "steps": login_steps(R_SCAN) + [
        {"action": "real.click", "selector": "#fhId_anti_port_scan_enable", "desc": "选择 Enable 开启防端口扫描"},
        {"action": "real.click", "selector": "#fhId_onEnableApply", "desc": "点击 Apply 应用"},
        {"action": "real.wait", "ms": "2000", "desc": "等待生效"},
        {"action": "real.logout", "desc": "登出"},
        {"action": "real.navigate", "path": "/login.html", "desc": "访问登录页"},
        {"action": "real.login", "desc": "重新登录"},
        {"action": "real.navigate_spa", "route": R_SCAN, "desc": "直达防端口扫描页面"},
        {"action": "real.wait", "ms": "1500", "desc": "等待页面加载"},
        {"action": "real.assert_checked", "selector": "#fhId_anti_port_scan_enable", "desc": "跨会话回读断言 Enable 保持"},
        {"action": "real.click", "selector": "#fhId_anti_port_scan_disable", "desc": "切回 Disable 恢复基线"},
        {"action": "real.click", "selector": "#fhId_onEnableApply", "desc": "点击 Apply 应用"},
        {"action": "real.wait", "ms": "2000", "desc": "等待生效"},
        {"action": "real.assert_checked", "selector": "#fhId_anti_port_scan_disable", "desc": "回读断言 Disable 已恢复"},
        {"action": "real.screenshot", "name": "INTL-FIREWALL-030_portscan_session", "desc": "截图留证"},
    ],
})

# ============ macFilter ============
R_MAC = '/security/firewall/macFilter'
T_MAC = '#fhId_MACFilterLists'

cases.append({
    "id": "INTL-FIREWALL-031", "title": "MAC 过滤规则新增修改删除完整链路回读",
    "priority": "P1", "tags": tags("positive", "crud"),
    "precondition": PRECOND + "；若页面当前为 TimeLimit 模式请先切回非限时模式",
    "steps": login_steps(R_MAC) + [
        {"action": "real.click", "selector": "#fhId_Add", "desc": "点击 Add 打开新增抽屉"},
        {"action": "real.fill", "selector": "#fhId_MAC", "value": "AA:BB:CC:DD:EE:11", "desc": "填写 MAC 地址"},
        {"action": "real.evaluate", "script": TIME_FILL, "desc": "填写生效时间段"},
        {"action": "real.select_option", "selector": "#fhId_Enable", "option_text": "Enable", "desc": "选择 Enable"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 提交"},
        {"action": "real.wait", "ms": "2000", "desc": "等待提交生效"},
        {"action": "real.assert_text_contains", "selector": T_MAC, "text": "AA:BB:CC:DD:EE:11", "desc": "回读验证新规则已生成"},
        {"action": "real.evaluate", "script": pick_enable(T_MAC), "desc": "点击第一行编辑图标"},
        {"action": "real.wait", "ms": "800", "desc": "等待抽屉展开"},
        {"action": "real.fill", "selector": "#fhId_MAC", "value": "AA:BB:CC:DD:EE:12", "desc": "修改 MAC 地址"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 提交修改"},
        {"action": "real.wait", "ms": "2000", "desc": "等待修改生效"},
        {"action": "real.assert_text_contains", "selector": T_MAC, "text": "AA:BB:CC:DD:EE:12", "desc": "回读验证修改已生效"},
        {"action": "real.assert_text_not_contains", "selector": T_MAC, "text": "AA:BB:CC:DD:EE:11", "desc": "回读验证旧值已消失"},
    ] + delete_first(T_MAC) + [
        {"action": "real.assert_text_not_contains", "selector": T_MAC, "text": "AA:BB:CC:DD:EE:12", "desc": "删除后规则无残留"},
        {"action": "real.screenshot", "name": "INTL-FIREWALL-031_mac_crud", "desc": "截图留证"},
    ],
})

cases.append({
    "id": "INTL-FIREWALL-032", "title": "MAC 过滤非法 MAC 地址被前端拦截",
    "priority": "P1", "tags": tags("negative", "invalid"),
    "precondition": PRECOND,
    "steps": login_steps(R_MAC) + [
        {"action": "real.click", "selector": "#fhId_Add", "desc": "点击 Add 打开新增抽屉"},
        {"action": "real.fill", "selector": "#fhId_MAC", "value": "GG:BB:CC:DD:EE:FF", "desc": "输入非法十六进制 MAC"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_MAC'), "text": "Please enter a valid MAC address.", "desc": "MAC 格式错误提示可见"},
    ] + close_drawer() + [
        {"action": "real.assert_text_not_contains", "selector": T_MAC, "text": "GG:BB:CC:DD:EE:FF", "desc": "非法规则未生成"},
        {"action": "real.screenshot", "name": "INTL-FIREWALL-032_mac_illegal", "desc": "截图留证"},
    ],
})

cases.append({
    "id": "INTL-FIREWALL-033", "title": "MAC 过滤重复 MAC 地址被前端拦截",
    "priority": "P1", "tags": tags("negative", "invalid"),
    "precondition": PRECOND + "；若页面当前为 TimeLimit 模式请先切回非限时模式",
    "steps": login_steps(R_MAC) + [
        {"action": "real.click", "selector": "#fhId_Add", "desc": "点击 Add 打开新增抽屉"},
        {"action": "real.fill", "selector": "#fhId_MAC", "value": "AA:BB:CC:DD:EE:13", "desc": "填写 MAC 地址"},
        {"action": "real.evaluate", "script": TIME_FILL, "desc": "填写生效时间段"},
        {"action": "real.select_option", "selector": "#fhId_Enable", "option_text": "Enable", "desc": "选择 Enable"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 提交"},
        {"action": "real.wait", "ms": "2000", "desc": "等待提交生效"},
        {"action": "real.assert_text_contains", "selector": T_MAC, "text": "AA:BB:CC:DD:EE:13", "desc": "回读验证首条规则已生成"},
        {"action": "real.click", "selector": "#fhId_Add", "desc": "再次点击 Add 新增"},
        {"action": "real.fill", "selector": "#fhId_MAC", "value": "AA:BB:CC:DD:EE:13", "desc": "填写重复 MAC 地址"},
        {"action": "real.select_option", "selector": "#fhId_Enable", "option_text": "Enable", "desc": "选择 Enable"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发查重校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_MAC'), "text": "The MAC address already exists.", "desc": "重复 MAC 提示可见"},
    ] + close_drawer() + delete_first(T_MAC) + [
        {"action": "real.assert_text_not_contains", "selector": T_MAC, "text": "AA:BB:CC:DD:EE:13", "desc": "清理后无残留"},
        {"action": "real.screenshot", "name": "INTL-FIREWALL-033_mac_dup", "desc": "截图留证"},
    ],
})

cases.append({
    "id": "INTL-FIREWALL-034", "title": "MAC 过滤模式开关切换回读并恢复基线",
    "priority": "P1", "tags": tags("positive", "persist"),
    "precondition": PRECOND + "；设备出厂基线为 MAC 过滤 Enable 模式（若否请先手工置为 Enable）",
    "steps": login_steps(R_MAC) + mode_toggle_steps() + [
        {"action": "real.screenshot", "name": "INTL-FIREWALL-034_mac_mode", "desc": "截图留证"},
    ],
})

# ============ aclSettings ============
R_ACL = '/security/firewall/aclSettings'
T_ACL = '#fhId_ACLLists'


def acl_form(sip, eip, protocol="ALL", direction="WAN"):
    return [
        {"action": "real.select_option", "selector": "#fhId_RuleEnable", "option_text": "Yes", "desc": "规则启用选择 Yes"},
        {"action": "real.fill", "selector": "#fhId_StartIp", "value": sip, "desc": "填写起始源 IP"},
        {"action": "real.fill", "selector": "#fhId_EndIp", "value": eip, "desc": "填写结束源 IP"},
        {"action": "real.select_option", "selector": "#fhId_Direction", "option_text": direction, "desc": "选择方向 " + direction},
        {"action": "real.select_option", "selector": "#fhId_Protocol", "option_text": protocol, "desc": "选择协议 " + protocol},
    ]


cases.append({
    "id": "INTL-FIREWALL-035", "title": "ACL 规则新增修改删除完整链路回读",
    "priority": "P1", "tags": tags("positive", "crud"),
    "precondition": PRECOND,
    "steps": login_steps(R_ACL) + [
        {"action": "real.click", "selector": "#fhId_Add", "desc": "点击 Add 打开新增抽屉"},
    ] + acl_form("192.168.70.1", "192.168.70.10") + [
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 提交"},
        {"action": "real.wait", "ms": "2000", "desc": "等待提交生效"},
        {"action": "real.assert_text_contains", "selector": T_ACL, "text": "192.168.70.1--192.168.70.10", "desc": "回读验证新规则已生成"},
        {"action": "real.evaluate", "script": pick_enable(T_ACL), "desc": "点击第一行编辑图标"},
        {"action": "real.wait", "ms": "800", "desc": "等待抽屉展开"},
        {"action": "real.fill", "selector": "#fhId_StartIp", "value": "192.168.70.2", "desc": "修改起始源 IP"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 提交修改"},
        {"action": "real.wait", "ms": "2000", "desc": "等待修改生效"},
        {"action": "real.assert_text_contains", "selector": T_ACL, "text": "192.168.70.2--192.168.70.10", "desc": "回读验证修改已生效"},
    ] + delete_first(T_ACL) + [
        {"action": "real.assert_text_not_contains", "selector": T_ACL, "text": "192.168.70.2", "desc": "删除后规则无残留"},
        {"action": "real.screenshot", "name": "INTL-FIREWALL-035_acl_crud", "desc": "截图留证"},
    ],
})

cases.append({
    "id": "INTL-FIREWALL-036", "title": "ACL 规则非法 IPv4 地址被前端拦截",
    "priority": "P1", "tags": tags("negative", "invalid"),
    "precondition": PRECOND,
    "steps": login_steps(R_ACL) + [
        {"action": "real.click", "selector": "#fhId_Add", "desc": "点击 Add 打开新增抽屉"},
        {"action": "real.fill", "selector": "#fhId_StartIp", "value": "999.1.1.1", "desc": "输入非法 IPv4 地址"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_StartIp'), "text": "Please enter a valid IPv4 address!", "desc": "非法 IPv4 提示可见"},
    ] + close_drawer() + [
        {"action": "real.assert_text_not_contains", "selector": T_ACL, "text": "999.1.1.1", "desc": "非法规则未生成"},
        {"action": "real.screenshot", "name": "INTL-FIREWALL-036_acl_ip_illegal", "desc": "截图留证"},
    ],
})

cases.append({
    "id": "INTL-FIREWALL-037", "title": "ACL 规则起始 IP 大于结束 IP 被前端拦截",
    "priority": "P1", "tags": tags("negative", "limit"),
    "precondition": PRECOND,
    "steps": login_steps(R_ACL) + [
        {"action": "real.click", "selector": "#fhId_Add", "desc": "点击 Add 打开新增抽屉"},
        {"action": "real.fill", "selector": "#fhId_StartIp", "value": "192.168.70.10", "desc": "填写起始源 IP"},
        {"action": "real.fill", "selector": "#fhId_EndIp", "value": "192.168.70.1", "desc": "填写小于起始的结束 IP"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_EndIp'), "text": "End IP should be greater than or equal to the start IP.", "desc": "范围错误提示可见"},
    ] + close_drawer() + [
        {"action": "real.assert_text_not_contains", "selector": T_ACL, "text": "192.168.70.10", "desc": "非法规则未生成"},
        {"action": "real.screenshot", "name": "INTL-FIREWALL-037_acl_range", "desc": "截图留证"},
    ],
})

cases.append({
    "id": "INTL-FIREWALL-038", "title": "ACL 规则起始 IP 为空结束 IP 非空被拦截",
    "priority": "P1", "tags": tags("negative", "invalid"),
    "precondition": PRECOND,
    "steps": login_steps(R_ACL) + [
        {"action": "real.click", "selector": "#fhId_Add", "desc": "点击 Add 打开新增抽屉"},
        {"action": "real.fill", "selector": "#fhId_EndIp", "value": "192.168.70.1", "desc": "仅填写结束源 IP"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_StartIp'), "text": "Please enter the start IP first.", "desc": "起始 IP 必填提示可见"},
    ] + close_drawer() + [
        {"action": "real.assert_text_not_contains", "selector": T_ACL, "text": "192.168.70.1", "desc": "非法规则未生成"},
        {"action": "real.screenshot", "name": "INTL-FIREWALL-038_acl_startnull", "desc": "截图留证"},
    ],
})

cases.append({
    "id": "INTL-FIREWALL-039", "title": "ACL 规则 IPv6 非法地址被前端拦截",
    "priority": "P1", "tags": tags("negative", "invalid"),
    "precondition": PRECOND + "；INTL 基线设备 ACL 页面含 IPv6 页签（ROM_DIGI 定制设备无此页签不适用）",
    "steps": login_steps(R_ACL) + [
        {"action": "real.click", "selector": "#fhId_IPv6", "desc": "切换到 IPv6 页签"},
        {"action": "real.wait", "ms": "800", "desc": "等待页签切换"},
        {"action": "real.click", "selector": "#fhId_Add", "desc": "点击 Add 打开新增抽屉"},
        {"action": "real.fill", "selector": "#fhId_StartIp", "value": "gg::1", "desc": "输入非法 IPv6 地址"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_StartIp'), "text": "Please enter a valid IPv6 address!", "desc": "非法 IPv6 提示可见"},
    ] + close_drawer() + [
        {"action": "real.screenshot", "name": "INTL-FIREWALL-039_acl_ipv6_illegal", "desc": "截图留证"},
    ],
})

# ---------- 合并写回（按 ID 覆盖，幂等） ----------
existing = json.load(io.open(FW_JSON, encoding='utf-8'))
by_id = {c['id']: c for c in existing}
for c in cases:
    by_id[c['id']] = c
# 保持既有顺序，新用例按 ID 追加在尾部
new_ids = {c['id'] for c in cases}
out = [c for c in existing if c['id'] not in new_ids] + cases
io.open(FW_JSON, 'w', encoding='utf-8').write(json.dumps(out, ensure_ascii=False, indent=2))
print('firewall.json 写入 %d 条（新增/覆盖 %d 条）' % (len(out), len(cases)))
