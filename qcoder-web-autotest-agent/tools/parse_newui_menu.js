/**
 * 解析 html_new_ui menudata.js 得到运行时裁剪后的菜单树（L1 -> L2 -> L3 叶子）。
 *
 * 用法: node tools/parse_newui_menu.js [menudata.js 路径]
 * 输出: JSON 到 stdout（UTF-8），结构:
 *   [{ l1: 'network', l2: 'wifiSettings', leaf: 'wifiBasic',
 *      path: '/network/wifiSettings/wifiBasic', component: 'content/pages/wifiBasic',
 *      isFirst: true }]
 *
 * g_device_data 按 INTL 基线 HG6142HT 管理员视角 mock：
 *   operator_name=INTL、user=2、wifi=1、wifi5=1、pots_num=1、usb_num=1、
 *   MLOEnable=0、devicetype=HG6142HT、WorkMode=route、onu_type=1、
 *   support_mesh=1、self_mesh=0、meshEnble=0、wifi_cap=1、wifi5_cap=1。
 */
"use strict";
const fs = require("fs");
const vm = require("vm");

const MENUDATA = process.argv[2] ||
    String.raw`\\10.96.166.72\zhangbin2311\product_common\product_common_intl\netmgr\web\web\UI\INTL\fiberweb\html_new_ui\src\menu\menudata.js`;
const OUT_JSON = process.argv[3] ||
    require("path").join(__dirname, "newui_menu_tree.json");

const g_device_data = {
    operator_name: "INTL",
    user: "2",
    wifi: 1,
    wifi5: 1,
    pots_num: 1,
    usb_num: 1,
    MLOEnable: "0",
    devicetype: "HG6142HT",
    WorkMode: "route",
    onu_type: "1",
    support_mesh: 1,
    self_mesh: 0,
    meshEnble: 0,
    wifi_cap: 1,
    wifi5_cap: 1,
    fttr_type: "0",
    area_code: "0",
    multi_uplink_flag: 0,
    userEnable: 1,
};

const sandbox = {
    g_device_data,
    require: function () { return function () {}; },
    console: console,
    __menu: null,
};
sandbox.global = sandbox;
vm.createContext(sandbox);

const code = fs.readFileSync(MENUDATA, "utf-8");
// 执行 menudata.js：其末尾 define(["exports"], cb) 会调用全局 define；
// 注入捕获版 define：cb 执行完（exports.default = 裁剪后菜单）后取出结果。
vm.runInContext(
    "define = function(deps, cb){ var e = {}; cb(e); globalThis.__menu = e.default || null; }; " + code,
    sandbox
);

const menu = sandbox.__menu;
if (!menu || !Array.isArray(menu)) {
    console.error("FAIL: menu not captured, menu=", typeof menu);
    process.exit(1);
}

const out = [];
for (const l1 of menu) {
    const l1Title = l1.meta && l1.meta.title;
    const l1Path = typeof l1.path === "string" ? l1.path : "";
    // L1 自身也是叶子（无 children，如 /home）
    if (!l1.children || !l1.children.length) {
        out.push({
            l1: l1Title, l2: null, leaf: l1Title,
            path: l1Path, component: (l1.component && l1.component.__component) || null,
            isFirst: true,
        });
        continue;
    }
    for (const l2 of l1.children) {
        const l2Title = l2.meta && l2.meta.title;
        if (!l2.children || !l2.children.length) {
            out.push({
                l1: l1Title, l2: l2Title, leaf: l2Title,
                path: typeof l2.path === "string" ? l2.path : "",
                component: (l2.component && l2.component.__component) || null,
                isFirst: true,
            });
            continue;
        }
        l2.children.forEach((leaf, idx) => {
            out.push({
                l1: l1Title, l2: l2Title,
                leaf: leaf.meta && leaf.meta.title,
                path: typeof leaf.path === "string" ? leaf.path : "",
                component: (leaf.component && leaf.component.__component) || null,
                isFirst: idx === 0,
            });
        });
    }
}
process.stdout.write("menu leaves: " + out.length + "\n");
fs.writeFileSync(OUT_JSON, JSON.stringify(out, null, 1), "utf-8");
