from typing import Dict, Any, List


def generate_html(tree: Dict[str, Any], logs: List[str]) -> str:
    logs.append("[HTML] Starting HTML generation from layout tree")
    lines: List[str] = []
    lines.append('<!DOCTYPE html>')
    lines.append('<html lang="en">')
    lines.append('<head>')
    lines.append('  <meta charset="UTF-8" />')
    lines.append('  <meta name="viewport" content="width=device-width, initial-scale=1.0" />')
    lines.append('  <title>Generated Page</title>')
    lines.append('  <link rel="stylesheet" href="styles.css" />')
    lines.append('</head>')
    lines.append('<body>')

    for child in tree.get("children", []):
        _render_node(child, lines, indent=2)

    lines.append('</body>')
    lines.append('</html>')

    html = "\n".join(lines)
    logs.append(f"[HTML] Generated {len(lines)} lines of HTML")
    return html


def _render_node(node: Dict[str, Any], lines: List[str], indent: int = 0) -> None:
    pad = " " * indent
    t = node.get("type", "unknown")
    text = node.get("text") or ""
    children = node.get("children", [])

    if t == "navbar":
        lines.append(f'{pad}<nav class="navbar">')
        if text:
            lines.append(f'{pad}  <span class="nav-brand">{_escape(text)}</span>')
        lines.append(f'{pad}</nav>')

    elif t == "sidebar":
        lines.append(f'{pad}<aside class="sidebar">')
        if text:
            lines.append(f'{pad}  <p>{_escape(text)}</p>')
        for child in children:
            _render_node(child, lines, indent + 2)
        lines.append(f'{pad}</aside>')

    elif t == "layout":
        lines.append(f'{pad}<div class="layout">')
        for child in children:
            _render_node(child, lines, indent + 2)
        lines.append(f'{pad}</div>')

    elif t == "main":
        lines.append(f'{pad}<main class="main-content">')
        for child in children:
            _render_node(child, lines, indent + 2)
        lines.append(f'{pad}</main>')

    elif t == "row":
        lines.append(f'{pad}<div class="row">')
        for child in children:
            _render_node(child, lines, indent + 2)
        lines.append(f'{pad}</div>')

    elif t == "heading":
        tag = _pick_heading_tag(text)
        content = _escape(text) if text else "Heading"
        lines.append(f'{pad}<{tag} class="heading">{content}</{tag}>')

    elif t == "paragraph":
        content = _escape(text) if text else "Lorem ipsum dolor sit amet."
        lines.append(f'{pad}<p class="paragraph">{content}</p>')

    elif t == "button":
        label = _escape(text) if text else "Button"
        lines.append(f'{pad}<button class="btn">{label}</button>')

    elif t == "input":
        placeholder = _escape(text) if text else "Enter text..."
        lines.append(f'{pad}<input class="input-field" type="text" placeholder="{placeholder}" />')

    elif t == "form":
        lines.append(f'{pad}<form class="form">')
        if text:
            lines.append(f'{pad}  <label class="form-label">{_escape(text)}</label>')
        lines.append(f'{pad}  <input class="input-field" type="text" placeholder="Enter value..." />')
        lines.append(f'{pad}  <button class="btn btn-primary" type="submit">Submit</button>')
        lines.append(f'{pad}</form>')

    elif t == "card":
        lines.append(f'{pad}<div class="card">')
        if text:
            lines.append(f'{pad}  <div class="card-body">')
            lines.append(f'{pad}    <p>{_escape(text)}</p>')
            lines.append(f'{pad}  </div>')
        for child in children:
            _render_node(child, lines, indent + 2)
        lines.append(f'{pad}</div>')

    elif t == "table":
        lines.append(f'{pad}<div class="table-wrapper">')
        lines.append(f'{pad}  <table class="table">')
        lines.append(f'{pad}    <thead><tr><th>Column 1</th><th>Column 2</th><th>Column 3</th></tr></thead>')
        lines.append(f'{pad}    <tbody>')
        lines.append(f'{pad}      <tr><td>{_escape(text) if text else "Data"}</td><td>—</td><td>—</td></tr>')
        lines.append(f'{pad}    </tbody>')
        lines.append(f'{pad}  </table>')
        lines.append(f'{pad}</div>')

    elif t == "image":
        alt = _escape(text) if text else "image"
        lines.append(f'{pad}<div class="image-placeholder" aria-label="{alt}">')
        lines.append(f'{pad}  <span>{alt}</span>')
        lines.append(f'{pad}</div>')

    elif t == "root":
        for child in children:
            _render_node(child, lines, indent)

    else:
        pass


def _escape(text: str) -> str:
    return (text
            .replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace('"', "&quot;"))


def _pick_heading_tag(text: str) -> str:
    if len(text) > 60:
        return "h3"
    if len(text) > 30:
        return "h2"
    return "h1"
