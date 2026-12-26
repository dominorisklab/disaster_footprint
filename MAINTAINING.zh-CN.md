# Disaster Footprint Model 维护手册

源码、示例、测试和双语文档统一在 [dominorisklab/disaster_footprint](https://github.com/dominorisklab/disaster_footprint) 维护。软件作者为 Daoping Wang。旧 R 研究仓库保留原地址，供复查论文使用。

| 任务 | 入口 |
| --- | --- |
| 查阅正式版文档 | [English](https://disaster-footprint-model.readthedocs.io/en/stable/) · [中文](https://disaster-footprint-model.readthedocs.io/en/stable/zh.html) |
| 检查 main 的文档改动 | [English](https://disaster-footprint-model.readthedocs.io/en/latest/) · [中文](https://disaster-footprint-model.readthedocs.io/en/latest/zh.html) |
| 查看测试和发布记录 | [Test](https://github.com/dominorisklab/disaster_footprint/actions/workflows/test.yml) · [Publish](https://github.com/dominorisklab/disaster_footprint/actions/workflows/publish.yml) |
| 排查文档构建 | [Builds](https://app.readthedocs.org/projects/disaster-footprint-model/builds/) · [Versions](https://app.readthedocs.org/projects/disaster-footprint-model/versions/) |
| 核对正式版本 | [GitHub Releases](https://github.com/dominorisklab/disaster_footprint/releases) · [PyPI](https://pypi.org/project/disaster-footprint/) |

## 日常更新

已有仓库时先检查 `git status` 和 `git remote -v`，在干净的 main 分支上用 `git pull --ff-only` 同步。首次在新电脑上开发可运行以下命令。

```bash
git clone https://github.com/dominorisklab/disaster_footprint.git
cd disaster_footprint
```

| 操作 | GitHub Actions | Read the Docs | PyPI |
| --- | --- | --- | --- |
| 提交分支或发起 PR | 测试、试跑、检查图和文档 | 可选 PR 预览 | 不上传 |
| 合并到 main | 重新检查 | 更新 latest | 不上传 |
| 手动运行 Publish | 测试、构建并留存安装包 | 无变化 | 不上传 |
| 创建版本标签 | 单独打标签不会启动 Publish | 符合规则的新标签可能改变 stable | 不上传 |
| 发布正式 GitHub Release | 再次测试、核对标签、构建和发布 | 根据 Git 标签选择 stable | 发布对应版本 |

只修订说明时，提交后检查 GitHub 首页和 `latest`。README 面向安装正式版的读者，因此中英文入口都指向 `stable`。Read the Docs 按 Git 标签选择[稳定版本](https://docs.readthedocs.com/platform/stable/versions.html)，PyPI 在[上传发行文件时写入元数据](https://docs.pypi.org/api/json/)。仅推送 main 不会改写已发布版本的文档或 PyPI 项目说明。

## 本地修改和验证

| 需求 | 修改位置 |
| --- | --- |
| 模型行为或校验 | src/disaster_footprint/ 和 tests/ |
| 案例或数据 | examples/ 和 src/disaster_footprint/data/ |
| 面向新读者的概述 | README.md |
| 文档正文 | docs/ 与 docs/zh/ 的同名 Markdown |
| 文档布局及图形 | tools/guide.css、tools/build_docs.py、tools/diagrams.py |
| 发版 | pyproject.toml 和 GitHub Release 说明 |

在仓库根目录的独立 Python 环境里运行以下命令。只改文字时，装好依赖后单独运行最后一条即可。若示例数据或绘图逻辑发生变化，请重新生成并提交 `docs/figures/` 中的文件，同时核对 README 和两个语言版本的数字。

```bash
python -m pip install -e . -r tools/docs-requirements.txt
python -m unittest discover -s tests -v
dfm demo --plot
python tools/diagrams.py
python tools/build_docs.py
```

本地预览打开 `site/index.html` 或 `site/zh.html`。生成的 site、output、dist 和虚拟环境由 Git 忽略。Actions 的依赖版本按月由 Dependabot 分组提议更新，合并前检查测试。

## 发布新版本

1. 更新 `pyproject.toml` 中的 `[project].version`，例如从 `0.1.0` 改到 `0.1.1`。同步检查中英文说明、示例数值和 [CITATION.cff](CITATION.cff)。提交并推送，等待 Test 全部通过。
2. 打开 [Publish](https://github.com/dominorisklab/disaster_footprint/actions/workflows/publish.yml)，选择 [Run workflow](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/manually-run-a-workflow)，分支选 main。演练时 test 和 build 应通过，publish 应显示 Skipped。下载 distributions 检查 wheel 和源码包。演练不会验证 PyPI 授权。
3. 在 [Releases](https://github.com/dominorisklab/disaster_footprint/releases) 选择 [Draft a new release](https://docs.github.com/en/repositories/releasing-projects-on-github/managing-releases-in-a-repository)。选择已通过测试的提交，新建与软件版本匹配的标签，例如 `v0.1.1`。说明模型假设、输入格式、结果变化或文档修订。正式版本不勾选 pre-release。点击 Publish release 触发自动发布。
4. 确认 Publish 的三个阶段通过。核对 PyPI 的版本、作者、许可证和 Documentation 链接，检查 `stable` 的两种语言是否显示新版本。
5. 在新环境安装公开发行包。以下命令适用于 macOS 和 Linux。

```bash
cd "$(mktemp -d)"
python3 -m venv .venv
source .venv/bin/activate
pip install disaster_footprint
dfm --version
dfm demo --plot
deactivate
```

### 首版验收对照表

以下结果为演示经济系统的累计增加值净缺口。核对 `summary.csv` 的 `net_va_gap` 行，保留两位小数。三组命令需在安装过本包的环境中运行。

| 命令 | 模拟期数 | 预期结果 |
| --- | ---: | ---: |
| `dfm demo --plot` | 40 | 45,495.59 |
| `dfm demo --case transport -o output/transport` | 30 | 34,920.62 |
| `dfm demo --case rebuild -o output/rebuild` | 30 | 10,087.35 |

这些对照值可以检验打包和运行结果是否一致。它们来自演示参数，无法说明实际灾害损失的预测精度。

## 服务配置备查

### Read the Docs

[构建配置](.readthedocs.yaml) 安装 `tools/docs-requirements.txt` 中的依赖，运行 `python tools/build_docs.py`，把 `index.html` 和 `zh.html` 放入同一目录。两种语言共用一个项目。若需要恢复关联，先确认 [Read the Docs Community GitHub App](https://github.com/apps/read-the-docs-community) 已获组织 `dominorisklab` 授权并能访问该仓库。用有仓库管理权限的个人 GitHub 账号登录，在项目设置里核对 Connected repository。详见[集成排查指南](https://docs.readthedocs.com/platform/stable/reference/git-integration.html#troubleshooting)。

GitHub 的 About → Website 建议填写 `https://disaster-footprint-model.readthedocs.io/en/stable/`。PyPI 的 Documentation、Repository、Issues 和 Changelog 来自 [pyproject.toml](pyproject.toml) 中的 `[project.urls]`。工作流无需单独配置 `DOCS_URL`。如果文档域名变更，请同步更新 README、引用文件、项目元数据、本手册和 GitHub 的 Website。

### PyPI Trusted Publishing

项目已经发布。需要恢复配置时在现有 PyPI 项目的 Publishing 设置中核对[可信发布者](https://docs.pypi.org/trusted-publishers/adding-a-publisher/)。GitHub Owner 填组织账号，作者和版权署名仍为 Daoping Wang。

| 字段 | 值 |
| --- | --- |
| PyPI Project Name | `disaster_footprint` |
| Owner | `dominorisklab` |
| Repository name | `disaster_footprint` |
| Workflow name | `publish.yml` |
| Environment name | `pypi` |

只有上传任务申请 `id-token: write`。仓库无需保存 PyPI 密码或长期 Token。[Python 包名规范](https://packaging.python.org/en/latest/specifications/name-normalization/)允许 PyPI 将下划线规范化为连字符，安装和 Python 导入统一写 `disaster_footprint`。

如需重建发布环境，请按以下步骤操作。先在 GitHub 仓库进入 Settings → Environments → New environment，[创建环境](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments) `pypi`。在 Deployment branches and tags 选择 Selected branches and tags，点 Add deployment branch or tag rule，选择 **Tag**，填写 `v*` 并保存。手动演练会跳过上传任务，不能验证这里的权限配置。

## 故障处理

- 版本不匹配时，工作流在构建前退出。检查 Release 所指提交中的版本字段和标签。标签已经对外公开时，优先用新的修订版本修正。
- PyPI 身份校验失败时，核对仓库所有者、仓库名、工作流文件名和环境名。确认尚无文件上传后，可以从原 Release 对应的 Actions 运行记录重新执行失败任务。手动 Run workflow 只演练。
- 已成功发布后若发现错误，修正源码并提升版本号，避免不同研究者拿到同版本的不同实现。若只有文档修订，合并到 main 后先看 latest，再决定是否发修订版更新 stable。
- `tools/prepare_release.py` 只会改写打包副本中的 README，将示例、引用和许可证链接固定到发版提交。正常本地开发无需调用。
