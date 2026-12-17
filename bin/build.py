"""Build both outputs from a single, validated snapshot of data/."""
import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

try:
    import yaml
    from jinja2 import TemplateError
    import academic
    import resume
    import sitegen
except ImportError as error:
    sys.exit(f"{error}\n请先执行 python3 -m pip install -r requirements.txt")

ROOT = academic.ROOT
DIST = ROOT / "dist"
WORK = ROOT / ".local"


def build(target):
    data = academic.load()
    journals, conferences = (len(g) for g in data["groups"].values())
    print(f"已读取 {journals} 篇期刊、{conferences} 篇会议论文，含 {len(data['featured'])} 篇代表作。", flush=True)
    WORK.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="academic-", dir=WORK) as temp:
        staging = Path(temp)
        if target in ("all", "site", "check"):
            sitegen.render(data, staging / "website")
        if target in ("all", "resume", "tex", "check"):
            source = staging / "source"
            resume.render(data, source)
            if target == "tex":
                shutil.make_archive(str(staging / "Resume"), "zip", source)
            elif target != "check":
                try:
                    resume.compile_pdf(source).replace(staging / "Resume.pdf")
                except subprocess.CalledProcessError:
                    if (source / "main.log").is_file():
                        shutil.copyfile(source / "main.log", WORK / "main.log")
                        print("编译日志已保存到 .local/main.log", file=sys.stderr)
                    raise
        if target == "check":
            print("两种模板已通过试渲染。")
            return
        # Promote only finished outputs. A TeX failure leaves the previous build intact.
        DIST.mkdir(exist_ok=True)
        for name in ("website", "Resume.pdf", "Resume.zip"):
            item, output = staging / name, DIST / name
            if not item.exists():
                continue
            if output.is_dir():
                if not (output / ".nojekyll").is_file() or output.is_symlink():
                    raise ValueError(f"请先移走非自动生成的目录 {output}")
                output.rename(staging / "previous")
            item.replace(output)
            print(f"已生成 {output.relative_to(ROOT)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="从 data/ 生成双语个人主页和中文 PDF 简历")
    parser.add_argument("target", nargs="?", default="all", choices=["all", "site", "resume", "tex", "check"])
    args = parser.parse_args()
    try:
        build(args.target)
    except (OSError, ValueError, KeyError, TemplateError, yaml.YAMLError, subprocess.CalledProcessError) as error:
        sys.exit(f"生成失败，{error}")
