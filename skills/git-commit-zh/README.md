# 中文 Git 提交

<img src="assets/git-commit-zh.png" width="72" height="72" alt="Git 分支与 ZH 字母组成的插件图标">

[安装与升级](../../README.md) · [git-commit-zh 0.1.1](.codex-plugin/plugin.json) · [提交规则](git-commit-zh/SKILL.md) · [许可与历史版本](../../README.md#许可与历史版本)

这个 Skill 根据 Git 暂存区起草中文提交信息，也能复核已有提交。安装后无需配置。在目标 Git 工作树中新开 Codex 会话，选择 `$git-commit-zh:git-commit-zh`。

## 先核对范围

```sh
git status --short
git diff --cached --stat
git diff --cached
```

有已暂存的变更时，试用以下请求。完成后再次运行上面的检查，确认暂存内容没有变化。

```text
$git-commit-zh:git-commit-zh 根据暂存区写一条中文提交信息，不改动暂存区，不执行提交。
```

暂存区为空且仓库已有提交时，可以改用只读复核。

```text
$git-commit-zh:git-commit-zh 检查最近一次提交的标题和正文是否准确描述实际差异，不修改仓库。
```

## 提交信息示例

```text
fix(parser): 修复空行导致的导入中断

读取配置时跳过空行，继续解析后续条目。
```

类型、可选范围和 `BREAKING CHANGE:` 等关键字使用英文。摘要以中文动词开头，正文按需说明原因和影响。每行最多 100 个字符。

## 执行本地提交

只有明确要求提交时，Skill 才会执行 `git commit`。请先确认暂存区只包含本次变更。暂存区为空时，明确选定文件后再继续。

```text
$git-commit-zh:git-commit-zh 只提交当前暂存区，保留其他修改，不推送。
```

提交前检查 `git diff --cached --check` 的结果。提交后用 `git log -1 --oneline` 和 `git status --short` 核对提交及剩余修改。
