"""Rebuild the CV's section rules, heading font and profile icons.

Optional maintenance tool. Requires fonttools, brotli and reportlab
in addition to the project's regular Python dependencies.
"""
from pathlib import Path

import yaml
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.reportLabPen import ReportLabPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.ttLib import TTFont
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parents[1]
# Pages 2–9 in header-art.pdf. Code points and credits follow website/icons.css.
ICONS = [
    ("tabler-icons-outline.woff2", [0xEAE5, 0xEAE8, 0xEB54]),  # Mail, pin, world
    ("academicons.woff", [0xE9D4, 0xE94F, 0xE9D9, 0xE96E]),  # Scholar, DBLP, ORCID, Semantic Scholar
    ("fa-brands-400.woff2", [0xF09B]),  # GitHub
]


class CanvasPen(ReportLabPen):
    """The PDF canvas path uses close() instead of the graphics API's closePath()."""
    def _closePath(self):
        self.path.close()


def build_heading_font():
    """Recombine the website's WOFF2 shards into a small XeLaTeX font."""
    sections = yaml.safe_load((ROOT / "data/sections.yml").read_text(encoding="utf-8"))
    text = (ROOT / "resume/main.tex").read_text(encoding="utf-8")
    text += "".join(section["title"] for section in sections.values())
    points = {ord(ch) for ch in text if "\u4e00" <= ch <= "\u9fff"}
    cmap = {code: f"uni{code:04X}" for code in sorted(points)}
    shards = {"core"} | {f"{code // 1024:03x}" for code in points}
    cmap[32] = "space"
    outlines = {".notdef": T2CharStringPen(1000, None).getCharString()}
    metrics = {".notdef": (1000, 0)}
    for shard in sorted(shards):
        source = ROOT / f"assets/fonts/zh/source-han-sans-bold-{shard}.woff2"
        with TTFont(source) as font:
            mapping = font.getBestCmap()
            glyphs = font.getGlyphSet()
            for code in sorted(cmap.keys() & mapping.keys()):
                name = mapping[code]
                metrics[cmap[code]] = font["hmtx"][name]
                pen = T2CharStringPen(metrics[cmap[code]][0], glyphs)
                glyphs[name].draw(pen)
                outlines[cmap[code]] = pen.getCharString()
            if shard == "core":
                names = {i: font["name"].getDebugName(i) for i in (0, 1, 2, 4, 5, 6, 13, 14)}
                timestamp = font["head"].created
    missing = [chr(code) for code, name in cmap.items() if name not in outlines]
    if missing:
        raise ValueError(f"网站字体缺少标题用字：{''.join(missing)}")

    builder = FontBuilder(1000, isTTF=False)
    builder.setupHead(created=timestamp, modified=timestamp)
    builder.setupGlyphOrder([".notdef", *cmap.values()])
    builder.setupCharacterMap(cmap)
    builder.setupCFF(names[6], {"FullName": names[4], "FamilyName": names[1],
                                "Weight": names[2]}, outlines, {})
    builder.setupHorizontalMetrics(metrics)
    builder.setupHorizontalHeader(ascent=1160, descent=-288)
    builder.setupNameTable(names)
    builder.setupOS2(sTypoAscender=880, sTypoDescender=-120, usWinAscent=1160,
                     usWinDescent=288, usWeightClass=700)
    builder.setupPost()
    builder.save(ROOT / "resume/SiteSansSC-Bold.otf")


def build_artwork():
    pdf = Canvas(str(ROOT / "resume/header-art.pdf"), invariant=True, pageCompression=1)
    pdf.setTitle("CV | Section rule and profile icons")
    pdf.setAuthor("Zezhi Shao | Tabler Icons, Academicons, Font Awesome Free by Fonticons, Inc.")
    # Match .section-title::after at 26% opacity on white paper.
    pdf.setPageSize((420, 1))
    pdf.linearGradient(0, 0, 420, 0, ["#dbc4c6", "#ffffff"])
    pdf.showPage()

    for filename, codes in ICONS:
        with TTFont(ROOT / "assets/fonts" / filename) as font:
            glyphs = font.getGlyphSet()
            for code in codes:
                glyph = glyphs[font.getBestCmap()[code]]
                bounds = BoundsPen(glyphs)
                glyph.draw(bounds)
                left, bottom, right, top = bounds.bounds
                pdf.setPageSize((right - left, top - bottom))
                pdf.translate(-left, -bottom)
                pdf.setFillColor("#761c24")
                path = pdf.beginPath()
                glyph.draw(CanvasPen(glyphs, path))
                pdf.drawPath(path, fill=1, stroke=0, fillMode=1)
                pdf.showPage()
    pdf.save()


if __name__ == "__main__":
    build_heading_font()
    build_artwork()
