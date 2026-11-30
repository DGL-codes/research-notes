"""Build the reading website from the GitHub Wiki checkout."""

import argparse
import html
import json
from pathlib import Path
import re
import shutil
from string import Template
from urllib.parse import quote

import markdown
from markdown.extensions.toc import slugify_unicode

parser = argparse.ArgumentParser()
parser.add_argument("wiki", type=Path)
parser.add_argument("output", type=Path)
args = parser.parse_args()
assets = Path(__file__).parent
template = Template((assets / "page.html").read_text())
args.output.mkdir(parents=True, exist_ok=True)
(args.output / "articles").mkdir(exist_ok=True)
for name in ("style.css", "site.js"):
    shutil.copyfile(assets / name, args.output / name)
(args.output / ".nojekyll").touch()


def plain(value):
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", value)).split())


documents = []
for path in sorted(args.wiki.rglob("*.md")):
    if path.stem in {"Home", "LICENSE"} or path.name.startswith("_"):
        continue
    name = path.relative_to(args.wiki).with_suffix("").as_posix()
    source = path.read_text()
    # The page title is h1; headings inside the note start at h2.
    source = re.sub(r"^(#{1,5}) ", r"#\1 ", source, flags=re.MULTILINE)
    converter = markdown.Markdown(
        extensions=["extra", "toc", "sane_lists"],
        extension_configs={"toc": {"slugify": slugify_unicode}},
    )
    body = converter.convert(source)
    paragraphs = re.findall(r"<p>(.*?)</p>", body, flags=re.DOTALL)
    documents.append({
        "title": path.stem.replace("-", " "),
        "name": name,
        "url": "articles/" + quote(name, safe="/") + ".html",
        "file": "articles/" + name + ".html",
        "body": body,
        "toc": converter.toc,
        "text": plain(body),
        "summary": plain(paragraphs[0])[:120] if paragraphs else "",
    })


def render(title, root, current, content, toc=""):
    links = "".join(
        f'<a class="note-link {"selected" if current == d["name"] else ""}" '
        f'href="{root}{d["url"]}"'
        f'{" aria-current=\"page\"" if current == d["name"] else ""}>'
        f'{html.escape(d["title"])}</a>'
        for d in documents
    )
    return template.substitute(
        title=html.escape(title if title == "科研杂谈" else title + " · 科研杂谈"),
        root=root, navigation=links, content=content,
        home_current='aria-current="page"' if current == "Home" else "",
        toc=f'<p class="nav-label">本页目录</p>{toc}' if toc else "",
        mobile_toc=f'<details class="mobile-toc"><summary>本页目录</summary>{toc}</details>' if toc else "",
    )


cards = "".join(
    f'<a class="article-card" href="{d["url"]}">'
    f'<span class="card-label">科研笔记</span><h2>{html.escape(d["title"])}</h2>'
    f'<p>{html.escape(d["summary"])}…</p><span class="read-link">阅读全文</span></a>'
    for d in documents
)
home = (
    '<header class="page-heading"><span class="eyebrow">文章目录</span>'
    '<h1>科研杂谈</h1></header>'
    f'<div class="section-heading"><h2>全部文章</h2><span>{len(documents)} 篇</span></div>'
    f'<div class="article-list">{cards}</div>'
)
(args.output / "index.html").write_text(render("科研杂谈", "./", "Home", home))

for doc in documents:
    root = "../" * (doc["name"].count("/") + 1)
    body = doc["body"]
    for target in documents:
        for name in (target["name"], quote(target["name"])):
            body = body.replace(
                "https://github.com/DGL-codes/research-notes/wiki/" + name,
                root + target["url"],
            )
    content = (
        f'<header class="page-heading"><a class="eyebrow" href="{root}index.html">科研杂谈 / 科研笔记</a>'
        f'<h1>{html.escape(doc["title"])}</h1></header>'
        f'<article class="prose">{body}</article>'
        f'<div class="article-end"><a href="{root}index.html">返回文章目录</a>'
        f'<a href="https://github.com/DGL-codes/research-notes/wiki/{quote(doc["name"])}">在 Wiki 中编辑</a></div>'
    )
    destination = args.output / doc["file"]
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(render(doc["title"], root, doc["name"], content, doc["toc"]))

license_html = markdown.markdown((args.wiki / "LICENSE.md").read_text())
license_content = '<header class="page-heading"><span class="eyebrow">使用许可</span><h1>MIT License</h1></header>'
license_content += f'<article class="prose license">{license_html}</article>'
(args.output / "license.html").write_text(render("MIT License", "./", "LICENSE", license_content))
(args.output / "search-index.json").write_text(json.dumps(
    [{key: doc[key] for key in ("title", "url", "text")} for doc in documents], ensure_ascii=False,
))
print(f"Built {len(documents)} articles in {args.output}")
