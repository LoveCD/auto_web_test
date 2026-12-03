# -*- coding: utf-8 -*-
"""P1 批次2：lan 组规则深度用例
- lanSettings：非法 LAN IP/掩码/末位255/DNS/池范围/租约时间边界拦截（不提交合法修改避免断网）
- staticIPSettings：静态绑定 CRUD + 非法 IP/MAC + IP/MAC 查重 + 刷新/跨会话回读
- defaultRoute：默认路由 WAN 切换回读恢复 + Enable checkbox 切换回读恢复
"""
import json, io, os

CASE_DIR = os.path.join(os.path.dirname(__file__), '..', 'qcoder-web-autotest-agent', 'operators', 'intl', 'cases', 'real', 'new_ui')
LAN_JSON = os.path.join(CASE_DIR, 'lan.json')

PRECOND = "设备已上电，管理员可正常登录，INTL 基线运营商，静态绑定列表为出厂空状态（如有历史记录请先手工清空）"

DELETE_ALERT = "Are you sure you want to delete the selected WAN?"

SAVE_WAN = ("(() => { var input = document.querySelector('#fhId_selectWan input'); "
            "if (!input) return false; window.__savedWan = input.value; return true; })()")
PICK_OTHER_WAN = ("(() => { var sel = document.querySelector('#fhId_selectWan'); if (!sel) return false; "
                  "var input = sel.querySelector('input'); sel.click(); "
                  "var items = document.querySelectorAll('.el-select-dropdown__item'); var pick = null; "
                  "for (var i = 0; i < items.length; i++) { var t = items[i].innerText.trim(); "
                  "if (t !== window.__savedWan) { pick = items[i]; break; } } "
                  "if (!pick) return false; pick.click(); window.__newWan = pick.innerText.trim(); return true; })()")
CHECK_NEW_WAN = ("(() => { var input = document.querySelector('#fhId_selectWan input'); "
                 "return input && input.value === window.__newWan; })()")
RESTORE_WAN = ("(() => { var sel = document.querySelector('#fhId_selectWan'); if (!sel) return false; "
               "sel.click(); var items = document.querySelectorAll('.el-select-dropdown__item'); "
               "for (var i = 0; i < items.length; i++) { if (items[i].innerText.trim() === window.__savedWan) "
               "{ items[i].click(); return true; } } return false; })()")
CHECK_RESTORED = ("(() => { var input = document.querySelector('#fhId_selectWan input'); "
                  "return input && input.value === window.__savedWan; })()")


def tags(kind, capa):
    return ["suite:regression", "type:" + kind, "module:lan", "专项:" + capa]


def login_steps(route):
    return [
        {"action": "real.navigate", "path": "/login.html", "desc": "访问登录页"},
        {"action": "real.login", "desc": "管理员登录"},
        {"action": "real.navigate_spa", "route": route, "desc": "直达目标页面"},
        {"action": "real.wait", "ms": "1500", "desc": "等待页面加载"},
    ]


def err(form_item_sel):
    return 'div.el-form-item:has(' + form_item_sel + ') .el-form-item__error'


def pick_edit(table):
    return "(() => { var img = document.querySelector('" + table + " .edit_icon'); if(!img) return false; img.parentElement.click(); return true; })()"


def row_check(table):
    return table + ' tbody tr:nth-child(1) .el-checkbox'


def delete_first(table):
    return [
        {"action": "real.check", "selector": row_check(table), "desc": "勾选第一行"},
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


cases = []

# ============ lanSettings ============
R_LAN = '/network/lanSettings/lanSettings'

cases.append({
    "id": "INTL-LAN-020", "title": "LAN IP 非法地址被前端拦截",
    "priority": "P1", "tags": tags("negative", "invalid"),
    "precondition": "设备已上电，管理员可正常登录，INTL 基线运营商",
    "steps": login_steps(R_LAN) + [
        {"action": "real.fill", "selector": "#fhId_IPInterfaceIPAddress", "value": "999.1.1.1", "desc": "输入非法 LAN IP"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_IPInterfaceIPAddress'), "text": "Please enter a valid IPv4 address.", "desc": "非法 LAN IP 提示可见"},
        {"action": "real.screenshot", "name": "INTL-LAN-020_lan_ip_illegal", "desc": "截图留证"},
    ],
})

cases.append({
    "id": "INTL-LAN-021", "title": "LAN 子网掩码非法值被前端拦截",
    "priority": "P1", "tags": tags("negative", "invalid"),
    "precondition": "设备已上电，管理员可正常登录，INTL 基线运营商",
    "steps": login_steps(R_LAN) + [
        {"action": "real.fill", "selector": "#fhId_IPInterfaceSubnetMask", "value": "255.0.255.0", "desc": "输入非法子网掩码"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_IPInterfaceSubnetMask'), "text": "Please enter a valid subnet mask.", "desc": "非法掩码提示可见"},
        {"action": "real.screenshot", "name": "INTL-LAN-021_lan_mask_illegal", "desc": "截图留证"},
    ],
})

cases.append({
    "id": "INTL-LAN-022", "title": "LAN IP 末位 255 被前端拦截",
    "priority": "P1", "tags": tags("negative", "limit"),
    "precondition": "设备已上电，管理员可正常登录，INTL 基线运营商",
    "steps": login_steps(R_LAN) + [
        {"action": "real.fill", "selector": "#fhId_IPInterfaceIPAddress", "value": "192.168.1.255", "desc": "输入末位为 255 的 LAN IP"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_IPInterfaceIPAddress'), "text": "The last bit of IPv4 address cannot be 0 or 255.", "desc": "末位 0/255 限制提示可见"},
        {"action": "real.screenshot", "name": "INTL-LAN-022_lan_ip_last", "desc": "截图留证"},
    ],
})

cases.append({
    "id": "INTL-LAN-023", "title": "LAN 主 DNS 非法地址被前端拦截",
    "priority": "P1", "tags": tags("negative", "invalid"),
    "precondition": "设备已上电，管理员可正常登录，INTL 基线运营商",
    "steps": login_steps(R_LAN) + [
        {"action": "real.fill", "selector": "#fhId_IPV4Pri_DNS", "value": "999.1.1.1", "desc": "输入非法主 DNS"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_IPV4Pri_DNS'), "text": "Please enter a valid IPv4 address.", "desc": "非法 DNS 提示可见"},
        {"action": "real.screenshot", "name": "INTL-LAN-023_lan_dns_illegal", "desc": "截图留证"},
    ],
})

cases.append({
    "id": "INTL-LAN-024", "title": "DHCP 池起始地址大于结束地址被前端拦截",
    "priority": "P1", "tags": tags("negative", "limit"),
    "precondition": "设备已上电，管理员可正常登录，INTL 基线运营商，DHCP 服务为开启状态",
    "steps": login_steps(R_LAN) + [
        {"action": "real.fill", "selector": "#fhId_IPV4MinAddress", "value": "200", "desc": "填写池起始地址 200"},
        {"action": "real.fill", "selector": "#fhId_IPV4MaxAddress", "value": "100", "desc": "填写小于起始的池结束地址 100"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_IPV4MaxAddress'), "text": "DHCP end IP cannot be smaller than DHCP start IP!", "desc": "池范围错误提示可见"},
        {"action": "real.screenshot", "name": "INTL-LAN-024_dhcp_range", "desc": "截图留证"},
    ],
})

cases.append({
    "id": "INTL-LAN-025", "title": "DHCP 租约时间小时数 100 越界被前端拦截",
    "priority": "P1", "tags": tags("negative", "limit"),
    "precondition": "设备已上电，管理员可正常登录，INTL 基线运营商",
    "steps": login_steps(R_LAN) + [
        {"action": "real.fill", "selector": "#fhId_DHCPHours", "value": "100", "desc": "填写越界小时数 100"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_DHCPHours'), "text": "Please enter an integer between 0 and 99.", "desc": "小时越界提示可见"},
        {"action": "real.screenshot", "name": "INTL-LAN-025_dhcp_hour", "desc": "截图留证"},
    ],
})

cases.append({
    "id": "INTL-LAN-026", "title": "DHCP 租约时间分钟数 60 越界被前端拦截",
    "priority": "P1", "tags": tags("negative", "limit"),
    "precondition": "设备已上电，管理员可正常登录，INTL 基线运营商",
    "steps": login_steps(R_LAN) + [
        {"action": "real.fill", "selector": "#fhId_DHCPMinutes", "value": "60", "desc": "填写越界分钟数 60"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_DHCPMinutes'), "text": "Please enter an integer between 0 and 59.", "desc": "分钟越界提示可见"},
        {"action": "real.screenshot", "name": "INTL-LAN-026_dhcp_minute", "desc": "截图留证"},
    ],
})

# ============ staticIPSettings ============
R_SIP = '/network/lanSettings/staticIPSettings'
T_SIP = '#fhId_StaticDhcpLists'


def add_binding(ip, mac):
    return [
        {"action": "real.click", "selector": "#fhId_Add", "desc": "点击 Add 打开新增抽屉"},
        {"action": "real.fill", "selector": "#fhId_IPAddress", "value": ip, "desc": "填写绑定 IP " + ip},
        {"action": "real.fill", "selector": "#fhId_MACAddress", "value": mac, "desc": "填写绑定 MAC " + mac},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 提交"},
        {"action": "real.wait", "ms": "2000", "desc": "等待提交生效"},
    ]


cases.append({
    "id": "INTL-LAN-027", "title": "静态 IP 绑定新增修改删除完整链路回读",
    "priority": "P1", "tags": tags("positive", "crud"),
    "precondition": PRECOND + "；绑定 IP 需落在设备 DHCP 池内（基线池通常为 192.168.1.100-200，若设备池不同请换池内 IP）",
    "steps": login_steps(R_SIP) + add_binding("192.168.1.150", "AA:BB:CC:DD:EE:21") + [
        {"action": "real.assert_text_contains", "selector": T_SIP, "text": "192.168.1.150", "desc": "回读验证绑定已生成"},
        {"action": "real.evaluate", "script": pick_edit(T_SIP), "desc": "点击第一行编辑图标"},
        {"action": "real.wait", "ms": "800", "desc": "等待抽屉展开"},
        {"action": "real.fill", "selector": "#fhId_IPAddress", "value": "192.168.1.151", "desc": "修改绑定 IP"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 提交修改"},
        {"action": "real.wait", "ms": "2000", "desc": "等待修改生效"},
        {"action": "real.assert_text_contains", "selector": T_SIP, "text": "192.168.1.151", "desc": "回读验证修改已生效"},
    ] + delete_first(T_SIP) + [
        {"action": "real.assert_text_not_contains", "selector": T_SIP, "text": "192.168.1.151", "desc": "删除后无残留"},
        {"action": "real.screenshot", "name": "INTL-LAN-027_sip_crud", "desc": "截图留证"},
    ],
})

cases.append({
    "id": "INTL-LAN-028", "title": "静态 IP 绑定非法 IP 地址被前端拦截",
    "priority": "P1", "tags": tags("negative", "invalid"),
    "precondition": PRECOND,
    "steps": login_steps(R_SIP) + [
        {"action": "real.click", "selector": "#fhId_Add", "desc": "点击 Add 打开新增抽屉"},
        {"action": "real.fill", "selector": "#fhId_IPAddress", "value": "999.1.1.1", "desc": "输入非法 IP"},
        {"action": "real.fill", "selector": "#fhId_MACAddress", "value": "AA:BB:CC:DD:EE:29", "desc": "填写合法 MAC"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_IPAddress'), "text": "Please enter a valid IPv4 address.", "desc": "非法 IP 提示可见"},
    ] + close_drawer() + [
        {"action": "real.assert_text_not_contains", "selector": T_SIP, "text": "999.1.1.1", "desc": "非法绑定未生成"},
        {"action": "real.screenshot", "name": "INTL-LAN-028_sip_ip_illegal", "desc": "截图留证"},
    ],
})

cases.append({
    "id": "INTL-LAN-029", "title": "静态 IP 绑定非法 MAC 地址被前端拦截",
    "priority": "P1", "tags": tags("negative", "invalid"),
    "precondition": PRECOND,
    "steps": login_steps(R_SIP) + [
        {"action": "real.click", "selector": "#fhId_Add", "desc": "点击 Add 打开新增抽屉"},
        {"action": "real.fill", "selector": "#fhId_IPAddress", "value": "192.168.1.155", "desc": "填写合法 IP"},
        {"action": "real.fill", "selector": "#fhId_MACAddress", "value": "GG:BB:CC:DD:EE:FF", "desc": "输入非法 MAC"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_MACAddress'), "text": "Please enter a valid MAC address.", "desc": "非法 MAC 提示可见"},
    ] + close_drawer() + [
        {"action": "real.assert_text_not_contains", "selector": T_SIP, "text": "GG:BB:CC:DD:EE:FF", "desc": "非法绑定未生成"},
        {"action": "real.screenshot", "name": "INTL-LAN-029_sip_mac_illegal", "desc": "截图留证"},
    ],
})

cases.append({
    "id": "INTL-LAN-030", "title": "静态 IP 绑定重复 IP 地址被前端拦截",
    "priority": "P1", "tags": tags("negative", "invalid"),
    "precondition": PRECOND + "；绑定 IP 需落在设备 DHCP 池内",
    "steps": login_steps(R_SIP) + add_binding("192.168.1.152", "AA:BB:CC:DD:EE:22") + [
        {"action": "real.assert_text_contains", "selector": T_SIP, "text": "192.168.1.152", "desc": "回读验证首条绑定已生成"},
        {"action": "real.click", "selector": "#fhId_Add", "desc": "再次点击 Add"},
        {"action": "real.fill", "selector": "#fhId_IPAddress", "value": "192.168.1.152", "desc": "填写重复 IP"},
        {"action": "real.fill", "selector": "#fhId_MACAddress", "value": "AA:BB:CC:DD:EE:24", "desc": "填写不同 MAC"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发查重校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_IPAddress'), "text": "IP address is already in use.", "desc": "重复 IP 提示可见"},
    ] + close_drawer() + delete_first(T_SIP) + [
        {"action": "real.assert_text_not_contains", "selector": T_SIP, "text": "192.168.1.152", "desc": "清理后无残留"},
        {"action": "real.screenshot", "name": "INTL-LAN-030_sip_ip_dup", "desc": "截图留证"},
    ],
})

cases.append({
    "id": "INTL-LAN-031", "title": "静态 IP 绑定重复 MAC 地址被前端拦截",
    "priority": "P1", "tags": tags("negative", "invalid"),
    "precondition": PRECOND + "；绑定 IP 需落在设备 DHCP 池内",
    "steps": login_steps(R_SIP) + add_binding("192.168.1.153", "AA:BB:CC:DD:EE:23") + [
        {"action": "real.assert_text_contains", "selector": T_SIP, "text": "192.168.1.153", "desc": "回读验证首条绑定已生成"},
        {"action": "real.click", "selector": "#fhId_Add", "desc": "再次点击 Add"},
        {"action": "real.fill", "selector": "#fhId_IPAddress", "value": "192.168.1.154", "desc": "填写不同 IP"},
        {"action": "real.fill", "selector": "#fhId_MACAddress", "value": "AA:BB:CC:DD:EE:23", "desc": "填写重复 MAC"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发查重校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_MACAddress'), "text": "MAC address is already in use.", "desc": "重复 MAC 提示可见"},
    ] + close_drawer() + delete_first(T_SIP) + [
        {"action": "real.assert_text_not_contains", "selector": T_SIP, "text": "AA:BB:CC:DD:EE:23", "desc": "清理后无残留"},
        {"action": "real.screenshot", "name": "INTL-LAN-031_sip_mac_dup", "desc": "截图留证"},
    ],
})

cases.append({
    "id": "INTL-LAN-032", "title": "静态 IP 绑定刷新与跨会话回读一致",
    "priority": "P1", "tags": tags("positive", "persist"),
    "precondition": PRECOND + "；绑定 IP 需落在设备 DHCP 池内",
    "steps": login_steps(R_SIP) + add_binding("192.168.1.156", "AA:BB:CC:DD:EE:26") + [
        {"action": "real.assert_text_contains", "selector": T_SIP, "text": "192.168.1.156", "desc": "回读验证绑定已生成"},
        {"action": "real.navigate_spa", "route": R_SIP, "desc": "刷新页面"},
        {"action": "real.wait", "ms": "1500", "desc": "等待页面加载"},
        {"action": "real.assert_text_contains", "selector": T_SIP, "text": "192.168.1.156", "desc": "刷新后回读一致"},
        {"action": "real.logout", "desc": "登出"},
        {"action": "real.navigate", "path": "/login.html", "desc": "访问登录页"},
        {"action": "real.login", "desc": "重新登录"},
        {"action": "real.navigate_spa", "route": R_SIP, "desc": "直达静态绑定页面"},
        {"action": "real.wait", "ms": "1500", "desc": "等待页面加载"},
        {"action": "real.assert_text_contains", "selector": T_SIP, "text": "192.168.1.156", "desc": "跨会话回读一致"},
    ] + delete_first(T_SIP) + [
        {"action": "real.assert_text_not_contains", "selector": T_SIP, "text": "192.168.1.156", "desc": "清理后无残留"},
        {"action": "real.screenshot", "name": "INTL-LAN-032_sip_persist", "desc": "截图留证"},
    ],
})

# ============ defaultRoute ============
R_DR = '/network/lanSettings/defaultRoute'

cases.append({
    "id": "INTL-LAN-033", "title": "默认路由 WAN 切换回读并恢复基线",
    "priority": "P1", "tags": tags("positive", "persist"),
    "precondition": "设备已上电，管理员可正常登录，INTL 基线运营商；设备需存在至少 2 个 WAN 连接可选，否则本用例跳过",
    "steps": login_steps(R_DR) + [
        {"action": "real.evaluate", "script": SAVE_WAN, "desc": "记录当前默认路由 WAN"},
        {"action": "real.evaluate", "script": PICK_OTHER_WAN, "desc": "选择另一个 WAN 作为默认路由"},
        {"action": "real.click", "selector": "#fhId_onEnableApply", "desc": "点击 Apply 应用"},
        {"action": "real.wait", "ms": "2000", "desc": "等待生效"},
        {"action": "real.navigate_spa", "route": R_DR, "desc": "刷新页面"},
        {"action": "real.wait", "ms": "1500", "desc": "等待页面加载"},
        {"action": "real.evaluate", "script": CHECK_NEW_WAN, "desc": "回读断言切换后的 WAN 已生效"},
        {"action": "real.evaluate", "script": RESTORE_WAN, "desc": "选择原 WAN 恢复基线"},
        {"action": "real.click", "selector": "#fhId_onEnableApply", "desc": "点击 Apply 应用"},
        {"action": "real.wait", "ms": "2000", "desc": "等待生效"},
        {"action": "real.evaluate", "script": CHECK_RESTORED, "desc": "回读断言基线已恢复"},
        {"action": "real.screenshot", "name": "INTL-LAN-033_defaultroute_wan", "desc": "截图留证"},
    ],
})

cases.append({
    "id": "INTL-LAN-034", "title": "默认路由使能开关切换回读并恢复基线",
    "priority": "P1", "tags": tags("positive", "persist"),
    "precondition": "设备已上电，管理员可正常登录，INTL 基线运营商；出厂基线为默认路由使能勾选（若否请先手工置为勾选）",
    "steps": login_steps(R_DR) + [
        {"action": "real.uncheck", "selector": "#fhId_DefaultConnectionService", "desc": "取消勾选默认路由使能"},
        {"action": "real.click", "selector": "#fhId_onEnableApply", "desc": "点击 Apply 应用"},
        {"action": "real.wait", "ms": "2000", "desc": "等待生效"},
        {"action": "real.assert_unchecked", "selector": "#fhId_DefaultConnectionService", "desc": "回读断言已去使能"},
        {"action": "real.check", "selector": "#fhId_DefaultConnectionService", "desc": "重新勾选恢复基线"},
        {"action": "real.click", "selector": "#fhId_onEnableApply", "desc": "点击 Apply 应用"},
        {"action": "real.wait", "ms": "2000", "desc": "等待生效"},
        {"action": "real.assert_checked", "selector": "#fhId_DefaultConnectionService", "desc": "回读断言已恢复使能"},
        {"action": "real.screenshot", "name": "INTL-LAN-034_defaultroute_enable", "desc": "截图留证"},
    ],
})

# ---------- 合并写回 ----------
existing = json.load(io.open(LAN_JSON, encoding='utf-8'))
by_id = {c['id']: c for c in existing}
for c in cases:
    by_id[c['id']] = c
new_ids = {c['id'] for c in cases}
out = [c for c in existing if c['id'] not in new_ids] + cases
io.open(LAN_JSON, 'w', encoding='utf-8').write(json.dumps(out, ensure_ascii=False, indent=2))
print('lan.json 写入 %d 条（新增/覆盖 %d 条）' % (len(out), len(cases)))
