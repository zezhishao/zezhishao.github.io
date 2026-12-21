# 个人主页与简历的维护约定

用户通常用中文提出修改。先看最新要求，再按需查阅 [README.md](README.md) 的字段示例和构建说明。用户说“帮我加一篇论文”“更新一下职位”时，默认直接修改共享资料，生成网站和简历并核对结果。若只指定一个成品，按指定范围处理。

## 先找到要改的地方

| 用户想改的内容 | 从这里开始 |
| --- | --- |
| 姓名、职位、单位、邮箱、简介、头像、总引用量和 Stars | `data/profile.yml` |
| 论文、代表作、接收动态、作者标记、摘要、引用与资源 | `data/publications.yml` |
| 工作与教育经历、主持项目、开源与学术贡献、荣誉 | `data/sections.yml` |
| 两边共享的校验、分组、格式和变量 | `bin/academic.py` |
| 主页布局与交互 | `website/index.html`、`website/papers.html`、`website/home.css`、`assets/js/` |
| PDF 栏目、字体、行距和分页 | `resume/main.tex`、`resume/cvstyle.sty` |

- 当前项目用 Python 和 Jinja，从同一份数据生成中文首页、英文首页和中文 PDF。旧 Jekyll 站点和独立栏目页已停用。生成结果在 `dist/`，直接改成品会在下次构建时丢失。
- 涉及双语文案时同步更新对应英文，留意 `_en` 和 `topic_zh`、`topic_en`。网站的 `welcome` 保留来信邀请，简历只用正文 `bio`。优先复用已有的资料变量。
- 新增论文前查重，已有记录保留稳定的 `key`。期刊和会议按数据文件中的顺序分别编号。代表作在同一条记录下设置 `feature`，以唯一正整数 `order` 排序。论文数和页数随数据变化。
- 代表作按用户指定的 `feature.order` 排列，保留手动选择和顺序，不按作者身份自动增补或重排。期刊影响因子在 `data/profile.yml` 的 `journal_impact_factors` 中按年度维护。
- 近期动态可上下滚动，默认收录新增期刊和会议论文，按年份倒序，同年同刊会合并。保留单篇论文的 `show_in_news: false` 设置，尤其是 `liang2022basicts` 和 `zhao2022metro`，两篇均保留在完整论文列表和简历中。
- 新增论文时补全双语主题，必要时填 `news_label`。新录用的 `accepted` 只写已确认的刊会简称，正式发表后移除该字段仍保留动态。引用量、Stars、获奖和接收状态按用户提供或已核实的资料更新。
- 区分代表作概述 `feature.summary` 和可展开的论文原文摘要 `abstract`。开源项目统一称 BasicTS，保留论文中的正式模型名称。
- 论文的正式出版编号写 `doi`，预印本和评审页分别用带引号的 `arxiv`、`openreview` 编号。网站全文优先使用已核实的官方 `pdf` 直链，其次由 arXiv、OpenReview 自动生成。仅有网页版全文时用 `fulltext`。无可靠外链且允许公开时才使用 `assets/pdf/` 内的本地文件。替换前核对题名、作者和文件内容。简历只保留主链接。

## 延续当前设计

- 主页沿用学术简历的紧凑版式。浅色主题用深绛红 `#761c24`，中文标题与导航用微软雅黑或思源黑体粗体，英文正文用 Belleza，姓名英文保留 Pagella 风格。头像、竖线、联系方式和学术主页链接集中在页首，Semantic Scholar 与 ORCID 同行。
- 顶栏为首页、论文、项目、荣誉，使用页内定位。保留语言切换、明暗主题、滚动进度和自上而下的入场效果。栏目标题右侧只保留代表作的“完整论文列表”入口。
- 代表作的摘要与 BibTeX 就地展开，论文检索框保持小巧。洛伦兹动画使用柔和拖尾，运行和静止时颜色应一致，注意画布上边缘残影及减少动态效果设置。访客地球加载失败时回退到平面地图，计数位于下方。

## 修改后如何核对

1. 运行 `./bin/build check` 校验两套模板。改共享资料后运行 `./bin/build`，只改网站或 PDF 样式可分别运行 `./bin/build site` 或 `./bin/build resume`。
2. 改构建逻辑时，用安装了项目依赖的 Python 执行 `python3 -B -m unittest discover -s bin`。本机可用 `.local/bin/python3`，新环境参照 README 创建 `.venv`。
3. 按改动范围检查中英文页面、手机布局、交互、PDF 的分页和链接。预览命令为 `python3 -m http.server 4000 --bind 127.0.0.1 --directory dist/website`。只对外提供站点目录。
4. 本地构建与线上发布分开。当前部署工作流只发布 `dist/website/`，个人简历放在 `dist/Resume.pdf`。

## 历史背景

本机若有 `.local/conversations/`，可按需查阅其中的 Markdown 对话与配图。它们是历史资料，早期方案可能已被后续决定取代。维护时以用户当前要求和现有项目为准。该目录由 Git 忽略，不要将对话、截图或本机路径写入公开页面。后续若有新的长期设计决定，可简要更新本文件。
