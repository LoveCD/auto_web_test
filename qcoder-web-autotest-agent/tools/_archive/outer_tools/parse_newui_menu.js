// 解析 html_new_ui menudata.js：在 Node VM 中执行，提取菜单树
// 用法: node parse_newui_menu.js > newui_menu_tree.txt
const fs = require('fs');
const vm = require('vm');

const SRC = String.raw`\\10.96.166.72\zhangbin2311\product_common\product_common_intl\netmgr\web\web\UI\INTL\fiberweb\html_new_ui\src\menu\menudata.js`;

const code = fs.readFileSync(SRC, 'utf8').replace(
  /var getRoute = function\(componentName\) \{[\s\S]*?\n\}/,
  "var getRoute = function(componentName) {\n        var f = function(resolve) { require([componentName], resolve); };\n        f.__componentName = componentName;\n        return f;\n    }"
);
const ctx = {
  // HG6142HT 国际版真机参数（双频 WiFi6 + VOIP + USB，路由模式，非 MLO/FTTR/mesh）
  g_device_data: {
    operator_name: 'INTL',
    user: '2',
    onu_type: '1',
    wifi: 1, wifi5: 1,
    wifi_cap: 1, wifi5_cap: 1,
    devicetype: 'HG6142HT',
    MLOEnable: '0',
    fttr_type: '',
    meshEnble: '0', self_mesh: '0', support_mesh: 0,
    pots_num: 1,
    usb_num: 1,
    multi_uplink_flag: 0,
    WorkMode: 'route',
    area_code: '',
    userEnable: 1,
  },
  require: () => () => {},
  define: (deps, factory) => {
    const exports = {};
    factory(exports);
    Object.assign(globalThis, exports);
  },
  console: console,
};
vm.createContext(ctx);
vm.runInContext(code + '\n;globalThis.__menu = meunDefault;', ctx);

function compOf(node) {
  if (!node.component) return '';
  if (node.component.__componentName) return node.component.__componentName.replace('content/pages/', '');
  try {
    const s = node.component.toString();
    const m = s.match(/content\/pages\/([\w]+)/);
    return m ? m[1] : s;
  } catch (e) { return ''; }
}

function resolvePath(node) {
  try { return typeof node.path === 'function' ? node.path() : (node.path || ''); }
  catch (e) { return ''; }
}

function titleOf(node) {
  return (node.meta && node.meta.title) || '';
}

function walk(nodes, depth, l1, l2) {
  for (const n of nodes || []) {
    const t = titleOf(n);
    const p = resolvePath(n);
    const c = compOf(n);
    const cur1 = depth === 0 ? t : l1;
    const cur2 = depth === 1 ? t : l2;
    if (c) {
      console.log([cur1, cur2, t, p, c].join('\t'));
    } else {
      console.log([cur1, cur2, t, p, '---'].join('\t'));
    }
    if (n.children) walk(n.children, depth + 1, cur1, cur2);
  }
}

walk(ctx.__menu, 0, '', '');
