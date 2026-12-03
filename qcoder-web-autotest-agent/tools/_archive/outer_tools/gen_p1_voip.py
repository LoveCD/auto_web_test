# -*- coding: utf-8 -*-
"""P1 批次6：voip 组规则深度用例（callService/mediaCoding/timer/advanced）
- callService：CallWaiting 开关切换回读恢复 + HotlineNumber 64 字符拦截 + TransmitGain 越界
- timer：InterDigitTimerShort/Long 越界 + DigMap 4096 字符拦截（evaluate 绕过 maxlength 直设值）
- advanced：RegisterExpires 越界拦截 + 合法修改回读恢复（evaluate 动态存/恢复）
- mediaCoding：PacketizationPeriod 非法值 fh_alert 拦截 + 首行 Mode 切换回读恢复
注意：Hotline 区块仅部分运营商显示；所有失败用例不提交、无残留，成功用例末尾恢复基线。
"""
import json, io, os

CASE_DIR = os.path.join(os.path.dirname(__file__), '..', 'qcoder-web-autotest-agent', 'operators', 'intl', 'cases', 'real', 'new_ui')
VOIP_JSON = os.path.join(CASE_DIR, 'voip.json')

PRECOND = "设备已上电，管理员可正常登录，INTL 基线运营商，设备具备语音功能（VoIP 相关节点可读写）"

# ---------- evaluate 脚本 ----------
# mediaCoding 首行 Mode 切换-回读-恢复闭环
SAVE_MC = ("(() => { var input = document.querySelector('#fhId_Mode_0_0 input'); "
           "if (!input) return false; window.__savedMc = input.value; return true; })()")
PICK_OTHER_MC = ("(() => { var sel = document.querySelector('#fhId_Mode_0_0'); if (!sel) return false; "
                 "var used = []; document.querySelectorAll('[id^=\"fhId_Mode_0_\"] input').forEach(function(i){ used.push(i.value); }); "
                 "sel.click(); var items = document.querySelectorAll('.el-select-dropdown__item'); var pick = null; "
                 "for (var i = 0; i < items.length; i++) { if (items[i].offsetParent === null) continue; "
                 "var t = items[i].innerText.trim(); if (t && used.indexOf(t) === -1) { pick = items[i]; break; } } "
                 "if (!pick) return false; pick.click(); window.__newMc = pick.innerText.trim(); return true; })()")
CHECK_NEW_MC = ("(() => { var input = document.querySelector('#fhId_Mode_0_0 input'); "
                "return input && input.value === window.__newMc; })()")
RESTORE_MC = ("(() => { var sel = document.querySelector('#fhId_Mode_0_0'); if (!sel) return false; "
              "sel.click(); var items = document.querySelectorAll('.el-select-dropdown__item'); "
              "for (var i = 0; i < items.length; i++) { if (items[i].offsetParent !== null && "
              "items[i].innerText.trim() === window.__savedMc) { items[i].click(); return true; } } return false; })()")
CHECK_RESTORED_MC = ("(() => { var input = document.querySelector('#fhId_Mode_0_0 input'); "
                     "return input && input.value === window.__savedMc; })()")

# advanced RegisterExpires 动态取值-改值-恢复闭环
SET_RE = ("(() => { var input = document.querySelector('#fhId_RegisterExpires input'); if (!input) return false; "
          "window.__savedRE = input.value; var newVal = (window.__savedRE === '3600') ? '3601' : '3600'; "
          "input.value = newVal; input.dispatchEvent(new Event('input', {bubbles: true})); window.__newRE = newVal; return true; })()")
CHECK_RE = ("(() => { var input = document.querySelector('#fhId_RegisterExpires input'); "
            "return input && input.value === window.__newRE; })()")
RESTORE_RE = ("(() => { var input = document.querySelector('#fhId_RegisterExpires input'); if (!input) return false; "
              "input.value = window.__savedRE; input.dispatchEvent(new Event('input', {bubbles: true})); return true; })()")
CHECK_RESTORED_RE = ("(() => { var input = document.querySelector('#fhId_RegisterExpires input'); "
                     "return input && input.value === window.__savedRE; })()")

# DigMap 4096 字符（textarea 带 maxlength=4095，evaluate 直设值绕过并触发 input）
DIGMAP_FILL = ("(() => { var t = document.querySelector('#fhId_DigMap textarea'); if (!t) return false; "
               "t.value = new Array(4097).join('x'); t.dispatchEvent(new Event('input', {bubbles: true})); return true; })()")


def tags(kind, capa):
    return ["suite:regression", "type:" + kind, "module:network", "专项:" + capa]


def login_steps(route):
    return [
        {"action": "real.navigate", "path": "/login.html", "desc": "访问登录页"},
        {"action": "real.login", "desc": "管理员登录"},
        {"action": "real.navigate_spa", "route": route, "desc": "直达目标页面"},
        {"action": "real.wait", "ms": "1500", "desc": "等待页面加载"},
    ]


def err(form_item_sel):
    return 'div.el-form-item:has(' + form_item_sel + ') .el-form-item__error'


def close_alert():
    return [
        {"action": "real.click", "selector": ".el-message-box__btns .el-button--primary", "desc": "点击 OK 关闭提示弹窗"},
        {"action": "real.wait", "ms": "800", "desc": "等待弹窗关闭"},
    ]


cases = []

# ============ voipCallService ============
R_CS = '/network/voipSettings/voipCallService'

cases.append({
    "id": "INTL-VOIP-010", "title": "呼叫服务 Call Waiting 开关切换回读并恢复基线",
    "priority": "P1", "tags": tags("positive", "persist"),
    "precondition": PRECOND + "；出厂基线为 Call Waiting Enable",
    "steps": login_steps(R_CS) + [
        {"action": "real.click", "selector": "#fhId_CallWaitingDisable1", "desc": "选择 Disable 关闭呼叫等待"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 应用"},
        {"action": "real.wait", "ms": "2500", "desc": "等待配置生效"},
        {"action": "real.assert_checked", "selector": "#fhId_CallWaitingDisable1", "desc": "回读断言 Disable 已生效"},
        {"action": "real.click", "selector": "#fhId_CallWaitingEnable1", "desc": "切回 Enable 恢复基线"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 应用"},
        {"action": "real.wait", "ms": "2500", "desc": "等待配置恢复"},
        {"action": "real.assert_checked", "selector": "#fhId_CallWaitingEnable1", "desc": "回读断言 Enable 已恢复"},
        {"action": "real.screenshot", "name": "INTL-VOIP-010_callwaiting_toggle", "desc": "截图留证"},
    ],
})

cases.append({
    "id": "INTL-VOIP-011", "title": "呼叫服务热线号码 64 字符超长被前端拦截",
    "priority": "P1", "tags": tags("negative", "limit"),
    "precondition": PRECOND + "；运营商非 OMN_OMANTEL/PAK_PTCL/CHL_MP（否则 Hotline 区块不显示）",
    "steps": login_steps(R_CS) + [
        {"action": "real.click", "selector": "#fhId_HotlineEnableEnable1", "desc": "选择 Enable 展开热线号码输入框"},
        {"action": "real.wait", "ms": "800", "desc": "等待热线号码输入框显示"},
        {"action": "real.fill", "selector": "#fhId_HotlineNumber1 input", "value": "1234567890123456789012345678901234567890123456789012345678901234", "desc": "输入 64 字符热线号码"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_HotlineNumber1'), "text": "Please enter 1-63 characters.", "desc": "长度超限提示可见"},
        {"action": "real.screenshot", "name": "INTL-VOIP-011_hotline_len", "desc": "截图留证"},
    ],
})

cases.append({
    "id": "INTL-VOIP-012", "title": "呼叫服务发送增益 7 越界被前端拦截",
    "priority": "P1", "tags": tags("negative", "limit"),
    "precondition": PRECOND,
    "steps": login_steps(R_CS) + [
        {"action": "real.fill", "selector": "#fhId_TransmitGain1 input", "value": "7", "desc": "输入越界增益值 7"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_TransmitGain1'), "text": "Please enter an integer between -12 and 6.", "desc": "增益越界提示可见"},
        {"action": "real.screenshot", "name": "INTL-VOIP-012_gain_range", "desc": "截图留证"},
    ],
})

# ============ voipTimer ============
R_TM = '/network/voipSettings/voipTimer'

cases.append({
    "id": "INTL-VOIP-013", "title": "短位间隔定时器 11 越界被前端拦截",
    "priority": "P1", "tags": tags("negative", "limit"),
    "precondition": PRECOND,
    "steps": login_steps(R_TM) + [
        {"action": "real.fill", "selector": "#fhId_InterDigitTimerShort input", "value": "11", "desc": "输入越界短位间隔 11"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_InterDigitTimerShort'), "text": "Please enter an integer between 1 and 10.", "desc": "短位间隔越界提示可见"},
        {"action": "real.screenshot", "name": "INTL-VOIP-013_shortdigittimer", "desc": "截图留证"},
    ],
})

cases.append({
    "id": "INTL-VOIP-014", "title": "长位间隔定时器 21 越界被前端拦截",
    "priority": "P1", "tags": tags("negative", "limit"),
    "precondition": PRECOND,
    "steps": login_steps(R_TM) + [
        {"action": "real.fill", "selector": "#fhId_InterDigitTimerLong input", "value": "21", "desc": "输入越界长位间隔 21"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_InterDigitTimerLong'), "text": "Please enter an integer between 4 and 20.", "desc": "长位间隔越界提示可见"},
        {"action": "real.screenshot", "name": "INTL-VOIP-014_longdigittimer", "desc": "截图留证"},
    ],
})

cases.append({
    "id": "INTL-VOIP-015", "title": "拨号规则 Dig Map 4096 字符超长被前端拦截",
    "priority": "P1", "tags": tags("negative", "limit"),
    "precondition": PRECOND,
    "steps": login_steps(R_TM) + [
        {"action": "real.evaluate", "script": DIGMAP_FILL, "desc": "evaluate 直设 4096 字符 Dig Map 并触发 input"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_DigMap'), "text": "The length of Dig Map cannot be more than 4095 characters.", "desc": "Dig Map 超长提示可见"},
        {"action": "real.screenshot", "name": "INTL-VOIP-015_digmap_len", "desc": "截图留证"},
    ],
})

# ============ voipAdvanced ============
R_ADV = '/network/voipSettings/voipAdvanced'

cases.append({
    "id": "INTL-VOIP-016", "title": "SIP 注册周期 119 越界被前端拦截",
    "priority": "P1", "tags": tags("negative", "limit"),
    "precondition": PRECOND,
    "steps": login_steps(R_ADV) + [
        {"action": "real.fill", "selector": "#fhId_RegisterExpires input", "value": "119", "desc": "输入越界注册周期 119"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验结果"},
        {"action": "real.assert_text_contains", "selector": err('#fhId_RegisterExpires'), "text": "Please enter an integer between 120 and 65535.", "desc": "注册周期越界提示可见"},
        {"action": "real.screenshot", "name": "INTL-VOIP-016_regexpires", "desc": "截图留证"},
    ],
})

cases.append({
    "id": "INTL-VOIP-017", "title": "SIP 注册周期合法修改回读并恢复基线",
    "priority": "P1", "tags": tags("positive", "persist"),
    "precondition": PRECOND + "；页面其余定时器字段为设备有效出厂值（否则 Apply 会被必填校验拦截）",
    "steps": login_steps(R_ADV) + [
        {"action": "real.evaluate", "script": SET_RE, "desc": "记录当前注册周期并动态改为另一合法值"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 应用"},
        {"action": "real.wait", "ms": "2500", "desc": "等待配置生效"},
        {"action": "real.evaluate", "script": CHECK_RE, "desc": "回读断言新值已生效"},
        {"action": "real.evaluate", "script": RESTORE_RE, "desc": "恢复原注册周期"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 应用"},
        {"action": "real.wait", "ms": "2500", "desc": "等待配置恢复"},
        {"action": "real.evaluate", "script": CHECK_RESTORED_RE, "desc": "回读断言基线已恢复"},
        {"action": "real.screenshot", "name": "INTL-VOIP-017_regexpires_persist", "desc": "截图留证"},
    ],
})

# ============ voipMediaCoding ============
R_MC = '/network/voipSettings/voipMediaCoding'

cases.append({
    "id": "INTL-VOIP-018", "title": "媒体编码打包周期 9 非法值被前端拦截",
    "priority": "P1", "tags": tags("negative", "limit"),
    "precondition": PRECOND,
    "steps": login_steps(R_MC) + [
        {"action": "real.fill", "selector": "#fhId_PacketizationPeriod_0_0 input", "value": "9", "desc": "首行打包周期输入非法值 9"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 触发校验"},
        {"action": "real.wait", "ms": "1500", "desc": "等待校验弹窗"},
        {"action": "real.assert_text_contains", "selector": "body", "text": "Packetization Period must be an integer between 10 and 60!", "desc": "打包周期非法提示弹窗可见"},
        {"action": "real.screenshot", "name": "INTL-VOIP-018_packetperiod", "desc": "截图留证"},
    ] + close_alert(),
})

cases.append({
    "id": "INTL-VOIP-019", "title": "媒体编码首行编码模式切换回读并恢复基线",
    "priority": "P1", "tags": tags("positive", "persist"),
    "precondition": PRECOND + "；编码表 5 种编解码中至少存在一个未被当前行使用的模式可供切换",
    "steps": login_steps(R_MC) + [
        {"action": "real.evaluate", "script": SAVE_MC, "desc": "记录首行当前编码模式"},
        {"action": "real.evaluate", "script": PICK_OTHER_MC, "desc": "选择首行未使用的另一编码模式"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 应用"},
        {"action": "real.wait", "ms": "2500", "desc": "等待配置生效"},
        {"action": "real.evaluate", "script": CHECK_NEW_MC, "desc": "回读断言新编码模式已生效"},
        {"action": "real.evaluate", "script": RESTORE_MC, "desc": "恢复原编码模式"},
        {"action": "real.click", "selector": "#fhId_onApply", "desc": "点击 Apply 应用"},
        {"action": "real.wait", "ms": "2500", "desc": "等待配置恢复"},
        {"action": "real.evaluate", "script": CHECK_RESTORED_MC, "desc": "回读断言基线已恢复"},
        {"action": "real.screenshot", "name": "INTL-VOIP-019_mode_persist", "desc": "截图留证"},
    ],
})

# ---------- 合并写回 ----------
existing = json.load(io.open(VOIP_JSON, encoding='utf-8'))
by_id = {c['id']: c for c in existing}
for c in cases:
    by_id[c['id']] = c
new_ids = {c['id'] for c in cases}
out = [c for c in existing if c['id'] not in new_ids] + cases
io.open(VOIP_JSON, 'w', encoding='utf-8').write(json.dumps(out, ensure_ascii=False, indent=2))
print('voip.json 写入 %d 条（新增/覆盖 %d 条）' % (len(out), len(cases)))
