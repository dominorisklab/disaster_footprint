"""Compile Markdown into a portable, bilingual site with no runtime services."""

import base64
import re
from pathlib import Path

import mistune

try:
    import tomllib
except ModuleNotFoundError:
    import tomli as tomllib

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
SITE = ROOT / "site"
VERSION = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
CHAPTERS = [
    "index",
    "start",
    "economy",
    "events",
    "simulation",
    "results",
    "experiments",
    "references",
]
MARKDOWN = mistune.create_markdown(plugins=["table"])


def embed(match):
    path = DOCS / "figures" / match.group(1)
    mime = "svg+xml" if path.suffix == ".svg" else "png"
    encoded = base64.b64encode(path.read_bytes()).decode()
    return f'src="data:image/{mime};base64,{encoded}"'


def build(zh=False):
    folder = DOCS / "zh" if zh else DOCS
    filename, other = ("zh.html", "index.html") if zh else ("index.html", "zh.html")
    lang = "zh-CN" if zh else "en"
    zoom = "放大图表" if zh else "Enlarge figure"
    close = "关闭" if zh else "Close"
    switch = "English" if zh else "中文"
    subtitle = "模型与使用指南" if zh else "Model & user guide"
    links, sections = [], []
    for n, key in enumerate(CHAPTERS):
        raw = (folder / f"{key}.md").read_text(encoding="utf-8")
        title, body = raw[2:].split("\n", 1)
        label = title if n else ("概览" if zh else "Overview")
        links.append(f'<a href="#{key}"><span>{n}</span>{label}</a>')
        content = MARKDOWN(body)
        # Reuse descriptive Markdown alt text as a numbered print caption.
        if "<img " in content:
            number = f"图 {n + 1}" if zh else f"Fig. {n + 1}."
            content = re.sub(
                r'<p>(<img [^>]*alt="([^"]*)"[^>]*>)</p>',
                rf"<figure>\1<figcaption><b>{number}</b>\2</figcaption></figure>",
                content,
            )
        content = re.sub(r'src="(?:\.\./)?figures/(.*?)"', embed, content)
        content = re.sub(r'href="([a-z]+)\.md"', r'href="#\1"', content)
        content = content.replace("<table>", '<div class="table"><table>').replace(
            "</table>", "</table></div>"
        )
        sections.append(f'<section id="{key}"><h1>{title}</h1>{content}</section>')
    css = (ROOT / "tools" / "guide.css").read_text(encoding="utf-8")
    page = f"""<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Disaster Footprint Model · {subtitle}</title><style>{css}</style></head>
<body><header><div class="bar">
<b>Disaster Footprint Model</b><span>v{VERSION}</span>
<a id="lang" href="{other}" lang="{"en" if zh else "zh"}">{switch}</a></div></header>
<div class="layout"><nav aria-label="{subtitle}"><strong>{subtitle}</strong>{"".join(links)}</nav>
<main>{"".join(sections)}</main></div>
<dialog id="zoom"><form method="dialog"><button>{close} ×</button></form><div></div></dialog>
<script>
const zoom = document.getElementById("zoom");
document.querySelectorAll("main img").forEach(image => {{
  const button = document.createElement("button");
  button.className = "enlarge";
  button.setAttribute("aria-label", "{zoom} · " + image.alt);
  button.title = "{zoom}";
  image.replaceWith(button);
  button.append(image);
  button.addEventListener("click", () => {{
    zoom.querySelector("div").replaceChildren(image.cloneNode());
    zoom.showModal();
  }});
}});
zoom.addEventListener("click", e => {{if (e.target === zoom) zoom.close();}});
const menu = [...document.querySelectorAll("nav a")];
const chapters = [...document.querySelectorAll("section")];
function highlight() {{
  let i = chapters.filter(c => c.getBoundingClientRect().top < 165).length - 1;
  i = Math.max(0,i);
  if (window.innerHeight + window.scrollY >= document.body.scrollHeight - 3) i = chapters.length-1;
  menu.forEach((a,k)=>a.classList.toggle("active",k===i));
  document.getElementById("lang").href="{other}#" + chapters[i].id;
}}
window.addEventListener("scroll",highlight,{{passive:true}});
window.addEventListener("load",highlight);
</script></body></html>"""
    assert set(re.findall(r'href="#([^"]+)"', page)) == set(CHAPTERS)
    assert page.count('src="data:image/') == 6
    assert page.count("<figure>") == 6
    assert page.count("<table>") >= 6
    (SITE / filename).write_text(page, encoding="utf-8")


if __name__ == "__main__":
    SITE.mkdir(exist_ok=True)
    build()
    build(zh=True)
    print("Built site/index.html and site/zh.html")
