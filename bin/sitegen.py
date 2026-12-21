"""Generate only the two language editions of the current single-page website."""
import hashlib
import re
import shutil
from html import escape

from jinja2 import Environment, FileSystemLoader, StrictUndefined
from markupsafe import Markup
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import get_lexer_by_name

from academic import ROOT, asset, authors, inline


def bibtex(p):
    extra = p.get("bib", {}).copy()
    kind = extra.pop("type", "article" if p["group"] == "journal" else "inproceedings")
    names = p["authors"].rstrip(".").replace(", ", " and ")
    fields = {
        "author": extra.pop("author", names).replace("*", "").replace("†", ""),
        "title": p["title"],
        "journal" if kind == "article" else "booktitle": p["venue"],
        "year": p["year"],
    }
    fields.update({k: p[k] for k in ("volume", "number", "pages") if k in p})
    if p.get("link", "").startswith("https://doi.org/"):
        fields["doi"] = p["link"].split("doi.org/", 1)[1]
    elif p.get("link"):
        fields["url"] = p["link"]
    fields.update(extra)
    if "pages" in fields:
        fields["pages"] = re.sub(r"[-–]+", "--", str(fields["pages"]))
    lines = [f"  {k} = {{{v}}}" for k, v in fields.items()]
    return f"@{kind}{{{p['key']},\n" + ",\n".join(lines) + "\n}"


def highlight_bibtex(p):
    return Markup(highlight(bibtex(p), get_lexer_by_name("bibtex"), HtmlFormatter(nowrap=True)))


def keywords(p):
    f = p.get("feature", {})
    terms = [f.get("alias", ""), f.get("event", ""), p.get("news_label", ""),
             p.get("topic_zh", ""), p.get("topic_en", "")]
    if "title_zh" in p:
        terms.extend(p[key] for key in ("title", "authors", "venue", "title_zh", "authors_zh", "venue_zh"))
    return " ".join(terms)


def render(data, dest):
    dest.mkdir(parents=True, exist_ok=True)
    profile = data["profile"]
    static = dest / "assets"
    for directory in ("css", "img", "js", "fonts", "pdf"):
        (static / directory).mkdir(parents=True, exist_ok=True)
    for css in ("home.css", "icons.css"):
        shutil.copyfile(ROOT / "website" / css, static / "css" / css)
    shutil.copytree(ROOT / "assets/fonts/zh", static / "fonts/zh", ignore=shutil.ignore_patterns(".*"))

    def copy(path):
        dest_file = static / path
        if not dest_file.is_file():
            src = asset("assets/" + path)
            dest_file.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dest_file)
        return dest_file

    for path in ("fonts/academicons.woff", "fonts/tabler-icons-outline.woff2", "img/lorenz.svg",
                 "js/highlight-search-term.js", "fonts/fa-solid-900.woff2", "fonts/fa-brands-400.woff2"):
        copy(path)
    for papers in data["groups"].values():
        for p in papers:
            if p.get("pdf", "").startswith("/assets/"):
                copy(p["pdf"].removeprefix("/assets/"))

    def url(path):
        file = copy(path)
        version = hashlib.sha256(file.read_bytes()).hexdigest()[:10]
        return f"/assets/{path}?{version}"

    env = Environment(loader=FileSystemLoader(ROOT / "website"), autoescape=True,
                      undefined=StrictUndefined, trim_blocks=True, lstrip_blocks=True)
    env.filters.update(inline=inline, authors=lambda text, name=profile["name_en"]: authors(text, name),
                       bibtex=highlight_bibtex, keywords=keywords)
    template = env.get_template("index.html")
    for zh, folder in [(True, dest), (False, dest / "en")]:
        def local(row, key):
            return row.get(key if zh else key + "_en", row.get(key, ""))

        folder.mkdir(exist_ok=True)
        html = template.render(**data, zh=zh, asset=url, local=local, tr=lambda cn, en: cn if zh else en)
        (folder / "index.html").write_text(html, encoding="utf-8")
    base = profile["homepage"]
    (dest / "robots.txt").write_text(f"User-agent: *\nDisallow:\n\nSitemap: {base}/sitemap.xml\n")
    (dest / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{escape(base)}/{suffix}</loc></url>\n" for suffix in ("", "en/"))
        + "</urlset>\n")
    for path in [*(ROOT / "website/static").glob("google*.html"), ROOT / "CNAME"]:
        if path.is_file():
            shutil.copyfile(path, dest / path.name)
    (dest / ".nojekyll").touch()
