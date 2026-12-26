# Leon Toolshed Release 安装与升级

[首页](README.md) · [本地安装](#本地安装备选) · [更新记录](CHANGELOG.md)

推荐直接用 GitHub 链接添加市场，由 Codex 管理仓库副本。先运行 `git --version` 检查 Git。如果使用命令行，再运行 `codex plugin marketplace --help` 确认 CLI 支持 `add` 和 `upgrade`。

| 插件 | 用途 | 额外依赖 |
| --- | --- | --- |
| [dev-lifecycle-mgmt 0.3.0](plugins/dev-lifecycle-mgmt/README.zh-CN.md) | 盘点可清理的文件，记录中断时的进展，方便下次继续 | 支持 Hooks 和 MCP 的 Codex，`PATH` 中有 Node.js 24（含 `node:sqlite`） |
| [git-commit-zh 0.1.0](skills/git-commit-zh/README.zh-CN.md) | 依据暂存差异写中文提交信息，复核已有提交 | 无 |

## 通过 GitHub 添加市场（推荐）

如果已添加过同名市场，先运行 `codex plugin marketplace list --json` 核对来源。已使用本仓库 `main` 分支的用户可直接安装或升级。若指向本地目录，请参阅[本地安装与切换来源](#本地安装备选)。

首次添加时，在 Codex 的插件页面选择「添加插件市场」。将以下地址粘贴到来源栏，Git 引用填 `main`，稀疏检出路径留空，然后确认添加。

```text
https://github.com/xulu199705/leon-toolshed-release.git
```

也可以在任意目录打开终端，执行以下命令。`--ref main` 让后续升级跟随 `main` 分支。两种方式任选其一。

```sh
codex plugin marketplace add https://github.com/xulu199705/leon-toolshed-release.git --ref main
```

## 安装并验证插件

在 Codex 的插件页面选择 **Leon Toolshed Release**，打开需要的插件并点击「安装」。如果使用命令行，先查看市场中的插件及版本。

```sh
codex plugin list --marketplace leon-toolshed-release --available --json
```

`available` 列出尚未安装的插件，`installed` 列出已安装的插件。只执行需要的安装命令。同名插件或手动安装的同名 Skill 只保留一份启用。

```sh
codex plugin add dev-lifecycle-mgmt@leon-toolshed-release
codex plugin add git-commit-zh@leon-toolshed-release
```

运行 `codex plugin list --marketplace leon-toolshed-release --json`。在 `installed` 中核对插件名和 `version`，确认 `enabled` 为 `true`。完成以下配置后，在目标项目中新开会话验证。

- **开发生命周期管理**还需[审核 5 个 Hook 并检查 MCP 服务](plugins/dev-lifecycle-mgmt/README.zh-CN.md)。仅查询工作列表时，空项目不会创建状态库。
- **中文 Git 提交**无需额外配置。用[只读示例](skills/git-commit-zh/README.zh-CN.md)检查最近一次提交，或根据已暂存的差异起草提交信息。

## 升级 GitHub 市场中的插件

在 Codex 的市场列表中找到 **Leon Toolshed Release**，点击「升级」。如果使用命令行，第一条命令只刷新 `leon-toolshed-release` 市场并更新其中已安装的插件，第二条命令用于核对结果。

```sh
codex plugin marketplace upgrade leon-toolshed-release
codex plugin list --marketplace leon-toolshed-release --json
```

对照[更新记录](CHANGELOG.md)核对 `installed` 中的版本。若仍是旧版，重新执行对应的 `codex plugin add` 命令并复查。升级开发生命周期管理后，请重新审核 Hook。最后在目标项目中新开会话。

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
```
