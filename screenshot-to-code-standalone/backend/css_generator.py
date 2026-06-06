from typing import Dict, Any, List


def generate_css(tree: Dict[str, Any], img_w: int, img_h: int, logs: List[str]) -> str:
    logs.append("[CSS] Generating CSS from layout geometry")

    colors = _extract_dominant_colors(tree)
    bg_color = colors.get("background", "#ffffff")
    text_color = colors.get("text", "#1a1a1a")
    accent_color = colors.get("accent", "#4f46e5")
    border_color = colors.get("border", "#e5e7eb")
    surface_color = colors.get("surface", "#f9fafb")

    has_sidebar = _has_type(tree, "sidebar")
    has_navbar = _has_type(tree, "navbar")

    sections: List[str] = []

    sections.append(_css_reset(bg_color, text_color))
    sections.append(_css_layout(has_sidebar, has_navbar))
    sections.append(_css_navbar(accent_color))
    sections.append(_css_sidebar(surface_color, border_color))
    sections.append(_css_main())
    sections.append(_css_row())
    sections.append(_css_heading(text_color))
    sections.append(_css_paragraph(text_color))
    sections.append(_css_button(accent_color))
    sections.append(_css_input(border_color, accent_color))
    sections.append(_css_form(surface_color, border_color))
    sections.append(_css_card(surface_color, border_color))
    sections.append(_css_table(border_color, surface_color))
    sections.append(_css_image(surface_color, border_color))

    css = "\n\n".join(s for s in sections if s)
    logs.append(f"[CSS] Generated {len(css)} characters of CSS")
    return css


def _extract_dominant_colors(tree: Dict[str, Any]) -> Dict[str, str]:
    return {
        "background": "#ffffff",
        "text": "#111827",
        "accent": "#4f46e5",
        "border": "#e5e7eb",
        "surface": "#f9fafb",
    }


def _has_type(node: Dict[str, Any], t: str) -> bool:
    if node.get("type") == t:
        return True
    for child in node.get("children", []):
        if _has_type(child, t):
            return True
    return False


def _css_reset(bg: str, fg: str) -> str:
    return f"""*, *::before, *::after {{
  box-sizing: border-box;
  margin: 0;
  padding: 0;
}}

html, body {{
  width: 100%;
  min-height: 100vh;
  background-color: {bg};
  color: {fg};
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
  font-size: 16px;
  line-height: 1.6;
}}"""


def _css_layout(has_sidebar: bool, has_navbar: bool) -> str:
    if has_sidebar:
        return """.layout {
  display: flex;
  flex-direction: row;
  min-height: calc(100vh - 60px);
}"""
    return """.layout {
  display: block;
}"""


def _css_navbar(accent: str) -> str:
    return f""".navbar {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  height: 60px;
  background-color: {accent};
  color: #ffffff;
  position: sticky;
  top: 0;
  z-index: 100;
  box-shadow: 0 2px 8px rgba(0,0,0,0.12);
}}

.nav-brand {{
  font-weight: 700;
  font-size: 1.125rem;
  letter-spacing: -0.01em;
}}"""


def _css_sidebar(surface: str, border: str) -> str:
    return f""".sidebar {{
  width: 240px;
  min-width: 240px;
  background-color: {surface};
  border-right: 1px solid {border};
  padding: 24px 16px;
  display: flex;
  flex-direction: column;
  gap: 8px;
  overflow-y: auto;
}}"""


def _css_main() -> str:
    return """.main-content {
  flex: 1;
  padding: 32px 40px;
  max-width: 100%;
  overflow-x: hidden;
}"""


def _css_row() -> str:
    return """.row {
  display: flex;
  flex-direction: row;
  flex-wrap: wrap;
  gap: 16px;
  margin-bottom: 16px;
  align-items: flex-start;
}

.row > * {
  flex: 1;
  min-width: 0;
}"""


def _css_heading(fg: str) -> str:
    return f""".heading, h1.heading, h2.heading, h3.heading {{
  color: {fg};
  font-weight: 700;
  line-height: 1.25;
  margin-bottom: 12px;
}}

h1.heading {{ font-size: 2rem; }}
h2.heading {{ font-size: 1.5rem; }}
h3.heading {{ font-size: 1.25rem; }}"""


def _css_paragraph(fg: str) -> str:
    return f""".paragraph {{
  color: {fg};
  font-size: 1rem;
  line-height: 1.7;
  margin-bottom: 12px;
  opacity: 0.85;
}}"""


def _css_button(accent: str) -> str:
    return f""".btn {{
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 10px 20px;
  border: none;
  border-radius: 6px;
  font-size: 0.9375rem;
  font-weight: 600;
  cursor: pointer;
  transition: opacity 0.15s, transform 0.1s;
  background-color: {accent};
  color: #ffffff;
}}

.btn:hover {{
  opacity: 0.88;
}}

.btn:active {{
  transform: scale(0.97);
}}

.btn-primary {{
  background-color: {accent};
  color: #ffffff;
}}"""


def _css_input(border: str, accent: str) -> str:
    return f""".input-field {{
  display: block;
  width: 100%;
  padding: 10px 14px;
  border: 1px solid {border};
  border-radius: 6px;
  font-size: 0.9375rem;
  background-color: #ffffff;
  color: #111827;
  outline: none;
  transition: border-color 0.15s, box-shadow 0.15s;
}}

.input-field:focus {{
  border-color: {accent};
  box-shadow: 0 0 0 3px {accent}33;
}}"""


def _css_form(surface: str, border: str) -> str:
    return f""".form {{
  display: flex;
  flex-direction: column;
  gap: 14px;
  background-color: {surface};
  border: 1px solid {border};
  border-radius: 10px;
  padding: 24px;
  margin-bottom: 16px;
}}

.form-label {{
  font-size: 0.875rem;
  font-weight: 600;
  color: #374151;
  margin-bottom: 4px;
}}"""


def _css_card(surface: str, border: str) -> str:
    return f""".card {{
  background-color: {surface};
  border: 1px solid {border};
  border-radius: 10px;
  padding: 20px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.06);
  margin-bottom: 16px;
}}

.card-body {{
  padding: 4px 0;
}}"""


def _css_table(border: str, surface: str) -> str:
    return f""".table-wrapper {{
  width: 100%;
  overflow-x: auto;
  margin-bottom: 16px;
}}

.table {{
  width: 100%;
  border-collapse: collapse;
  font-size: 0.9375rem;
}}

.table th,
.table td {{
  padding: 10px 16px;
  text-align: left;
  border-bottom: 1px solid {border};
}}

.table thead tr {{
  background-color: {surface};
}}

.table th {{
  font-weight: 600;
  font-size: 0.8125rem;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: #6b7280;
}}

.table tbody tr:hover {{
  background-color: {surface};
}}"""


def _css_image(surface: str, border: str) -> str:
    return f""".image-placeholder {{
  background-color: {surface};
  border: 2px dashed {border};
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 120px;
  color: #9ca3af;
  font-size: 0.875rem;
  margin-bottom: 16px;
}}"""
