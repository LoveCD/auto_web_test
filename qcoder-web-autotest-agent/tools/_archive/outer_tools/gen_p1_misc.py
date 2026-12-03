# -*- coding: utf-8 -*-
"""P1 批次8：system/media/upnp/ntp/ddns/auth 补齐
- account.json：adminAccount 新密码过短/中文/不一致/旧密码错误后端拦截 + userAccount 过短/不一致
- reboot.json：restoreDefault 点击 Restore 弹确认框 -> 取消不恢复
- media.json：FTP 开关动态切换回读恢复 + 用户名非法字符 + 密码超长
- upnp.json：UPNP 开关动态切换回读恢复
- ntp.json：间隔 100000 越界 + 服务器非法地址
- ddns.json：用户名 33 字符超长 + 未选 WAN 必填
- auth.json：LOID 25 字符超长 + LOID 中文 + Pass Key 特殊字符
"""
import json, io, os

CASE_DIR = os.path.join(os.path.dirname(__file__), '..', 'qcoder-web-autotest-agent', 'operators', 'intl', 'cases', 'real', 'new_ui')
ACCOUNT_JSON = os.path.join(CASE_DIR, 'account.json')
REBOOT_JSON = os.path.join(CASE_DIR, 'reboot.json')
MEDIA_JSON = os.path.join(CASE_DIR, 'media.json')
UPNP_JSON = os.path.join(CASE_DIR, 'upnp.json')
NTP_JSON = os.path.join(CASE_DIR, 'ntp.json')
DDNS_JSON = os.path.join(CASE_DIR, 'ddns.json')
AUTH_JSON = os.path.join(CASE_DIR, 'auth.json')

PRECOND_ACCOUNT = "设备已上电，管理员可正常登录，INTL 基线运营商（非 BZ_VERO）；adminAccount 页可访问"
PRECOND_USER = "设备已上电，管理员可正常登录，INTL 基线运营商（非 BZ_VERO）；userAccount 页可访问"
PRECOND_RESTORE = "设备已上电，管理员可正常登录，INTL 基线运营商；本用例仅取消确认框，不执行恢复"
PRECOND_FTP = "设备已上电，管理员可正常登录，INTL 基线运营商；FTP 服务器开关可操作"
PRECOND_UPNP = "设备已上电，管理员可正常登录，INTL 基线运营商；设备存在至少一条 WAN 连接（UpnpInterface 下拉有值）"
PRECOND_NTP = "设备已上电，管理员可正常登录，INTL 基线运营商"
PRECOND_DDNS = "设备已上电，管理员可正常登录，INTL 基线运营商；DDNS 页可访问"
PRECOND_AUTH = "设备已上电，管理员可正常登录，INTL 基线运营商（非 BZ_VIVO，否则页面无表单）"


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


# ---------- radio 动态切换 evaluate 脚本 ----------
def save_radio(sel_on, sel_off, key):
    return ("(() => { var on = document.querySelector('" + sel_on + "'); var off = document.querySelector('" + sel_off + "'); "
            "window.__" + key + " = (on && on.classList.contains('is-checked')) ? '1' : '0'; return true; })()")


def click_other_radio(sel_on, sel_off, key):
    return ("(() => { var on = document.querySelector('" + sel_on + "'); var off = document.querySelector('" + sel_off + "'); "
            "var isOn = !!(on && on.classList.contains('is-checked')); "
            "var t = isOn ? off : on; if (!t) return false; t.click(); "
            "window.__" + key + "New = isOn ? '0' : '1'; return true; })()")


def check_radio_new(sel_on, sel_off, key):
    return ("(() => { var el = document.querySelector(window.__" + key + "New === '1' ? '" + sel_on + "' : '" + sel_off + "'); "
            "return !!(el && el.classList.contains('is-checked')); })()")


def restore_radio(sel_on, sel_off, key):
    return ("(() => { var t = document.querySelector(window.__" + key + "New === '1' ? '" + sel_off + "' : '" + sel_on + "'); "
            "if (!t) return false; t.click(); return true; })()")


def check_radio_restored(sel_on, sel_off, key):
    return ("(() => { var el = document.querySelector(window.__" + key + "New === '1' ? '" + sel_off + "' : '" + sel_on + "'); "
            "return !!(el && el.classList.contains('is-checked')); })()")


# ============ account ============
R_ADMIN = '/management/accountManagement/adminAccount'
R_USER = '/management/accountManagement/userAccount'
account_cases = []

account_cases.append({
    "id": "INTL-ACCOUNT-004", "title": "adminAccount 新密码 7 字符过短被前端拦截",
    "priority": "P1", "tags": tags("system", "negative", "limit"),
    "precondition": PRECOND_ACCOUNT,
    "steps": login_steps(R_ADMIN) + [
        {"action": "real.fill", "selector": "#fhId_New_pd input", "value": "1234567", "desc": "输入 7 位过短新密码（BVA 离点）"},
        {"action": "real.fill", "selector": "#fhId_confirm_pd input", "value": "1234567", "desc": "确认密码一致"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_New_pd'), "text": "Please enter 8-32 characters.", "desc": "新密码过短提示可见"},
        {"action": "real.screenshot", "name": "INTL-ACCOUNT-004_short", "desc": "截图留证"},
    ],
})

account_cases.append({
    "id": "INTL-ACCOUNT-005", "title": "adminAccount 新密码含中文被前端拦截",
    "priority": "P1", "tags": tags("system", "negative", "invalid"),
    "precondition": PRECOND_ACCOUNT,
    "steps": login_steps(R_ADMIN) + [
        {"action": "real.fill", "selector": "#fhId_New_pd input", "value": "Abc12345中", "desc": "输入含中文的新密码"},
        {"action": "real.fill", "selector": "#fhId_confirm_pd input", "value": "Abc12345中", "desc": "确认密码一致"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_New_pd'), "text": "Please do not enter chinese character.", "desc": "中文禁用提示可见"},
        {"action": "real.screenshot", "name": "INTL-ACCOUNT-005_cn", "desc": "截图留证"},
    ],
})

account_cases.append({
    "id": "INTL-ACCOUNT-006", "title": "adminAccount 两次密码不一致被前端拦截",
    "priority": "P1", "tags": tags("system", "negative", "invalid"),
    "precondition": PRECOND_ACCOUNT,
    "steps": login_steps(R_ADMIN) + [
        {"action": "real.fill", "selector": "#fhId_New_pd input", "value": "Abc12345!a", "desc": "输入满足强度要求的新密码"},
        {"action": "real.fill", "selector": "#fhId_confirm_pd input", "value": "Abc12345!b", "desc": "输入不一致的确认密码"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_confirm_pd'), "text": "Please enter the same value again.", "desc": "密码不一致提示可见"},
        {"action": "real.screenshot", "name": "INTL-ACCOUNT-006_mismatch", "desc": "截图留证"},
    ],
})

account_cases.append({
    "id": "INTL-ACCOUNT-007", "title": "adminAccount 旧密码错误被后端拦截弹窗提示",
    "priority": "P1", "tags": tags("system", "negative", "auth"),
    "precondition": PRECOND_ACCOUNT,
    "steps": login_steps(R_ADMIN) + [
        {"action": "real.fill", "selector": "#fhId_Org_pd input", "value": "WrongOldPwd1", "desc": "输入错误旧密码"},
        {"action": "real.fill", "selector": "#fhId_New_pd input", "value": "Abc12345!a", "desc": "输入满足强度要求的新密码"},
        {"action": "real.fill", "selector": "#fhId_confirm_pd input", "value": "Abc12345!a", "desc": "确认密码一致"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 提交"},
        {"action": "real.wait", "ms": "2500", "desc": "等待后端校验结果"},
        {"action": "real.assert_text_contains", "selector": ".el-message-box", "text": "The original password is incorrect, please re-enter the password!", "desc": "旧密码错误弹窗可见"},
        {"action": "real.click", "selector": ".el-message-box__btns .el-button--primary", "desc": "关闭错误提示弹窗"},
        {"action": "real.screenshot", "name": "INTL-ACCOUNT-007_wrong_old", "desc": "截图留证"},
    ],
})

account_cases.append({
    "id": "INTL-ACCOUNT-008", "title": "userAccount 新密码 7 字符过短被前端拦截",
    "priority": "P1", "tags": tags("system", "negative", "limit"),
    "precondition": PRECOND_USER,
    "steps": login_steps(R_USER) + [
        {"action": "real.fill", "selector": "#fhId_New_pd input", "value": "1234567", "desc": "输入 7 位过短新密码（BVA 离点）"},
        {"action": "real.fill", "selector": "#fhId_confirm_pd input", "value": "1234567", "desc": "确认密码一致"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_New_pd'), "text": "Please enter 8-32 characters.", "desc": "新密码过短提示可见"},
        {"action": "real.screenshot", "name": "INTL-ACCOUNT-008_short", "desc": "截图留证"},
    ],
})

account_cases.append({
    "id": "INTL-ACCOUNT-009", "title": "userAccount 两次密码不一致被前端拦截",
    "priority": "P1", "tags": tags("system", "negative", "invalid"),
    "precondition": PRECOND_USER,
    "steps": login_steps(R_USER) + [
        {"action": "real.fill", "selector": "#fhId_New_pd input", "value": "Abc12345!a", "desc": "输入满足强度要求的新密码"},
        {"action": "real.fill", "selector": "#fhId_confirm_pd input", "value": "Mismatch123", "desc": "输入不一致的确认密码"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_confirm_pd'), "text": "Please enter the same value again.", "desc": "密码不一致提示可见"},
        {"action": "real.screenshot", "name": "INTL-ACCOUNT-009_mismatch", "desc": "截图留证"},
    ],
})

# ============ reboot (restoreDefault) ============
R_RESTORE = '/management/deviceManagement/restoreDefault'
reboot_cases = []

reboot_cases.append({
    "id": "INTL-REBOOT-006", "title": "restoreDefault 点击 Restore 弹确认框并取消不恢复",
    "priority": "P1", "tags": tags("system", "positive", "persist"),
    "precondition": PRECOND_RESTORE,
    "steps": login_steps(R_RESTORE) + [
        {"action": "real.click", "selector": "#fhId_Restore", "desc": "点击 Restore 按钮"},
        {"action": "real.assert_confirm_visible", "keyword": "restore", "desc": "确认对话框出现且含 restore 提示"},
        {"action": "real.click_confirm", "accept": False, "desc": "点击 Cancel 取消"},
        {"action": "real.assert_confirm_hidden", "desc": "确认框关闭"},
        {"action": "real.assert_url_contains", "substring": "restoreDefault", "desc": "仍停留在恢复出厂页面（未触发恢复）"},
        {"action": "real.screenshot", "name": "INTL-REBOOT-006_cancel", "desc": "截图留证"},
    ],
})

# ============ media (ftp) ============
R_FTP = '/application/mediaShare/ftp'
media_cases = []

media_cases.append({
    "id": "INTL-MEDIA-002", "title": "FTP 使能开关动态切换回读并恢复基线",
    "priority": "P1", "tags": tags("application", "positive", "persist"),
    "precondition": PRECOND_FTP,
    "steps": login_steps(R_FTP) + [
        {"action": "real.evaluate", "script": save_radio('#fhId_Enable', '#fhId_disable', 'ftp'), "desc": "记录当前 FTP 开关状态"},
        {"action": "real.evaluate", "script": click_other_radio('#fhId_Enable', '#fhId_disable', 'ftp'), "desc": "切换到相反状态"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 应用"},
        {"action": "real.wait", "ms": "2500", "desc": "等待配置生效"},
        {"action": "real.evaluate", "script": check_radio_new('#fhId_Enable', '#fhId_disable', 'ftp'), "desc": "回读断言新状态已生效"},
        {"action": "real.evaluate", "script": restore_radio('#fhId_Enable', '#fhId_disable', 'ftp'), "desc": "切回原状态恢复基线"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 应用"},
        {"action": "real.wait", "ms": "2500", "desc": "等待配置恢复"},
        {"action": "real.evaluate", "script": check_radio_restored('#fhId_Enable', '#fhId_disable', 'ftp'), "desc": "回读断言基线已恢复"},
        {"action": "real.screenshot", "name": "INTL-MEDIA-002_toggle", "desc": "截图留证"},
    ],
})

ENSURE_FTP_ENABLE = ("(() => { var on = document.querySelector('#fhId_Enable'); var off = document.querySelector('#fhId_disable'); "
                     "if (on && on.classList.contains('is-checked')) return true; "
                     "if (off && off.classList.contains('is-checked')) { on.click(); return true; } return false; })()")

media_cases.append({
    "id": "INTL-MEDIA-003", "title": "FTP 用户名含非法字符被前端拦截",
    "priority": "P1", "tags": tags("application", "negative", "invalid"),
    "precondition": PRECOND_FTP,
    "steps": login_steps(R_FTP) + [
        {"action": "real.evaluate", "script": ENSURE_FTP_ENABLE, "desc": "确保 FTP 已使能以显示用户名字段"},
        {"action": "real.wait", "ms": "800", "desc": "等待字段显示"},
        {"action": "real.fill", "selector": "#fhId_FtpUserName input", "value": "abc!@#", "desc": "输入含特殊字符的用户名"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_FtpUserName'), "text": "Please enter alphanumeric and '_'.", "desc": "用户名非法字符提示可见"},
        {"action": "real.screenshot", "name": "INTL-MEDIA-003_username", "desc": "截图留证"},
    ],
})

media_cases.append({
    "id": "INTL-MEDIA-004", "title": "FTP 密码 9 字符超长被前端拦截",
    "priority": "P1", "tags": tags("application", "negative", "limit"),
    "precondition": PRECOND_FTP,
    "steps": login_steps(R_FTP) + [
        {"action": "real.evaluate", "script": ENSURE_FTP_ENABLE, "desc": "确保 FTP 已使能以显示密码字段"},
        {"action": "real.wait", "ms": "800", "desc": "等待字段显示"},
        {"action": "real.fill", "selector": "#fhId_FtpPassword input", "value": "123456789", "desc": "输入 9 位超长密码（BVA 离点）"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_FtpPassword'), "text": "Please enter 1-8 characters.", "desc": "密码超长提示可见"},
        {"action": "real.screenshot", "name": "INTL-MEDIA-004_pwd", "desc": "截图留证"},
    ],
})

# ============ upnp ============
R_UPNP = '/application/upnp/upnp'
upnp_cases = []

upnp_cases.append({
    "id": "INTL-UPNP-002", "title": "UPNP 使能开关动态切换回读并恢复基线",
    "priority": "P1", "tags": tags("application", "positive", "persist"),
    "precondition": PRECOND_UPNP,
    "steps": login_steps(R_UPNP) + [
        {"action": "real.evaluate", "script": save_radio('#fhId_Enable', '#fhId_Disable', 'upnp'), "desc": "记录当前 UPNP 开关状态"},
        {"action": "real.evaluate", "script": click_other_radio('#fhId_Enable', '#fhId_Disable', 'upnp'), "desc": "切换到相反状态"},
        {"action": "real.click", "selector": "#fhId_onEnableApply", "desc": "点击 Apply 应用"},
        {"action": "real.wait", "ms": "2500", "desc": "等待配置生效"},
        {"action": "real.evaluate", "script": check_radio_new('#fhId_Enable', '#fhId_Disable', 'upnp'), "desc": "回读断言新状态已生效"},
        {"action": "real.evaluate", "script": restore_radio('#fhId_Enable', '#fhId_Disable', 'upnp'), "desc": "切回原状态恢复基线"},
        {"action": "real.click", "selector": "#fhId_onEnableApply", "desc": "点击 Apply 应用"},
        {"action": "real.wait", "ms": "2500", "desc": "等待配置恢复"},
        {"action": "real.evaluate", "script": check_radio_restored('#fhId_Enable', '#fhId_Disable', 'upnp'), "desc": "回读断言基线已恢复"},
        {"action": "real.screenshot", "name": "INTL-UPNP-002_toggle", "desc": "截图留证"},
    ],
})

# ============ ntp ============
R_NTP = '/application/networkTiming/ntp'
ntp_cases = []

ntp_cases.append({
    "id": "INTL-NTP-006", "title": "NTP 同步间隔 100000 越界被前端拦截",
    "priority": "P1", "tags": tags("application", "negative", "limit"),
    "precondition": PRECOND_NTP,
    "steps": login_steps(R_NTP) + [
        {"action": "real.fill", "selector": "#fhId_NTPInterval input", "value": "100000", "desc": "输入越界同步间隔 100000（BVA 离点）"},
        {"action": "real.click", "selector": "#fhId_CheckTime", "desc": "点击 Check Time 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_NTPInterval'), "text": "Please enter an integer between 1 and 99999", "desc": "间隔越界提示可见"},
        {"action": "real.screenshot", "name": "INTL-NTP-006_interval", "desc": "截图留证"},
    ],
})

ntp_cases.append({
    "id": "INTL-NTP-007", "title": "NTP 服务器1非法地址被前端拦截",
    "priority": "P1", "tags": tags("application", "negative", "invalid"),
    "precondition": PRECOND_NTP,
    "steps": login_steps(R_NTP) + [
        {"action": "real.fill", "selector": "#fhId_NTPServer1 input", "value": "not_valid", "desc": "输入非法服务器地址"},
        {"action": "real.click", "selector": "#fhId_CheckTime", "desc": "点击 Check Time 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_NTPServer1'), "text": "Please enter a legal server address", "desc": "服务器地址非法提示可见"},
        {"action": "real.screenshot", "name": "INTL-NTP-007_server", "desc": "截图留证"},
    ],
})

# ============ ddns ============
R_DDNS = '/application/ddns/ddns'
ddns_cases = []

ddns_cases.append({
    "id": "INTL-DDNS-003", "title": "DDNS 用户名 33 字符超长被前端拦截",
    "priority": "P1", "tags": tags("application", "negative", "limit"),
    "precondition": PRECOND_DDNS,
    "steps": login_steps(R_DDNS) + [
        {"action": "real.click", "selector": "#fhId_Add", "desc": "点击 Add 打开抽屉"},
        {"action": "real.wait", "ms": "1200", "desc": "等待添加抽屉打开"},
        {"action": "real.fill", "selector": "#fhId_DDNSUsername input", "value": "a" * 33, "desc": "输入 33 字符超长用户名（BVA 离点）"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_DDNSUsername'), "text": "Please enter 1-32 characters.", "desc": "用户名超长提示可见"},
        {"action": "real.screenshot", "name": "INTL-DDNS-003_username", "desc": "截图留证"},
    ],
})

ddns_cases.append({
    "id": "INTL-DDNS-004", "title": "DDNS 未选 WAN 被必填校验拦截",
    "priority": "P1", "tags": tags("application", "negative", "invalid"),
    "precondition": PRECOND_DDNS,
    "steps": login_steps(R_DDNS) + [
        {"action": "real.click", "selector": "#fhId_Add", "desc": "点击 Add 打开抽屉"},
        {"action": "real.wait", "ms": "1200", "desc": "等待添加抽屉打开"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "不选 WAN 直接点击 Apply"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_wanSelect'), "text": "Please select a WAN.", "desc": "WAN 必填提示可见"},
        {"action": "real.screenshot", "name": "INTL-DDNS-004_wan", "desc": "截图留证"},
    ],
})

# ============ auth (OLTAuthentication) ============
R_OLT = '/network/authentication/OLTAuthentication'
auth_cases = []

auth_cases.append({
    "id": "INTL-AUTH-005", "title": "LOID 25 字符超长被前端拦截",
    "priority": "P1", "tags": tags("network", "negative", "limit"),
    "precondition": PRECOND_AUTH,
    "steps": login_steps(R_OLT) + [
        {"action": "real.fill", "selector": "#fhId_UserName input", "value": "a" * 25, "desc": "输入 25 字符超长 LOID（BVA 离点）"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_UserName'), "text": "Please enter 1-24 characters.", "desc": "LOID 超长提示可见"},
        {"action": "real.screenshot", "name": "INTL-AUTH-005_loid_long", "desc": "截图留证"},
    ],
})

auth_cases.append({
    "id": "INTL-AUTH-006", "title": "LOID 含中文被前端拦截",
    "priority": "P1", "tags": tags("network", "negative", "invalid"),
    "precondition": PRECOND_AUTH,
    "steps": login_steps(R_OLT) + [
        {"action": "real.fill", "selector": "#fhId_UserName input", "value": "中文LOID", "desc": "输入含中文的 LOID"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_UserName'), "text": "LOID cannot contain Chinese characters.", "desc": "LOID 中文禁用提示可见"},
        {"action": "real.screenshot", "name": "INTL-AUTH-006_loid_cn", "desc": "截图留证"},
    ],
})

# Pass Key 输入框 id 在 pwd_enable_flag 下为 Passwordshow，否则为 Password，两分支均兼容
FILL_PASSKEY = ("(() => { var el = document.querySelector('#fhId_Password input, #fhId_Passwordshow input'); "
                "if (!el) return false; el.value = 'abc!!!'; "
                "el.dispatchEvent(new Event('input', {bubbles: true})); return true; })()")
ERR_PASSKEY = 'div.el-form-item:has(#fhId_Password, #fhId_Passwordshow) .el-form-item__error'

auth_cases.append({
    "id": "INTL-AUTH-007", "title": "Pass Key 含特殊字符被前端拦截",
    "priority": "P1", "tags": tags("network", "negative", "invalid"),
    "precondition": PRECOND_AUTH,
    "steps": login_steps(R_OLT) + [
        {"action": "real.evaluate", "script": FILL_PASSKEY, "desc": "输入含特殊字符的 Pass Key"},
        {"action": "real.click", "selector": "#fhId_onApply2", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": ERR_PASSKEY, "text": "Please enter a valid Pass Key.", "desc": "Pass Key 非法提示可见"},
        {"action": "real.screenshot", "name": "INTL-AUTH-007_passkey", "desc": "截图留证"},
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


merge(ACCOUNT_JSON, account_cases)
merge(REBOOT_JSON, reboot_cases)
merge(MEDIA_JSON, media_cases)
merge(UPNP_JSON, upnp_cases)
merge(NTP_JSON, ntp_cases)
merge(DDNS_JSON, ddns_cases)
merge(AUTH_JSON, auth_cases)
