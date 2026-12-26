# 安装 Leon Toolshed Release

[首页](README.md) · 简体中文 (zh-CN) · [English (en-US)](README.en-US.md) · [更新记录](CHANGELOG.md)

这两个 Codex 插件可以单独使用。先用 `codex plugin --help` 确认 CLI 支持插件管理，再用 `git --version` 检查 Git。

| 插件 | 用途 | 额外依赖 |
| --- | --- | --- |
| [dev-lifecycle-mgmt 0.3.0](plugins/dev-lifecycle-mgmt/README.zh-CN.md) | 盘点可清理的文件，记录中断时的进展，方便下次继续 | 支持 Hooks 和 MCP 的 Codex，`PATH` 中有 Node.js 24（含 `node:sqlite`） |
| [git-commit-zh 0.1.0](skills/git-commit-zh/README.zh-CN.md) | 依据暂存差异写中文提交信息，复核已有提交 | 无 |

## 注册本地市场

在包含[市场清单](.agents/plugins/marketplace.json)的仓库根目录打开终端。先运行 `codex plugin marketplace list` 核对来源。若 `leon-toolshed-release` 已指向当前目录，可跳过第一条命令。若它指向其他位置，请先确认要使用哪份副本。

```sh
codex plugin marketplace add .
codex plugin list --marketplace leon-toolshed-release --available --json
```

在 `available` 和 `installed` 中核对上表中的插件名和版本。保留此目录供后续更新。

## 选择插件并验证

只运行需要的安装命令。同名插件或手动安装的同名 Skill 只保留一份启用。

```sh
codex plugin add dev-lifecycle-mgmt@leon-toolshed-release
codex plugin add git-commit-zh@leon-toolshed-release
```

运行 `codex plugin list --marketplace leon-toolshed-release --json`。所选插件应出现在 `installed` 中，且 `enabled` 为 `true`。然后在目标项目中新开会话。

- **开发生命周期管理**还需[审核 5 个 Hook 并检查 MCP 服务](plugins/dev-lifecycle-mgmt/README.zh-CN.md)。仅查询工作列表时，空项目不会创建状态库。
- **中文 Git 提交**无需额外配置。用[只读示例](skills/git-commit-zh/README.zh-CN.md)检查最近一次提交，或根据已暂存的差异起草提交信息。

## 更新和卸载

更新本地市场目录的内容后，重新执行对应的 `codex plugin add` 命令，核对版本并新开会话。如果 Hook 命令有变动，使用前请重新审核。

要卸载某个插件，只运行对应的一行。卸载生命周期插件会保留各项目的 `.dev-lifecycle/` 数据。

```sh
codex plugin remove dev-lifecycle-mgmt@leon-toolshed-release
codex plugin remove git-commit-zh@leon-toolshed-release
```
