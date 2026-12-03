# -*- coding: utf-8 -*-
"""提取缺口叶子页面的核心元素 id 与页面特征。"""
import os, re

UI = r'\\10.96.166.72\zhangbin2311\product_common\product_common_intl\netmgr\web\web\UI\INTL\fiberweb\html_new_ui'

# 缺口叶子: (模块, 叶子组件名, 路由)
GAPS = [
    ("status", "opticalInfo", "/status/interfaceStatus/opticalInfo"),
    ("status", "wanStatus", "/status/interfaceStatus/wanStatus"),
    ("status", "ethPorts", "/status/interfaceStatus/ethPorts"),
    ("status", "wifiStatus", "/status/interfaceStatus/wifiStatus"),
    ("status", "voipStatus", "/status/interfaceStatus/voipStatus"),
    ("status", "lanStatus", "/status/deviceInfo/lanStatus"),
    ("status", "wifiCoverage", "/status/networkTopology/wifiCoverage"),
    ("wifi", "wifiRadio", "/network/wifiSettings/wifiRadio"),
    ("wifi", "bandSteering", "/network/wifiSettings/bandSteering"),
    ("wifi", "wps", "/network/wifiSettings/wps"),
    ("lan", "staticIPSettings", "/network/lanSettings/staticIPSettings"),
    ("lan", "defaultRoute", "/network/lanSettings/defaultRoute"),
    ("lan", "staticRoute", "/network/lanSettings/staticRoute"),
    ("wan", "iptvSettings", "/network/broadBandSettings/iptvSettings"),
    ("voip", "voipCallService", "/network/voipSettings/voipCallService"),
    ("voip", "voipMediaCoding", "/network/voipSettings/voipMediaCoding"),
    ("voip", "voipTimer", "/network/voipSettings/voipTimer"),
    ("voip", "voipAdvanced", "/network/voipSettings/voipAdvanced"),
    ("firewall", "ipFilter", "/security/firewall/ipFilter"),
    ("firewall", "dhcpFilter", "/security/firewall/dhcpFilter"),
    ("firewall", "urlFilter", "/security/firewall/urlFilter"),
    ("firewall", "portScan", "/security/firewall/portScan"),
    ("firewall", "macFilter", "/security/firewall/macFilter"),
    ("firewall", "aclSettings", "/security/firewall/aclSettings"),
    ("web", "webPort", "/security/web/webPort"),
    ("nat", "nat", "/application/nat/nat"),
    ("nat", "dmz", "/application/nat/dmz"),
    ("diag", "traceroute", "/application/diagnose/traceroute"),
    ("account", "adminAccount", "/management/accountManagement/adminAccount"),
    ("reboot", "restoreDefault", "/management/deviceManagement/restoreDefault"),
    ("reboot", "firmwareUp", "/management/deviceManagement/firmwareUp"),
    ("reboot", "configFile", "/management/deviceManagement/configFile"),
    ("help", "interfaceAndIndicators", "/help/userManual/interfaceAndIndicators"),
    ("help", "wirelessOperationDescription", "/help/userManual/wirelessOperationDescription"),
]

for mod, comp, route in GAPS:
    p = os.path.join(UI, 'src', 'content', 'pages', comp + '.js')
    if not os.path.exists(p):
        print(f"{mod}\t{comp}\t{route}\t<JS-NOT-FOUND>")
        continue
    text = open(p, encoding='utf-8').read()
    ids = re.findall(r"setItemId\(\s*\\?['\"]([^'\\\"]+)\\?['\"]", text)
    # 页面标题/表格特征
    titles = re.findall(r"class=[\"']main_item_title[\"'][^>]*>", text)
    has_table = ('el-table' in text)
    print(f"{mod}\t{comp}\t{route}\tids={','.join(ids[:3])}\ttable={has_table}")
