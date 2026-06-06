from typing import List, Dict, Any


def build_tree(regions: List[Dict[str, Any]], img_w: int, img_h: int, logs: List[str]) -> Dict[str, Any]:
    logs.append("[TREE] Building layout tree from detected regions")

    sorted_regions = sorted(regions, key=lambda r: (r["y"], r["x"]))

    root: Dict[str, Any] = {
        "type": "root",
        "x": 0, "y": 0,
        "w": img_w, "h": img_h,
        "children": [],
        "text": None,
    }

    navbar = next((r for r in sorted_regions if r["type"] == "navbar"), None)
    sidebar = next((r for r in sorted_regions if r["type"] == "sidebar"), None)

    if navbar:
        root["children"].append(_make_node(navbar))

    if sidebar:
        sidebar_node = _make_node(sidebar)
        content_regions = [r for r in sorted_regions if r["type"] not in ("navbar", "sidebar")]
        grouped = _group_into_rows(content_regions, img_w)
        main_node: Dict[str, Any] = {
            "type": "main",
            "x": sidebar["x"] + sidebar["w"],
            "y": navbar["y"] + navbar["h"] if navbar else 0,
            "w": img_w - sidebar["w"],
            "h": img_h,
            "children": grouped,
            "text": None,
        }
        layout_node: Dict[str, Any] = {
            "type": "layout",
            "x": 0, "y": navbar["y"] + navbar["h"] if navbar else 0,
            "w": img_w, "h": img_h,
            "children": [sidebar_node, main_node],
            "text": None,
        }
        root["children"].append(layout_node)
    else:
        content_regions = [r for r in sorted_regions if r["type"] not in ("navbar",)]
        grouped = _group_into_rows(content_regions, img_w)
        main_node = {
            "type": "main",
            "x": 0,
            "y": navbar["y"] + navbar["h"] if navbar else 0,
            "w": img_w, "h": img_h,
            "children": grouped,
            "text": None,
        }
        root["children"].append(main_node)

    logs.append(f"[TREE] Tree built with {_count_nodes(root)} nodes")
    return root


def _group_into_rows(regions: List[Dict[str, Any]], img_w: int) -> List[Dict[str, Any]]:
    if not regions:
        return []

    rows: List[List[Dict]] = []
    current_row: List[Dict] = []
    row_y_max = -1

    for region in sorted(regions, key=lambda r: r["y"]):
        if not current_row:
            current_row.append(region)
            row_y_max = region["y"] + region["h"]
        else:
            if region["y"] < row_y_max - 10:
                current_row.append(region)
                row_y_max = max(row_y_max, region["y"] + region["h"])
            else:
                rows.append(current_row)
                current_row = [region]
                row_y_max = region["y"] + region["h"]

    if current_row:
        rows.append(current_row)

    nodes = []
    for row in rows:
        if len(row) == 1:
            nodes.append(_make_node(row[0]))
        else:
            min_x = min(r["x"] for r in row)
            max_x = max(r["x"] + r["w"] for r in row)
            min_y = min(r["y"] for r in row)
            max_y = max(r["y"] + r["h"] for r in row)
            row_node: Dict[str, Any] = {
                "type": "row",
                "x": min_x, "y": min_y,
                "w": max_x - min_x, "h": max_y - min_y,
                "children": [_make_node(r) for r in sorted(row, key=lambda r: r["x"])],
                "text": None,
            }
            nodes.append(row_node)

    return nodes


def _make_node(region: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "type": region["type"],
        "x": region["x"],
        "y": region["y"],
        "w": region["w"],
        "h": region["h"],
        "text": region.get("text"),
        "confidence": region.get("confidence", 0.5),
        "children": [],
    }


def _count_nodes(node: Dict[str, Any]) -> int:
    count = 1
    for child in node.get("children", []):
        count += _count_nodes(child)
    return count
