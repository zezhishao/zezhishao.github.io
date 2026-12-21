"""Regression tests use private copies; no fixture enters the published site."""
import shutil
import tempfile
import unittest
from html import unescape
from pathlib import Path
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

import academic
import resume
import sitegen


class BuildTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.data = self.root / "data"
        shutil.copytree(academic.ROOT / "data", self.data)

    def test_one_edit_reaches_both_templates(self):
        # Insert a new paper with LaTeX special characters and no sidecar BibTeX.
        path = self.data / "publications.yml"
        path.write_text("""- key: demo_2099
  title: "Study of A&B_1 at 50%"
  authors: "Alex Example*, Lee Example"
  group: conference
  venue: Example
  year: 2099
  link: https://doi.org/10.0000/example_1
  accepted: Example
  feature:
    order: 9999
    role: 第一作者
    summary: "**测试** 方法"
""" + path.read_text())
        data = academic.load(self.data)
        paper = data["groups"]["conference"][0]
        self.assertEqual(paper["accepted"], "Example 2099")
        self.assertIn("doi = {10.0000/example_1}", sitegen.bibtex(paper))
        self.assertIn("Alex Example and Lee Example", sitegen.bibtex(paper))
        sitegen.render(data, self.root / "web")
        resume.render(data, self.root / "tex")
        tex = (self.root / "tex/main.tex").read_text()
        self.assertIn(r"Study of A\&B\_1 at 50\%", tex)
        self.assertIn(r"\textbf{测试}", tex)
        self.assertNotIn(data["profile"]["welcome"], tex)
        for file in ("index.html", "en/index.html"):
            html = (self.root / "web" / file).read_text()
            self.assertIn("Study of A&amp;B_1 at 50%", html)
            self.assertIn("Example 2099", html)
            self.assertIn("<strong>测试</strong>", html)
            self.assertEqual(html.count('class="ref-number"'), sum(map(len, data["groups"].values())))
        self.assertFalse((self.root / "web/cv").exists())
        self.assertFalse((self.root / "web/Resume.pdf").exists())

    def test_citation_and_full_text_are_independent(self):
        fields = dict(key="links", group="conference", year=2026, authors="A. Author",
                      title="Sample paper", venue="Conference")
        cases = [
            ({"doi": "10.1000/demo", "arxiv": "2401.12340", "openreview": "X-1",
              "pdf": "https://example.org/demo.pdf"}, "DOI", "https://example.org/demo.pdf"),
            ({"doi": "10.1000/demo", "arxiv": "2401.12340"}, "DOI", "https://arxiv.org/pdf/2401.12340"),
            ({"arxiv": "2401.12340v2", "openreview": "X-1"}, "arXiv", "https://arxiv.org/pdf/2401.12340v2"),
            ({"openreview": "X-1"}, "OpenReview", "https://openreview.net/pdf?id=X-1"),
            ({"link": "https://arxiv.org/abs/2401.12340"}, "arXiv", "https://arxiv.org/pdf/2401.12340"),
            ({"code": "https://github.com/example/demo"}, "Code", None),
        ]
        for resources, label, pdf in cases:
            with self.subTest(resources=resources):
                paper = dict(fields, **resources)
                academic.normalize_paper(paper, {})
                self.assertEqual(paper["label"], label)
                self.assertEqual(paper.get("pdf"), pdf)
                if label == "DOI":
                    self.assertEqual(paper["link"], "https://doi.org/10.1000/demo")
                    self.assertIn("doi = {10.1000/demo}", sitegen.bibtex(paper))

    def test_paper_link_validation(self):
        for resources in ({"arxiv": 2301.0123}, {"openreview": "id=test&x=y"},
                          {"doi": "https://doi.org/10.1000/demo"}, {"pdf": "../other.pdf"},
                          {"fulltext": "javascript:void(0)"},
                          {"doi": "10.1000/demo", "bib": {"doi": "10.1000/other"}}):
            with self.subTest(resources=resources), self.assertRaises(ValueError):
                academic.paper_links(dict(key="example", **resources))

    def test_unfeatured_pdfs_are_published_and_html_is_labeled(self):
        path = self.data / "publications.yml"
        path.write_text("""- key: localonly
  group: journal
  title: Local paper
  authors: Example
  venue: Example
  year: 2099
  doi: "10.1000/demo"
  pdf: local.pdf
- key: readonly
  group: journal
  title: Web article
  authors: Example
  venue: Example
  year: 2099
  fulltext: https://example.org/read
""" + path.read_text())
        pdf = self.root / "assets/pdf/local.pdf"
        pdf.parent.mkdir(parents=True)
        pdf.write_bytes(b"%PDF-test")
        # Resolve just the test PDF from the fixture without writing to project assets.
        def asset(name):
            return pdf if name == "assets/pdf/local.pdf" else site_asset(name)

        site_asset = academic.asset
        with patch.object(academic, "asset", asset), patch.object(sitegen, "asset", asset):
            data = academic.load(self.data)
            sitegen.render(data, self.root / "web")
        resume.render(data, self.root / "tex")
        self.assertEqual((self.root / "web/assets/pdf/local.pdf").read_bytes(), pdf.read_bytes())
        tex = (self.root / "tex/main.tex").read_text()
        self.assertIn("https://doi.org/10.1000/demo", tex)
        self.assertNotIn("local.pdf", tex)
        for filename, label in (("index.html", "全文"), ("en/index.html", "Full text")):
            html = (self.root / "web" / filename).read_text()
            row = html.split('<li id="J1"')[1].split("</li>")[0]
            self.assertIn('href="/assets/pdf/local.pdf"', row)
            self.assertIn('>[PDF]</a>', row)
            web = html.split('<li id="J2"')[1].split("</li>")[0]
            self.assertIn(f'>[{label}]</a>', web)
            self.assertNotIn('[PDF]', web)

    def test_title_case_is_for_display_only(self):
        original = "HUTFormer: a long-term study of U-Net With Next-x-Token prediction"
        display = "HUTFormer: A Long-Term Study of U-Net with Next-x-Token Prediction"
        path = self.data / "publications.yml"
        path.write_text(f"""- key: mixedcase
  group: conference
  title: "{original}"
  authors: Example Author
  venue: Example
  year: 2099
  feature:
    order: 9999
    role: 第一作者
    summary: 测试
""" + path.read_text())
        data = academic.load(self.data)
        paper = data["groups"]["conference"][0]
        self.assertEqual(paper["title"], original)
        self.assertEqual(paper["display_title"], display)
        self.assertIn("title = {" + original + "}", sitegen.bibtex(paper))
        self.assertEqual(parse_qs(urlsplit(paper["scholar"]).query), {"q": [f'"{original}"']})
        sitegen.render(data, self.root / "web")
        resume.render(data, self.root / "tex")
        for file in ("index.html", "en/index.html"):
            html = (self.root / "web" / file).read_text()
            self.assertIn(f'title="{display}"', html)
            self.assertIn(f'<h3 class="title" lang="en">{display}</h3>', html)
            self.assertIn(f'“{display}.”', html)
            self.assertIn(f'Example Author. {display}.', html)
        tex = (self.root / "tex/main.tex").read_text()
        self.assertEqual(tex.count(display), 3)

    def test_scholar_links_use_paper_clusters_or_title_search(self):
        data = academic.load(self.data)
        sitegen.render(data, self.root / "web")
        for file, search_label in (("index.html", "Google Scholar 检索"),
                                   ("en/index.html", "Search Google Scholar")):
            html = (self.root / "web" / file).read_text()
            self.assertNotIn("citation_for_view=", html)
            self.assertIn(f'href="{data["profile"]["scholar_url"]}"', html)
            for paper in data["featured"]:
                links = html.split(f'class="paper" id="{paper["key"]}"')[1].split('class="links">')[1].split('</div>')[0]
                if not paper.get("show_scholar_search", True) and not paper.get("google_scholar_cluster"):
                    self.assertNotIn("scholar.google.com", links)
                    self.assertNotIn("Google Scholar", links)
                    continue
                url = urlsplit(paper["scholar"])
                self.assertEqual((url.scheme, url.netloc, url.path),
                                 ("https", "scholar.google.com", "/scholar"))
                if "google_scholar_cluster" in paper:
                    expected = {"cluster": [paper["google_scholar_cluster"]]}
                    label = "Google Scholar"
                else:
                    expected = {"q": [f'"{paper["title"]}"']}
                    label = search_label
                self.assertEqual(parse_qs(url.query), expected)
                self.assertIn(f'href="{paper["scholar"]}"', links)
                self.assertIn(f'>{label}</a>', links)

    def test_reject_profile_record_as_scholar_cluster(self):
        with self.assertRaisesRegex(ValueError, "google_scholar_cluster"):
            academic.normalize_paper(dict(key="example", group="conference", year=2026,
                                          authors="Example", title="Sample", venue="Example",
                                          google_scholar_cluster="QBXC_7Xd1GUC"), {})

    def test_chinese_citation_in_lists_and_search(self):
        path = self.data / "publications.yml"
        path.write_text("""- key: bilingual
  group: journal
  title: Sample paper
  authors: "{name_en}, Alex Example"
  venue: Sample journal
  title_zh: 中文论文示例
  authors_zh: "{name}，某作者"
  venue_zh: 示例学报
  year: 2099
  volume: 3
  number: 2
  pages: 11--18
""" + path.read_text())
        data = academic.load(self.data)
        article = data["groups"]["journal"][0]
        profile = data["profile"]
        sitegen.render(data, self.root / "web")
        resume.render(data, self.root / "tex")
        tex = (self.root / "tex/main.tex").read_text()
        self.assertIn(r"\underline{\textbf{" + profile["name"] + "}}，某作者．中文论文示例", tex)
        self.assertIn(f"《示例学报》，{article['year']}，3(2): 11–18．", tex)
        for file, title in (("index.html", article["title_zh"]), ("en/index.html", "Sample Paper")):
            html = (self.root / "web" / file).read_text()
            row = html.split('<li id="J1" data-keywords="')[1].split("</li>")[0]
            keywords, body = row.split('">', 1)
            self.assertIn(title, unescape(body))
            self.assertIn(article["title_zh"], unescape(keywords))
            self.assertIn(article["title"], unescape(keywords))

    def test_journal_impact_factor_in_both_lists_and_languages(self):
        data = academic.load(self.data)
        papers = data["groups"]["journal"]
        sitegen.render(data, self.root / "web")
        resume.render(data, self.root / "tex")
        tex = (self.root / "tex/main.tex").read_text()
        for venue, metric in data["profile"]["journal_impact_factors"].items():
            quartile = f", {metric['quartile']}" if metric.get("quartile") else ""
            label = f"[IF {metric['value']} ({metric['year']}){quartile}]"
            articles = [p for p in papers if p["venue"] == venue]
            featured = sum("feature" in p for p in articles)
            self.assertEqual(tex.count(label), len(articles) + featured)
            for paper in articles:
                self.assertNotIn(label, sitegen.bibtex(paper))
            for file in ("index.html", "en/index.html"):
                html = (self.root / "web" / file).read_text()
                selected, rest = html.split('<section id="papers">')
                self.assertEqual(selected.count(label), featured)
                self.assertEqual(rest.count(label), len(articles))

    def test_cv_header_uses_profile_and_includes_artwork(self):
        data = academic.load(self.data)
        data["profile"]["homepage"] = "https://cv.example.org"
        dest = self.root / "tex"
        resume.render(data, dest)
        tex = (dest / "main.tex").read_text()
        self.assertIn(r"\cvHomepageURL}{https://cv.example.org}", tex)
        self.assertNotIn("semanticscholar.org/author/", tex)
        self.assertNotIn("Semantic Scholar", (dest / "cvstyle.sty").read_text())
        self.assertIn("https://orcid.org/" + str(data["profile"]["orcid_id"]), tex)
        for filename in ("header-art.pdf", "SiteSansSC-Bold.otf"):
            self.assertEqual((dest / filename).read_bytes(),
                             (academic.ROOT / "resume" / filename).read_bytes())
        self.assertTrue((dest / "Source-Han-Sans-OFL.txt").is_file())

    def test_reject_duplicate_keys(self):
        path = self.data / "publications.yml"
        path.write_text(path.read_text() + "\n" + path.read_text())
        with self.assertRaisesRegex(ValueError, "论文 key 重复"):
            academic.load(self.data)

    def test_news_groups_visible_papers_once_by_year_and_venue(self):
        data = academic.load(self.data)
        papers = [p for group in data["groups"].values() for p in group]
        visible = [p for p in papers if p.get("show_in_news", True)]
        hidden = [p for p in papers if not p.get("show_in_news", True)]
        self.assertTrue({"zhao2022metro", "liang2022basicts"} <= {p["key"] for p in hidden})
        events = data["events"]
        self.assertCountEqual([p["key"] for _, group in events for p in group],
                              [p["key"] for p in visible])
        years = [int(group[0]["year"]) for _, group in events]
        self.assertEqual(years, sorted(years, reverse=True))
        self.assertEqual(len(dict(events)), len(events))
        for name, group in events:
            for p in group:
                venue = academic.NEWS_VENUES.get(p["venue"], p["venue"])
                self.assertEqual(name, p.get("accepted") or f"{venue} {p['year']}")
        sitegen.render(data, self.root / "web")
        for file in ("index.html", "en/index.html"):
            html = (self.root / "web" / file).read_text()
            news = html.split('<section id="news">')[1].split("</section>")[0]
            self.assertEqual(news.count("<li>"), len(events))
            self.assertEqual(news.count("<a "), len(visible))
            paper_list = html.split('<section id="papers">')[1].split("</section>")[0]
            for paper in hidden:
                if paper.get("link"):
                    self.assertNotIn(paper["link"], unescape(news))
                    self.assertIn(paper["link"], unescape(paper_list))
            self.assertIn('tabindex="0"', news)

    def test_reject_unresolved_reference(self):
        path = self.data / "profile.yml"
        path.write_text(path.read_text() + '\nunknown: "{missing_field}"\n')
        with self.assertRaisesRegex(ValueError, "missing_field"):
            academic.load(self.data)

    def test_inline_formatting_escapes_text(self):
        self.assertEqual(academic.inline("**A&B**"), "<strong>A&amp;B</strong>")
        self.assertEqual(academic.inline("**A&B**", True), r"\textbf{A\&B}")
        self.assertEqual(academic.inline("<script>"), "&lt;script&gt;")
        with self.assertRaises(ValueError):
            academic.inline("[bad](javascript:alert)")


if __name__ == "__main__":
    unittest.main()
