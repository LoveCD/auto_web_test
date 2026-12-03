# -*- coding: utf-8 -*-
"""生成 P0 菜单全覆盖 smoke 用例并追加到现有 new_ui 用例文件。

用例设计（smoke 级）：
- 状态页/文档页：navigate_spa 直达 + URL 断言 + 核心元素可见 + 截图
- interfaceStatus L2 首个叶子（opticalInfo）：用 click_menu 走菜单点击路径
"""
import json, os

CASES_DIR = r'd:\zhangbin2311\Desktop\web自动化基线\auto_web_test_repo\qcoder-web-autotest-agent\operators\intl\cases\real\new_ui'

# (文件, id, title, 进入方式, 路由, 断言选择器, 描述)
# 进入方式: spa=navigate_spa 直达; menu=click_menu 菜单点击
PLAN = [
    # --- status ---
    ("status", "INTL-STATUS-SMK-001", "光模块状态页面可访问（interfaceStatus 菜单进入）",
     "menu", ("fhId_status_L1", "fhId_interfaceStatus_L2"), "/status/interfaceStatus/opticalInfo",
     "#fhId_opticalInfo", "光模块状态核心元素可见"),
    ("status", "INTL-STATUS-SMK-002", "WAN 状态页面可访问并显示连接信息",
     "spa", None, "/status/interfaceStatus/wanStatus",
     "#fhId_wanInfo", "WAN 状态信息可见"),
    ("status", "INTL-STATUS-SMK-003", "以太网端口状态页面可访问",
     "spa", None, "/status/interfaceStatus/ethPorts",
     "#fhId_lanCountInfo", "LAN 端口计数信息可见"),
    ("status", "INTL-STATUS-SMK-004", "WiFi 状态页面可访问（2.4G/5G 信息）",
     "spa", None, "/status/interfaceStatus/wifiStatus",
     "#fhId_wifiInfo", "WiFi 状态信息可见"),
    ("status", "INTL-STATUS-SMK-005", "VoIP 状态页面可访问并显示注册信息",
     "spa", None, "/status/interfaceStatus/voipStatus",
     "#fhId_voipInfo", "VoIP 状态信息可见"),
    ("status", "INTL-STATUS-SMK-006", "LAN IP 状态页面可访问（deviceInfo 下 lanIP 叶子）",
     "spa", None, "/status/deviceInfo/lanStatus",
     "#fhId_lanStatusInfo", "LAN 状态信息可见"),
    ("status", "INTL-STATUS-SMK-007", "WiFi 覆盖范围页面可访问（邻居 AP 列表）",
     "spa", None, "/status/networkTopology/wifiCoverage",
     "#fhId_NeighborLists", "邻居 AP 列表可见"),
    # --- wifi ---
    ("wifi", "INTL-WIFI-SMK-001", "WiFi 射频配置页面可访问（2.4G/5G 射频开关）",
     "spa", None, "/network/wifiSettings/wifiRadio",
     "#fhId_Enable", "射频使能控件可见"),
    ("wifi", "INTL-WIFI-SMK-002", "Band Steering 页面可访问",
     "spa", None, "/network/wifiSettings/bandSteering",
     "#fhId_SSIDTip", "Band Steering SSID 提示可见"),
    ("wifi", "INTL-WIFI-SMK-003", "WPS 页面可访问",
     "spa", None, "/network/wifiSettings/wps",
     "#fhId_selSSID", "WPS SSID 选择控件可见"),
    # --- lan ---
    ("lan", "INTL-LAN-SMK-001", "静态 IP 设置页面可访问（DHCP 静态绑定列表）",
     "spa", None, "/network/lanSettings/staticIPSettings",
     "#fhId_StaticDhcpLists", "静态 DHCP 列表可见"),
    ("lan", "INTL-LAN-SMK-002", "默认路由页面可访问",
     "spa", None, "/network/lanSettings/defaultRoute",
     "#fhId_DefaultConnectionService", "默认连接服务控件可见"),
    ("lan", "INTL-LAN-SMK-003", "静态路由页面可访问（静态路由列表）",
     "spa", None, "/network/lanSettings/staticRoute",
     "#fhId_StaticRouterLists", "静态路由列表可见"),
    # --- wan ---
    ("wan", "INTL-WAN-SMK-001", "IPTV 设置页面可访问",
     "spa", None, "/network/broadBandSettings/iptvSettings",
     "#fhId_ProxyEnable", "IGMP Proxy 控件可见"),
    # --- voip ---
    ("voip", "INTL-VOIP-SMK-001", "VoIP 呼叫服务页面可访问（回声消除等开关）",
     "spa", None, "/network/voipSettings/voipCallService",
     "#fhId_EchoCancellationEnableEnable", "回声消除使能控件可见"),
    ("voip", "INTL-VOIP-SMK-002", "VoIP 媒体编码页面可访问（编码端口表）",
     "spa", None, "/network/voipSettings/voipMediaCoding",
     "#fhId_PortTable", "编码端口表可见"),
    ("voip", "INTL-VOIP-SMK-003", "VoIP 定时器页面可访问（拨号定时器配置）",
     "spa", None, "/network/voipSettings/voipTimer",
     "#fhId_StartDigitTimer", "首位数定时器控件可见"),
    ("voip", "INTL-VOIP-SMK-004", "VoIP 高级设置页面可访问（传真模式等）",
     "spa", None, "/network/voipSettings/voipAdvanced",
     "#fhId_FaxMode", "传真模式控件可见"),
    # --- firewall ---
    ("firewall", "INTL-FIREWALL-SMK-001", "IP 过滤页面可访问（IPv4/IPv6 规则列表）",
     "spa", None, "/security/firewall/ipFilter",
     "#fhId_firewall_white_v4", "IPv4 过滤规则区可见"),
    ("firewall", "INTL-FIREWALL-SMK-002", "DHCP 过滤页面可访问",
     "spa", None, "/security/firewall/dhcpFilter",
     "#fhId_firewall_white", "DHCP 过滤规则区可见"),
    ("firewall", "INTL-FIREWALL-SMK-003", "URL 过滤页面可访问",
     "spa", None, "/security/firewall/urlFilter",
     "#fhId_firewall_white", "URL 过滤规则区可见"),
    ("firewall", "INTL-FIREWALL-SMK-004", "端口扫描防护页面可访问",
     "spa", None, "/security/firewall/portScan",
     "#fhId_anti_port_scan_enable", "端口扫描防护开关可见"),
    ("firewall", "INTL-FIREWALL-SMK-005", "MAC 过滤页面可访问",
     "spa", None, "/security/firewall/macFilter",
     "#fhId_firewall_enable", "MAC 过滤使能控件可见"),
    ("firewall", "INTL-FIREWALL-SMK-006", "ACL 设置页面可访问",
     "spa", None, "/security/firewall/aclSettings",
     "#fhId_firewall_enable", "ACL 使能控件可见"),
    # --- web ---
    ("web", "INTL-WEB-SMK-001", "Web 服务端口页面可访问",
     "spa", None, "/security/web/webPort",
     "#fhId_WebServicePort", "Web 服务端口控件可见"),
    # --- nat ---
    ("nat", "INTL-NAT-SMK-001", "NAT 规则页面可访问（NAT 列表）",
     "spa", None, "/application/nat/nat",
     "#fhId_NatList", "NAT 规则列表可见"),
    ("nat", "INTL-NAT-SMK-002", "DMZ 设置页面可访问（DMZ 列表）",
     "spa", None, "/application/nat/dmz",
     "#fhId_DMZLists", "DMZ 列表可见"),
    # --- diag ---
    ("diag", "INTL-DIAG-SMK-001", "Traceroute 诊断页面可访问",
     "spa", None, "/application/diagnose/traceroute",
     "#fhId_Host", "Traceroute 主机输入框可见"),
    # --- account ---
    ("account", "INTL-ACCOUNT-SMK-001", "管理员账户设置页面可访问（密码修改表单）",
     "spa", None, "/management/accountManagement/adminAccount",
     "#fhId_Org_pd", "原密码输入框可见"),
    # --- reboot（设备管理组）---
    ("reboot", "INTL-REBOOT-SMK-001", "恢复出厂设置页面可访问（不触发恢复）",
     "spa", None, "/management/deviceManagement/restoreDefault",
     "#fhId_Restore", "恢复出厂按钮可见"),
    ("reboot", "INTL-REBOOT-SMK-002", "固件升级页面可访问（分片上传界面）",
     "spa", None, "/management/deviceManagement/firmwareUp",
     "#fhId_firmwareup", "固件升级区域可见"),
    ("reboot", "INTL-REBOOT-SMK-003", "配置文件页面可访问（备份/恢复界面）",
     "spa", None, "/management/deviceManagement/configFile",
     "#fhId_ConfigFileBackup", "配置备份区域可见"),
    # --- help ---
    ("help", "INTL-HELP-SMK-001", "接口与指示灯说明页可访问",
     "spa", None, "/help/userManual/interfaceAndIndicators",
     ".el-table", "说明表格可见"),
    ("help", "INTL-HELP-SMK-002", "无线操作说明页可访问",
     "spa", None, "/help/userManual/wirelessOperationDescription",
     ".main_div", "说明内容区可见"),
]

LOGIN_STEPS = [
    {"action": "real.navigate", "path": "/login.html", "desc": "访问登录页"},
    {"action": "real.login", "desc": "管理员登录"},
]

def build_case(fname, cid, title, mode, menu, route, selector, desc):
    steps = list(LOGIN_STEPS)
    if mode == "menu":
        steps.append({"action": "real.click_menu", "l1": menu[0], "l2": menu[1],
                      "desc": "通过菜单进入目标分组"})
        steps.append({"action": "real.wait", "ms": "2000", "desc": "等待页面渲染"})
    else:
        steps.append({"action": "real.navigate_spa", "route": route, "desc": "直达目标页面路由"})
    steps.append({"action": "real.assert_url_contains", "substring": route.split("/")[-1],
                  "desc": "URL 停留在目标页面"})
    steps.append({"action": "real.assert_visible", "selector": selector, "desc": desc})
    steps.append({"action": "real.screenshot", "name": cid, "desc": "截图留证"})
    return {
        "id": cid,
        "title": title,
        "priority": "P1",
        "tags": ["suite:smoke", "type:positive", "module:" + fname, "\u4e13\u9879:query"],
        "precondition": "设备已上电，管理员可正常登录，INTL 基线运营商",
        "steps": steps,
    }

def main():
    by_file = {}
    for item in PLAN:
        fname, cid, title, mode, menu, route, selector, desc = item
        case = build_case(fname, cid, title, mode, menu, route, selector, desc)
        by_file.setdefault(fname, []).append(case)

    total = 0
    for fname, cases in by_file.items():
        path = os.path.join(CASES_DIR, fname + '.json')
        data = json.load(open(path, encoding='utf-8'))
        # ID 冲突检查
        exist = {c.get('id') for c in data}
        dup = [c['id'] for c in cases if c['id'] in exist]
        if dup:
            raise SystemExit(f"ID 冲突: {fname}: {dup}")
        data.extend(cases)
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write('\n')
        total += len(cases)
        print(f"{fname}.json +{len(cases)} -> {len(data)} cases")

    print(f"\n共追加 {total} 条 P0 smoke 用例")

if __name__ == "__main__":
    main()
