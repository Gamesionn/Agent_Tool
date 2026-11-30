#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""用 structure.json 和本 skill 的模板生成 graph.html。"""
import json
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile

SKILL_DIR = Path(__file__).resolve().parent.parent
TEMPLATE = SKILL_DIR / "html" / "graph_template.html"
START_MARK = "/*__GRAPH_DATA__*/"
REGION_ID = "__isolated_region__"


def validate_tours(tours, edge_ids):
    if not isinstance(tours, list):
        raise ValueError("tours 应为数组")
    for i, tour in enumerate(tours):
        at = f"tours[{i}]"
        if not isinstance(tour, dict) or not isinstance(tour.get("title"), str) or not tour["title"].strip():
            raise ValueError(f"{at}.title 应为非空标题")
        steps = tour.get("steps")
        if not isinstance(steps, list) or not steps:
            raise ValueError(f"{at}.steps 至少需要一个阅读步骤")
        for j, step in enumerate(steps):
            where = f"{at}.steps[{j}]"
            if not isinstance(step, dict):
                raise ValueError(f"{where} 应为对象")
            edge = step.get("edge")
            if not isinstance(edge, str) or edge not in edge_ids:
                raise ValueError(f"{where}.edge 引用了不存在的边 {edge!r}")
            if not isinstance(step.get("note"), str) or not step["note"].strip():
                raise ValueError(f"{where}.note 应说明这一步要读什么")


def validate_graph(data):
    """验证模板需要的图结构，包括旧模型中省略 ID 的单条边。"""
    if not isinstance(data, dict):
        raise ValueError("structure.json 顶层应为对象")
    for field in ("nodes", "edges"):
        if not isinstance(data.get(field), list):
            raise ValueError(f"{field} 应为数组")

    used_ids = {REGION_ID}
    node_ids = set()

    def register(element_id, location):
        if not isinstance(element_id, str) or not element_id.strip():
            raise ValueError(f"{location} 应为非空字符串")
        if element_id in used_ids:
            raise ValueError(f"{location} 使用了重复或保留的 ID {element_id!r}")
        used_ids.add(element_id)

    for index, node in enumerate(data["nodes"]):
        if not isinstance(node, dict):
            raise ValueError(f"nodes[{index}] 应为对象")
        node_id = node.get("id")
        register(node_id, f"nodes[{index}].id")
        node_ids.add(node_id)

    edge_ids = set()
    for index, edge in enumerate(data["edges"]):
        if not isinstance(edge, dict):
            raise ValueError(f"edges[{index}] 应为对象")
        for field in ("source", "target"):
            endpoint = edge.get(field)
            if not isinstance(endpoint, str) or endpoint not in node_ids:
                raise ValueError(f"edges[{index}].{field} 引用了不存在的节点 {endpoint!r}")
        edge_id = edge.get("id") or f"{edge['source']}->{edge['target']}"
        register(edge_id, f"edges[{index}].id")
        edge_ids.add(edge_id)
        if "evidence" in edge and not isinstance(edge["evidence"], str):
            raise ValueError(f"edges[{index}].evidence 应为文字")
    validate_tours(data.get("tours", []), edge_ids)


def replace_data(template_text, data_json):
    before, marker, after = template_text.partition(START_MARK)
    if not marker or marker in after:
        raise ValueError("模板需要恰好一个图数据占位符")
    example = after.lstrip()
    if not example.startswith("{"):
        raise ValueError("模板占位符后需要一个 JSON 对象")
    _, end = json.JSONDecoder().raw_decode(example)
    # 保留 JSON 字符串的原值，并防止其中的 HTML 字符打断脚本元素。
    return before + data_json.replace("<", r"\u003c") + example[end:]


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if len(sys.argv) > 3:
        raise SystemExit("用法: python build_graph.py [structure.json] [graph.html]")
    struct = Path(sys.argv[1]) if len(sys.argv) >= 2 else Path(".codegraph/structure.json")
    out = Path(sys.argv[2]) if len(sys.argv) == 3 else struct.with_name("graph.html")

    try:
        if out.resolve() in (struct.resolve(), TEMPLATE.resolve()):
            raise ValueError("输出路径与输入模型或模板重合")
        data = json.loads(struct.read_text(encoding="utf-8-sig"))
        validate_graph(data)
        data_json = json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False)
        html = replace_data(TEMPLATE.read_text(encoding="utf-8"), data_json)
        # 同目录临时文件保证写入中断时仍可打开上一版结构图。
        tmp = NamedTemporaryFile(mode="w", encoding="utf-8", dir=out.parent, suffix=".tmp", delete=False)
        temp_path = Path(tmp.name)
        try:
            with tmp:
                tmp.write(html)
            temp_path.replace(out)
        finally:
            temp_path.unlink(missing_ok=True)
    except (ValueError, OSError) as exc:
        raise SystemExit(f"生成失败（{struct}）: {exc}") from exc
    print(f"已生成 {out.resolve()}（{len(data['nodes'])} 个节点，{len(data['edges'])} 条边）")


if __name__ == "__main__":
    main()
