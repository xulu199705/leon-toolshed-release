# Leon Toolshed Release

[安装与升级指南](README.zh-CN.md) · [本地安装](README.zh-CN.md#本地安装备选) · [更新记录](CHANGELOG.md)

这里提供两个可以单独安装的 Codex 插件。

| 插件 | 用途 | 额外要求 |
| --- | --- | --- |
| [开发生命周期管理 0.3.0](plugins/dev-lifecycle-mgmt/README.zh-CN.md) | 盘点可清理的文件，跨会话继续未完成的工作 | Node.js 24、Hooks 和 MCP |
| [中文 Git 提交 0.1.0](skills/git-commit-zh/README.zh-CN.md) | 根据暂存区起草中文提交信息，复核已有提交 | 无 |

## 通过 GitHub 安装（推荐）

请先安装 Git。在 Codex 的插件页面选择「添加插件市场」，将以下地址粘贴到来源栏，Git 引用填 `main`，稀疏检出路径留空。无需手动克隆仓库。

```text
https://github.com/xulu199705/leon-toolshed-release.git
```

也可以在终端运行以下命令添加同一个市场。两种方式任选其一。

```sh
codex plugin marketplace add https://github.com/xulu199705/leon-toolshed-release.git --ref main
```

添加后，在 **Leon Toolshed Release** 中选择需要的插件安装，或按需运行以下命令。第一行安装开发生命周期管理，第二行安装中文 Git 提交。

```sh
codex plugin add dev-lifecycle-mgmt@leon-toolshed-release
codex plugin add git-commit-zh@leon-toolshed-release
```

使用开发生命周期管理前，请先[审核 5 个 Hook 并检查 MCP 服务](plugins/dev-lifecycle-mgmt/README.zh-CN.md#启用与验证)。安装完成后，在目标项目中新开会话。

## 升级

在 Codex 的市场列表中找到 **Leon Toolshed Release**，点击「升级」。也可以在终端运行以下命令获取 `main` 分支的更新并核对已安装版本。

```sh
codex plugin marketplace upgrade leon-toolshed-release
codex plugin list --marketplace leon-toolshed-release --json
```

升级开发生命周期管理后，请重新审核 Hook。升级完成后，新开会话使用新版插件。

如果之前用 `codex plugin marketplace add .` 添加了本地目录，请按[本地安装与更新说明](README.zh-CN.md#本地安装备选)更新或切换到 GitHub。
