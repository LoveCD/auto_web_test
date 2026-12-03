# -*- coding: utf-8 -*-
"""解析 html_new_ui/src/menu/menudata.js，提取菜单树（path/title/component/层级）。"""
import re
import sys

SRC = r"\\10.96.166.72\zhangbin2311\product_common\product_common_intl\netmgr\web\web\UI\INTL\fiberweb\html_new_ui\src\menu\menudata.js"

def parse(path):
    with open(path, encoding="utf-8") as f:
        lines = f.readlines()

    nodes = []          # 所有节点: {depth, path, title, component, show}
    stack = []          # 当前路径上的节点 index
    root_depth = None

    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if stripped.startswith("var meunDefault") or stripped.startswith("meunDefault"):
            root_depth = None  # 深度以第一个 { 为基准
            continue
        # 花括号深度跟踪（粗略，忽略字符串内括号——本文件字符串内无裸大括号）
        depth_delta = stripped.count("{") - stripped.count("}")
        # 记录字段
        m_path = re.search(r"path\s*:\s*(?:function\(\)\s*\{|\'([^\']+)\'|\"([^\"]+)\")", stripped)
        m_title = re.search(r"title\s*:\s*[\'\"]([^\'\"]+)[\'\"]", stripped)
        m_comp = re.search(r"getRoute\(\s*[\'\"]([^\'\"]+)[\'\"]", stripped)
        m_show = re.search(r"show\s*:\s*function", stripped)

        if m_path or m_title or m_comp:
            depth = len(stack)
            node = {
                "line": i,
                "depth": depth,
                "path": m_path.group(1) if m_path else None,
                "title": m_title.group(1) if m_title else None,
                "component": m_comp.group(1) if m_comp else None,
            }
            nodes.append(node)
        if stripped.endswith("{"):
            stack.append(i)
        if stripped.endswith("}"):
            if stack:
                stack.pop()
    return nodes

def main():
    nodes = parse(SRC)
    # 输出 TSV：行号 | 深度 | path | title | component
    print("line\tdepth\tpath\ttitle\tcomponent")
    for n in nodes:
        print(f"{n['line']}\t{n['depth']}\t{n['path'] or ''}\t{n['title'] or ''}\t{n['component'] or ''}")

if __name__ == "__main__":
    main()
