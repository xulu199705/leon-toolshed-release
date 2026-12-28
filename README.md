# Leon Toolshed Release

<a href=".agents/plugins/marketplace.json"><img src="assets/logo.png" width="88" height="88" alt="Leon Toolshed Release 插件市场"></a>

[添加市场](#通过-github-添加市场推荐) · [安装与验证](#安装并验证插件) · [升级](#升级) · [本地安装](#本地安装备选) · [卸载](#卸载插件) · [更新记录](CHANGELOG.md) · [许可与历史版本](#许可与历史版本)

这里提供三个可以单独安装的 Codex 插件。推荐直接用 GitHub 链接添加市场，由 Codex 管理仓库副本，无需手动克隆。

| 插件 | 用途 | 额外依赖 |
| --- | --- | --- |
| [开发生命周期管理](plugins/dev-lifecycle-mgmt/README.md)（`dev-lifecycle-mgmt` 0.3.1） | 盘点可清理的文件，跨会话继续未完成的工作 | 支持 Hooks 和 MCP 的 Codex，`PATH` 中有 Node.js 24（含 `node:sqlite`） |
| [中文 Git 提交](skills/git-commit-zh/README.md)（`git-commit-zh` 0.1.1） | 根据暂存区起草中文提交信息，复核已有提交 | 无 |
| [RTL Coding](plugins/rtl-coding/README.md)（`rtl-coding` 1.6.0） | 设计和审查 RTL，编写自检测试，运行或重放仿真 | 随附脚本需 Python 3.10+，运行 QuestaSim 仿真需相应工具和许可 |

## 通过 GitHub 添加市场（推荐）

先运行 `git --version` 检查 Git。如果使用命令行，再运行 `codex plugin marketplace --help` 确认 CLI 支持 `add` 和 `upgrade`。

如果已添加过 `leon-toolshed-release`，先用 `codex plugin marketplace list --json` 核对来源。已使用本仓库 `main` 分支的用户可直接[安装插件](#安装并验证插件)或[升级](#升级)。若指向本地目录，请参阅[本地安装与切换来源](#本地安装备选)。

首次添加市场时，桌面端和命令行任选一种。

**桌面端**　在 Codex 插件页面选择「添加插件市场」，将以下地址粘贴到来源栏，Git 引用填 `main`，稀疏检出路径留空，然后确认添加。

```text
https://github.com/xulu199705/leon-toolshed-release.git
```

**命令行**　在任意目录运行以下命令。`--ref main` 让后续升级跟随 `main` 分支。

```sh
codex plugin marketplace add https://github.com/xulu199705/leon-toolshed-release.git --ref main
```

## 安装并验证插件

在 Codex 插件页面选择 **Leon Toolshed Release**，打开需要的插件并点击「安装」。同名插件或手动安装的同名 Skill 只保留一份启用。

如果使用命令行，可先查看插件及版本。`available` 列出尚未安装的插件，`installed` 列出已安装的插件。

```sh
codex plugin list --marketplace leon-toolshed-release --available --json
```

只运行需要安装的插件所对应的命令。

```sh
codex plugin add dev-lifecycle-mgmt@leon-toolshed-release
codex plugin add git-commit-zh@leon-toolshed-release
codex plugin add rtl-coding@leon-toolshed-release
```

运行以下命令，在 `installed` 中核对插件名和 `version`，确认 `enabled` 为 `true`。

```sh
codex plugin list --marketplace leon-toolshed-release --json
```

- **开发生命周期管理**需先[审核 5 个 Hook 并检查 MCP 服务](plugins/dev-lifecycle-mgmt/README.md#启用与验证)。仅查询工作列表时，空项目不会创建状态库。
- **中文 Git 提交**无需额外配置。可用[只读示例](skills/git-commit-zh/README.md#先核对范围)检查最近一次提交，或根据已暂存的差异起草提交信息。
- **RTL Coding** 可用[只读示例](plugins/rtl-coding/README.md#验证安装)核对定点累加位宽，并检查 8 个 Skill 是否可选。运行仿真前请先[配置工具](plugins/rtl-coding/README.md#依赖与配置)。

安装完成后，在目标项目中新开会话验证。

## 升级

通过 GitHub 添加市场后，在 Codex 的市场列表中找到 **Leon Toolshed Release**，点击「升级」。也可以在终端运行以下命令，只更新该市场及其中已安装的插件，然后核对版本。

```sh
codex plugin marketplace upgrade leon-toolshed-release
codex plugin list --marketplace leon-toolshed-release --json
```

对照[更新记录](CHANGELOG.md)核对 `installed` 中的版本。若仍是旧版，重新执行对应的 [`codex plugin add` 命令](#安装并验证插件)并复查。升级开发生命周期管理后，请重新审核 Hook。最后在目标项目中新开会话。

## 本地安装（备选）

如果已有仓库副本，或 Codex 无法直接访问 GitHub，可以使用本地目录。请保留完整的仓库目录，包括隐藏的 `.agents` 目录。在包含[市场清单](.agents/plugins/marketplace.json)的仓库根目录运行以下命令。

```sh
codex plugin marketplace add .
```

然后按[安装并验证插件](#安装并验证插件)操作。保留此目录供后续更新。

- **更新本地安装**时，先更新原目录中的文件，再重新执行相应的 `codex plugin add` 命令，核对版本并新开会话。`marketplace upgrade` 只适用于 Git 来源。
- **从本地切换到 GitHub** 时，先用 `codex plugin marketplace list --json` 确认同名市场指向要替换的本地目录。运行 `codex plugin marketplace remove leon-toolshed-release` 取消注册，再[通过 GitHub 添加市场](#通过-github-添加市场推荐)，核对所需插件的安装和启用状态。

## 卸载插件

要卸载某个插件，只运行对应的一行。卸载生命周期插件会保留各项目的 `.dev-lifecycle/` 数据。

```sh
codex plugin remove dev-lifecycle-mgmt@leon-toolshed-release
codex plugin remove git-commit-zh@leon-toolshed-release
codex plugin remove rtl-coding@leon-toolshed-release
```

## 许可与历史版本

[许可声明](LICENSE)覆盖本仓库自首个提交 `9d10484` 起的**所有 Git 提交**，包括添加许可证之前的全部内容。即使旧版本没有 `LICENSE` 文件，也可从本声明发布之日起按以下条款使用该版本中本项目有权许可的内容。

| 内容 | 适用许可 | 修改后如何共享 |
| --- | --- | --- |
| MCP 服务、Hooks、脚本、独立的 SystemVerilog 源文件、插件及市场配置 | [AGPL-3.0-only](LICENSES/AGPL-3.0-only.txt) | 分发修改版时按 AGPLv3 授权并按规定提供对应源码。即使没有分发副本，也须向所有通过网络与修改版远程交互的用户提供醒目的入口，供其免费获取该版本的对应源码。 |
| Skill 指令、参考资料、Markdown 文档及其中的示例、标识和图标 | [CC BY-SA 4.0](LICENSES/CC-BY-SA-4.0.txt) | 公开分享改编作品时保留署名，附许可链接并说明修改。改编贡献须按相同或兼容的许可共享。 |

两类许可均允许商业使用，作者不要求支付许可费或分享收益。仅用工具生成或审查独立的 RTL，不会自动改变该 RTL 的许可。直接复制或改编随附的代码或文档时，请核对相应条款。

第三方材料保留原许可。RTL Coding 参考的 lowRISC 风格指南、OpenTitan 和 Doris 见[第三方来源与许可](THIRD_PARTY_NOTICES.md)。

本项目按原样提供。请自行评估使用和修改的风险。在适用法律允许的范围内，作者不提供担保，责任限制详见 AGPLv3 第 15 至 17 条和 CC BY-SA 4.0 第 5 条。

## AI 协作

Codex 根据维护者的建议制作了仓库标识和插件图标，协助编写 RTL Skill 指令、定点参考模型和流接口检查器，并更新了安装指南、验证了插件安装。

Following the maintainer’s guidance, Codex created the repository logo and plugin icons, helped write the RTL skill instructions, fixed-point reference model and stream checker, updated the installation guide, and verified plugin installation.
