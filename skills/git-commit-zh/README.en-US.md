# Git commit messages in Simplified Chinese

[Install and update](../../README.en-US.md) · [git-commit-zh 0.1.0](.codex-plugin/plugin.json) · [Commit rules in Chinese](git-commit-zh/SKILL.md) · [简体中文](README.zh-CN.md)

This skill drafts messages from staged Git changes and reviews existing commits. It needs no configuration. Open a new Codex session in the target Git worktree and select `$git-commit-zh:git-commit-zh`.

## Check the scope

```sh
git status --short
git diff --cached --stat
git diff --cached
```

If you have staged changes, try this prompt. Run the same checks afterward to verify that the staged changes are intact.

```text
$git-commit-zh:git-commit-zh Draft a commit message in Simplified Chinese from the staged changes.
Leave the index unchanged and do not commit.
```

If the index is empty and the repository has at least one commit, try a read-only review.

```text
$git-commit-zh:git-commit-zh Check whether the latest commit's subject and body match its diff.
Leave the repository unchanged.
```

## Example message

```text
fix(parser): 修复空行导致的导入中断

读取配置时跳过空行，继续解析后续条目。
```

The example describes a parser fix that skips blank lines so imports can continue. The type, optional scope, and keywords such as `BREAKING CHANGE:` stay in English. The subject begins with a verb in Simplified Chinese. An optional body explains the reason and impact in Chinese. Each line is limited to 100 characters.

## Create a local commit

The skill runs `git commit` only when explicitly requested. First check that the index contains only the intended changes. If it is empty, select the files to stage before proceeding.

```text
$git-commit-zh:git-commit-zh Commit only the staged changes. Preserve other edits and do not push.
```

Check `git diff --cached --check` before committing. Afterward, verify the commit and any remaining changes with `git log -1 --oneline` and `git status --short`.
