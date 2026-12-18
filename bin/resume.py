"""Render a self-contained XeLaTeX project and compile it without shell escape."""
import os
import shutil
import subprocess

from jinja2 import Environment, FileSystemLoader, StrictUndefined

from academic import ROOT, asset, authors, inline, tex


def render(data, dest):
    env = Environment(loader=FileSystemLoader(ROOT / "resume"), undefined=StrictUndefined,
                      variable_start_string="<<", variable_end_string=">>",
                      block_start_string="<%", block_end_string="%>", trim_blocks=True,
                      lstrip_blocks=True, keep_trailing_newline=True)
    profile = data["profile"]
    env.filters.update(tex=tex, inline=lambda s: inline(s, pdf=True),
                       authors=lambda s, name=profile["name_en"]: authors(s, name, pdf=True))
    source = asset(profile["photo"])
    if source.suffix.lower() not in (".jpg", ".jpeg", ".png"):
        raise ValueError("头像请使用 PNG 或 JPEG")
    dest.mkdir(parents=True, exist_ok=True)
    photo = "portrait" + source.suffix.lower()
    shutil.copyfile(source, dest / photo)
    for filename in ("cvstyle.sty", "header-art.pdf", "SiteSansSC-Bold.otf"):
        shutil.copyfile(ROOT / "resume" / filename, dest / filename)
    license_file = ROOT / "assets/fonts/zh/licenses/Source-Han-Sans-OFL.txt"
    shutil.copyfile(license_file, dest / license_file.name)
    text = env.get_template("main.tex").render(**data, photo=photo)
    (dest / "main.tex").write_text(text, encoding="utf-8")


def compile_pdf(dest):
    if shutil.which("tectonic"):
        cmd = ["tectonic", "--untrusted", "--keep-logs"]
        if os.environ.get("TECTONIC_CACHE_DIR") == str(ROOT / ".local/tectonic-cache"):
            cmd.append("--only-cached")
        subprocess.run(cmd + ["main.tex"], cwd=dest, check=True)
    elif shutil.which("xelatex"):
        cmd = ["xelatex", "-no-shell-escape", "-halt-on-error", "-interaction=batchmode", "main.tex"]
        for _ in range(2):
            subprocess.run(cmd, cwd=dest, check=True)
    else:
        raise ValueError("生成 PDF 需安装 Tectonic 或 XeLaTeX。可用 ./bin/build tex 导出 Overleaf 源码。")
    log = (dest / "main.log").read_text(encoding="utf-8", errors="replace")
    for line in log.splitlines():
        if "Missing character:" in line or "Overfull " in line:
            print("请检查排版", line)
    return dest / "main.pdf"
