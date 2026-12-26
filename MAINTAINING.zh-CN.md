# Disaster Footprint Model 上线与维护

只在 GitHub 的 `daopingw/disaster_footprint` 维护源码、演示数据、测试、图和双语文档。Read the Docs 负责文档，PyPI 负责安装包。首次发布版本为 `0.1.0`，Git 标签为 `v0.1.0`。两个旧 R 仓库保留原地址，便于追溯论文。

首次操作顺序为 **建仓并推送 → 确认 Test 通过 → 导入文档 → 绑定 PyPI → 演练 → 正式发布 → 全新环境验收**。日常开发只需提交修改，要发布新软件版本时再看第 5 至 7 步。

| 操作 | GitHub Actions | Read the Docs | PyPI |
| --- | --- | --- | --- |
| 提交分支或发起 PR | 测试、试跑、检查图和文档 | 可选 PR 预览 | 不上传 |
| 合并到 main | 重新检查 | 更新 latest | 不上传 |
| 手动运行 Publish | 测试、构建并留存安装包 | 无变化 | 不上传 |
| 创建版本标签 | 单独打标签不会启动 Publish | 符合规则的新标签可能改变 stable | 不上传 |
| 发布正式 GitHub Release | 再次测试、核对标签、构建和发布 | 根据 Git 标签选择 stable | 发布对应版本 |

## 首次设置

### 1. 新建空仓库并推送

登录 [GitHub 新建仓库页面](https://github.com/new)，Owner 选 `daopingw`，名称填 `disaster_footprint`，可见性选 Public。关闭自动生成 README，.gitignore 和 License 都选 None。本地已有 [MIT 许可证](LICENSE) 和 [软件引用文件](CITATION.cff)，作者为 Daoping Wang。许可证覆盖本项目、文档和随包示例。若更换仓库所有者，请同步更新引用文件中的 repository-code 和下文的账号。

建议的 About 描述为 *An agent-based Python model for simulating cascading economic impacts of disasters and recovery in production networks.*

按照 [Python 包名规范](https://packaging.python.org/en/latest/specifications/name-normalization/)，PyPI 会把连续的下划线、点和连字符归一化为单个连字符。文档和安装命令统一用下划线，平台生成的网址可能使用连字符。GitHub 仓库使用你创建时填写的实际名称。

在 Mac 上用 Finder 找到新项目目录 `disaster_footprint`。打开终端，输入 `cd `（保留空格），将该目录拖入终端并回车。在下列命令中，`ls` 应列出这四个文件。确认处于新项目目录后，首次初始化并检查将要上传的内容。

```bash
ls pyproject.toml LICENSE CITATION.cff .readthedocs.yaml
git init -b main
git add .github .readthedocs.yaml .gitignore README.md MAINTAINING.zh-CN.md
git add LICENSE CITATION.cff MANIFEST.in pyproject.toml src docs examples tests tools
git status --short
```

清单应包含两个工作流、六个示例数据文件、测试和双语文档。不要提交真实受限数据、虚拟环境、模拟输出、安装包或凭证。以下推送沿用旧项目的 SSH 方式，需要当前电脑已设置 [GitHub SSH 访问](https://docs.github.com/en/authentication/connecting-to-github-with-ssh)。没有 SSH 时可以用 GitHub Desktop 添加已提交的本地仓库，再将 origin 设置为新空仓库的 HTTPS 地址并推送。

```bash
git commit -m "Add the disaster footprint model, examples and bilingual guide"
git remote add origin git@github.com:daopingw/disaster_footprint.git
git push -u origin main
```

已有本地 Git 仓库时跳过初始化，先用 `git remote -v` 确认地址。详见 [GitHub 本地项目导入说明](https://docs.github.com/en/migrations/importing-source-code/using-the-command-line-to-import-source-code/adding-locally-hosted-code-to-github)。

### 2. 核对 GitHub 首页和测试

仓库首页应显示 README、MIT 和 Cite this repository。打开 Actions → Test，确认本次推送的所有 Python 版本都通过。若 Actions 被关闭，先在仓库设置中启用并重新执行。失败时点击红色步骤查看最早的错误。修复后重新推送，等检查通过再发版。

### 3. 接入 Read the Docs

在 [Read the Docs 项目页面](https://app.readthedocs.org/) 连接有仓库管理权限的 GitHub 账号，选择 Add project，搜索并选择 `daopingw/disaster_footprint`。依次选择 Continue、Next、This file exists。根目录已有配置。若找不到仓库，请检查 Read the Docs GitHub App 是否有权访问该仓库。详见[官方导入说明](https://docs.readthedocs.com/platform/stable/intro/add-project.html)。

仓库根目录的 [配置文件](.readthedocs.yaml) 使用[自定义构建命令](https://docs.readthedocs.com/platform/stable/build-customization.html)。平台只需安装 tools/docs-requirements.txt 中的 Markdown 渲染依赖，读取已提交的图，运行 `python tools/build_docs.py`，将两个页面放入指定的 HTML 输出目录。不要再手工上传 site 或 ZIP。

- 默认语言选 English。中英文共用一次构建，中文版是同目录的 `zh.html`，通过页面顶部切换。
- 首次发布前查看 `latest`。建立第一个稳定标签后，检查 `stable` 版本是否构建成功，并建议将默认版本改为 `stable`。如需给历史论文保留对应页面，请另外激活所用标签版本。
- `latest` 默认跟随主分支，`stable` 通常跟随最高稳定语义版本标签。文档只看 Git 引用，不知道 PyPI 上传是否成功。详见[版本规则](https://docs.readthedocs.com/platform/stable/versions.html)。
- 在 Builds 中打开首次构建，点击 View docs，检查首页和语言切换。把文档网址填入 GitHub 仓库的 About → Website。可在 Settings → Secrets and variables → Actions → Variables → New repository variable 添加普通[仓库变量](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-variables) `DOCS_URL`。复制实际可访问的英文文档目录网址（通常以 `/en/latest/` 结尾，去掉 `index.html`、查询参数和章节片段）。确认在其末尾加 `zh.html` 也能打开中文页。发布时它会成为 PyPI 的 Documentation 链接。留空则回退到发布提交对应的 GitHub 文档。首次稳定版构建成功后可改为 `/en/stable/`，在下次发版生效。
- README 内的相对链接可在 GitHub 直接访问。首次上线后可将开头两个指南链接更新成文档站实际地址。发布工作流自动补全仍指向仓库文件的相对链接。

### 4. 绑定 PyPI

先在 GitHub 仓库进入 Settings → Environments → New environment，[创建环境](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments) `pypi`。在 Deployment branches and tags 选择 Selected branches and tags，点 Add deployment branch or tag rule，选择 **Tag**，填写 `v*` 并保存。手动演练会跳过上传任务，不能验证这里的权限配置。

在 [PyPI](https://pypi.org/) 注册或登录，验证邮箱，开启双重验证，离线保管恢复码。首次发布新包时，打开[账号的 Publishing 页面](https://pypi.org/manage/account/publishing/)，选择 GitHub，按下表添加 Pending Publisher。若项目已由你管理，则在该项目的 Publishing 设置里添加。

| PyPI 字段 | 填写内容 |
| --- | --- |
| PyPI Project Name | disaster_footprint |
| Owner | `daopingw` |
| Repository name | `disaster_footprint` |
| Workflow name | publish.yml，填文件名，省略目录 |
| Environment name | pypi |

[Pending Publisher](https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/) 不预留包名。首次成功上传才会创建项目。[Trusted Publishing](https://docs.pypi.org/trusted-publishers/using-a-publisher/) 通过 GitHub Actions 的短期身份凭据发布，仓库中无需保存 PyPI 密码或长期 Token。只有发布任务申请 `id-token: write`。

### 5. 手动演练，验证打包

在 GitHub 的 Actions → Publish → [Run workflow](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/manually-run-a-workflow) 选择 main。成功标志是 test、build 通过，publish 显示 Skipped。下载 distributions，应只有一个 wheel 和一个源码 .tar.gz。不要手动将本地 dist 目录或 ZIP 上传到 PyPI。

### 6. 发布正式版本

版本号统一取自 `pyproject.toml` 的 `[project].version`。首次为 `0.1.0`。在 GitHub 的 Releases → [Draft a new release](https://docs.github.com/en/repositories/releasing-projects-on-github/managing-releases-in-a-repository) 中选择已通过测试的 main 提交，新建标签 `v0.1.0`。标题可填 `Disaster Footprint Model v0.1.0`。说明中写明三种示例、适用范围及校准限制。保持 pre-release 未选中，确认后点击 Publish release。该操作将触发正式上传。单独创建标签不会上传。

首版的 Release notes 可使用下面这段英文。

```markdown
Disaster Footprint Model v0.1.0 is the first public Python release. It simulates how disruptions spread across production networks and how producers recover.

- Follow orders, inventories, deliveries and reconstruction over time.
- Compare sourcing and allocation rules across regions and sectors.
- Try the bundled labor shortage, transport interruption and reconstruction scenarios. All inputs are editable CSV and JSON files.

Use Python 3.10 or later. Install with `pip install disaster_footprint` and run `dfm demo --plot`.

The examples support teaching and small scenario experiments at fixed prices. Empirical studies require calibrated inputs and behavior. This version has not been validated against the original case studies.
```

### 7. 在新环境验收

在 Actions → Publish 确认三个阶段都成功。打开 PyPI 项目页，核对作者、许可证、文档链接、版本和两个发行文件。检查 Read the Docs 的 stable 版本与标签一致。在 Mac 终端用临时环境试装公开版本，避免误用本地可编辑安装。

```bash
cd "$(mktemp -d)"
python3 -m venv .venv
source .venv/bin/activate
pip install disaster_footprint
dfm --version
dfm demo --plot
deactivate
```

首次结果应显示 `disaster_footprint 0.1.0`，40 期 `net_va_gap` 约为 45,495.59。确认 `output/recovery.png` 与 `output/regions.csv` 可读。后续修订将版本号改为新值（例如 `0.1.1`），提交并推送，再用对应标签（例如 `v0.1.1`）重复第 5 至 7 步。

### 首版验收对照表

以下结果为演示经济系统的累计增加值净缺口。核对 `summary.csv` 的 `net_va_gap` 行，保留两位小数。三组命令需在安装过本包的环境中运行。

| 命令 | 模拟期数 | 预期结果 |
| --- | ---: | ---: |
| `dfm demo --plot` | 40 | 45,495.59 |
| `dfm demo --case transport -o output/transport` | 30 | 34,920.62 |
| `dfm demo --case rebuild -o output/rebuild` | 30 | 10,087.35 |

这些对照值可以检验打包和运行结果是否一致。它们来自演示参数，无法说明实际灾害损失的预测精度。

## 以后维护哪些文件

| 需求 | 修改位置 |
| --- | --- |
| 模型行为或校验 | src/disaster_footprint/ 和 tests/ |
| 案例或数据 | examples/ 和 src/disaster_footprint/data/ |
| 面向新读者的概述 | README.md |
| 文档正文 | docs/ 与 docs/zh/ 的同名 Markdown |
| 文档布局及图形 | tools/guide.css、tools/build_docs.py、tools/diagrams.py |
| 发版 | pyproject.toml 和 GitHub Release 说明 |

在独立 Python 环境里运行下列命令进行本地验证。只改文字时，装好依赖后单独运行最后一条即可。若示例数据或绘图逻辑发生变化，请重新生成并提交 `docs/figures/` 中的文件，同时核对 README 和两个语言版本的数字。

```bash
python -m pip install -e . -r tools/docs-requirements.txt
python -m unittest discover -s tests -v
dfm demo --plot
python tools/diagrams.py
python tools/build_docs.py
```

本地预览打开 `site/index.html` 或 `site/zh.html`。生成的 site、output、dist 和虚拟环境由 Git 忽略。Actions 的依赖版本按月由 Dependabot 分组提议更新，合并前检查测试。

## 故障处理

- 版本不匹配时，工作流在构建前退出。检查 Release 所指提交中的版本字段和标签。标签已经对外公开时，优先用新的修订版本修正。
- PyPI 身份校验失败时，核对仓库所有者、仓库名、工作流文件名和环境名。确认尚无文件上传后，可以从原 Release 对应的 Actions 运行记录重新执行失败任务。手动 Run workflow 只演练。
- 已成功发布后若发现错误，修正源码并提升版本号，避免不同研究者拿到同版本的不同实现。若只有文档修订，合并到 main 后先看 latest，再决定是否发修订版更新 stable。
- `tools/prepare_release.py` 会改写打包副本中的 README 和元数据，只供 Actions 临时工作区使用。正常本地开发无需调用。
