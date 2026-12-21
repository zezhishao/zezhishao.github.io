"""Shared academic data and display conventions for the homepage and CV."""
import re
from datetime import date
from html import escape
from pathlib import Path
from urllib.parse import urlencode, urlsplit

import yaml
from markupsafe import Markup

ROOT = Path(__file__).resolve().parents[1]
GROUPS = ("journal", "conference")
SECTIONS = ("experience", "projects", "opensource", "honors")
TITLE_MINOR_WORDS = frozenset(
    "a an the and but for nor or so yet as at by from in into of on over through to "
    "toward towards under via with without".split()
)
# Keep the full citation in the paper list and the CV.
NEWS_VENUES = {
    "IEEE Trans. Pattern Anal. Mach. Intell. (TPAMI)": "TPAMI",
    "IEEE Trans. Knowl. Data Eng. (TKDE)": "TKDE",
    "Communications in Transportation Research (COMMTR)": "COMMTR",
    "ACM SIGKDD": "KDD",
    "ACM SIGKDD (ADS Track)": "KDD",
    "Proc. VLDB Endow.": "PVLDB",
    "ACM CIKM": "CIKM",
    "IEEE ICASSP": "ICASSP",
    "Journal of Command and Control": "JCC",
}
PDF_SOURCES = {
    "arxiv.org": "arXiv",
    "openreview.net": "OpenReview",
    "proceedings.neurips.cc": "NeurIPS",
    "www.vldb.org": "VLDB",
    "aclanthology.org": "ACL Anthology",
    "ojs.aaai.org": "AAAI",
    "pmc-oa-opendata.s3.amazonaws.com": "PubMed Central",
}


class UniqueLoader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        result = super().construct_mapping(node, deep)
        if len(result) != len(node.value):
            raise ValueError(f"YAML 存在重名字段，位置 {node.start_mark}")
        return result


def required(record, keys, location):
    for key in keys.split():
        if not record.get(key):
            raise ValueError(f"{location} 缺少 {key}")


def asset(path):
    source = (ROOT / path).resolve()
    if not source.is_file() or ROOT / "assets" not in source.parents or ".." in Path(path).parts or Path(path).is_absolute():
        raise ValueError(f"找不到本地资源或路径不合法 {path}")
    return source


def web_url(url):
    if not re.fullmatch(r"https?://[^\s{}\\]+", url) or not urlsplit(url).netloc:
        raise ValueError(f"网址无效 {url}")
    return url


def expand(value, variables):
    """Only expand named references, never interpret user content as a template."""
    if isinstance(value, str):
        def substitute(match):
            key = match[1]
            if key not in variables:
                raise ValueError(f"未知的资料引用 {{{key}}}")
            return str(variables[key])
        return re.sub(r"\{([a-z][a-z0-9_]+)\}", substitute, value)
    if isinstance(value, list):
        return [expand(v, variables) for v in value]
    if isinstance(value, dict):
        return {k: expand(v, variables) for k, v in value.items()}
    return value


def citation_details(p, zh=False):
    year = str(p["year"])
    pages = str(p.get("pages", "")).replace("--", "–")
    if p.get("volume"):
        number = f"({p['number']})" if p.get("number") else ""
        issue = f"{p['volume']}{number}" + (f": {pages}" if pages else "")
        return f"{year}，{issue}．" if zh else f"{issue}, {year}."
    if zh:
        return year + (f"：{pages}" if pages else "") + "．"
    if pages:
        return year + (", pp. " if p["group"] == "conference" else ", ") + pages + "."
    return year + "."


def display_title(title):
    """Apply title case for display only, keeping the source title for lookups and BibTeX."""
    def capitalize(match):
        word = match[0]
        # Leave model names, acronyms, variables and identifiers such as A&B_1 intact.
        if not re.fullmatch(r"[A-Za-z][a-z]+|[Aa]", word):
            return word
        prefix = title[:match.start()].rstrip()
        if (word.lower() in TITLE_MINOR_WORDS and prefix and not prefix.endswith((":", "?", "!", "—"))
                and match.end() < len(title)):
            return word.lower()
        return word.capitalize()

    # Treat the parts of hyphenated compounds separately, e.g. End-to-End.
    return re.sub(r"[\w&]+", capitalize, title)


def paper_links(p):
    """Choose one citation link and one full text, without network access at build time."""
    link = p.get("link", "")
    if link:
        host = urlsplit(web_url(link)).hostname
        labels = {"doi.org": "DOI", "arxiv.org": "arXiv", "openreview.net": "OpenReview",
                  "github.com": "Code", "dblp.org": "DBLP"}
        p.setdefault("label", labels.get(host, "Paper"))
        if host == "github.com":
            p.setdefault("code", link)

    # Also accept the previous single-link format.
    arxiv = p.get("arxiv")
    review = p.get("openreview")
    if link.startswith("https://arxiv.org/abs/"):
        arxiv = link.split("/abs/", 1)[1]
    if link.startswith("https://openreview.net/forum?id="):
        review = link.split("?id=", 1)[1]
    if arxiv is not None and (not isinstance(arxiv, str) or not re.fullmatch(r"\d{4}\.\d{4,5}(?:v\d+)?", arxiv)):
        raise ValueError(f"{p['key']} 的 arxiv 需填写带引号的论文编号")
    if review is not None and (not isinstance(review, str) or not re.fullmatch(r"[a-zA-Z0-9_-]+", review)):
        raise ValueError(f"{p['key']} 的 openreview 需填写论文的 forum id")
    for field in ("code", "fulltext"):
        if p.get(field):
            web_url(p[field])

    doi = p.get("doi")
    if doi is not None:
        if not isinstance(doi, str) or not re.fullmatch(r"10\.\d{4,9}/[^\s?#{}\\]+", doi):
            raise ValueError(f"{p['key']} 的 doi 需填写 10. 开头的 DOI 编号")
        if p.get("bib", {}).get("doi", doi) != doi:
            raise ValueError(f"{p['key']} 的 doi 与 bib.doi 不一致")
        p["link"], p["label"] = "https://doi.org/" + doi, "DOI"
    elif not link:
        if arxiv:
            p["link"], p["label"] = "https://arxiv.org/abs/" + arxiv, "arXiv"
        elif review:
            p["link"], p["label"] = "https://openreview.net/forum?id=" + review, "OpenReview"
        elif p.get("code"):
            p["link"], p["label"] = p["code"], "Code"

    pdf = p.get("pdf")
    if pdf and not isinstance(pdf, str):
        raise ValueError(f"{p['key']} 的 pdf 需填写网址或本地文件名")
    if pdf and "://" in pdf:
        p["pdf"] = web_url(pdf)
    elif arxiv:
        p["pdf"] = "https://arxiv.org/pdf/" + arxiv
    elif review:
        p["pdf"] = "https://openreview.net/pdf?id=" + review
    elif pdf:
        if not pdf.lower().endswith(".pdf") or Path(pdf).name != pdf:
            raise ValueError(f"{p['key']} 的本地 pdf 需填写 assets/pdf/ 下的 PDF 文件名")
        asset("assets/pdf/" + pdf)
        p["pdf"] = "/assets/pdf/" + pdf
    else:
        return
    host = urlsplit(p["pdf"]).hostname
    if p["pdf"].startswith("https://raw.githubusercontent.com/mlresearch/"):
        p["pdf_source"] = "PMLR"
    else:
        p["pdf_source"] = PDF_SOURCES.get(host, host)


def normalize_paper(p, profile):
    required(p, "key group authors title venue year", "论文 " + str(p.get("title", "")))
    p["key"] = str(p["key"])
    if not re.fullmatch(r"[\w.:/-]+", p["key"]) or p["group"] not in GROUPS:
        raise ValueError(f"{p['key']} 的 key 或 group 不合法")
    if not re.fullmatch(r"\d{4}", str(p["year"])):
        raise ValueError(f"{p['key']} 的 year 需为四位年份")
    p["authors"] = p["authors"].strip().rstrip(".") + "."
    p["display_title"] = display_title(p["title"])
    p["details"] = citation_details(p)
    if "title_zh" in p:
        required(p, "title_zh authors_zh venue_zh", p["key"] + " 中文引文")
        p["details_zh"] = citation_details(p, zh=True)
    if p["group"] == "journal" and p["venue"] in profile.get("journal_impact_factors", {}):
        metric = profile["journal_impact_factors"][p["venue"]]
        required(metric, "year value", p["venue"] + " 影响因子")
        p["impact_factor"] = f"IF {metric['value']} ({metric['year']})"
        if metric.get("quartile"):
            p["impact_factor"] += f", {metric['quartile']}"
    paper_links(p)
    # Profile-specific citation_for_view IDs can change. Use the paper's
    # numeric "All versions" ID, independent of the author's profile.
    if "google_scholar_cluster" in p:
        cluster = str(p["google_scholar_cluster"])
        if not re.fullmatch(r"[1-9][0-9]*", cluster):
            raise ValueError(f"{p['key']} 的 google_scholar_cluster 需为论文的纯数字编号")
        p["google_scholar_cluster"] = cluster
    for flag in ("show_in_news", "show_scholar_search"):
        if not isinstance(p.get(flag, True), bool):
            raise ValueError(f"{p['key']} 的 {flag} 需为 true 或 false")
    if p.get("accepted"):
        if not isinstance(p["accepted"], str) or re.search(r" \d{4}$", p["accepted"]):
            raise ValueError(f"{p['key']} 的 accepted 只需填写刊会名称，年份由 year 提供")
        p["accepted"] = f"{p['accepted']} {p['year']}"
    p.setdefault("news_label", p.get("feature", {}).get("alias") or p["display_title"].split(": ")[0])

    if "feature" not in p:
        return
    f = p["feature"]
    required(f, "order summary role", p["key"] + ".feature")
    if not isinstance(f["order"], int) or f["order"] < 1:
        raise ValueError(f"{p['key']} 的 feature.order 需为正整数")
    event = f.get("event", p["venue"])
    f["event"] = p.get("accepted") or f"{event} {p['year']}"
    f.setdefault("venue", p["venue"])
    f.setdefault("role_en", {"通讯作者": "Corresponding author", "第一作者": "First author",
                             "共同第一作者": "Co-first author"}.get(f["role"], f["role"]))
    names = p["authors"].split(", ")
    if len(names) > 3 and profile["name_en"] in ", ".join(names[:3]):
        f.setdefault("authors", ", ".join(names[:3]) + ", et al.")
    f.setdefault("authors", p["authors"])
    if p.get("award"):
        f.setdefault("award", p["award"])
        f.setdefault("award_en", p.get("award_en", f["award"]))
    cluster = p.get("google_scholar_cluster")
    if cluster or p.get("show_scholar_search", True):
        query = {"cluster": cluster} if cluster else {"q": f'"{p["title"]}"'}
        p["scholar"] = "https://scholar.google.com/scholar?" + urlencode(query)


def load(folder=ROOT / "data"):
    def read(name):
        with (folder / (name + ".yml")).open(encoding="utf-8") as source:
            return yaml.load(source, Loader=UniqueLoader)

    profile = read("profile")
    required(profile, "name name_en affiliation position photo address email homepage institution_url "
                      "scholar_userid github_username dblp_url orcid_id semanticscholar_id bio description", "profile.yml")
    if not isinstance(profile["bio"], list) or not isinstance(profile.get("bio_en", []), list):
        raise ValueError("profile.yml 的 bio 与 bio_en 需要逐段列出")
    asset(profile["photo"])
    if not re.fullmatch(r"[^@\s]+@[^@\s]+", profile["email"]):
        raise ValueError("profile.yml 邮箱格式错误")
    for key in ("homepage", "institution_url", "dblp_url"):
        web_url(profile[key])
    profile["homepage"] = profile["homepage"].rstrip("/")
    profile["scholar_url"] = "https://scholar.google.com/citations?user=" + profile["scholar_userid"]
    profile["github_url"] = "https://github.com/" + profile["github_username"]
    variables = {k: v for k, v in profile.items() if isinstance(v, (int, str))}
    variables.update({k + "_en": f"{v:,}" for k, v in profile.items() if isinstance(v, int)})
    profile = expand(profile, variables)
    sections = expand(read("sections"), variables)
    for key in SECTIONS:
        required(sections.get(key, {}), "title rows", "sections.yml " + key)
        for i, row in enumerate(sections[key]["rows"], 1):
            required(row, "label body", f"{key} 第 {i} 行")

    papers = []
    for item in read("publications"):
        refs = variables.copy()
        if "paper_citations" in item:
            refs["paper_citations"] = item["paper_citations"]
        papers.append(expand(item, refs))
    seen, orders, news = set(), set(), {}
    for p in papers:
        normalize_paper(p, profile)
        if p["key"] in seen:
            raise ValueError(f"论文 key 重复 {p['key']}")
        seen.add(p["key"])
        if "feature" in p:
            order = p["feature"]["order"]
            if order in orders:
                raise ValueError(f"代表作序号重复 {order}")
            orders.add(order)
        if p.get("show_in_news", True):
            venue = NEWS_VENUES.get(p["venue"], p["venue"])
            event = p.get("accepted") or f"{venue} {p['year']}"
            news.setdefault(event, []).append(p)
    featured = sorted((p for p in papers if "feature" in p), key=lambda p: p["feature"]["order"])
    events = sorted(news.items(), key=lambda item: item[0][-4:], reverse=True)
    groups = {key: [p for p in papers if p["group"] == key] for key in GROUPS}
    return dict(profile=profile, sections=sections, featured=featured, groups=groups,
                events=events, today=date.today())


TEX = {"\\": r"\textbackslash{}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}",
       "\u00a0": "~", "†": r"\dag{}", **{c: "\\" + c for c in "#$%&_{}"}}


def tex(text):
    return "".join(TEX.get(c, c) for c in str(text))


# The same deliberately small inline syntax is used in both editions.
INLINE = re.compile(r"\*\*(.+?)\*\*|\*([^*]+)\*|\[([^\]]+)\]\(([^)\s]+)\)")


def inline(text, pdf=False):
    render = tex if pdf else escape
    parts, pos = [], 0
    for m in INLINE.finditer(text):
        parts.append(render(text[pos:m.start()]))
        if m[3]:
            url = m[4]
            if not url.startswith("mailto:"):
                web_url(url)
            if pdf:
                parts.append(r"\href{" + tex(url) + "}{" + tex(m[3]) + "}")
            else:
                parts.append(f'<a href="{escape(url)}" target="_blank" rel="noopener">{escape(m[3])}</a>')
        else:
            body = inline(m[1] or m[2], pdf)
            tag = ("textbf" if m[1] else "textit") if pdf else ("strong" if m[1] else "em")
            parts.append("\\" + tag + "{" + body + "}" if pdf else f"<{tag}>{body}</{tag}>")
        pos = m.end()
    parts.append(render(text[pos:]))
    result = "".join(parts)
    return result if pdf else Markup(result)


def authors(text, name, pdf=False):
    if pdf:
        return tex(text).replace(tex(name), r"\underline{\textbf{" + tex(name) + "}}")
    result = escape(text).replace(escape(name), f"<strong><u>{escape(name)}</u></strong>")
    return Markup(re.sub(r"([*†])", r"<sup>\1</sup>", result))
