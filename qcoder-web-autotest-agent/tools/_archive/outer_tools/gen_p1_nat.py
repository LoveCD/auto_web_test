# -*- coding: utf-8 -*-
"""P1 批次4：nat 组规则深度用例
- portMapping：刷新/跨会话回读 + 结束端口小于起始 + 非法 RemoteHost + 描述超长
- multiNat：CRUD + 非法 LocalIP + 起始大于结束
- dmz：CRUD + 非法 HostIP + 同 WAN 第二条拦截
WAN 下拉均为动态选项，用 evaluate 点第一个可见 option。
"""
import json, io, os

CASE_DIR = os.path.join(os.path.dirname(__file__), '..', 'qcoder-web-autotest-agent', 'operators', 'intl', 'cases', 'real', 'new_ui')
NAT_JSON = os.path.join(CASE_DIR, 'nat.json')

PRECOND = "设备已上电，管理员可正常登录，INTL 基线运营商，设备已存在启用的 INTERNET WAN 连接，对应规则列表为出厂空状态（如有历史规则请先手工清空）"

DELETE_ALERT = "Are you sure you want to delete the selected rule?"

PICK_WAN = ("(() => { var items = document.querySelectorAll('.el-select-dropdown__item'); "
            "for (var i = 0; i < items.length; i++) { if (items[i].offsetParent !== null) "
            "{ items[i].click(); return items[i].innerText; } } return false; })()")


def tags(kind, capa):
    return ["suite:regression", "type:" + kind, "module:nat", "专项:" + capa]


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


def open_pick_wan():
    return [
        {"action": "real.click", "selector": "#fhId_wanSelect", "desc": "打开 WAN 下拉"},
        {"action": "real.wait", "ms": "500", "desc": "等待下拉展开"},
        {"action": "real.evaluate", "script": PICK_WAN, "desc": "选择第一个可用 WAN 选项"},
        {"action": "real.wait", "ms": "500", "desc": "等待选择生效"},
    ]


cases = []

# ============ portMapping ============
R_PM = '/application/nat/portMapping'
T_PM = '#fhId_portMappingList'


def pm_form(desc, ext_port, ext_end, client_ip, int_port, int_end, remote="8.8.8.8"):
    return open_pick_wan() + [
        {"action": "real.fill", "selector": "#fhId_PortMappingDescription", "value": desc, "desc": "填写描述 " + desc},
        {"action": "real.select_option", "selector": "#fhId_Protocol", "option_text": "TCP/UDP", "desc": "选择协议 TCP/UDP"},
        {"action": "real.fill", "selector": "#fhId_RemoteHost", "value": remote, "desc": "填写公网源 IP"},
        {"action": "real.fill", "selector": "#fhId_ExternalPort", "value": ext_port, "desc": "填写外部起始端口"},
        {"action": "real.fill", "selector": "#fhId_ExternalPortEndRange", "value": ext_end, "desc": "填写外部结束端口"},
        {"action": "real.fill", "selector": "#fhId_InternalClient", "value": client_ip, "desc": "填写内网客户端 IP"},
        {"action": "real.fill", "selector": "#fhId_InternalPort", "value": int_port, "desc": "填写内部起始端口"},
        {"action": "real.fill", "selector": "#fhId_InternalPortEndRange", "value": int_end, "desc": "填写内部结束端口"},
        {"action": "real.select_option", "selector": "#fhId_Enabled", "option_text": "Enable", "desc": "选择 Enable"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 提交"},
        {"action": "real.wait", "ms": "2000", "desc": "等待提交生效"},
    ]


cases.append({
    "id": "INTL-NAT-004", "title": "端口映射刷新与跨会话回读一致",
    "priority": "P1", "tags": tags("positive", "persist"),
    "precondition": PRECOND,
    "steps": login_steps(R_PM) + [
        {"action": "real.click", "selector": "#fhId_Add", "desc": "点击 Add 打开新增抽屉"},
    ] + pm_form("test_pm_persist", "8081", "8081", "192.168.1.100", "80", "80") + [
        {"action": "real.assert_text_contains", "selector": T_PM, "text": "test_pm_persist", "desc": "回读验证规则已生成"},
        {"action": "real.navigate_spa", "route": R_PM, "desc": "刷新页面"},
        {"action": "real.wait", "ms": "1500", "desc": "等待页面加载"},
        {"action": "real.assert_text_contains", "selector": T_PM, "text": "test_pm_persist", "desc": "刷新后回读一致"},
        {"action": "real.logout", "desc": "登出"},
        {"action": "real.navigate", "path": "/login.html", "desc": "访问登录页"},
        {"action": "real.login", "desc": "重新登录"},
        {"action": "real.navigate_spa", "route": R_PM, "desc": "直达端口映射页面"},
        {"action": "real.wait", "ms": "1500", "desc": "等待页面加载"},
        {"action": "real.assert_text_contains", "selector": T_PM, "text": "test_pm_persist", "desc": "跨会话回读一致"},
    ] + delete_first(T_PM) + [
        {"action": "real.assert_text_not_contains", "selector": T_PM, "text": "test_pm_persist", "desc": "清理后无残留"},
        {"action": "real.screenshot", "name": "INTL-NAT-004_pm_persist", "desc": "截图留证"},
    ],
})

cases.append({
    "id": "INTL-NAT-005", "title": "端口映射外部结束端口小于起始端口被拦截",
    "priority": "P1", "tags": tags("negative", "limit"),
    "precondition": PRECOND,
    "steps": login_steps(R_PM) + [
        {"action": "real.click", "selector": "#fhId_Add", "desc": "点击 Add 打开新增抽屉"},
    ] + open_pick_wan() + [
        {"action": "real.fill", "selector": "#fhId_PortMappingDescription", "value": "test_pm_range", "desc": "填写描述"},
        {"action": "real.fill", "selector": "#fhId_RemoteHost", "value": "8.8.8.8", "desc": "填写公网源 IP"},
        {"action": "real.fill", "selector": "#fhId_ExternalPort", "value": "8000", "desc": "填写外部起始端口 8000"},
        {"action": "real.fill", "selector": "#fhId_ExternalPortEndRange", "value": "7000", "desc": "填写小于起始的外部结束端口 7000"},
        {"action": "real.fill", "selector": "#fhId_InternalClient", "value": "192.168.1.100", "desc": "填写内网客户端 IP"},
        {"action": "real.fill", "selector": "#fhId_InternalPort", "value": "80", "desc": "填写内部起始端口"},
        {"action": "real.fill", "selector": "#fhId_InternalPortEndRange", "value": "80", "desc": "填写内部结束端口"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_ExternalPortEndRange'), "text": "End port should be greater than or equal to the start port.", "desc": "端口范围错误提示可见"},
    ] + close_drawer() + [
        {"action": "real.assert_text_not_contains", "selector": T_PM, "text": "test_pm_range", "desc": "非法规则未生成"},
        {"action": "real.screenshot", "name": "INTL-NAT-005_pm_endport", "desc": "截图留证"},
    ],
})

cases.append({
    "id": "INTL-NAT-006", "title": "端口映射非法公网源 IP 被前端拦截",
    "priority": "P1", "tags": tags("negative", "invalid"),
    "precondition": PRECOND,
    "steps": login_steps(R_PM) + [
        {"action": "real.click", "selector": "#fhId_Add", "desc": "点击 Add 打开新增抽屉"},
    ] + open_pick_wan() + [
        {"action": "real.fill", "selector": "#fhId_PortMappingDescription", "value": "test_pm_ip", "desc": "填写描述"},
        {"action": "real.fill", "selector": "#fhId_RemoteHost", "value": "999.1.1.1", "desc": "填写非法公网源 IP"},
        {"action": "real.fill", "selector": "#fhId_ExternalPort", "value": "8080", "desc": "填写外部起始端口"},
        {"action": "real.fill", "selector": "#fhId_ExternalPortEndRange", "value": "8080", "desc": "填写外部结束端口"},
        {"action": "real.fill", "selector": "#fhId_InternalClient", "value": "192.168.1.100", "desc": "填写内网客户端 IP"},
        {"action": "real.fill", "selector": "#fhId_InternalPort", "value": "80", "desc": "填写内部起始端口"},
        {"action": "real.fill", "selector": "#fhId_InternalPortEndRange", "value": "80", "desc": "填写内部结束端口"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_RemoteHost'), "text": "Please enter a valid IPv4 address!", "desc": "非法 IP 提示可见"},
    ] + close_drawer() + [
        {"action": "real.assert_text_not_contains", "selector": T_PM, "text": "test_pm_ip", "desc": "非法规则未生成"},
        {"action": "real.screenshot", "name": "INTL-NAT-006_pm_ip_illegal", "desc": "截图留证"},
    ],
})

cases.append({
    "id": "INTL-NAT-007", "title": "端口映射描述 33 字符超长被前端拦截",
    "priority": "P1", "tags": tags("negative", "limit"),
    "precondition": PRECOND,
    "steps": login_steps(R_PM) + [
        {"action": "real.click", "selector": "#fhId_Add", "desc": "点击 Add 打开新增抽屉"},
    ] + open_pick_wan() + [
        {"action": "real.fill", "selector": "#fhId_PortMappingDescription", "value": "123456789012345678901234567890123", "desc": "填写 33 字符超长描述"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_PortMappingDescription'), "text": "Please enter up to 32 characters.", "desc": "描述超长提示可见"},
    ] + close_drawer() + [
        {"action": "real.screenshot", "name": "INTL-NAT-007_pm_desc", "desc": "截图留证"},
    ],
})

# ============ multiNat ============
R_MN = '/application/nat/nat'
T_MN = '#fhId_NatList'


def mn_form(desc, ls, le, ps, pe):
    return open_pick_wan() + [
        {"action": "real.select_option", "selector": "#fhId_RuleType", "option_text": "One-to-One", "desc": "选择规则类型 One-to-One"},
        {"action": "real.fill", "selector": "#fhId_Description", "value": desc, "desc": "填写描述 " + desc},
        {"action": "real.fill", "selector": "#fhId_LocalIPStart", "value": ls, "desc": "填写本地起始 IP"},
        {"action": "real.fill", "selector": "#fhId_LocalIPEnd", "value": le, "desc": "填写本地结束 IP"},
        {"action": "real.fill", "selector": "#fhId_PublicIPStart", "value": ps, "desc": "填写公网起始 IP"},
        {"action": "real.fill", "selector": "#fhId_PublicIPEnd", "value": pe, "desc": "填写公网结束 IP"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 提交"},
        {"action": "real.wait", "ms": "2000", "desc": "等待提交生效"},
    ]


cases.append({
    "id": "INTL-NAT-008", "title": "NAT 规则新增修改删除完整链路回读",
    "priority": "P1", "tags": tags("positive", "crud"),
    "precondition": PRECOND,
    "steps": login_steps(R_MN) + [
        {"action": "real.click", "selector": "#fhId_Add", "desc": "点击 Add 打开新增抽屉"},
    ] + mn_form("test_mn_1", "192.168.1.10", "192.168.1.20", "100.1.1.10", "100.1.1.20") + [
        {"action": "real.assert_text_contains", "selector": T_MN, "text": "test_mn_1", "desc": "回读验证规则已生成"},
        {"action": "real.evaluate", "script": pick_edit(T_MN), "desc": "点击第一行编辑图标"},
        {"action": "real.wait", "ms": "800", "desc": "等待抽屉展开"},
        {"action": "real.fill", "selector": "#fhId_Description", "value": "test_mn_2", "desc": "修改描述"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 提交修改"},
        {"action": "real.wait", "ms": "2000", "desc": "等待修改生效"},
        {"action": "real.assert_text_contains", "selector": T_MN, "text": "test_mn_2", "desc": "回读验证修改已生效"},
        {"action": "real.assert_text_not_contains", "selector": T_MN, "text": "test_mn_1", "desc": "回读验证旧值已消失"},
    ] + delete_first(T_MN) + [
        {"action": "real.assert_text_not_contains", "selector": T_MN, "text": "test_mn_2", "desc": "删除后无残留"},
        {"action": "real.screenshot", "name": "INTL-NAT-008_mn_crud", "desc": "截图留证"},
    ],
})

cases.append({
    "id": "INTL-NAT-009", "title": "NAT 规则非法本地 IP 被前端拦截",
    "priority": "P1", "tags": tags("negative", "invalid"),
    "precondition": PRECOND,
    "steps": login_steps(R_MN) + [
        {"action": "real.click", "selector": "#fhId_Add", "desc": "点击 Add 打开新增抽屉"},
    ] + open_pick_wan() + [
        {"action": "real.fill", "selector": "#fhId_LocalIPStart", "value": "999.1.1.1", "desc": "填写非法本地起始 IP"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_LocalIPStart'), "text": "Please enter a valid IPv4 address!", "desc": "非法 IP 提示可见"},
    ] + close_drawer() + [
        {"action": "real.assert_text_not_contains", "selector": T_MN, "text": "999.1.1.1", "desc": "非法规则未生成"},
        {"action": "real.screenshot", "name": "INTL-NAT-009_mn_ip_illegal", "desc": "截图留证"},
    ],
})

cases.append({
    "id": "INTL-NAT-010", "title": "NAT 规则本地起始 IP 大于结束 IP 被拦截",
    "priority": "P1", "tags": tags("negative", "limit"),
    "precondition": PRECOND + "；NAT 范围提示文案如与 IP 语义不符（复用端口文案）属已知前端文案缺陷，真机验证时据实记录",
    "steps": login_steps(R_MN) + [
        {"action": "real.click", "selector": "#fhId_Add", "desc": "点击 Add 打开新增抽屉"},
    ] + open_pick_wan() + [
        {"action": "real.fill", "selector": "#fhId_LocalIPStart", "value": "192.168.1.20", "desc": "填写本地起始 IP"},
        {"action": "real.fill", "selector": "#fhId_LocalIPEnd", "value": "192.168.1.10", "desc": "填写小于起始的本地结束 IP"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_LocalIPEnd'), "text": "End", "desc": "范围错误提示可见"},
    ] + close_drawer() + [
        {"action": "real.screenshot", "name": "INTL-NAT-010_mn_range", "desc": "截图留证"},
    ],
})

# ============ dmz ============
R_DMZ = '/application/nat/dmz'
T_DMZ = '#fhId_DMZLists'


def dmz_form(ip):
    return open_pick_wan() + [
        {"action": "real.select_option", "selector": "#fhId_DMZEnable", "option_text": "Enable", "desc": "选择 Enable"},
        {"action": "real.fill", "selector": "#fhId_DMZHostIP", "value": ip, "desc": "填写 DMZ 主机 IP " + ip},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 提交"},
        {"action": "real.wait", "ms": "2000", "desc": "等待提交生效"},
    ]


cases.append({
    "id": "INTL-NAT-011", "title": "DMZ 规则新增修改删除完整链路回读",
    "priority": "P1", "tags": tags("positive", "crud"),
    "precondition": PRECOND + "；DMZ 主机 IP 不能与 LAN IP 相同",
    "steps": login_steps(R_DMZ) + [
        {"action": "real.click", "selector": "#fhId_Add", "desc": "点击 Add 打开新增抽屉"},
    ] + dmz_form("192.168.1.200") + [
        {"action": "real.assert_text_contains", "selector": T_DMZ, "text": "192.168.1.200", "desc": "回读验证 DMZ 已生成"},
        {"action": "real.evaluate", "script": pick_edit(T_DMZ), "desc": "点击第一行编辑图标"},
        {"action": "real.wait", "ms": "800", "desc": "等待抽屉展开"},
        {"action": "real.fill", "selector": "#fhId_DMZHostIP", "value": "192.168.1.201", "desc": "修改 DMZ 主机 IP"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 提交修改"},
        {"action": "real.wait", "ms": "2000", "desc": "等待修改生效"},
        {"action": "real.assert_text_contains", "selector": T_DMZ, "text": "192.168.1.201", "desc": "回读验证修改已生效"},
    ] + delete_first(T_DMZ) + [
        {"action": "real.assert_text_not_contains", "selector": T_DMZ, "text": "192.168.1.201", "desc": "删除后无残留"},
        {"action": "real.screenshot", "name": "INTL-NAT-011_dmz_crud", "desc": "截图留证"},
    ],
})

cases.append({
    "id": "INTL-NAT-012", "title": "DMZ 非法主机 IP 被前端拦截",
    "priority": "P1", "tags": tags("negative", "invalid"),
    "precondition": PRECOND,
    "steps": login_steps(R_DMZ) + [
        {"action": "real.click", "selector": "#fhId_Add", "desc": "点击 Add 打开新增抽屉"},
    ] + open_pick_wan() + [
        {"action": "real.fill", "selector": "#fhId_DMZHostIP", "value": "999.1.1.1", "desc": "填写非法 DMZ 主机 IP"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_DMZHostIP'), "text": "Please enter a valid IPv4 address.", "desc": "非法 IP 提示可见"},
    ] + close_drawer() + [
        {"action": "real.assert_text_not_contains", "selector": T_DMZ, "text": "999.1.1.1", "desc": "非法规则未生成"},
        {"action": "real.screenshot", "name": "INTL-NAT-012_dmz_ip_illegal", "desc": "截图留证"},
    ],
})

cases.append({
    "id": "INTL-NAT-013", "title": "DMZ 同一 WAN 重复规则被前端拦截",
    "priority": "P1", "tags": tags("negative", "limit"),
    "precondition": PRECOND + "；基线设备所选 WAN 上无既有 DMZ 配置（如有请先手工删除）",
    "steps": login_steps(R_DMZ) + [
        {"action": "real.click", "selector": "#fhId_Add", "desc": "点击 Add 打开新增抽屉"},
    ] + dmz_form("192.168.1.210") + [
        {"action": "real.assert_text_contains", "selector": T_DMZ, "text": "192.168.1.210", "desc": "回读验证首条 DMZ 已生成"},
        {"action": "real.click", "selector": "#fhId_Add", "desc": "再次点击 Add"},
    ] + open_pick_wan() + [
        {"action": "real.fill", "selector": "#fhId_DMZHostIP", "value": "192.168.1.211", "desc": "填写第二条 DMZ 主机 IP"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发唯一性校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_wanSelect'), "text": "Each WAN have only one DMZ configuration.", "desc": "唯一性提示可见"},
    ] + close_drawer() + delete_first(T_DMZ) + [
        {"action": "real.assert_text_not_contains", "selector": T_DMZ, "text": "192.168.1.210", "desc": "清理后无残留"},
        {"action": "real.screenshot", "name": "INTL-NAT-013_dmz_onlyone", "desc": "截图留证"},
    ],
})

# ---------- 合并写回 ----------
existing = json.load(io.open(NAT_JSON, encoding='utf-8'))
by_id = {c['id']: c for c in existing}
for c in cases:
    by_id[c['id']] = c
new_ids = {c['id'] for c in cases}
out = [c for c in existing if c['id'] not in new_ids] + cases
io.open(NAT_JSON, 'w', encoding='utf-8').write(json.dumps(out, ensure_ascii=False, indent=2))
print('nat.json 写入 %d 条（新增/覆盖 %d 条）' % (len(out), len(cases)))
