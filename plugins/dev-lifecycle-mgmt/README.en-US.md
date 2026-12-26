# Development lifecycle management

[Install and update](../../README.en-US.md) · [dev-lifecycle-mgmt 0.3.0](plugin/plugin.json) · [简体中文](README.zh-CN.md)

Use `project-cleanup` to review files in an existing project. For work that spans sessions, Codex can record your goal, progress, and next steps. Routine tasks need no record.

## Enable and verify

1. Follow the [installation guide](../../README.en-US.md). Make sure Codex can find Git and Node.js 24. Run `node -e "require('node:sqlite')"` to check SQLite support. No npm packages are required.
2. Open `/hooks` or the Hooks settings in Codex. Compare `SessionStart`, `UserPromptSubmit`, `Interrupt`, `Stop`, and `SessionEnd` with [hooks.json](plugin/hooks/hooks.json). They run [hook.cjs](plugin/scripts/hook.cjs) through Node.js. Enable them only after reviewing the source and commands.
3. Open a new session in your project. Check that [project-cleanup](plugin/skills/project-cleanup/SKILL.md) is available and the [lifecycle MCP server](plugin/mcp.json) lists eight `lifecycle_*` tools. Try this read-only request.

```text
Use lifecycle_list to show unfinished work in this project. List only the goals and their current states.
```

An empty list is normal on first use. If the tools are missing, check hook trust, the Node.js path, and whether the MCP server started.

## Review files

```text
$dev-lifecycle-mgmt:project-cleanup Review build outputs in this project.
Identify files I can regenerate, files still in use, and anything that needs review.
Estimate how much space I could recover. Do not move or delete files.
```

After reviewing the list, specify which paths and actions you authorize. For remote work, include the host and scope. Keep files whose ownership or use is unclear.

## Resume work

| When | Example request |
| --- | --- |
| Before a long run | Record the test goal, job ID, and output location so we can check them tomorrow. |
| In the next session | Check yesterday's job and source revision before continuing. Avoid starting a duplicate run. |
| When pausing | Pause the analysis, keep the results, and record which cases still need to be reproduced. |

Work marked `waiting` has a planned follow-up and receives no interruption reminder. After 168 hours in `paused`, work is eligible for a reminder on a subsequent request. Reminders are grouped at most once per project per local calendar day. Choosing to keep an item silences reminders for that interruption. You can still resume it.

If a session ends unexpectedly, check the actual job status separately. Updating or closing a record does not stop a job, delete files, or create an archive.

## Project scope and privacy

The plugin searches upward from the current directory for the nearest Git worktree or existing state database. If it finds neither, it uses the current directory. To select a specific root, set `DEV_LIFECYCLE_ROOT` to its absolute path in the environment that starts Codex. Limit this setting to that project.

- The first tracked task creates `.dev-lifecycle/state.sqlite3`. Exclude `.dev-lifecycle/` from sync and packaging. Keep credentials, source code, and raw logs out of records.
- The hook's `context` value contains the project path, session ID, and turn ID. Keep this value and the `context.key` file in `PLUGIN_DATA` private.

To list records for a specific project, run these PowerShell commands from this repository's root. The `--root` option overrides automatic detection and `DEV_LIFECYCLE_ROOT` for this query only. Inspect `root` and `result` locally.

```powershell
$project = Read-Host 'Absolute path to the project root'
node plugins/dev-lifecycle-mgmt/plugin/scripts/lifecycle.cjs list --root "$project"
```
