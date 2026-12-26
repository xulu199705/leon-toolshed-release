# Install Leon Toolshed Release

[Home](README.md) · [简体中文 (zh-CN)](README.zh-CN.md) · English (en-US) · [Changelog](CHANGELOG.md)

You can install either Codex plugin on its own. Run `codex plugin --help` to check for plugin support and `git --version` to confirm that Git is on your `PATH`.

| Plugin | Use it to | Additional requirements |
| --- | --- | --- |
| [dev-lifecycle-mgmt 0.3.0](plugins/dev-lifecycle-mgmt/README.en-US.md) | Review files for cleanup and pick up interrupted work in a later session | Codex with Hooks and MCP support, Node.js 24 with `node:sqlite` on your `PATH` |
| [git-commit-zh 0.1.0](skills/git-commit-zh/README.en-US.md) | Draft commit messages in Simplified Chinese from staged changes and review past commits | None |

## Register the local marketplace

Open a terminal at the repository root containing the [marketplace manifest](.agents/plugins/marketplace.json). Run `codex plugin marketplace list` first. If `leon-toolshed-release` already points here, skip the first command below. If it points elsewhere, check which copy you want to use before proceeding.

```sh
codex plugin marketplace add .
codex plugin list --marketplace leon-toolshed-release --available --json
```

Check the names and versions under `available` and `installed` against the table. Keep this directory in place for updates.

## Install and verify

Run the command for each plugin you want. If you already have a plugin or manually installed skill with the same name, keep only one copy enabled.

```sh
codex plugin add dev-lifecycle-mgmt@leon-toolshed-release
codex plugin add git-commit-zh@leon-toolshed-release
```

Run `codex plugin list --marketplace leon-toolshed-release --json`. Look for the selected plugins under `installed` with `enabled` set to `true`. Open a new session in your project.

- For **dev-lifecycle-mgmt**, [review the five hooks and check the MCP server](plugins/dev-lifecycle-mgmt/README.en-US.md). Listing work in an empty project does not create a database.
- **git-commit-zh** needs no configuration. Try a [read-only prompt](skills/git-commit-zh/README.en-US.md) to review the latest commit or draft a message from staged changes.

## Update or uninstall

After updating the files in the local marketplace directory, repeat the relevant `codex plugin add` command, check the version, and open a new session. Review any changed hook commands before you use them.

To uninstall a plugin, run its command below. Removing the lifecycle plugin leaves each project's `.dev-lifecycle/` data in place.

```sh
codex plugin remove dev-lifecycle-mgmt@leon-toolshed-release
codex plugin remove git-commit-zh@leon-toolshed-release
```
