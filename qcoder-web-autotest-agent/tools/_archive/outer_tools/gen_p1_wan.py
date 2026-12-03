# -*- coding: utf-8 -*-
"""P1 批次7：wan 组补 iptvSettings + remote 组 BVA
- iptvSettings：IGMP/MLD Proxy 开关切换回读恢复 + GlobalVlan 0/4095 越界拦截 + 合法修改回读恢复
- acsServer(TR069)：URL 非法格式 / ConPort 0 / InformInterval 0 拦截 + 使能开关切换回读恢复 + ConPort 合法修改回读恢复
- stunServer：URL 非法 / Port 0 拦截（需先 Enable 以显示字段）
- iotServer：HttpConnectUrl 非法 / 弱密码拦截
注意：acsServer/stunServer 在 CHL_MP/PRT_LIGAT 运营商下表单禁用，iotServer 在 PL_CDR 下无表单。
"""
import json, io, os

CASE_DIR = os.path.join(os.path.dirname(__file__), '..', 'qcoder-web-autotest-agent', 'operators', 'intl', 'cases', 'real', 'new_ui')
WAN_JSON = os.path.join(CASE_DIR, 'wan.json')
REMOTE_JSON = os.path.join(CASE_DIR, 'remote.json')

PRECOND_IPTV = "设备已上电，管理员可正常登录，INTL 基线运营商；出厂基线为 IGMP/MLD Proxy 均勾选"
PRECOND_ACS = "设备已上电，管理员可正常登录，INTL 基线运营商；运营商非 CHL_MP/PRT_LIGAT（否则表单禁用），设备 TR069 密码节点状态有效（否则 Apply 被必填校验拦截）"
PRECOND_STUN = "设备已上电，管理员可正常登录，INTL 基线运营商；运营商非 CHL_MP/PRT_LIGAT（否则表单禁用）"
PRECOND_IOT = "设备已上电，管理员可正常登录，INTL 基线运营商；运营商非 PL_CDR（否则页面无表单）"

# ---------- evaluate 脚本 ----------
def save_script(sel, key):
    return ("(() => { var input = document.querySelector('" + sel + " input'); if (!input) return false; "
            "window.__" + key + " = input.value; return true; })()")


def set_script(sel, key, alt_a, alt_b):
    return ("(() => { var input = document.querySelector('" + sel + " input'); if (!input) return false; "
            "var newVal = (window.__" + key + " === '" + alt_a + "') ? '" + alt_b + "' : '" + alt_a + "'; "
            "input.value = newVal; input.dispatchEvent(new Event('input', {bubbles: true})); "
            "window.__new" + key + " = newVal; return true; })()")


def check_script(sel, key):
    return ("(() => { var input = document.querySelector('" + sel + " input'); "
            "return input && input.value === window.__new" + key + "; })()")


def restore_script(sel, key):
    return ("(() => { var input = document.querySelector('" + sel + " input'); if (!input) return false; "
            "input.value = window.__" + key + "; input.dispatchEvent(new Event('input', {bubbles: true})); return true; })()")


def check_restored_script(sel, key):
    return ("(() => { var input = document.querySelector('" + sel + " input'); "
            "return input && input.value === window.__" + key + "; })()")


def tags(module, kind, capa):
    return ["suite:regression", "type:" + kind, "module:" + module, "专项:" + capa]


def login_steps(route):
    return [
        {"action": "real.navigate", "path": "/login.html", "desc": "访问登录页"},
        {"action": "real.login", "desc": "管理员登录"},
        {"action": "real.navigate_spa", "route": route, "desc": "直达目标页面"},
        {"action": "real.wait", "ms": "1500", "desc": "等待页面加载"},
    ]


def err(form_item_sel):
    return 'div.el-form-item:has(' + form_item_sel + ') .el-form-item__error'


wan_cases = []

# ============ iptvSettings ============
R_IPTV = '/network/broadBandSettings/iptvSettings'


def checkbox_toggle_steps(cb_id, name, shot):
    return [
        {"action": "real.uncheck", "selector": "#fhId_" + cb_id, "desc": "取消勾选 " + name},
        {"action": "real.click", "selector": "#fhId_onEnableApply", "desc": "点击 Apply 应用"},
        {"action": "real.wait", "ms": "2000", "desc": "等待配置生效"},
        {"action": "real.assert_unchecked", "selector": "#fhId_" + cb_id, "desc": "回读断言 " + name + " 已去使能"},
        {"action": "real.check", "selector": "#fhId_" + cb_id, "desc": "重新勾选恢复基线"},
        {"action": "real.click", "selector": "#fhId_onEnableApply", "desc": "点击 Apply 应用"},
        {"action": "real.wait", "ms": "2000", "desc": "等待配置恢复"},
        {"action": "real.assert_checked", "selector": "#fhId_" + cb_id, "desc": "回读断言 " + name + " 已恢复"},
        {"action": "real.screenshot", "name": shot, "desc": "截图留证"},
    ]


wan_cases.append({
    "id": "INTL-WAN-010", "title": "IPTV IGMP Proxy 开关切换回读并恢复基线",
    "priority": "P1", "tags": tags("wan", "positive", "persist"),
    "precondition": PRECOND_IPTV,
    "steps": login_steps(R_IPTV) + checkbox_toggle_steps("ProxyEnable", "IGMP Proxy", "INTL-WAN-010_igmp_toggle"),
})

wan_cases.append({
    "id": "INTL-WAN-011", "title": "IPTV MLD Proxy 开关切换回读并恢复基线",
    "priority": "P1", "tags": tags("wan", "positive", "persist"),
    "precondition": PRECOND_IPTV,
    "steps": login_steps(R_IPTV) + checkbox_toggle_steps("MLDProxyEnable", "MLD Proxy", "INTL-WAN-011_mld_toggle"),
})

wan_cases.append({
    "id": "INTL-WAN-012", "title": "IPTV 组播 VLAN 0 越界被前端拦截",
    "priority": "P1", "tags": tags("wan", "negative", "limit"),
    "precondition": PRECOND_IPTV,
    "steps": login_steps(R_IPTV) + [
        {"action": "real.fill", "selector": "#fhId_GlobalVlan input", "value": "0", "desc": "输入越界组播 VLAN 0"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_GlobalVlan'), "text": "Please enter an integer between 1 and 4094.", "desc": "组播 VLAN 越界提示可见"},
        {"action": "real.screenshot", "name": "INTL-WAN-012_vlan_min", "desc": "截图留证"},
    ],
})

wan_cases.append({
    "id": "INTL-WAN-013", "title": "IPTV 组播 VLAN 4095 越界被前端拦截",
    "priority": "P1", "tags": tags("wan", "negative", "limit"),
    "precondition": PRECOND_IPTV,
    "steps": login_steps(R_IPTV) + [
        {"action": "real.fill", "selector": "#fhId_GlobalVlan input", "value": "4095", "desc": "输入越界组播 VLAN 4095"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_GlobalVlan'), "text": "Please enter an integer between 1 and 4094.", "desc": "组播 VLAN 越界提示可见"},
        {"action": "real.screenshot", "name": "INTL-WAN-013_vlan_max", "desc": "截图留证"},
    ],
})

GV = '#fhId_GlobalVlan'
wan_cases.append({
    "id": "INTL-WAN-014", "title": "IPTV 组播 VLAN 合法修改回读并恢复基线",
    "priority": "P1", "tags": tags("wan", "positive", "persist"),
    "precondition": PRECOND_IPTV,
    "steps": login_steps(R_IPTV) + [
        {"action": "real.evaluate", "script": save_script(GV, 'Gv'), "desc": "记录当前组播 VLAN"},
        {"action": "real.evaluate", "script": set_script(GV, 'Gv', '2', '3'), "desc": "动态改为另一合法 VLAN"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 应用"},
        {"action": "real.wait", "ms": "2000", "desc": "等待配置生效"},
        {"action": "real.evaluate", "script": check_script(GV, 'Gv'), "desc": "回读断言新值已生效"},
        {"action": "real.evaluate", "script": restore_script(GV, 'Gv'), "desc": "恢复原组播 VLAN"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 应用"},
        {"action": "real.wait", "ms": "2000", "desc": "等待配置恢复"},
        {"action": "real.evaluate", "script": check_restored_script(GV, 'Gv'), "desc": "回读断言基线已恢复"},
        {"action": "real.screenshot", "name": "INTL-WAN-014_vlan_persist", "desc": "截图留证"},
    ],
})

# ============ acsServer (TR069 远程管理) ============
R_ACS = '/network/remoteManagement/acsServer'
remote_cases = []

remote_cases.append({
    "id": "INTL-REMOTE-006", "title": "TR069 ACS URL 非法格式被前端拦截",
    "priority": "P1", "tags": tags("network", "negative", "invalid"),
    "precondition": PRECOND_ACS,
    "steps": login_steps(R_ACS) + [
        {"action": "real.fill", "selector": "#fhId_TR69URL input", "value": "not_a_url", "desc": "输入非法 URL"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_TR69URL'), "text": "Please enter a valid URL.", "desc": "URL 非法提示可见"},
        {"action": "real.screenshot", "name": "INTL-REMOTE-006_url_illegal", "desc": "截图留证"},
    ],
})

remote_cases.append({
    "id": "INTL-REMOTE-007", "title": "TR069 连接请求端口 0 越界被前端拦截",
    "priority": "P1", "tags": tags("network", "negative", "limit"),
    "precondition": PRECOND_ACS,
    "steps": login_steps(R_ACS) + [
        {"action": "real.fill", "selector": "#fhId_TR69ConPort input", "value": "0", "desc": "输入越界连接请求端口 0"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_TR69ConPort'), "text": "Please enter an integer between 1 and 65535.", "desc": "端口越界提示可见"},
        {"action": "real.screenshot", "name": "INTL-REMOTE-007_conport", "desc": "截图留证"},
    ],
})

remote_cases.append({
    "id": "INTL-REMOTE-008", "title": "TR069 Inform 间隔 0 越界被前端拦截",
    "priority": "P1", "tags": tags("network", "negative", "limit"),
    "precondition": PRECOND_ACS,
    "steps": login_steps(R_ACS) + [
        {"action": "real.fill", "selector": "#fhId_TR69InformInterval input", "value": "0", "desc": "输入越界 Inform 间隔 0"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_TR69InformInterval'), "text": "Please enter an integer between 1 and 2147483647.", "desc": "间隔越界提示可见"},
        {"action": "real.screenshot", "name": "INTL-REMOTE-008_interval", "desc": "截图留证"},
    ],
})

remote_cases.append({
    "id": "INTL-REMOTE-009", "title": "TR069 使能开关切换回读并恢复基线",
    "priority": "P1", "tags": tags("network", "positive", "persist"),
    "precondition": PRECOND_ACS + "；出厂基线为 TR069 Enable",
    "steps": login_steps(R_ACS) + [
        {"action": "real.click", "selector": "#fhId_TR69Disable", "desc": "选择 Disable 关闭 TR069"},
        {"action": "real.click", "selector": "#fhId_onEnableApply", "desc": "点击 Apply 应用"},
        {"action": "real.wait", "ms": "2500", "desc": "等待配置生效"},
        {"action": "real.assert_checked", "selector": "#fhId_TR69Disable", "desc": "回读断言 Disable 已生效"},
        {"action": "real.click", "selector": "#fhId_TR69Enable", "desc": "切回 Enable 恢复基线"},
        {"action": "real.click", "selector": "#fhId_onEnableApply", "desc": "点击 Apply 应用"},
        {"action": "real.wait", "ms": "2500", "desc": "等待配置恢复"},
        {"action": "real.assert_checked", "selector": "#fhId_TR69Enable", "desc": "回读断言 Enable 已恢复"},
        {"action": "real.screenshot", "name": "INTL-REMOTE-009_enable_toggle", "desc": "截图留证"},
    ],
})

CP = '#fhId_TR69ConPort'
remote_cases.append({
    "id": "INTL-REMOTE-010", "title": "TR069 连接请求端口合法修改回读并恢复基线",
    "priority": "P1", "tags": tags("network", "positive", "persist"),
    "precondition": PRECOND_ACS,
    "steps": login_steps(R_ACS) + [
        {"action": "real.evaluate", "script": save_script(CP, 'Cp'), "desc": "记录当前连接请求端口"},
        {"action": "real.evaluate", "script": set_script(CP, 'Cp', '30005', '30006'), "desc": "动态改为另一合法端口"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 应用"},
        {"action": "real.wait", "ms": "2500", "desc": "等待配置生效"},
        {"action": "real.evaluate", "script": check_script(CP, 'Cp'), "desc": "回读断言新值已生效"},
        {"action": "real.evaluate", "script": restore_script(CP, 'Cp'), "desc": "恢复原连接请求端口"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 应用"},
        {"action": "real.wait", "ms": "2500", "desc": "等待配置恢复"},
        {"action": "real.evaluate", "script": check_restored_script(CP, 'Cp'), "desc": "回读断言基线已恢复"},
        {"action": "real.screenshot", "name": "INTL-REMOTE-010_conport_persist", "desc": "截图留证"},
    ],
})

# ============ stunServer ============
R_STUN = '/network/remoteManagement/stunServer'


def stun_enable_steps():
    return [
        {"action": "real.click", "selector": "#fhId_TR69STUNEnable", "desc": "选择 Enable 展开 STUN 配置字段"},
        {"action": "real.wait", "ms": "800", "desc": "等待 STUN 字段显示"},
    ]


remote_cases.append({
    "id": "INTL-REMOTE-011", "title": "STUN 服务器 URL 非法格式被前端拦截",
    "priority": "P1", "tags": tags("network", "negative", "invalid"),
    "precondition": PRECOND_STUN,
    "steps": login_steps(R_STUN) + stun_enable_steps() + [
        {"action": "real.fill", "selector": "#fhId_TR69STUNURL input", "value": "not_a_url", "desc": "输入非法 STUN URL"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_TR69STUNURL'), "text": "Please enter a valid URL.", "desc": "URL 非法提示可见"},
        {"action": "real.screenshot", "name": "INTL-REMOTE-011_stun_url", "desc": "截图留证"},
    ],
})

remote_cases.append({
    "id": "INTL-REMOTE-012", "title": "STUN 服务器端口 0 越界被前端拦截",
    "priority": "P1", "tags": tags("network", "negative", "limit"),
    "precondition": PRECOND_STUN,
    "steps": login_steps(R_STUN) + stun_enable_steps() + [
        {"action": "real.fill", "selector": "#fhId_TR69STUNPort input", "value": "0", "desc": "输入越界 STUN 端口 0"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_TR69STUNPort'), "text": "Please enter an integer between 1 and 65535.", "desc": "端口越界提示可见"},
        {"action": "real.screenshot", "name": "INTL-REMOTE-012_stun_port", "desc": "截图留证"},
    ],
})

# ============ iotServer ============
R_IOT = '/network/remoteManagement/iotServer'

remote_cases.append({
    "id": "INTL-REMOTE-013", "title": "IOT HTTP Connect URL 非法格式被前端拦截",
    "priority": "P1", "tags": tags("network", "negative", "invalid"),
    "precondition": PRECOND_IOT,
    "steps": login_steps(R_IOT) + [
        {"action": "real.fill", "selector": "#fhId_HttpConnectUrl input", "value": "not_a_url", "desc": "输入非法 HTTP Connect URL"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_HttpConnectUrl'), "text": "Please enter a valid URL.", "desc": "URL 非法提示可见"},
        {"action": "real.screenshot", "name": "INTL-REMOTE-013_iot_url", "desc": "截图留证"},
    ],
})

remote_cases.append({
    "id": "INTL-REMOTE-014", "title": "IOT HTTP Connect 弱密码被前端拦截",
    "priority": "P1", "tags": tags("network", "negative", "invalid"),
    "precondition": PRECOND_IOT,
    "steps": login_steps(R_IOT) + [
        {"action": "real.fill", "selector": "#fhId_HttpConnectPassword input", "value": "12345678", "desc": "输入仅含数字的弱密码"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_HttpConnectPassword'), "text": "four types of characters", "desc": "弱密码提示可见"},
        {"action": "real.screenshot", "name": "INTL-REMOTE-014_iot_pwd", "desc": "截图留证"},
    ],
})

# ---------- 合并写回 ----------
def merge(json_path, cases):
    existing = json.load(io.open(json_path, encoding='utf-8'))
    by_id = {c['id']: c for c in existing}
    for c in cases:
        by_id[c['id']] = c
    new_ids = {c['id'] for c in cases}
    out = [c for c in existing if c['id'] not in new_ids] + cases
    io.open(json_path, 'w', encoding='utf-8').write(json.dumps(out, ensure_ascii=False, indent=2))
    print('%s 写入 %d 条（新增/覆盖 %d 条）' % (os.path.basename(json_path), len(out), len(cases)))


merge(WAN_JSON, wan_cases)
merge(REMOTE_JSON, remote_cases)
