# 开发生命周期管理

<img src="plugin/assets/lifecycle.png" width="72" height="72" alt="开发生命周期管理插件图标">

[安装与升级](../../README.md) · [dev-lifecycle-mgmt 0.3.1](plugin/plugin.json) · [许可与历史版本](../../README.md#许可与历史版本)

用 `project-cleanup` 盘点已有项目。需要跨会话继续工作时，Codex 可以记录目标、进展和待办。普通任务无需登记。

## 启用与验证

1. 按[安装指南](../../README.md)安装插件。确认运行 Codex 的环境能找到 Git 和 Node.js 24。运行 `node -e "require('node:sqlite')"` 检查 SQLite 支持，无需安装 npm 依赖。
2. 在 `/hooks` 或 Codex 的 Hooks 设置中，对照 [hooks.json](plugin/hooks/hooks.json) 审核 `SessionStart`、`UserPromptSubmit`、`Interrupt`、`Stop` 和 `SessionEnd`。它们通过 Node.js 调用 [hook.cjs](plugin/scripts/hook.cjs)。确认来源和命令可信后再启用。
3. 在目标项目新开会话，确认能选择 [project-cleanup](plugin/skills/project-cleanup/SKILL.md)，且 [lifecycle MCP 服务](plugin/mcp.json)列出 8 个 `lifecycle_*` 工具。试用以下只读请求。

```text
请用 lifecycle_list 查询当前项目尚未收尾的工作，只列出目标和状态。
```

首次查询返回空列表是正常结果。若找不到工具，先检查 Hook 的信任状态、Node.js 路径和 MCP 服务是否启动。

## 盘点文件

```text
$dev-lifecycle-mgmt:project-cleanup 只读盘点当前项目的构建产物。
列出可以重新生成、仍在使用和需要确认的文件，估算可释放的空间。不要移动或删除文件。
```

核对清单后，明确指定允许操作的路径和动作。涉及远端时还要指定主机和授权范围。归属或占用情况不明的文件应保留。

## 继续上次的工作

| 时机 | 示例请求 |
| --- | --- |
| 开始长任务前 | 记下测试目标、作业号和结果位置，明天继续检查。 |
| 下次会话 | 先核对昨天的作业状态和源码版本，再继续分析，避免重复启动。 |
| 需要暂停时 | 暂停分析，保留结果，记下还需要复现的用例。 |

`waiting` 表示已有后续安排，不触发中断提醒。`paused` 满 168 小时的工作可在后续请求中合并提醒，每个项目按本地日期每天最多一次。选择保留后，该项工作仍可恢复，本次中断不再提醒。

中断会话后，请另行确认作业是否仍在运行。更新或关闭记录不会停止作业、删除文件或创建归档。

## 项目范围与隐私

默认从当前目录向上查找最近的 Git 工作树或已有状态库。如果都找不到，就使用当前目录。如需固定范围，在启动 Codex 的环境中把 `DEV_LIFECYCLE_ROOT` 设为目标项目的绝对路径，避免跨项目共用该设置。

- 首次登记时创建 `.dev-lifecycle/state.sqlite3`。在同步或打包时排除 `.dev-lifecycle/`，记录中不要写入凭据、源码或原始日志。
- Hook 提供的 `context` 含项目路径、会话和轮次信息。请勿分享该值或 `PLUGIN_DATA` 中的 `context.key`。

通过 GitHub 添加市场后，直接在目标项目中用上面的 `lifecycle_list` 示例查询记录即可。

如果本地有本仓库的副本，也可以在仓库根目录运行以下 PowerShell 命令，只读查询指定项目。`--root` 仅在本次查询中覆盖自动定位和 `DEV_LIFECYCLE_ROOT` 设置。请在本地核对输出的 `root` 和 `result`。

```powershell
$project = Read-Host '项目根目录的绝对路径'
node plugins/dev-lifecycle-mgmt/plugin/scripts/lifecycle.cjs list --root "$project"
```
