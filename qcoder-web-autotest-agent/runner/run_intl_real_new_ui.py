#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""INTL 国际版真机 E2E 测试执行器 —— 新 UI（SPA）专用
目标设备: HG6142HT / HG6163FC1 等国际版网关（login.html 独立登录页 + main.html#/... SPA，ElementUI）
用例目录: operators/intl/cases/real/new_ui/（按 L3 叶子页面拆分，55 个页面文件）

用法:
  python runner/run_intl_real_new_ui.py --suite login|wan|status|reboot|all [--scheme <协议>] [--headful] [--out DIR]
  --scheme 支持自然语言描述是否走 HTTPS/HTTP，如 "https加密访问"、"http明文"、"自动探测"；
           默认 auto：自动探测设备可达协议（HTTPS 优先，自签证书自动忽略校验）。

老 UI（HTML 多页版）用例请使用独立执行器: runner/run_intl_real_html.py
"""
import argparse
import json
import os
import re
import time
from datetime import datetime

from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys
sys.path.insert(0, ROOT)

from core.config import load_dotenv, resolve_env_value  # noqa: E402

load_dotenv()  # 从工程根 .env 注入 QCT_INTL_* 等凭据（.env 不入库）

BASE_URL = os.environ.get("QCT_INTL_BASE_URL", "http://192.168.1.1")
ADMIN_USER = os.environ.get("QCT_INTL_ADMIN_USER", "admin")
ADMIN_PASS = os.environ.get("QCT_INTL_ADMIN_PASS", "")  # 无默认值：缺失即空串
USER_USER = os.environ.get("QCT_INTL_USER_USER", "user")
USER_PASS = os.environ.get("QCT_INTL_USER_PASS", "")    # 同上，真机登录前须在 .env 配置

# 会话复用（默认开，--no-reuse-session 关闭）：只对「声明了复用语义」的用例生效
# —— 即首个步骤为 real.ensure_login 的用例。若本次执行范围里存在这类用例，run 开始
# 先登录一次并存 storage_state，这些用例的 context 注入该存档 → 整个 run 只登录一次。
# 未声明复用语义的用例（未登录拦截、登录流程、错误密码等）不注入会话，行为与改动前
# 完全一致，避免把「已认证」偷偷带进本来就该处于未登录态的用例。
SESSION_REUSE = True

# ---------- 提速模式（--fast）----------
# new_ui（SPA）页面固定的「睡等」占比很高（navigate/navigate_spa 固定 2.5s、
# click_menu 固定 1.2+2.0+2.0s、login 固定 3.0s，每条用例合计约 8~10s 纯等待）。
# --fast 把这些固定等待改为「就绪轮询」：等到页面/控件真正就绪即返回，
# 未就绪才等到超时上限。语义不变（等的是同一件事），只是不再盲等固定时长。
# 机制与老 UI 执行器 run_intl_real_html.py 的 --fast 同源（真机已验证）。
FAST_MODE = False       # --fast 开启
WAIT_SCALE = 1.0        # 用例内 real.wait 的时长系数（--fast 默认 0.5）
FAST_POLL_MS = 150      # 就绪轮询间隔

# L2 菜单 id → 默认首叶子 hash 路由（深链直达用；--fast 下菜单点击合并为一次 goto）。
# 取自 tools/newui_menu_tree.json 的 isFirst 叶子（Node VM 解析 menudata.js 的产物），
# 与 new_ui 菜单点击进入的默认子页一致；深链落地不符时自动回退菜单点击，零风险。
L2_DEFAULT_ROUTE = {
    'FAQs': '/help/FAQs/FAQs',
    'accountManagement': '/management/accountManagement/userAccount',
    'authentication': '/network/authentication/OLTAuthentication',
    'broadBandSettings': '/network/broadBandSettings/internetSettings',
    'ddns': '/application/ddns/ddns',
    'ddos': '/security/ddos/ddos',
    'deviceInfo': '/status/deviceInfo/deviceInfo',
    'deviceManagement': '/management/deviceManagement/rebootDevice',
    'diagnose': '/application/diagnose/ping',
    'firewall': '/security/firewall/firewallControl',
    'interfaceStatus': '/status/interfaceStatus/opticalInfo',
    'lanSettings': '/network/lanSettings/lanSettings',
    'log': '/management/log/logView',
    'mediaShare': '/application/mediaShare/ftp',
    'nat': '/application/nat/portMapping',
    'networkTiming': '/application/networkTiming/ntp',
    'networkTopology': '/status/networkTopology/clientList',
    'remoteManagement': '/network/remoteManagement/acsServer',
    'routeSettings': '/network/routeSettings/policyRouteConfig',
    'upnp': '/application/upnp/upnp',
    'userManual': '/help/userManual/productIntroduction',
    'voipSettings': '/network/voipSettings/voipBasic',
    'vpn': '/application/vpn/vpn',
    'web': '/security/web/https',
    'wifiSettings': '/network/wifiSettings/wifiBasic',
}


def _ms(value):
    """按 WAIT_SCALE 折算用例内的固定等待时长（下限 100ms）。"""
    try:
        return max(100, int(int(value) * WAIT_SCALE))
    except (TypeError, ValueError):
        return 100


def route_from_menu(l1, l2, l3):
    """由菜单 id 推导 hash SPA 路由（--fast 深链直达用）。

    new_ui 菜单只渲染 L1/L2 两级，L2 点击进入默认首叶子；L3 为页面内叶子路由
    （reboot 等少数用例显式写了 l3）。带 l3 时按同源命名规律推导：
    fhId_management_L1 / fhId_deviceManagement_L2 / fhId_rebootDevice_L3
    → /management/deviceManagement/rebootDevice。推导失败返回 None，
    调用方保持原菜单点击不变。
    """
    def _clean(x, suffix):
        x = (x or "").strip()
        if x.startswith("fhId_"):
            x = x[len("fhId_"):]
        if suffix and x.endswith(suffix):
            x = x[:-len(suffix)]
        return x

    l2name = _clean(l2, "_L2")
    if l3:
        parts = [_clean(l1, "_L1"), l2name, _clean(l3, "_L3")]
        if not all(parts):
            return None
        return "/" + "/".join(parts)
    if l2name in L2_DEFAULT_ROUTE:
        return L2_DEFAULT_ROUTE[l2name]
    return None


# ---------- 访问协议（HTTP/HTTPS）选择：支持自然语言描述 ----------
def set_base_url(url):
    """运行期更新模块级 BASE_URL（SPA 路由/登录页跳转均引用它）"""
    global BASE_URL
    BASE_URL = url.rstrip("/")


def parse_scheme(text):
    """自然语言解析访问协议: 返回 'https' | 'http' | 'auto'

    支持: "https" / "https加密" / "安全" / "tls" / "ssl" -> https
          "http" / "明文" / "不加密" / "非加密"          -> http
          "自动" / "auto" / "都支持" / 空                -> auto（探测，HTTPS 优先）
    """
    if not text:
        return "auto"
    t = str(text).strip().lower()
    if not t:
        return "auto"
    if any(k in t for k in ("auto", "自动", "都支持", "都可以", "both", "探测")):
        return "auto"
    # https 关键词先判（避免 'http' 子串误命中 'https'）
    if any(k in t for k in ("https", "加密", "安全", "tls", "ssl", "证书")):
        return "https"
    if any(k in t for k in ("http", "明文", "不加密", "非加密", "普通")):
        return "http"
    return "auto"


def probe_scheme(host):
    """探测设备实际可达协议：HTTPS 优先（自签证书忽略校验），失败回退 HTTP"""
    import ssl
    import urllib.request
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    for scheme in ("https", "http"):
        try:
            req = urllib.request.Request(f"{scheme}://{host}/login.html", method="GET")
            resp = urllib.request.urlopen(req, timeout=6, context=ctx if scheme == "https" else None)
            if resp.status in (200, 301, 302, 401, 403):
                return scheme
        except Exception:
            continue
    return None


def resolve_base_url(scheme_text):
    """按自然语言协议描述解析最终 BASE_URL；auto 时自动探测"""
    m = re.match(r"^(?:https?://)?([^/]+)", BASE_URL)
    host = m.group(1) if m else "192.168.1.1"
    scheme = parse_scheme(scheme_text)
    if scheme == "auto":
        detected = probe_scheme(host)
        if not detected:
            print("[WARN] 自动探测失败（HTTPS/HTTP 均不可达），回退 HTTP")
            detected = "http"
        scheme = detected
        print(f"[SCHEME] 自动探测: 使用 {scheme.upper()} 访问 {host}")
    else:
        print(f"[SCHEME] 指定协议: 使用 {scheme.upper()} 访问 {host}")
    set_base_url(f"{scheme}://{host}")
    return BASE_URL


SEL = json.load(open(os.path.join(ROOT, "operators", "intl", "selectors_real.json"), encoding="utf-8"))


def resolve_sel(key):
    """支持 'login.username' 或原始 CSS 选择器"""
    if key.startswith(("#", ".", "[", ":")):
        return key
    parts = key.split(".")
    node = SEL
    for p in parts:
        if isinstance(node, dict) and p in node:
            node = node[p]
        else:
            return None
    return node if isinstance(node, str) else None


class IntlSession:
    def __init__(self, page, out_dir):
        self.page = page
        self.out_dir = out_dir
        self._dialogs = []
        self._unauthorized = False
        page.on("dialog", lambda d: (self._dialogs.append(d.message), d.accept()))
        page.on("response", self._on_response)

    def _on_response(self, resp):
        if resp.status in (401, 403):
            self._unauthorized = True

    # ---------- 基础操作 ----------
    def _wait_visible(self, selector, timeout_ms=6000):
        """就绪轮询：等选择器可见即返回（--fast 用于替代固定睡等）。"""
        selector = resolve_sel(selector) or selector
        deadline = time.time() + timeout_ms / 1000.0
        while time.time() < deadline:
            try:
                if self.page.locator(selector).first.is_visible():
                    return True
            except Exception:
                pass
            self.page.wait_for_timeout(FAST_POLL_MS)
        return False

    def _wait_until(self, predicate, timeout_ms=3000, poll_ms=FAST_POLL_MS):
        """轮询直到 predicate() 为真或超时，返回是否命中。

        用于把「点击后盲等 N ms 再校验」改为「校验命中即返回」——
        语义完全一致（仍然校验最终状态），只是不再死等固定时长。
        """
        deadline = time.time() + timeout_ms / 1000.0
        while True:
            try:
                if predicate():
                    return True
            except Exception:
                pass
            if time.time() >= deadline:
                return False
            self.page.wait_for_timeout(poll_ms)

    _READY_JS = """() => {
        const mask = Array.from(document.querySelectorAll('.el-loading-mask'))
            .some(m => m.getBoundingClientRect().width > 0);
        if (mask) return false;
        const forms = Array.from(document.querySelectorAll('.el-form'))
            .filter(f => f.getBoundingClientRect().width > 0);
        return forms.length > 0;
    }"""

    def _wait_ready(self, timeout_ms=8000):
        """就绪轮询：等目标页表单渲染完成且 loading 遮罩消失。

        超时不算失败（部分页面无 el-form，如列表页），交由后续断言的轮询兜底。
        """
        deadline = time.time() + timeout_ms / 1000.0
        while time.time() < deadline:
            try:
                if self.page.evaluate(self._READY_JS):
                    return True
            except Exception:
                pass
            self.page.wait_for_timeout(FAST_POLL_MS)
        return False

    _LOADING_MASK_JS = """() => Array.from(document.querySelectorAll('.el-loading-mask'))
        .some(m => m.getBoundingClientRect().width > 0)"""

    def _wait_page_loaded(self, timeout_ms=8000, observe_ms=600, quiet_ms=300):
        """等目标页「首屏数据落地」——比 _wait_ready 可靠的就绪信号。

        与老 UI 执行器同源（真机验证过）：页面在 created() 里 openLoading()、
        数据回调开头 closeLoading()。而 _READY_JS 要求存在可见的 .el-form——
        部分页面唯一表单是 Add 表单、默认 v-show 隐藏，_wait_ready 永远等不到
        会白等到超时。

        判据：遮罩出现 → 消失并静默 quiet_ms（多段数据请求会重置静默计时）。
        观察窗内始终未见遮罩（少数页面未用 openLoading）时，退回原有
        「等 .el-form 渲染（最多 2s）」的旧行为兜底，不做无遮罩的长盲等。
        """
        t0 = time.time()
        deadline = t0 + timeout_ms / 1000.0
        seen = False
        quiet_since = None
        while time.time() < deadline:
            try:
                masking = bool(self.page.evaluate(self._LOADING_MASK_JS))
            except Exception:
                masking = False
            if masking:
                seen, quiet_since = True, None
            elif seen:
                if quiet_since is None:
                    quiet_since = time.time()
                elif (time.time() - quiet_since) * 1000 >= quiet_ms:
                    return True
            elif (time.time() - t0) * 1000 >= observe_ms:
                break  # 该页未使用 loading 遮罩 → 走旧兜底
            self.page.wait_for_timeout(FAST_POLL_MS)
        if not seen:
            return self._wait_ready(2000)
        return False

    def navigate(self, path):
        url = BASE_URL if path in ("/", "") else BASE_URL + path
        self.page.goto(url, timeout=20000, wait_until="domcontentloaded")
        if FAST_MODE:
            # 登录页等表单出现；其余页面等表单就绪（免盲等 2.5s）
            if "login.html" in url:
                self._wait_visible("#user_name", 6000)
            else:
                self._wait_ready(6000)
        else:
            self.page.wait_for_timeout(2500)

    def navigate_spa(self, route):
        self.page.goto(f"{BASE_URL}/main.html#{route}", timeout=20000, wait_until="domcontentloaded")
        if FAST_MODE:
            self._wait_page_loaded(6000, observe_ms=2500)
        else:
            self.page.wait_for_timeout(2500)

    def click_menu(self, l1=None, l2=None, l3=None):
        if l1:
            self.page.click(f"#{l1}", timeout=8000)
            if FAST_MODE:
                # 一级菜单展开后等二级项可点（未给 l2 则短等）
                if l2:
                    self._wait_visible(f"#{l2}", 3000)
                else:
                    self.page.wait_for_timeout(FAST_POLL_MS)
            else:
                self.page.wait_for_timeout(1200)
        if l2:
            self.page.click(f"#{l2}", timeout=8000)
            if FAST_MODE:
                if l3:
                    self._wait_visible(f"#{l3}", 3000)
                else:
                    # 二级菜单（无 l3）落到的默认子页同样要等首屏数据落地
                    self._wait_page_loaded(8000)
            else:
                self.page.wait_for_timeout(2000)
        if l3:
            self.page.click(f"#{l3}", timeout=8000)
            if FAST_MODE:
                self._wait_page_loaded(8000)
            else:
                self.page.wait_for_timeout(2000)

    def fill(self, selector, value):
        sel = resolve_sel(selector) or selector
        loc = self.page.locator(sel)
        loc.wait_for(state="visible", timeout=8000)
        loc.fill(resolve_env_value(value))

    def click(self, selector):
        sel = resolve_sel(selector) or selector
        loc = self.page.locator(sel)
        loc.wait_for(state="visible", timeout=8000)
        loc.click()

    def wait(self, ms):
        self.page.wait_for_timeout(_ms(ms))

    # ---------- 登录/登出 ----------
    # 会话复用：run 开始时登录一次并存 storage_state，其余用例以该状态建 context，
    # 免去每条用例重复走登录表单（会话失效时 ensure_login 会自动重登并刷新存档）。
    _STATE_PATH = None

    def _save_session_state(self):
        """登录成功后刷新会话存档。

        作用有二：① 首次登录后立即建立存档，后续用例即可复用（不必再逐条登录）；
        ② 会话被登出类用例销毁后，下一次重登写回新存档，避免后续用例拿到失效 cookie。
        仅在登录成功时调用（expect=False 的负向登录不会污染存档）。
        """
        if not (SESSION_REUSE and IntlSession._STATE_PATH):
            return
        try:
            self.page.context.storage_state(path=IntlSession._STATE_PATH)
        except Exception:
            pass

    def ensure_login(self):
        """确保当前 context 已登录：会话有效则直达主页，失效则完整登录一次。"""
        self.page.goto(f"{BASE_URL}/main.html", timeout=20000, wait_until="domcontentloaded")
        if FAST_MODE:
            self._wait_page_loaded(6000)
        else:
            self.page.wait_for_timeout(2500)
        if "/login.html" in self.page.url:
            self.page.goto(f"{BASE_URL}/login.html", timeout=20000, wait_until="domcontentloaded")
            if FAST_MODE:
                self._wait_visible("#user_name", 6000)
            else:
                self.page.wait_for_timeout(2000)
            # 会话曾被登出销毁：重登由 login() 内部写回新存档，保证后续用例仍可复用
            self.login()
        return True

    def open_page(self, route, l1=None, l2=None, l3=None):
        """深链直达目标页：一次 goto 取代「进主页 + 菜单点击」（--fast 自动合并产物）。

        new_ui 是 hash SPA，路由 #/network/wifiSettings/wifiBasic 可直接挂载目标页。
        落地路由与预期不符或页面未就绪时，自动回退到原菜单点击，保证与既有链路
        语义一致、不会因深链失效而误判。
        """
        self.page.goto(f"{BASE_URL}/main.html#{route}", timeout=20000, wait_until="domcontentloaded")
        ready = self._wait_page_loaded(6000, observe_ms=2500)
        if "/login.html" in self.page.url:
            # 会话被登出类用例销毁：完整登录一次（login() 内部写回新存档），再深链
            self.page.goto(f"{BASE_URL}/login.html", timeout=20000, wait_until="domcontentloaded")
            self._wait_visible("#user_name", 6000)
            self.login()
            self.page.goto(f"{BASE_URL}/main.html#{route}", timeout=20000,
                           wait_until="domcontentloaded")
            ready = self._wait_page_loaded(6000, observe_ms=2500)
        landed = (self.page.url.split("#")[-1] or "").rstrip("/")
        if ready and landed == route.rstrip("/"):
            return True
        print(f"[fast] 深链 {route} 未按预期落地（实际 {landed}，就绪={ready}），回退菜单点击")
        self.click_menu(l1, l2, l3)
        return True

    def login(self, role="admin", expect=True):
        username = ADMIN_USER if role == "admin" else USER_USER
        password = ADMIN_PASS if role == "admin" else USER_PASS
        self.page.fill("#user_name", username)
        self.page.fill("#loginpp", password)
        self.page.click("#login_btn")
        # --fast：直接等跳转完成（wait_for_url 命中即返回），不先盲等 3s
        if not FAST_MODE:
            self.page.wait_for_timeout(3000)
        if expect:
            self.page.wait_for_url(re.compile(r"main\.html#/"), timeout=15000)
            self._save_session_state()
            return True
        else:
            return "/login.html" in self.page.url

    def logout(self):
        try:
            self.page.click(".el-dropdown-link.header_admin", timeout=8000)
            self.page.wait_for_timeout(1000)
            self.page.click("#fhId_logout", timeout=8000)
            self.page.wait_for_timeout(1500)
            # 处理退出确认框
            box = self.page.locator(".el-message-box")
            if box.count() and box.first.is_visible():
                box.locator("button").last.click()
                self.page.wait_for_timeout(2500)
            self.page.wait_for_url(re.compile(r"login\.html"), timeout=15000)
        except Exception:
            self.page.goto(f"{BASE_URL}/login.html", timeout=15000)
            self.page.wait_for_timeout(1500)

    # ---------- 断言 ----------
    def assert_visible(self, selector):
        sel = resolve_sel(selector) or selector
        self.page.locator(sel).wait_for(state="visible", timeout=8000)
        return True

    def assert_hidden(self, selector):
        sel = resolve_sel(selector) or selector
        loc = self.page.locator(sel)
        if loc.count() == 0:
            return True
        try:
            loc.wait_for(state="hidden", timeout=5000)
            return True
        except PWTimeout:
            return False

    def assert_url_contains(self, substring):
        self.page.wait_for_url(re.compile(re.escape(substring)), timeout=10000)
        return True

    def assert_input_value(self, selector, value):
        sel = resolve_sel(selector) or selector
        loc = self.page.locator(sel)
        loc.wait_for(state="visible", timeout=8000)
        return str(loc.input_value()) == str(value)

    def assert_input_value_not(self, selector, value):
        sel = resolve_sel(selector) or selector
        loc = self.page.locator(sel)
        loc.wait_for(state="visible", timeout=8000)
        return str(loc.input_value()) != str(value)

    def assert_text_contains(self, selector, text):
        sel = resolve_sel(selector) or selector
        loc = self.page.locator(sel)
        loc.wait_for(state="visible", timeout=8000)
        return text in (loc.inner_text() or "")

    def assert_text_not_contains(self, selector, text):
        sel = resolve_sel(selector) or selector
        loc = self.page.locator(sel)
        loc.wait_for(state="visible", timeout=8000)
        return text not in (loc.inner_text() or "")

    def assert_login_error(self):
        err = self.page.locator("#login_error_hint, .login_error_hint")
        err.wait_for(state="visible", timeout=8000)
        return True

    def assert_login_stays(self):
        # 空用户名/空密码等前端校验拦截：停留登录页且错误提示隐藏
        if "/login.html" not in self.page.url:
            return False
        err = self.page.locator("#login_error_hint, .login_error_hint")
        if err.count() == 0:
            return True
        return not err.first.is_visible()

    def assert_element(self, selector):
        return self.assert_visible(selector)

    def assert_page(self, component="main"):
        self.page.locator("#app").wait_for(state="visible", timeout=8000)
        return True

    # ---------- 下拉 ----------
    def select_option(self, selector, option_text):
        sel = resolve_sel(selector) or selector
        loc = self.page.locator(sel)
        loc.wait_for(state="visible", timeout=8000)
        loc.click()
        self.page.wait_for_timeout(800)
        # 用 filter(visible=True) 基于 is_visible() 精确过滤，避免多下拉框页面
        # （如日志页 LogLevel/LogViewLevel 共用下拉面板）匹配到隐藏面板的同名选项
        opt = self.page.locator(".el-select-dropdown__item").filter(has_text=option_text).filter(visible=True)
        opt.first.wait_for(state="visible", timeout=5000)
        opt.first.click()
        self.page.wait_for_timeout(500)
        return True

    def assert_option_present(self, selector, option_text):
        sel = resolve_sel(selector) or selector
        loc = self.page.locator(sel)
        loc.wait_for(state="visible", timeout=8000)
        loc.click()
        self.page.wait_for_timeout(800)
        opts = self.page.locator(".el-select-dropdown__item")
        texts = [o.inner_text().strip() for o in opts.all() if o.is_visible()]
        self.page.keyboard.press("Escape")
        self.page.wait_for_timeout(400)
        return option_text in texts

    # ---------- 确认框 ----------
    def assert_confirm_visible(self, keyword=""):
        box = self.page.locator(".el-message-box")
        box.wait_for(state="visible", timeout=8000)
        if keyword:
            return keyword in (box.inner_text() or "")
        return True

    def click_confirm(self, accept=True):
        box = self.page.locator(".el-message-box")
        box.wait_for(state="visible", timeout=8000)
        btns = box.locator("button")
        if accept:
            btns.last.click()
        else:
            btns.nth(btns.count() - 2).click()
        self.page.wait_for_timeout(1500)
        return True

    def assert_confirm_hidden(self):
        box = self.page.locator(".el-message-box")
        if box.count() == 0:
            return True
        try:
            box.wait_for(state="hidden", timeout=5000)
            return True
        except PWTimeout:
            return False

    # 关闭表单/弹窗对话框（WAN 添加表单等）。
    # 老 UI 的 WAN 添加表单为页面内嵌表单（无 el-dialog），关闭用 #fhId_Cancel；
    # Element UI 弹窗用 .el-dialog__headerbtn/.el-dialog__close；兜底按 Escape。
    def close_dialog(self):
        for sel in ("#fhId_Cancel", ".el-dialog__headerbtn", ".el-dialog__close",
                    ".el-dialog__header-close", ".modal_close", ".close_btn"):
            loc = self.page.locator(sel)
            if loc.count() and loc.first.is_visible():
                loc.first.click()
                self.page.wait_for_timeout(500)
                return True
        self.page.keyboard.press("Escape")
        self.page.wait_for_timeout(500)
        return True

    def close_boxes(self):
        """容错：循环关闭页面上所有残留弹窗/提示（模态遮罩会拦截后续点击）。
        覆盖 Element UI message-box / dialog / message 及常见自定义弹层，
        最多 5 轮直到无可见弹窗。返回是否清干净。"""
        for _ in range(5):
            cleaned = False
            # 1) Element UI 确认框（.el-message-box）：点最后一个按钮（确定/OK）
            boxes = self.page.locator(".el-message-box")
            for i in range(boxes.count()):
                b = boxes.nth(i)
                if b.is_visible():
                    btns = b.locator("button").all()
                    if btns:
                        btns[-1].click()
                        self.page.wait_for_timeout(600)
                        cleaned = True
            if boxes.count() and cleaned:
                continue
            # 2) Element UI 对话框关闭按钮
            for sel in (".el-dialog__headerbtn", ".el-dialog__close", ".el-dialog__header-close"):
                loc = self.page.locator(sel)
                for i in range(loc.count()):
                    el = loc.nth(i)
                    if el.is_visible():
                        el.click()
                        self.page.wait_for_timeout(500)
                        cleaned = True
            if cleaned:
                continue
            # 3) Element UI message 提示（右上角小气泡）关闭
            for sel in (".el-message__closeBtn", ".el-notification__closeBtn"):
                loc = self.page.locator(sel)
                for i in range(loc.count()):
                    el = loc.nth(i)
                    if el.is_visible():
                        el.click()
                        self.page.wait_for_timeout(300)
                        cleaned = True
            if cleaned:
                continue
            # 4) 兜底：Escape 关闭
            any_visible = any(
                self.page.locator(sel).count() and self.page.locator(sel).first.is_visible()
                for sel in (".el-message-box", ".el-dialog", ".el-message", ".modal_mask", ".ui-dialog")
            )
            if any_visible:
                self.page.keyboard.press("Escape")
                self.page.wait_for_timeout(500)
                cleaned = True
            if not cleaned:
                break
        self.page.wait_for_timeout(500)
        return True

    def _find_wan_table(self):
        """定位 WAN 列表数据表格（兼容老 UI 多页版与 SPA 新 UI）。
        SPA 新 UI 用 #fhId_wanTable；老 UI 多页版是两个独立 table，数据表含
        INTERNET/TR069/VOIP 行且行末有 checkbox。"""
        page = self.page
        table = page.locator("#fhId_wanTable")
        if table.count() and table.first.is_visible():
            return table.first
        best = None
        best_score = -1
        all_tables = page.locator("table")
        for i in range(all_tables.count()):
            t = all_tables.nth(i)
            try:
                if not t.is_visible():
                    continue
            except Exception:
                continue
            rows = t.locator("tr")
            score = 0
            for j in range(rows.count()):
                try:
                    r = rows.nth(j)
                    txt = (r.inner_text() or "").replace("\n", " ")
                except Exception:
                    continue
                if any(k in txt for k in ("INTERNET", "TR069", "VOIP")):
                    score += 10
                if r.locator("input[type=checkbox]").count():
                    score += 1
            if score > best_score:
                best_score = score
                best = t
        return best

    # ---------- WAN 列表行删除（老 UI 表格） ----------
    def delete_wan_row(self):
        """老 UI（HTML 多页版）WAN 表格行删除：
        勾选列表第一行（checkbox/radio 优先，其次点击行本身），再点击表格 Delete 按钮。
        用例前置已创建目标 WAN 并处于宽带设置页；删除确认框由后续
        assert_confirm_visible / click_confirm 步骤处理。"""
        page = self.page
        # 确保在宽带设置页
        try:
            if page.locator("#fhId_broadBandSettings_L2").count() == 0:
                page.click("#fhId_network_L1", timeout=8000)
                page.wait_for_timeout(1200)
                page.click("#fhId_broadBandSettings_L2", timeout=8000)
                page.wait_for_timeout(2500)
        except Exception:
            pass
        # 先关闭残留弹窗，避免模态遮罩拦截勾选/删除点击
        self.close_boxes()
        # 1) 定位 WAN 列表数据表格（老 UI 多页版 table 不含 id，按内容打分）
        table = self._find_wan_table()
        if not table:
            raise AssertionError("delete_wan_row: 未找到 WAN 表格")
        # 2) 勾选第一行：行内 checkbox/radio 优先，其次点击行本身
        picked = False
        if table.count() and table.is_visible():
            rows = table.locator("tbody tr")
            if rows.count() == 0:
                rows = table.locator("tr")
            if rows.count():
                row = rows.first
                # 行内单选/复选控件（Element UI 老 UI 隐藏 input，优先点击 label）
                for sel in (".el-checkbox", ".el-radio", ".el-checkbox__input", ".el-radio__input"):
                    cb = row.locator(sel)
                    if cb.count() and cb.first.is_visible():
                        try:
                            cb.first.click()
                        except Exception:
                            cb.first.click(force=True)
                        page.wait_for_timeout(500)
                        picked = True
                        break
                if not picked:
                    for sel in ("input[type=checkbox]", "input[type=radio]"):
                        cb = row.locator(sel)
                        if cb.count() and cb.first.is_visible():
                            try:
                                cb.first.check()
                            except Exception:
                                cb.first.click(force=True)
                            page.wait_for_timeout(500)
                            picked = True
                            break
                if not picked:
                    # 兜底：JS 勾选隐藏 input 并触发 change 事件
                    hidden = row.locator("input[type=checkbox]").first
                    if hidden.count():
                        hidden.evaluate(
                            "el => { el.checked = true; "
                            "el.dispatchEvent(new Event('change', { bubbles: true })); }"
                        )
                        page.wait_for_timeout(500)
                        picked = True
                if not picked:
                    row.click()
                    page.wait_for_timeout(500)
                    picked = True
        if not picked:
            # 3) 兜底：li 列表结构（与 cleanup_wan 一致的旧容器）
            items = page.locator("li[id^='fhId_Wan']").all()
            if not items:
                items = page.locator("li:has(.del_wan_icon)").all()
            if items:
                items[0].click()
                page.wait_for_timeout(500)
                picked = True
        if not picked:
            raise AssertionError("delete_wan_row: 未找到可勾选的 WAN 行")
        # 4) 点击表格 Delete 按钮
        del_btn = page.locator("#fhId_Delete")
        if del_btn.count() == 0 or not del_btn.first.is_visible():
            # 容错：未勾选时点 Delete 会弹"未选择"提示——此处已勾选，理论上不会走到
            raise AssertionError("delete_wan_row: 未找到 Delete 按钮 #fhId_Delete")
        del_btn.first.click(timeout=5000)
        page.wait_for_timeout(1200)
        return True

    # ---------- 其它 ----------
    def evaluate(self, script):
        return self.page.evaluate(script)

    def screenshot(self, name):
        os.makedirs(self.out_dir, exist_ok=True)
        path = os.path.join(self.out_dir, f"{name}.png")
        # --fast：整页长图较慢（SPA 长页面每张约 1~3s），提速模式改为视口截图
        self.page.screenshot(path=path, full_page=not FAST_MODE)
        return path

    def no_dialog(self):
        return len(self._dialogs) == 0

    def assert_unauthorized(self):
        # 未登录访问受保护页面时，数据接口应返回 401/403
        return self._unauthorized

    def assert_unauth_redirect(self):
        # 未登录访问受保护页面：应跳转登录页（URL 含 login.html 或登录表单可见）
        self.page.wait_for_timeout(2500)
        if "/login.html" in self.page.url:
            return True
        if self.page.locator("#user_name").count() and self.page.locator("#user_name").first.is_visible():
            return True
        # 兜底：未跳转则视为未授权保护失效（记录为失败，暴露安全弱项）
        return False

    # ---------- 端口绑定（复选框） ----------
    def _is_checked(self, selector):
        sel = resolve_sel(selector) or selector
        loc = self.page.locator(sel)
        loc.wait_for(state="visible", timeout=8000)
        return loc.first.evaluate("el => el.classList.contains('is-checked')")

    def check(self, selector):
        if not self._is_checked(selector):
            self.click(selector)
        return True

    def uncheck(self, selector):
        if self._is_checked(selector):
            self.click(selector)
        return True

    def assert_checked(self, selector):
        return self._is_checked(selector) is True

    def assert_unchecked(self, selector):
        return self._is_checked(selector) is False

    # ---------- WAN 清理 ----------
    def cleanup_wan(self):
        """删除宽带设置页面中所有 WAN 连接，保证用例起始状态干净。
        返回删除的 WAN 数量。若页面不在宽带设置页，先尝试导航过去。"""
        page = self.page
        # 确保在宽带设置页面
        try:
            if page.locator("#fhId_broadBandSettings_L2").count() == 0:
                page.click("#fhId_network_L1", timeout=8000)
                page.wait_for_timeout(1200)
                page.click("#fhId_broadBandSettings_L2", timeout=8000)
                page.wait_for_timeout(2500)
        except Exception:
            pass
        deleted = 0
        # 关闭任何残留的提示/警告框（如"最多4条路由"警告），避免其干扰后续删除确认框
        try:
            for _ in range(3):
                box = page.locator(".el-message-box")
                if box.count() and box.first.is_visible():
                    btns = box.locator(".el-message-box__btns button").all()
                    if btns:
                        btns[-1].click()
                        page.wait_for_timeout(1000)
                    else:
                        break
                else:
                    break
        except Exception:
            pass
        # 若 Add 表单处于打开状态，先点击 Add 切换回列表视图，避免表单遮挡干扰删除
        try:
            if page.locator("#fhId_onApply").count() and page.locator("#fhId_onApply").is_visible():
                page.click("#fhId_Add", timeout=5000)
                page.wait_for_timeout(1200)
        except Exception:
            pass
        # 反复扫描列表，直到没有 WAN 项为止
        for _ in range(20):
            items = page.locator("li[id^='fhId_Wan']").all()
            if not items:
                items = page.locator("li:has(.del_wan_icon)").all()
            if not items:
                break
            # 取第一个 WAN 项
            item = items[0]
            try:
                item.click()
                page.wait_for_timeout(600)
            except Exception:
                pass
            del_icon = item.locator(".del_wan_icon")
            if del_icon.count() == 0:
                # 尝试通过列表内删除按钮
                del_icon = page.locator("li:has(.del_wan_icon) .del_wan_icon").first
            try:
                del_icon.click(timeout=5000)
            except Exception:
                break
            # 确认删除：优先点 message-box 中的"确定/OK"按钮
            try:
                box = page.locator(".el-message-box")
                if box.count() and box.first.is_visible():
                    btns = box.locator(".el-message-box__btns button").all()
                    target = None
                    for b in btns:
                        t = (b.inner_text() or "").strip().lower()
                        if t in ("ok", "确定", "yes", "确认", "delete", "删除"):
                            target = b
                            break
                    if target is None and btns:
                        target = btns[-1]
                    if target is not None:
                        target.click()
                    page.wait_for_timeout(2500)
                else:
                    page.wait_for_timeout(1500)
            except Exception:
                page.wait_for_timeout(1500)
            deleted += 1
        # 删除完成后重新导航刷新列表，确保 body 文本更新
        try:
            page.click("#fhId_network_L1", timeout=8000)
            page.wait_for_timeout(1200)
            page.click("#fhId_broadBandSettings_L2", timeout=8000)
            page.wait_for_timeout(2500)
        except Exception:
            pass
        # 轮询等待 body 不再包含任何 WAN 项文本，确保删除完全生效
        try:
            for _ in range(10):
                body_txt = page.locator("body").inner_text()
                if "VID_" not in body_txt and "INTERNET_R_" not in body_txt:
                    break
                page.wait_for_timeout(1000)
        except Exception:
            pass
        return True


ACTION_MAP = {
    "real.navigate": lambda s, a: s.navigate(a["path"]),
    "real.navigate_spa": lambda s, a: s.navigate_spa(a["route"]),
    "real.ensure_login": lambda s, a: s.ensure_login(),
    "real.open_page": lambda s, a: s.open_page(a["route"], a.get("l1"), a.get("l2"), a.get("l3")),
    "real.login": lambda s, a: s.login(a.get("role", "admin"), a.get("expect", True)),
    "real.logout": lambda s, a: s.logout(),
    "real.fill": lambda s, a: s.fill(a["selector"], a["value"]),
    "real.click": lambda s, a: s.click(a["selector"]),
    "real.wait": lambda s, a: s.wait(a["ms"]),
    "real.click_menu": lambda s, a: s.click_menu(a.get("l1"), a.get("l2"), a.get("l3")),
    "real.assert_visible": lambda s, a: s.assert_visible(a["selector"]),
    "real.assert_hidden": lambda s, a: s.assert_hidden(a["selector"]),
    "real.assert_url_contains": lambda s, a: s.assert_url_contains(a["substring"]),
    "real.assert_input_value": lambda s, a: s.assert_input_value(a["selector"], a["value"]),
    "real.assert_input_value_not": lambda s, a: s.assert_input_value_not(a["selector"], a["value"]),
    "real.assert_text_contains": lambda s, a: s.assert_text_contains(a["selector"], a["text"]),
    "real.assert_text_not_contains": lambda s, a: s.assert_text_not_contains(a["selector"], a["text"]),
    "real.assert_login_error": lambda s, a: s.assert_login_error(),
    "real.assert_login_stays": lambda s, a: s.assert_login_stays(),
    "real.assert_page": lambda s, a: s.assert_page(a.get("component", "main")),
    "real.assert_element": lambda s, a: s.assert_element(a["selector"]),
    "real.select_option": lambda s, a: s.select_option(a["selector"], a["option_text"]),
    "real.assert_option_present": lambda s, a: s.assert_option_present(a["selector"], a["option_text"]),
    "real.assert_confirm_visible": lambda s, a: s.assert_confirm_visible(a.get("keyword", "")),
    "real.click_confirm": lambda s, a: s.click_confirm(a.get("accept", True)),
    "real.assert_confirm_hidden": lambda s, a: s.assert_confirm_hidden(),
    "real.close_dialog": lambda s, a: s.close_dialog(),
    "real.close_boxes": lambda s, a: s.close_boxes(),
    "real.delete_wan_row": lambda s, a: s.delete_wan_row(),
    "real.evaluate": lambda s, a: s.evaluate(a["script"]),
    "real.screenshot": lambda s, a: s.screenshot(a["name"]),
    "real.no_dialog": lambda s, a: s.no_dialog(),
    "real.assert_unauthorized": lambda s, a: s.assert_unauthorized(),
    "real.assert_unauth_redirect": lambda s, a: s.assert_unauth_redirect(),
    "real.check": lambda s, a: s.check(a["selector"]),
    "real.uncheck": lambda s, a: s.uncheck(a["selector"]),
    "real.assert_checked": lambda s, a: s.assert_checked(a["selector"]),
    "real.assert_unchecked": lambda s, a: s.assert_unchecked(a["selector"]),
    "real.cleanup_wan": lambda s, a: s.cleanup_wan(),
}


def run_case(session, case, out_dir):
    case_id = case.get("id", "case")
    steps = case.get("steps", [])
    result = {
        "id": case_id,
        "title": case.get("title", ""),
        "priority": case.get("priority", "P1"),
        "tags": case.get("tags", []),
        "status": "PASS",
        "steps": [],
        "error": None,
        "start": datetime.now().isoformat(),
    }
    for i, step in enumerate(steps):
        action = step.get("action")
        desc = step.get("desc", "")
        step_result = {"index": i + 1, "action": action, "desc": desc, "status": "PASS", "error": None}
        try:
            if action in ACTION_MAP:
                ok = ACTION_MAP[action](session, step)
                if ok is False:
                    raise AssertionError(f"action {action} returned False")
                # screenshot 动作：把截图路径记录到 detail（供报告嵌入）
                if action == "real.screenshot" and isinstance(ok, str):
                    step_result["detail"] = ok
            else:
                raise AssertionError(f"unknown action: {action}")
        except Exception as e:
            step_result["status"] = "FAIL"
            step_result["error"] = f"{type(e).__name__}: {str(e)[:300]}"
            result["status"] = "FAIL"
            result["error"] = f"step {i + 1} [{action}]: {type(e).__name__}: {str(e)[:300]}"
            try:
                step_result["screenshot"] = session.screenshot(f"FAIL_{case_id}_{i + 1}")
            except Exception:
                pass
            result["steps"].append(step_result)
            break
        result["steps"].append(step_result)
    result["end"] = datetime.now().isoformat()
    return result


def _fast_rewrite_case(case):
    """--fast 专属用例改写（不改动断言与清理逻辑）：

    「real.ensure_login + 紧跟的 real.click_menu」合并为单步 real.open_page 深链直达
    （一次 goto 取代 主页导航 + 三级菜单点击，真机点菜单约 5.2s，深链约 0.4~1s）。
    open_page 自身处理「会话失效则重登并写回存档」，故 ensure_login 一并去除，
    省一次「先进主页再跳深链」的冗余导航。路由推导失败时保持原步骤不变。
    """
    steps = case.get("steps", [])
    if (len(steps) >= 2
            and steps[0].get("action") == "real.ensure_login"
            and steps[1].get("action") == "real.click_menu"):
        m = steps[1]
        route = route_from_menu(m.get("l1"), m.get("l2"), m.get("l3"))
        if route:
            merged = {"action": "real.open_page", "route": route,
                      "l1": m.get("l1"), "l2": m.get("l2"), "l3": m.get("l3"),
                      "desc": f"深链直达 {route}（一次跳转取代主页+三级菜单；未按预期落地则自动回退）"}
            steps = [merged] + steps[2:]
    return {**case, "steps": steps}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--suite", default="all", help="login|wan|status|reboot|all")
    ap.add_argument("--headful", action="store_true")
    ap.add_argument("--out", default=None)
    # 访问协议：支持自然语言描述（"https加密"/"http明文"/"自动探测"），默认 auto=HTTPS 优先自动探测
    ap.add_argument("--scheme", default="auto",
                    help='访问协议，支持自然语言: "https加密"/"http明文"/"自动探测"，默认 auto')
    ap.add_argument("--no-reuse-session", action="store_true",
                    help="关闭登录会话复用（默认开启）：关闭后以 ensure_login 开头的用例"
                         "会在各自 context 内单独登录一次；未登录拦截类用例不受此开关影响")
    ap.add_argument("--fast", action="store_true",
                    help="提速模式：固定睡等改就绪轮询、ensure_login+菜单合并深链直达、"
                         "real.wait 折半、截图改视口（机制与老 UI 执行器同源，真机已验证）")
    args = ap.parse_args()
    global SESSION_REUSE, FAST_MODE, WAIT_SCALE
    SESSION_REUSE = not args.no_reuse_session
    if args.fast:
        FAST_MODE = True
        WAIT_SCALE = 0.5

    # new_ui（SPA 新 UI）套件在 operators/intl/cases/real/new_ui/
    # 按 L3 叶子页面粒度拆分：55 个页面文件（271 条通用用例），
    # 运营商管控专属页面（stunServer/iotServer 等）已排除，
    # 见 tools/newui_excluded_operator.json（内容保留在备份目录）。
    cases_dir = os.path.join(ROOT, "operators", "intl", "cases", "real", "new_ui")
    default_out = os.path.join(ROOT, "runs", "intl_real_new_ui")
    suites = {
        "login": ["login.json"],
        "security": ["login.json"],
        "wan": ["internet_settings.json", "iptv_settings.json"],
        "status": ["device_info.json", "eth_ports.json", "optical_info.json",
                   "lan_status.json", "wan_status.json", "wifi_status.json",
                   "voip_status.json", "wifi_coverage.json"],
        "reboot": ["reboot_device.json", "restore_default.json",
                   "config_file.json", "firmware_up.json"],
        "wifi": ["wifi_basic.json", "wifi_radio.json", "band_steering.json", "wps.json"],
        "lan": ["lan_settings.json", "static_ip_settings.json",
                "default_route.json", "static_route.json"],
        "nat": ["nat.json", "port_mapping.json", "dmz.json"],
        "firewall": ["firewall_control.json", "ip_filter.json", "dhcp_filter.json",
                     "mac_filter.json", "url_filter.json", "port_scan.json",
                     "acl_settings.json"],
        "account": ["user_account.json", "admin_account.json"],
        "remote": ["acs_server.json"],
        "voip": ["voip_basic.json", "voip_call_service.json", "voip_media_coding.json",
                 "voip_timer.json", "voip_advanced.json"],
        "auth": ["olt_authentication.json"],
        "ddos": ["ddos.json"],
        "web": ["web_port.json", "https.json"],
        "vpn": ["vpn.json"],
        "ddns": ["ddns.json"],
        "media": ["ftp.json"],
        "upnp": ["upnp.json"],
        "ntp": ["ntp.json"],
        "diag": ["ping.json", "traceroute.json"],
        "log": ["log_view.json"],
        "topology": ["client_list.json"],
        "help": ["help.json"],
    }
    resolve_base_url(args.scheme)
    args.out = args.out or default_out
    if args.suite == "all":
        # 隔离易产生副作用的页面，避免级联失败：
        #  - login.json 的 LOGIN-008 触发账号锁定（1 分钟），会波及其后所有用例登录
        #  - lan 组页面（lan_settings/static_ip_settings/default_route/static_route）
        #    修改 DHCP 租约/DNS 触发设备网络重启，会波及其后所有用例
        # 故将 login.json 与 lan 组页面置于全量回归最后，使其副作用不影响其它用例。
        files = ["device_info.json", "eth_ports.json", "optical_info.json",
                 "lan_status.json", "wan_status.json", "wifi_status.json",
                 "voip_status.json", "wifi_coverage.json",
                 "internet_settings.json", "iptv_settings.json",
                 "reboot_device.json", "restore_default.json",
                 "config_file.json", "firmware_up.json",
                 "wifi_basic.json", "wifi_radio.json", "band_steering.json", "wps.json",
                 "nat.json", "port_mapping.json", "dmz.json",
                 "firewall_control.json", "ip_filter.json", "dhcp_filter.json",
                 "mac_filter.json", "url_filter.json", "port_scan.json",
                 "acl_settings.json",
                 "user_account.json", "admin_account.json",
                 "acs_server.json",
                 "voip_basic.json", "voip_call_service.json", "voip_media_coding.json",
                 "voip_timer.json", "voip_advanced.json",
                 "olt_authentication.json", "ddos.json",
                 "web_port.json", "https.json",
                 "vpn.json", "ddns.json", "ftp.json", "upnp.json", "ntp.json",
                 "ping.json", "traceroute.json", "log_view.json", "client_list.json",
                 "help.json",
                 "lan_settings.json", "static_ip_settings.json",
                 "default_route.json", "static_route.json",
                 "login.json"]
    else:
        files = list(suites[args.suite])

    all_cases = []
    for f in files:
        p = os.path.join(cases_dir, f)
        if os.path.exists(p):
            all_cases.extend(json.load(open(p, encoding="utf-8")))

    if FAST_MODE:
        all_cases = [_fast_rewrite_case(c) for c in all_cases]
        n_merged = sum(1 for c in all_cases
                       if ((c.get("steps") or [{}])[0].get("action") == "real.open_page")
                       and (c.get("steps") or [{}])[0].get("route"))
        print(f"[FAST] 提速模式：固定等待改就绪轮询、real.wait 折半、截图改视口；"
              f"{n_merged} 条用例「登录+菜单」合并为深链直达", flush=True)

    os.makedirs(args.out, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_dir = os.path.join(args.out, ts)
    os.makedirs(out_dir, exist_ok=True)

    summary = {"total": 0, "pass": 0, "fail": 0, "cases": [], "start": datetime.now().isoformat()}
    # 会话复用按「用例是否声明复用语义」决定：以 ensure_login 开头的用例注入 run 开始
    # 保存的已认证会话；--fast 深链合并后首步变为 real.open_page（其自身处理会话失效
    # 重登），同样复用。未登录拦截 / 登录流程 / 错误密码等用例不注入，保持干净上下文。
    reuse_cases = [c for c in all_cases
                   if ((c.get("steps") or [{}])[0].get("action") in
                       ("real.ensure_login", "real.open_page"))]
    session_reuse_on = bool(SESSION_REUSE and reuse_cases)
    with sync_playwright() as p:
        # HTTPS 自签证书场景需忽略校验；纯 HTTP 场景该参数无副作用
        browser = p.chromium.launch(headless=not args.headful,
                                    args=["--ignore-certificate-errors"])
        # 会话复用：run 开始时登录一次，保存 storage_state 供声明了复用语义的用例注入，
        # 免去逐条用例重走登录表单（N 条用例原先需 N 次登录，纯浪费）。
        if session_reuse_on:
            IntlSession._STATE_PATH = os.path.join(out_dir, "_session_state.json")
            _boot = browser.new_context(viewport={"width": 1600, "height": 900})
            _bpage = _boot.new_page()
            _bsess = IntlSession(_bpage, out_dir)
            _bpage.goto(f"{BASE_URL}/login.html", timeout=20000, wait_until="domcontentloaded")
            _bpage.wait_for_timeout(2000)
            _bsess.login()
            _boot.storage_state(path=IntlSession._STATE_PATH)
            _boot.close()
            print(f"[SESSION] 已完成一次登录并保存会话存档；本次 {len(reuse_cases)}/{len(all_cases)} "
                  f"条用例复用该会话（其余用例保持各自独立登录/未登录前置）", flush=True)
        for case in all_cases:
            summary["total"] += 1
            t0 = datetime.now()
            # 每个用例使用独立 context，隔离会话与 cookie。页面状态仍按用例隔离，只复用
            # 「已认证会话」这一件事，且仅注入给声明了复用语义的用例（首个步骤为
            # ensure_login，--fast 深链合并后为 open_page）；未登录拦截、登录流程、
            # 错误密码等用例不注入，避免把它们本该处于的未登录态悄悄改成已登录。
            ctx_kwargs = {"viewport": {"width": 1600, "height": 900}}
            _first_act = (case.get("steps") or [{}])[0].get("action")
            if (session_reuse_on and IntlSession._STATE_PATH
                    and _first_act in ("real.ensure_login", "real.open_page")):
                ctx_kwargs["storage_state"] = IntlSession._STATE_PATH
            context = browser.new_context(**ctx_kwargs)
            page = context.new_page()
            session = IntlSession(page, out_dir)
            try:
                res = run_case(session, case, out_dir)
            except Exception as e:
                res = {"id": case.get("id"), "title": case.get("title"), "status": "ERROR",
                       "error": str(e)[:300], "steps": []}
            # 成功用例若未显式截图，自动补一张成果截图
            if res["status"] == "PASS":
                has_shot = any(st.get("detail") for st in res.get("steps", []))
                if not has_shot:
                    try:
                        shot = session.screenshot(f"OK_{case.get('id','case')}")
                        step = {"index": len(res.get("steps", [])) + 1, "action": "real.screenshot",
                                "desc": "用例成果截图", "status": "PASS", "detail": shot}
                        res.setdefault("steps", []).append(step)
                    except Exception:
                        pass
            context.close()
            # 每条用例耗时统计（秒，保留 1 位小数）
            res["duration_s"] = round((datetime.now() - t0).total_seconds(), 1)
            res["start"] = t0.isoformat()
            summary["cases"].append(res)
            if res["status"] == "PASS":
                summary["pass"] += 1
            else:
                summary["fail"] += 1
            print(f"[{res['status']}] {res['id']} - {res['title']}")
            if res.get("error"):
                print(f"    -> {res['error']}")
        browser.close()

    summary["end"] = datetime.now().isoformat()
    summary["duration_s"] = round((datetime.now() - datetime.fromisoformat(summary["start"])).total_seconds(), 1)
    summary["pass_rate"] = round(summary["pass"] / summary["total"] * 100, 1) if summary["total"] else 0
    result_file = os.path.join(out_dir, "result.json")
    with open(result_file, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    print(f"\n=== INTL 真机测试完成 ===")
    print(f"总数: {summary['total']}  通过: {summary['pass']}  失败: {summary['fail']}  通过率: {summary['pass_rate']}%")
    print(f"结果: {result_file}")
    return summary


if __name__ == "__main__":
    main()
