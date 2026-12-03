# -*- coding: utf-8 -*-
"""P1 批次2：ipFilter 列表型页面规则深度用例（CRUD 完整性 / 非法拦截 / 回读四维）
依据 ipFilter.js 源码：
- 校验：IPv4/IPv6 地址合法（ip_illegal/ipv6_illegal）、范围 start<=end（endipsmall_tip）、
  端口 1-65535（port_tip）、起始空且结束非空（startipnull_tip）
- 新增/编辑/删除均无成功弹窗，靠表格回读；删除有 fh_confirm 确认弹窗（delete_alert）
- 表格 id=#fhId_IPFilterLists，编辑图标 img.edit_icon，行 checkbox，表头全选框
- 容量上限 32 条（fw_most32RulesAlert）
"""
import json, io, os

CASE_DIR = os.path.join(os.path.dirname(__file__), '..', 'qcoder-web-autotest-agent', 'operators', 'intl', 'cases', 'real', 'new_ui')
FW_JSON = os.path.join(CASE_DIR, 'firewall.json')

ROUTE = '/security/firewall/ipFilter'
TABLE = '#fhId_IPFilterLists'
ROW_CHECK = TABLE + ' tbody tr:nth-child(1) .el-checkbox'
HEAD_CHECK = TABLE + ' .el-table__header-wrapper .el-checkbox'
CLICK_EDIT = "(() => { var img = document.querySelector('#fhId_IPFilterLists .edit_icon'); if(!img) return false; img.parentElement.click(); return true; })()"
ERR_SRCIP = 'div.el-form-item:has(#fhId_SourceIPStart) .el-form-item__error'
ERR_SRCPORT = 'div.el-form-item:has(#fhId_SourcePortStart) .el-form-item__error'

PRECOND = "设备已上电，管理员可正常登录，INTL 基线运营商，IP 过滤规则列表为出厂空状态（如有历史规则请先手工清空）"


def login_steps():
    return [
        {"action": "real.navigate", "path": "/login.html", "desc": "访问登录页"},
        {"action": "real.login", "desc": "管理员登录"},
        {"action": "real.navigate_spa", "route": ROUTE, "desc": "直达 IP 过滤页面"},
        {"action": "real.wait", "ms": "1500", "desc": "等待页面加载"},
    ]


def tags(kind, capa):
    return ["suite:regression", "type:" + kind, "module:firewall", "专项:" + capa]


def add_rule(sip, eip, sport, eport, dip, dip2, deport, deport2):
    """打开新增抽屉并填满表单"""
    return [
        {"action": "real.click", "selector": "#fhId_Add", "desc": "点击 Add 打开新增抽屉"},
        {"action": "real.fill", "selector": "#fhId_SourceIPStart", "value": sip, "desc": "填写起始源 IP"},
        {"action": "real.fill", "selector": "#fhId_SourceIPEnd", "value": eip, "desc": "填写结束源 IP"},
        {"action": "real.fill", "selector": "#fhId_SourcePortStart", "value": sport, "desc": "填写起始源端口"},
        {"action": "real.fill", "selector": "#fhId_SourcePortEnd", "value": eport, "desc": "填写结束源端口"},
        {"action": "real.fill", "selector": "#fhId_DestIPStart", "value": dip, "desc": "填写起始目的 IP"},
        {"action": "real.fill", "selector": "#fhId_DestIPEnd", "value": dip2, "desc": "填写结束目的 IP"},
        {"action": "real.fill", "selector": "#fhId_DestPortStart", "value": deport, "desc": "填写起始目的端口"},
        {"action": "real.fill", "selector": "#fhId_DestPortEnd", "value": deport2, "desc": "填写结束目的端口"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 提交"},
        {"action": "real.wait", "ms": "2000", "desc": "等待提交生效"},
    ]


def delete_first_row():
    """勾选第一行并确认删除"""
    return [
        {"action": "real.check", "selector": ROW_CHECK, "desc": "勾选第一行规则"},
        {"action": "real.click", "selector": "#fhId_Delete", "desc": "点击 Delete"},
        {"action": "real.assert_confirm_visible", "keyword": "Are you sure you want to delete the selected rule?", "desc": "删除确认弹窗可见"},
        {"action": "real.click_confirm", "desc": "点击确认删除"},
        {"action": "real.wait", "ms": "2000", "desc": "等待删除生效"},
    ]


cases = []

# 010 CRUD 主链路：新增回读 -> 修改回读 -> 删除无残留
cases.append({
    "id": "INTL-FIREWALL-010",
    "title": "IP 过滤规则新增修改删除完整链路回读",
    "priority": "P1",
    "tags": tags("positive", "crud"),
    "precondition": PRECOND,
    "steps": login_steps() + add_rule("192.168.100.1", "192.168.100.10", "1000", "2000", "10.0.0.1", "10.0.0.10", "80", "80") + [
        {"action": "real.assert_text_contains", "selector": TABLE, "text": "192.168.100.1-192.168.100.10", "desc": "回读验证新增规则条目已生成"},
        {"action": "real.evaluate", "script": CLICK_EDIT, "desc": "点击第一行编辑图标打开编辑抽屉"},
        {"action": "real.wait", "ms": "800", "desc": "等待抽屉展开"},
        {"action": "real.fill", "selector": "#fhId_SourceIPStart", "value": "192.168.100.2", "desc": "修改起始源 IP 为 192.168.100.2"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 提交修改"},
        {"action": "real.wait", "ms": "2000", "desc": "等待修改生效"},
        {"action": "real.assert_text_contains", "selector": TABLE, "text": "192.168.100.2-192.168.100.10", "desc": "回读验证修改已生效"},
        {"action": "real.assert_text_not_contains", "selector": TABLE, "text": "192.168.100.1-", "desc": "回读验证旧值已消失"},
    ] + delete_first_row() + [
        {"action": "real.assert_text_not_contains", "selector": TABLE, "text": "192.168.100.2", "desc": "删除确认后规则无残留"},
        {"action": "real.screenshot", "name": "INTL-FIREWALL-010_crud", "desc": "截图留证"},
    ],
})

# 011 非法 IPv4 地址拦截
cases.append({
    "id": "INTL-FIREWALL-011",
    "title": "IP 过滤非法 IPv4 地址被前端拦截",
    "priority": "P1",
    "tags": tags("negative", "invalid"),
    "precondition": PRECOND,
    "steps": login_steps() + [
        {"action": "real.click", "selector": "#fhId_Add", "desc": "点击 Add 打开新增抽屉"},
        {"action": "real.fill", "selector": "#fhId_SourceIPStart", "value": "999.1.1.1", "desc": "输入非法 IPv4 地址"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": ERR_SRCIP, "text": "Please enter a valid IPv4 address!", "desc": "错误提示可见"},
        {"action": "real.close_dialog", "desc": "按 Escape 关闭抽屉"},
        {"action": "real.wait", "ms": "1000", "desc": "等待抽屉关闭"},
        {"action": "real.assert_text_not_contains", "selector": TABLE, "text": "999.1.1.1", "desc": "非法规则未生成"},
        {"action": "real.screenshot", "name": "INTL-FIREWALL-011_ip_illegal", "desc": "截图留证"},
    ],
})

# 012 起始 IP 大于结束 IP 拦截
cases.append({
    "id": "INTL-FIREWALL-012",
    "title": "IP 过滤起始 IP 大于结束 IP 被前端拦截",
    "priority": "P1",
    "tags": tags("negative", "limit"),
    "precondition": PRECOND,
    "steps": login_steps() + [
        {"action": "real.click", "selector": "#fhId_Add", "desc": "点击 Add 打开新增抽屉"},
        {"action": "real.fill", "selector": "#fhId_SourceIPStart", "value": "192.168.1.10", "desc": "填写起始源 IP"},
        {"action": "real.fill", "selector": "#fhId_SourceIPEnd", "value": "192.168.1.1", "desc": "填写小于起始值的结束源 IP"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": ERR_SRCIP, "text": "End IP should be greater than or equal to the start IP.", "desc": "范围错误提示可见"},
        {"action": "real.close_dialog", "desc": "按 Escape 关闭抽屉"},
        {"action": "real.wait", "ms": "1000", "desc": "等待抽屉关闭"},
        {"action": "real.screenshot", "name": "INTL-FIREWALL-012_ip_range", "desc": "截图留证"},
    ],
})

# 013 端口越界拦截
cases.append({
    "id": "INTL-FIREWALL-013",
    "title": "IP 过滤端口 65536 越界被前端拦截",
    "priority": "P1",
    "tags": tags("negative", "limit"),
    "precondition": PRECOND,
    "steps": login_steps() + [
        {"action": "real.click", "selector": "#fhId_Add", "desc": "点击 Add 打开新增抽屉"},
        {"action": "real.fill", "selector": "#fhId_SourcePortStart", "value": "65536", "desc": "输入越界端口 65536"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": ERR_SRCPORT, "text": "Please enter an integer between 1 and 65535.", "desc": "端口错误提示可见"},
        {"action": "real.close_dialog", "desc": "按 Escape 关闭抽屉"},
        {"action": "real.wait", "ms": "1000", "desc": "等待抽屉关闭"},
        {"action": "real.screenshot", "name": "INTL-FIREWALL-013_port", "desc": "截图留证"},
    ],
})

# 014 起始 IP 空而结束 IP 非空拦截
cases.append({
    "id": "INTL-FIREWALL-014",
    "title": "IP 过滤起始 IP 为空结束 IP 非空被拦截",
    "priority": "P1",
    "tags": tags("negative", "invalid"),
    "precondition": PRECOND,
    "steps": login_steps() + [
        {"action": "real.click", "selector": "#fhId_Add", "desc": "点击 Add 打开新增抽屉"},
        {"action": "real.fill", "selector": "#fhId_SourceIPEnd", "value": "192.168.1.1", "desc": "仅填写结束源 IP"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": ERR_SRCIP, "text": "Please enter the start IP first.", "desc": "起始 IP 缺失提示可见"},
        {"action": "real.close_dialog", "desc": "按 Escape 关闭抽屉"},
        {"action": "real.wait", "ms": "1000", "desc": "等待抽屉关闭"},
        {"action": "real.screenshot", "name": "INTL-FIREWALL-014_startipnull", "desc": "截图留证"},
    ],
})

# 015 批量删除
cases.append({
    "id": "INTL-FIREWALL-015",
    "title": "IP 过滤规则批量删除后无残留",
    "priority": "P1",
    "tags": tags("positive", "crud"),
    "precondition": PRECOND,
    "steps": login_steps() + add_rule("192.168.55.1", "192.168.55.2", "100", "200", "10.0.0.55", "10.0.0.55", "80", "80")
    + add_rule("192.168.66.1", "192.168.66.2", "100", "200", "10.0.0.66", "10.0.0.66", "80", "80") + [
        {"action": "real.assert_text_contains", "selector": TABLE, "text": "192.168.55.1", "desc": "回读验证规则一已生成"},
        {"action": "real.assert_text_contains", "selector": TABLE, "text": "192.168.66.1", "desc": "回读验证规则二已生成"},
        {"action": "real.click", "selector": HEAD_CHECK, "desc": "点击表头全选框勾选全部规则"},
        {"action": "real.click", "selector": "#fhId_Delete", "desc": "点击 Delete"},
        {"action": "real.assert_confirm_visible", "keyword": "Are you sure you want to delete the selected rule?", "desc": "删除确认弹窗可见"},
        {"action": "real.click_confirm", "desc": "点击确认批量删除"},
        {"action": "real.wait", "ms": "2000", "desc": "等待删除生效"},
        {"action": "real.assert_text_not_contains", "selector": TABLE, "text": "192.168.55.1", "desc": "批量删除后规则一无残留"},
        {"action": "real.assert_text_not_contains", "selector": TABLE, "text": "192.168.66.1", "desc": "批量删除后规则二无残留"},
        {"action": "real.screenshot", "name": "INTL-FIREWALL-015_batchdel", "desc": "截图留证"},
    ],
})

# 016 删除确认弹窗取消后规则保留
cases.append({
    "id": "INTL-FIREWALL-016",
    "title": "IP 过滤删除确认弹窗取消后规则保留",
    "priority": "P1",
    "tags": tags("negative", "crud"),
    "precondition": PRECOND,
    "steps": login_steps() + add_rule("192.168.77.1", "192.168.77.2", "100", "200", "10.0.0.77", "10.0.0.77", "80", "80") + [
        {"action": "real.assert_text_contains", "selector": TABLE, "text": "192.168.77.1", "desc": "回读验证规则已生成"},
        {"action": "real.check", "selector": ROW_CHECK, "desc": "勾选该规则"},
        {"action": "real.click", "selector": "#fhId_Delete", "desc": "点击 Delete"},
        {"action": "real.assert_confirm_visible", "keyword": "Are you sure you want to delete the selected rule?", "desc": "删除确认弹窗可见"},
        {"action": "real.click_confirm", "accept": False, "desc": "点击取消删除"},
        {"action": "real.wait", "ms": "1500", "desc": "等待弹窗关闭"},
        {"action": "real.assert_text_contains", "selector": TABLE, "text": "192.168.77.1", "desc": "取消后规则仍保留"},
    ] + delete_first_row() + [
        {"action": "real.assert_text_not_contains", "selector": TABLE, "text": "192.168.77.1", "desc": "清理规则恢复基线"},
        {"action": "real.screenshot", "name": "INTL-FIREWALL-016_cancel", "desc": "截图留证"},
    ],
})

# 017 刷新后回读
cases.append({
    "id": "INTL-FIREWALL-017",
    "title": "IP 过滤规则刷新页面后回读一致",
    "priority": "P1",
    "tags": tags("positive", "persist"),
    "precondition": PRECOND,
    "steps": login_steps() + add_rule("192.168.88.1", "192.168.88.2", "100", "200", "10.0.0.88", "10.0.0.88", "80", "80") + [
        {"action": "real.assert_text_contains", "selector": TABLE, "text": "192.168.88.1", "desc": "回读验证规则已生成"},
        {"action": "real.navigate_spa", "route": ROUTE, "desc": "重新进入 IP 过滤页面（刷新回读）"},
        {"action": "real.wait", "ms": "2000", "desc": "等待页面加载"},
        {"action": "real.assert_text_contains", "selector": TABLE, "text": "192.168.88.1", "desc": "刷新后规则仍存在"},
    ] + delete_first_row() + [
        {"action": "real.assert_text_not_contains", "selector": TABLE, "text": "192.168.88.1", "desc": "清理规则恢复基线"},
        {"action": "real.screenshot", "name": "INTL-FIREWALL-017_refresh", "desc": "截图留证"},
    ],
})

# 018 跨会话回读
cases.append({
    "id": "INTL-FIREWALL-018",
    "title": "IP 过滤规则重新登录跨会话回读一致",
    "priority": "P1",
    "tags": tags("positive", "persist"),
    "precondition": PRECOND,
    "steps": login_steps() + add_rule("192.168.99.1", "192.168.99.2", "100", "200", "10.0.0.99", "10.0.0.99", "80", "80") + [
        {"action": "real.assert_text_contains", "selector": TABLE, "text": "192.168.99.1", "desc": "回读验证规则已生成"},
        {"action": "real.logout", "desc": "登出管理会话"},
        {"action": "real.login", "desc": "重新登录管理员"},
        {"action": "real.navigate_spa", "route": ROUTE, "desc": "直达 IP 过滤页面"},
        {"action": "real.wait", "ms": "2000", "desc": "等待页面加载"},
        {"action": "real.assert_text_contains", "selector": TABLE, "text": "192.168.99.1", "desc": "跨会话规则仍存在"},
    ] + delete_first_row() + [
        {"action": "real.assert_text_not_contains", "selector": TABLE, "text": "192.168.99.1", "desc": "清理规则恢复基线"},
        {"action": "real.screenshot", "name": "INTL-FIREWALL-018_resession", "desc": "截图留证"},
    ],
})

# 019 归一化回读：IP 前导零输入回读规范值
cases.append({
    "id": "INTL-FIREWALL-019",
    "title": "IP 过滤规则前导零 IP 归一化回读",
    "priority": "P1",
    "tags": tags("positive", "persist"),
    "precondition": PRECOND + "；若设备回读保留前导零（未归一化），该用例应标记为 product_bug",
    "steps": login_steps() + add_rule("192.168.001.001", "192.168.001.010", "100", "200", "010.000.000.001", "010.000.000.010", "80", "80") + [
        {"action": "real.assert_text_contains", "selector": TABLE, "text": "192.168.1.1-192.168.1.10", "desc": "回读验证源 IP 已归一化为无前导零形式"},
        {"action": "real.assert_text_contains", "selector": TABLE, "text": "10.0.0.1-10.0.0.10", "desc": "回读验证目的 IP 已归一化为无前导零形式"},
    ] + delete_first_row() + [
        {"action": "real.assert_text_not_contains", "selector": TABLE, "text": "192.168.1.1", "desc": "清理规则恢复基线"},
        {"action": "real.screenshot", "name": "INTL-FIREWALL-019_normalize", "desc": "截图留证"},
    ],
})

# ---- 幂等合并写入 firewall.json（按 ID 覆盖） ----
with io.open(FW_JSON, 'r', encoding='utf-8') as f:
    data = json.load(f)

flat = []
for x in data:
    if isinstance(x, list):
        flat.extend(x)
    else:
        flat.append(x)

by_id = {}
for c in flat:
    by_id[c['id']] = c
for c in cases:
    by_id[c['id']] = c
out = list(by_id.values())

new_text = json.dumps(out, indent=2, ensure_ascii=False)
with io.open(FW_JSON, 'w', encoding='utf-8', newline='\n') as f:
    f.write(new_text + '\n')

with io.open(FW_JSON, 'r', encoding='utf-8') as f:
    data = json.load(f)
print('firewall.json 用例总数:', len(data))
ids = [c['id'] for c in data]
assert len(ids) == len(set(ids)), 'ID 重复！'
print('新增:', [c['id'] for c in cases])
print('ID 唯一性 OK')
