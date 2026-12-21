# 邵泽志 · 个人主页与学术简历

仓库用同一份资料生成中英文单页网站和中文 PDF 简历。**日常更新从 [data/](data/) 开始。** 改完保存，在 VS Code 按 **⌘⇧B**，或在项目根目录运行 `./bin/build`。

| 想做的事 | 打开文件 | 常用字段 |
| --- | --- | --- |
| 改职位、邮箱、头像、简介或统计数字 | [data/profile.yml](data/profile.yml) | `position`、`email`、`photo`、`bio`、`citations` |
| 新增论文、发布接收动态、调整代表作 | [data/publications.yml](data/publications.yml) | `key`、`year`、`accepted`、`feature` |
| 修改教育经历、科研项目、开源贡献或荣誉 | [data/sections.yml](data/sections.yml) | `experience`、`projects`、`opensource`、`honors` |

第一次在新电脑上使用，请先看[安装环境](#安装环境)。只想了解实现，可以直接读[代码阅读顺序](#代码阅读顺序)。

## 生成与预览

在 VS Code 中打开整个仓库文件夹。默认构建任务由 [.vscode/tasks.json](.vscode/tasks.json) 配置，和终端命令使用同一个入口。

```bash
./bin/build
python3 -m http.server 4000 --bind 127.0.0.1 --directory dist/website
```

- **网站**位于 `dist/website/`。打开 [中文首页](http://127.0.0.1:4000/) 或 [英文首页](http://127.0.0.1:4000/en/)。页面从站点根目录加载资源，直接双击 HTML 会缺少样式。
- **简历**位于 `dist/Resume.pdf`。macOS 可用 `open dist/Resume.pdf` 打开。页脚年月取自构建日期，论文编号随列表顺序生成。
- 预览服务运行时，改完资料再按一次 **⌘⇧B**，刷新浏览器即可。按 **Ctrl+C** 停止预览。如果 4000 端口已有本项目的服务，直接打开上面的链接即可。

| 命令 | 用途 | 产物 |
| --- | --- | --- |
| `./bin/build` | 同一次读取数据，生成两份成品 | 网站和 PDF |
| `./bin/build check` | 校验数据并试渲染两套模板，不调用 TeX | 保留现有成品 |
| `./bin/build site` | 仅生成网站 | `dist/website/` |
| `./bin/build resume` | 仅编译简历 | `dist/Resume.pdf` |
| `./bin/build tex` | 导出独立 LaTeX 工程，可上传 Overleaf 并选择 XeLaTeX | `dist/Resume.zip` |

`dist/` 由构建脚本管理。保留修改时请编辑源文件。全量构建会先在临时目录完成渲染和编译，编译失败时原有成品仍可使用。按需导出的 ZIP 只在执行 `tex` 时更新。

## 日常维护

### 更新个人资料

简介按段落写入 `bio`，用于中文首页和简历。`welcome` 是仅在网站展示的来信邀请。英文内容通常使用同名字段加 `_en`，例如 `bio_en` 和 `position_en`。未提供译文的共用字段沿用中文。英文内容需要手动维护。

- **改邮箱**时只改 `email`。主页、简历抬头和欢迎语中的 `{email}` 会一起更新。
- **换头像**可以直接替换 `assets/img/portrait.png`，建议保持 5∶6 的宽高比。也可以把新的 PNG 或 JPEG 放入 `assets/img/`，再更新 `photo` 的仓库相对路径。
- **更新统计数字**时在 `profile.yml` 修改 `citations`、`basicts_stars`、`total_stars`。`{basicts_stars_en}` 会显示带千分位的数字。单篇论文的引用量写在该论文的 `paper_citations` 中，在 `feature.award` 和 `feature.award_en` 中用 `{paper_citations}` 引用，概述中不重复。引用量、Stars 和简介中的概括性数字由本人核实后更新。

简介、项目正文与代表作概述支持 `**粗体**`、`*斜体*` 和 `[文字](https://example.org)`。直接输入普通文本即可，渲染器会处理 HTML 与 LaTeX 特殊字符。YAML 使用空格缩进，包含冒号、井号或星号的文本建议加引号。

### 新增一篇论文

在 [publications.yml](data/publications.yml) 里插入一条记录。下面是可以直接用于试验的虚构示例，正式使用前请换成真实内容。

```yaml
- key: "example2027"
  group: "conference"
  title: "Example: A New Method"
  authors: "First Author†, Zezhi Shao*, Another Author."
  venue: "Example Conference"
  year: 2027
  link: "https://example.org/paper"
  accepted: "Example"
  topic_zh: "时间序列建模"
  topic_en: "Time series modeling"
```

1. 前六项是必填字段。`key` 是唯一且稳定的标识，`group` 填 `journal` 或 `conference`。两边都按文件中的先后顺序分别编号，最新论文可插到同类最前面。作者之间用英文逗号和空格分隔，`*` 表示通讯作者，`†` 表示共同第一作者。
2. 补充 `volume`、`number`、`pages` 可生成卷期页码。论文链接按下方规则填写，暂时没有的字段可以省略。
3. **近期动态**默认收录新增的会议和期刊论文。网页按年份倒序排列，同年按文件顺序，同年同刊会合并。滚动列表可查看往年记录。用 `topic_zh` 和 `topic_en` 写简短的中英文研究主题。链接文字依次取 `news_label`、`feature.alias` 或标题中英文冒号前的部分。
4. 新录用时可填 `accepted`，只写刊会简称，年份取自 `year`。正式发表后移除该字段，动态仍保留，代表作在网页和 PDF 中的 `Just Accepted` 标记会随之撤下。常用刊会的简称在 [bin/academic.py](bin/academic.py) 的 `NEWS_VENUES` 中统一维护，其他刊会默认显示 `venue`。
5. 若某篇论文只需从中英文近期动态中隐藏，在该条记录里与 `year` 同级写 `show_in_news: false`。后续构建会保留此设置，完整论文列表和 PDF 简历不受影响。
6. 中文论文可在同一条记录中补充 `title_zh`、`authors_zh`、`venue_zh`，参见 `shao2025decision`。中文主页和简历的论文列表用中文引文，英文主页使用英文题录。中英文页面都可以按两种语言检索。
7. 英文题名按原文填写在 `title` 中。构建时，网站和简历会自动将英文展示标题统一为 Title Case，保留 HUTFormer、U-Net 等名称的大小写。BibTeX 和 Google Scholar 题名检索仍使用原题，中文题名保持原样。

### 维护论文链接与全文

在论文的 `year` 下方填写资源。以 STID 为例，下面三行就能生成 DOI、PDF 和代码入口。

```yaml
  doi: "10.1145/3511808.3557702"
  arxiv: "2208.05233"
  code: "https://github.com/GestaltCogTeam/STID"
```

| 位置 | 选择规则 |
| --- | --- |
| 近期动态、论文列表和简历的主链接 | 依次使用正式 `doi`、指定的出版页 `link`、`arxiv`、`openreview`、`code`。可用 `label` 指定出版页名称，如 PMLR。 |
| 网站代表作与完整列表的 PDF | 依次使用 `pdf` 外部直链、arXiv、OpenReview、本地文件。悬停可查看来源。简历只显示主链接。 |
| 仅有网页版全文 | 用 `fulltext` 填写网页地址。没有 PDF 时显示“全文”或“Full text”。 |

- `doi` 填出版方的 DOI 编号，BibTeX 会自动引用它。预印本用 `arxiv` 填编号并加引号，保留末尾的零。`openreview` 填论坛网址中 `id=` 后的编号，保留大小写。例如 `openreview: "shYu2hOIOg"`。已有的单个 `link` 网址也能继续使用。
- 优先填写已核对的官方公开 PDF 直链。有 arXiv 或 OpenReview 编号时，系统能自动生成 PDF 链接。缺少这些来源时，可用公开档案库或作者主页的可靠全文链接。
- 只有在没有合适外链且确认允许公开时，才将文件放到 `assets/pdf/`（如不存在可新建），例如 `pdf: "2026_Venue_Model.pdf"`。构建时会检查并复制完整论文列表实际使用的本地文件。
- 新增或替换链接时，打开全文核对题名和作者，再删除冗余文件。构建和测试可离线运行，只校验字段格式和本地文件，不会检查外部网站的可用性。

### 将论文列为代表作

在同一条论文记录下，按下面的缩进追加字段。`feature` 与 `year` 同级。`order` 选一个尚未使用的正整数，数字越小越靠前。

```yaml
  feature:
    order: 13
    role: "通讯作者"
    summary: "用一两句话说明**方法和主要贡献**。"
    summary_en: "Describe the **method and contribution**."
  abstract: "Full abstract in English."
  code: "https://example.org/code"
```

- 代表作在网站和简历中共用 `order`、`role` 和 `summary`。按想要的展示顺序调整 `order` 即可，完整论文列表的编号保持不变。
- `feature.event` 可指定刊会简称，`feature.ccf` 可标注分区。若不再展示为代表作，移除整个 `feature` 块即可。
- 期刊影响因子在 [data/profile.yml](data/profile.yml) 的 `journal_impact_factors` 中按 `venue` 全名维护。更新影响因子所属年度 `year` 和数值 `value` 时，可同时填入当年 JCR 分区 `quartile`（如 `Q1`）。代表作和完整列表共用同一个标注，BibTeX 保持原样。
- `abstract` 是在网页上展开的完整摘要，`code` 用于生成代码按钮。
- 在 Google Scholar 中核对论文题名和作者，从“所有版本”链接复制 `cluster=` 后面的数字，填写为 `google_scholar_cluster: "8860540048115438117"`（以 STEP 为例）。作者档案中对应论文的“被引用次数”链接里，单个 `cites=` 编号也可用于定位同一篇论文。不要复制会变化的 `citation_for_view` 编号。暂无编号时省略该字段，网页会提供按完整题名检索的入口。
- 论文尚未公开时，可在 `year` 同级设置 `show_scholar_search: false`，隐藏中英文代表作的题名检索入口。日后填入 `google_scholar_cluster` 即可直接显示对应的 Google Scholar 链接。
- 网页的引用按钮自动生成 BibTeX。若展示作者使用了 `et al.`，可在 `bib.author` 中用 `and` 分隔完整作者。`bib.journal` 或 `bib.booktitle` 可补充正式刊会全称。

### 添加项目或荣誉

打开 [sections.yml](data/sections.yml)，在对应栏目的 `rows` 中复制一行并修改。以下示例放在 `projects.rows` 下。

```yaml
    - label: "科研项目"
      body: "**项目名称**，主持"
      detail: "项目期限或补充说明"
      label_en: "Research grant"
      body_en: "**Project title**, Principal Investigator"
      detail_en: "Project duration or other details"
```

`label` 在左栏，`body` 在右栏。可选的 `subtitle` 紧跟正文，`detail` 在下一行。顺序由 `rows` 决定。新增栏目时需要同步调整两种模板，单纯增加记录只改 YAML 即可。

## 代码阅读顺序

```text
data/                     唯一的内容来源
  └─ bin/academic.py      解析 YAML、校验、替换变量、整理代表作和动态
       ├─ bin/sitegen.py  + website/  → dist/website/
       └─ bin/resume.py   + resume/   → dist/Resume.pdf
assets/                   两个渲染器使用的图片、字体、论文及网页资源
```

1. 先看 [bin/build](bin/build) 和 [bin/build.py](bin/build.py)。前者选择本地环境，后者读取一次数据、按目标调用渲染器，最后替换生成文件。
2. 再看 [bin/academic.py](bin/academic.py) 的 `load()` 和 `normalize_paper()`。这里决定数据如何分组、缺省字段如何补全，以及动态、代表作和论文列表如何共享记录。修改两边都需要遵循的规则，从这里入手。
3. **网站**从 [website/index.html](website/index.html) 读起，论文部分在 [website/papers.html](website/papers.html)。页面样式在 [website/home.css](website/home.css)，图标在 [website/icons.css](website/icons.css)。[bin/sitegen.py](bin/sitegen.py) 使用 Jinja 渲染两种语言，生成 BibTeX、站点地图和爬虫规则，并把 [website/static/](website/static/) 的 Google 验证文件放到站点根目录。
4. **简历**从 [resume/main.tex](resume/main.tex) 查看栏目顺序，从 [resume/cvstyle.sty](resume/cvstyle.sty) 调整字体、颜色、页边距和行距。`main.tex` 含有 Jinja 占位符，`<< … >>` 输出值，`<% … %>` 控制循环和条件。[bin/resume.py](bin/resume.py) 先生成真正的 TeX，再调用编译器。需要手动编辑独立工程时，先运行 `./bin/build tex`。
5. **网页交互**集中在 [assets/js/](assets/js/)。`lorenz.js` 绘制粒子动画，`reveal.js` 在栏目和论文首次进入视野时逐项显示内容，`progress-bar.js` 管理锚点和阅读进度，`bibsearch.js` 负责检索，`publications.js` 管理摘要和引用，`theme.js` 切换主题，`visitors.js` 处理访客地图回退。

要核对动态的分组和显示文字，可从论文的 `venue`、`year` 和 `news_label` 开始，沿 `normalize_paper()` → `load()` 中的 `events` → `website/index.html` 中的 `id="news"` 依次查看。

## 安装环境

使用 Python 3.10 或更高版本和 Bash。在 macOS、Linux 或 WSL 的仓库根目录运行以下命令。

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
./bin/build check
.venv/bin/python -m unittest discover -s bin
```

生成 PDF 还需要 **Tectonic** 或安装了 ctex、Fandol 和 TeX Gyre Pagella 的 **XeLaTeX**。macOS 可用 `brew install tectonic`。Tectonic 首次编译通常需要联网获取宏包和字体。生成网站、检查模板或导出 ZIP 都可以独立于 TeX 编译器运行。

- [requirements.txt](requirements.txt) 是日常构建的 Python 依赖清单。`bin/build` 依次查找 `.venv/bin/`、`.local/bin/` 和系统路径。
- `.local/` 存放本机工具、TeX 缓存和构建临时文件。`.local/`、`.venv/`、`dist/` 都被 Git 忽略。保留本机的 `.local/` 可以继续离线编译。
- [bin/test_build.py](bin/test_build.py) 使用临时数据测试两种输出、重复标识、变量解析和字符转义，不修改正式资料。

<details>
<summary>可选维护 · 更新简历标题字体、渐变线和页首图标</summary>

页首的 Homepage 等链接来自 `data/profile.yml`。简历的栏目标题使用网站思源黑体粗体的子集 [SiteSansSC-Bold.otf](resume/SiteSansSC-Bold.otf)，新增用字缺失时自动回退到 Fandol 黑体。[header-art.pdf](resume/header-art.pdf) 的第 1 页是标题渐变线，第 2 至 9 页是网站使用的 Tabler、Academicons 和 Font Awesome 图标。导出 LaTeX 工程时会一并打包字体、许可和矢量图。

日常编译无需重新制作这些文件。更改栏目名称后想补齐思源黑体字形，或更换图标和渐变线时，可在已安装项目依赖的环境中运行以下命令。

```bash
.venv/bin/python -m pip install fonttools brotli reportlab
.venv/bin/python bin/build_cv_art.py
./bin/build resume
```

</details>

<details>
<summary>可选维护 · 重新生成网页字体</summary>

字体文件和许可已放在 [assets/fonts/zh/](assets/fonts/zh/)。普通增删文字无需重新生成字体。若要优化首屏字体分片，可从 [Belleza](https://github.com/google/fonts/tree/main/ofl/belleza)、[朱雀仿宋](https://github.com/TrionesType/zhuque/releases/tag/v0.212) 和 [思源黑体](https://github.com/adobe-fonts/source-han-sans/tree/release/OTF/SimplifiedChinese) 获取字体及许可，将下方路径换成本机文件路径。

```bash
.venv/bin/python -m pip install fonttools brotli
.venv/bin/python bin/build_zh_fonts.py \
  --belleza /path/Belleza-Regular.ttf --belleza-license /path/Belleza-OFL.txt \
  --zhuque /path/ZhuqueFangsong-Regular.ttf --zhuque-license /path/Zhuque-OFL.txt \
  --source-han-bold /path/SourceHanSansSC-Bold.otf \
  --source-han-bold-license /path/SourceHanSans-LICENSE.txt
```

脚本会更新字体分片和 `assets/css/chinese-fonts.css`。思源黑体的子集使用 `Site Sans SC` 名称，以遵守原字体的保留名称要求。

</details>

## 检查与发布

| 遇到的情况 | 处理办法 |
| --- | --- |
| 修改后页面没有变化 | 保存 YAML，重新构建，确认预览服务指向 `dist/website/`，再刷新页面 |
| 提示重复的 key、代表作序号或未知变量 | 在 `data/` 搜索报错中的字段或标识，修正后运行 `./bin/build check` |
| 找不到资源 | 核对文件名大小写。`photo` 是从仓库根目录开始的路径，论文 `pdf` 的本地路径从 `assets/pdf/` 开始 |
| 网页正常但 PDF 编译失败 | 查看终端输出和 `.local/main.log`（若有）。也可导出 ZIP 到 Overleaf 检查 |
| 新增论文后分页变化 | 打开 PDF 检查页尾与下一页开头，优先精简代表作概述，需要调整间距时再改 `cvstyle.sty` |

本地构建只写入本地文件。发布前请检查两种语言的页面、论文链接和 PDF 分页。把数据、引用的资源和代码改动一并提交。推送到 `main` 或 `master` 且命中[部署工作流](.github/workflows/deploy.yml)的路径规则后，GitHub Actions 运行测试、检查两套模板，并只发布 `dist/website/`。线上流程不编译或上传个人简历。若仓库公开，提交的 YAML 和论文附件仍会在仓库中公开。

网站沿用 [al-folio](https://github.com/alshedivat/al-folio) 的部分样式与资源。相关许可见 [LICENSE](LICENSE) 和[字体许可目录](assets/fonts/zh/licenses/)。
