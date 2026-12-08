#!/usr/bin/env python3
"""
Renders elementor/homepage.json to a static HTML file using Elementor-like markup,
so the design can be checked in a browser without WordPress.
Output: dist/preview.html  (open it locally; not used by WordPress)
"""
import html
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent

# Minimal stand-in for Elementor's frontend CSS (container defaults + button base).
ELEMENTOR_BASE = """
*,*::before,*::after{box-sizing:border-box}
body{margin:0}
.e-con{display:flex;flex-direction:column;padding:10px;gap:20px;width:100%;position:relative}
.elementor-button{display:inline-flex;align-items:center;text-decoration:none;cursor:pointer;background:#69727d;color:#fff;fill:#fff}
.elementor-heading-title{margin:0;padding:0;line-height:1}
"""


def attrs(el, base):
    s = el["settings"]
    cls = f'{base} {s.get("css_classes", s.get("_css_classes", ""))}'.strip()
    eid = f' id="{s["_element_id"]}"' if s.get("_element_id") else ""
    return f'class="{cls}"{eid}'


def render(el):
    s = el["settings"]
    if el["elType"] == "container":
        inner = "".join(render(c) for c in el["elements"])
        return f'<div {attrs(el, "e-con e-con-full")}>{inner}</div>'
    kind = el["widgetType"]
    base = f"elementor-element elementor-widget elementor-widget-{kind}"
    if kind == "heading":
        tag = s.get("header_size", "h2")
        title = s["title"]
        if s.get("link"):
            title = f'<a href="{html.escape(s["link"]["url"])}">{title}</a>'
        body = f'<{tag} class="elementor-heading-title elementor-size-default">{title}</{tag}>'
    elif kind == "text-editor":
        body = s["editor"]
    elif kind == "button":
        body = (f'<div class="elementor-button-wrapper"><a class="elementor-button elementor-button-link elementor-size-sm" '
                f'href="{html.escape(s["link"]["url"])}"><span class="elementor-button-content-wrapper">'
                f'<span class="elementor-button-text">{s["text"]}</span></span></a></div>')
    elif kind == "html":
        body = s["html"]
    else:
        body = ""
    return f'<div {attrs(el, base)}>{body}</div>'


def main():
    for src, out in [(ROOT / "elementor" / "homepage.json", "preview.html")] + [
            (f, f"preview-{f.stem}.html") for f in sorted((ROOT / "elementor" / "pages").glob("*.json"))]:
        render_file(src, out)


def render_file(src, out_name):
    tpl = json.loads(src.read_text())
    css = (ROOT / "theme" / "medicalgfe" / "assets" / "css" / "main.css").read_text()
    js = (ROOT / "theme" / "medicalgfe" / "assets" / "js" / "main.js").read_text()
    page = (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        '<title>MedicalGFE preview</title>'
        '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap" rel="stylesheet">'
        f"<style>{ELEMENTOR_BASE}\n{css}</style></head><body>"
        + "".join(render(e) for e in tpl["content"])
        + f"<script>{js}</script></body></html>"
    )
    out = ROOT / "dist" / out_name
    out.write_text(page)
    print("Wrote", out)


if __name__ == "__main__":
    main()
