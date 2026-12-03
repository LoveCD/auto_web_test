# -*- coding: utf-8 -*-
"""校验计划选择器在页面源码中的出现次数，标记可能的重复 id。"""
import os, re

UI = r'\\10.96.166.72\zhangbin2311\product_common\product_common_intl\netmgr\web\web\UI\INTL\fiberweb\html_new_ui'

# (组件, 选择器参数) —— 与 gen_p0_smoke.py 的选择器对应
CHECKS = [
    ("opticalInfo", "opticalInfo"),
    ("wanStatus", "wanInfo"),
    ("ethPorts", "lanCountInfo"),
    ("wifiStatus", "wifiInfo"),
    ("voipStatus", "voipInfo"),
    ("lanStatus", "lanStatusInfo"),
    ("wifiCoverage", "NeighborLists"),
    ("wifiRadio", "Enable"),
    ("wifiRadio", "2G"),
    ("bandSteering", "Enable"),
    ("wps", "selSSID"),
    ("staticIPSettings", "StaticDhcpLists"),
    ("defaultRoute", "DefaultConnectionService"),
    ("staticRoute", "StaticRouterLists"),
    ("iptvSettings", "ProxyEnable"),
    ("voipCallService", "EchoCancellationEnableEnable"),
    ("voipMediaCoding", "PortTable"),
    ("voipTimer", "StartDigitTimer"),
    ("voipAdvanced", "FaxMode"),
    ("ipFilter", "firewall_white_v4"),
    ("ipFilter", "IPv4"),
    ("dhcpFilter", "firewall_white"),
    ("urlFilter", "firewall_white"),
    ("portScan", "anti_port_scan_enable"),
    ("macFilter", "firewall_enable"),
    ("macFilter", "IPv4"),
    ("aclSettings", "firewall_enable"),
    ("aclSettings", "IPv4"),
    ("webPort", "WebServicePort"),
    ("nat", "NatList"),
    ("dmz", "DMZLists"),
    ("traceroute", "Host"),
    ("adminAccount", "Org_pd"),
    ("restoreDefault", "Restore"),
    ("firmwareUp", "firmwareup"),
    ("configFile", "ConfigFileBackup"),
    ("wifiStatus", "2G"),
]

for comp, param in CHECKS:
    p = os.path.join(UI, 'src', 'content', 'pages', comp + '.js')
    if not os.path.exists(p):
        print(f"{comp}\t{param}\t<JS-NOT-FOUND>")
        continue
    text = open(p, encoding='utf-8').read()
    n = len(re.findall(r"setItemId\(\s*\\?['\"]" + re.escape(param) + r"\\?['\"]", text))
    flag = 'OK' if n == 1 else ('DUP!' if n > 1 else 'MISSING!')
    print(f"{comp}\t{param}\tcount={n}\t{flag}")
