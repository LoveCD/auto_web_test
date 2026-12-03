# -*- coding: utf-8 -*-
"""P1 批次3：staticRoute 列表型页面规则深度用例（CRUD / 非法拦截 / 回读四维）
依据 staticRoute.js 源码：
- selectWan: required (wan_required)
- DestIPAddress: required + isIPv4Address (ipv4_illegal) + 查重 (ip_used)
- DestSubnetMask: required + isSubnetMask 且非 0.0.0.0 (mask_illegal)
- GatewayIPAddress: 可空，非空需合法 IPv4
- 新增/编辑/删除无成功弹窗靠表格回读；删除有 fh_confirm (internet_res.delete_alert)
- 表格 #fhId_StaticRouterLists；WAN 下拉选项随设备动态，用 evaluate 选第一个可见选项
"""
import json, io, os

CASE_DIR = os.path.join(os.path.dirname(__file__), '..', 'qcoder-web-autotest-agent', 'operators', 'intl', 'cases', 'real', 'new_ui')
LAN_JSON = os.path.join(CASE_DIR, 'lan.json')

ROUTE = '/network/lanSettings/staticRoute'
TABLE = '#fhId_StaticRouterLists'
ROW_CHECK = TABLE + ' tbody tr:nth-child(1) .el-checkbox'
HEAD_CHECK = TABLE + ' .el-table__header-wrapper .el-checkbox'
CLICK_EDIT = "(() => { var img = document.querySelector('#fhId_StaticRouterLists .edit_icon'); if(!img) return false; img.parentElement.click(); return true; })()"
PICK_WAN = "(() => { var items = document.querySelectorAll('.el-select-dropdown__item'); for (var i = 0; i < items.length; i++) { if (items[i].offsetParent !== null) { items[i].click(); return items[i].innerText; } } return false; })()"
ERR_WAN = 'div.el-form-item:has(#fhId_selectWan) .el-form-item__error'
ERR_DIP = 'div.el-form-item:has(#fhId_DestIPAddress) .el-form-item__error'
ERR_MASK = 'div.el-form-item:has(#fhId_DestSubnetMask) .el-form-item__error'

DELETE_CONFIRM = "Are you sure you want to delete the selected WAN?"

PRECOND = "设备已上电，管理员可正常登录，INTL 基线运营商，静态路由列表为出厂空状态（如有历史规则请先手工清空），WAN 侧已存在启用的路由型连接"


def login_steps():
    return [
        {"action": "real.navigate", "path": "/login.html", "desc": "访问登录页"},
        {"action": "real.login", "desc": "管理员登录"},
        {"action": "real.navigate_spa", "route": ROUTE, "desc": "直达 IPv4 静态路由页面"},
        {"action": "real.wait", "ms": "1500", "desc": "等待页面加载"},
    ]


def tags(kind, capa):
    return ["suite:regression", "type:" + kind, "module:lan", "专项:" + capa]


def pick_wan():
    return [
        {"action": "real.click", "selector": "#fhId_selectWan", "desc": "点击 WAN 下拉框展开"},
        {"action": "real.wait", "ms": "800", "desc": "等待下拉面板渲染"},
        {"action": "real.evaluate", "script": PICK_WAN, "desc": "选择第一个可见 WAN 选项"},
        {"action": "real.wait", "ms": "500", "desc": "等待选择生效"},
    ]


def add_rule(dip, mask, gw):
    return [
        {"action": "real.click", "selector": "#fhId_Add", "desc": "点击 Add 打开新增抽屉"},
    ] + pick_wan() + [
        {"action": "real.fill", "selector": "#fhId_DestIPAddress", "value": dip, "desc": "填写目的 IP"},
        {"action": "real.fill", "selector": "#fhId_DestSubnetMask", "value": mask, "desc": "填写子网掩码"},
        {"action": "real.fill", "selector": "#fhId_GatewayIPAddress", "value": gw, "desc": "填写网关 IP"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 提交"},
        {"action": "real.wait", "ms": "2000", "desc": "等待提交生效"},
    ]


def delete_first_row():
    return [
        {"action": "real.check", "selector": ROW_CHECK, "desc": "勾选第一行规则"},
        {"action": "real.click", "selector": "#fhId_Delete", "desc": "点击 Delete"},
        {"action": "real.assert_confirm_visible", "keyword": DELETE_CONFIRM, "desc": "删除确认弹窗可见"},
        {"action": "real.click_confirm", "desc": "点击确认删除"},
        {"action": "real.wait", "ms": "2000", "desc": "等待删除生效"},
    ]


cases = []

# 010 CRUD 主链路
cases.append({
    "id": "INTL-LAN-010",
    "title": "静态路由新增修改删除完整链路回读",
    "priority": "P1",
    "tags": tags("positive", "crud"),
    "precondition": PRECOND,
    "steps": login_steps() + add_rule("192.168.200.0", "255.255.255.0", "192.168.1.1") + [
        {"action": "real.assert_text_contains", "selector": TABLE, "text": "192.168.200.0", "desc": "回读验证新增路由条目已生成"},
        {"action": "real.evaluate", "script": CLICK_EDIT, "desc": "点击第一行编辑图标打开编辑抽屉"},
        {"action": "real.wait", "ms": "800", "desc": "等待抽屉展开"},
        {"action": "real.fill", "selector": "#fhId_DestIPAddress", "value": "192.168.201.0", "desc": "修改目的 IP 为 192.168.201.0"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 提交修改"},
        {"action": "real.wait", "ms": "2000", "desc": "等待修改生效"},
        {"action": "real.assert_text_contains", "selector": TABLE, "text": "192.168.201.0", "desc": "回读验证修改已生效"},
        {"action": "real.assert_text_not_contains", "selector": TABLE, "text": "192.168.200.0", "desc": "回读验证旧值已消失"},
    ] + delete_first_row() + [
        {"action": "real.assert_text_not_contains", "selector": TABLE, "text": "192.168.201.0", "desc": "删除确认后规则无残留"},
        {"action": "real.screenshot", "name": "INTL-LAN-010_crud", "desc": "截图留证"},
    ],
})

# 011 非法目的 IP 拦截
cases.append({
    "id": "INTL-LAN-011",
    "title": "静态路由非法目的 IP 被前端拦截",
    "priority": "P1",
    "tags": tags("negative", "invalid"),
    "precondition": PRECOND,
    "steps": login_steps() + [
        {"action": "real.click", "selector": "#fhId_Add", "desc": "点击 Add 打开新增抽屉"},
        {"action": "real.fill", "selector": "#fhId_DestIPAddress", "value": "999.1.1.1", "desc": "输入非法目的 IP"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": ERR_DIP, "text": "Please enter a valid IPv4 address.", "desc": "错误提示可见"},
        {"action": "real.close_dialog", "desc": "按 Escape 关闭抽屉"},
        {"action": "real.wait", "ms": "1000", "desc": "等待抽屉关闭"},
        {"action": "real.assert_text_not_contains", "selector": TABLE, "text": "999.1.1.1", "desc": "非法规则未生成"},
        {"action": "real.screenshot", "name": "INTL-LAN-011_ip_illegal", "desc": "截图留证"},
    ],
})

# 012 非法子网掩码拦截
cases.append({
    "id": "INTL-LAN-012",
    "title": "静态路由非法子网掩码被前端拦截",
    "priority": "P1",
    "tags": tags("negative", "invalid"),
    "precondition": PRECOND,
    "steps": login_steps() + [
        {"action": "real.click", "selector": "#fhId_Add", "desc": "点击 Add 打开新增抽屉"},
        {"action": "real.fill", "selector": "#fhId_DestIPAddress", "value": "192.168.202.0", "desc": "填写合法目的 IP"},
        {"action": "real.fill", "selector": "#fhId_DestSubnetMask", "value": "255.255.255.5", "desc": "输入非连续非法掩码"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": ERR_MASK, "text": "Please enter a valid subnet mask.", "desc": "掩码错误提示可见"},
        {"action": "real.close_dialog", "desc": "按 Escape 关闭抽屉"},
        {"action": "real.wait", "ms": "1000", "desc": "等待抽屉关闭"},
        {"action": "real.screenshot", "name": "INTL-LAN-012_mask", "desc": "截图留证"},
    ],
})

# 013 重复目的 IP 拦截（ip_used）
cases.append({
    "id": "INTL-LAN-013",
    "title": "静态路由重复目的 IP 被前端拦截",
    "priority": "P1",
    "tags": tags("negative", "invalid"),
    "precondition": PRECOND,
    "steps": login_steps() + add_rule("192.168.210.0", "255.255.255.0", "192.168.1.1") + [
        {"action": "real.assert_text_contains", "selector": TABLE, "text": "192.168.210.0", "desc": "回读验证首条规则已生成"},
        {"action": "real.click", "selector": "#fhId_Add", "desc": "点击 Add 打开新增抽屉"},
        {"action": "real.fill", "selector": "#fhId_DestIPAddress", "value": "192.168.210.0", "desc": "输入与现有规则重复的目的 IP"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": ERR_DIP, "text": "IP address is already in use.", "desc": "重复 IP 错误提示可见"},
        {"action": "real.close_dialog", "desc": "按 Escape 关闭抽屉"},
        {"action": "real.wait", "ms": "1000", "desc": "等待抽屉关闭"},
    ] + delete_first_row() + [
        {"action": "real.assert_text_not_contains", "selector": TABLE, "text": "192.168.210.0", "desc": "清理规则恢复基线"},
        {"action": "real.screenshot", "name": "INTL-LAN-013_dup", "desc": "截图留证"},
    ],
})

# 014 必填缺失拦截（WAN + 目的 IP）
cases.append({
    "id": "INTL-LAN-014",
    "title": "静态路由必填字段缺失被前端拦截",
    "priority": "P1",
    "tags": tags("negative", "invalid"),
    "precondition": PRECOND,
    "steps": login_steps() + [
        {"action": "real.click", "selector": "#fhId_Add", "desc": "点击 Add 打开新增抽屉"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "不填写任何字段直接 Apply"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": ERR_WAN, "text": "Please select a WAN!", "desc": "WAN 必填提示可见"},
        {"action": "real.assert_text_contains", "selector": ERR_DIP, "text": "Please enter a valid IPv4 address.", "desc": "目的 IP 必填提示可见"},
        {"action": "real.close_dialog", "desc": "按 Escape 关闭抽屉"},
        {"action": "real.wait", "ms": "1000", "desc": "等待抽屉关闭"},
        {"action": "real.screenshot", "name": "INTL-LAN-014_required", "desc": "截图留证"},
    ],
})

# 015 批量删除
cases.append({
    "id": "INTL-LAN-015",
    "title": "静态路由批量删除后无残留",
    "priority": "P1",
    "tags": tags("positive", "crud"),
    "precondition": PRECOND,
    "steps": login_steps() + add_rule("192.168.230.0", "255.255.255.0", "192.168.1.1")
    + add_rule("192.168.240.0", "255.255.255.0", "192.168.1.1") + [
        {"action": "real.assert_text_contains", "selector": TABLE, "text": "192.168.230.0", "desc": "回读验证规则一已生成"},
        {"action": "real.assert_text_contains", "selector": TABLE, "text": "192.168.240.0", "desc": "回读验证规则二已生成"},
        {"action": "real.click", "selector": HEAD_CHECK, "desc": "点击表头全选框勾选全部规则"},
        {"action": "real.click", "selector": "#fhId_Delete", "desc": "点击 Delete"},
        {"action": "real.assert_confirm_visible", "keyword": DELETE_CONFIRM, "desc": "删除确认弹窗可见"},
        {"action": "real.click_confirm", "desc": "点击确认批量删除"},
        {"action": "real.wait", "ms": "2000", "desc": "等待删除生效"},
        {"action": "real.assert_text_not_contains", "selector": TABLE, "text": "192.168.230.0", "desc": "批量删除后规则一无残留"},
        {"action": "real.assert_text_not_contains", "selector": TABLE, "text": "192.168.240.0", "desc": "批量删除后规则二无残留"},
        {"action": "real.screenshot", "name": "INTL-LAN-015_batchdel", "desc": "截图留证"},
    ],
})

# 016 删除确认弹窗取消后规则保留
cases.append({
    "id": "INTL-LAN-016",
    "title": "静态路由删除确认弹窗取消后规则保留",
    "priority": "P1",
    "tags": tags("negative", "crud"),
    "precondition": PRECOND,
    "steps": login_steps() + add_rule("192.168.250.0", "255.255.255.0", "192.168.1.1") + [
        {"action": "real.assert_text_contains", "selector": TABLE, "text": "192.168.250.0", "desc": "回读验证规则已生成"},
        {"action": "real.check", "selector": ROW_CHECK, "desc": "勾选该规则"},
        {"action": "real.click", "selector": "#fhId_Delete", "desc": "点击 Delete"},
        {"action": "real.assert_confirm_visible", "keyword": DELETE_CONFIRM, "desc": "删除确认弹窗可见"},
        {"action": "real.click_confirm", "accept": False, "desc": "点击取消删除"},
        {"action": "real.wait", "ms": "1500", "desc": "等待弹窗关闭"},
        {"action": "real.assert_text_contains", "selector": TABLE, "text": "192.168.250.0", "desc": "取消后规则仍保留"},
    ] + delete_first_row() + [
        {"action": "real.assert_text_not_contains", "selector": TABLE, "text": "192.168.250.0", "desc": "清理规则恢复基线"},
        {"action": "real.screenshot", "name": "INTL-LAN-016_cancel", "desc": "截图留证"},
    ],
})

# 017 刷新后回读
cases.append({
    "id": "INTL-LAN-017",
    "title": "静态路由刷新页面后回读一致",
    "priority": "P1",
    "tags": tags("positive", "persist"),
    "precondition": PRECOND,
    "steps": login_steps() + add_rule("192.168.251.0", "255.255.255.0", "192.168.1.1") + [
        {"action": "real.assert_text_contains", "selector": TABLE, "text": "192.168.251.0", "desc": "回读验证规则已生成"},
        {"action": "real.navigate_spa", "route": ROUTE, "desc": "重新进入静态路由页面（刷新回读）"},
        {"action": "real.wait", "ms": "2000", "desc": "等待页面加载"},
        {"action": "real.assert_text_contains", "selector": TABLE, "text": "192.168.251.0", "desc": "刷新后规则仍存在"},
    ] + delete_first_row() + [
        {"action": "real.assert_text_not_contains", "selector": TABLE, "text": "192.168.251.0", "desc": "清理规则恢复基线"},
        {"action": "real.screenshot", "name": "INTL-LAN-017_refresh", "desc": "截图留证"},
    ],
})

# 018 跨会话回读
cases.append({
    "id": "INTL-LAN-018",
    "title": "静态路由重新登录跨会话回读一致",
    "priority": "P1",
    "tags": tags("positive", "persist"),
    "precondition": PRECOND,
    "steps": login_steps() + add_rule("192.168.252.0", "255.255.255.0", "192.168.1.1") + [
        {"action": "real.assert_text_contains", "selector": TABLE, "text": "192.168.252.0", "desc": "回读验证规则已生成"},
        {"action": "real.logout", "desc": "登出管理会话"},
        {"action": "real.login", "desc": "重新登录管理员"},
        {"action": "real.navigate_spa", "route": ROUTE, "desc": "直达静态路由页面"},
        {"action": "real.wait", "ms": "2000", "desc": "等待页面加载"},
        {"action": "real.assert_text_contains", "selector": TABLE, "text": "192.168.252.0", "desc": "跨会话规则仍存在"},
    ] + delete_first_row() + [
        {"action": "real.assert_text_not_contains", "selector": TABLE, "text": "192.168.252.0", "desc": "清理规则恢复基线"},
        {"action": "real.screenshot", "name": "INTL-LAN-018_resession", "desc": "截图留证"},
    ],
})

# 019 归一化回读：目的 IP 前导零
cases.append({
    "id": "INTL-LAN-019",
    "title": "静态路由前导零目的 IP 归一化回读",
    "priority": "P1",
    "tags": tags("positive", "persist"),
    "precondition": PRECOND + "；若设备回读保留前导零（未归一化），该用例应标记为 product_bug",
    "steps": login_steps() + add_rule("192.168.220.001", "255.255.255.000", "192.168.1.1") + [
        {"action": "real.assert_text_contains", "selector": TABLE, "text": "192.168.220.1", "desc": "回读验证目的 IP 已归一化为无前导零形式"},
        {"action": "real.assert_text_contains", "selector": TABLE, "text": "255.255.255.0", "desc": "回读验证掩码已归一化为无前导零形式"},
    ] + delete_first_row() + [
        {"action": "real.assert_text_not_contains", "selector": TABLE, "text": "192.168.220.1", "desc": "清理规则恢复基线"},
        {"action": "real.screenshot", "name": "INTL-LAN-019_normalize", "desc": "截图留证"},
    ],
})

# ---- 幂等合并写入 lan.json ----
with io.open(LAN_JSON, 'r', encoding='utf-8') as f:
    data = json.load(f)

flat = []
for x in data:
    if isinstance(x, list):
        flat.extend(x)
    else:
        flat.append(x)

seen = set()
out = []
for c in flat:
    if c['id'] in seen:
        continue
    seen.add(c['id'])
    out.append(c)
out.extend([c for c in cases if c['id'] not in seen])

new_text = json.dumps(out, indent=2, ensure_ascii=False)
with io.open(LAN_JSON, 'w', encoding='utf-8', newline='\n') as f:
    f.write(new_text + '\n')

with io.open(LAN_JSON, 'r', encoding='utf-8') as f:
    data = json.load(f)
print('lan.json 用例总数:', len(data))
ids = [c['id'] for c in data]
assert len(ids) == len(set(ids)), 'ID 重复！'
print('新增:', [c['id'] for c in cases])
print('ID 唯一性 OK')
