# 更新记录

## 2026-12-28 仓库许可

- [许可声明](LICENSE)覆盖全部提交，包括添加许可证之前的历史版本。软件采用 AGPL-3.0-only，Skill 指令、文档和图形采用 CC BY-SA 4.0。新增 [lowRISC 来源和许可说明](THIRD_PARTY_NOTICES.md)。插件版本和安装方式保持不变。

## rtl-coding 1.6.0

- 首次提供 RTL Coding 插件。8 个 Skill 覆盖微架构、定点运算、寄存器、RTL 编码、CDC/RDC、Xilinx FPGA、功能验证和仿真。
- 随附定点参考模型和有序流检查器，可用 QuestaSim 运行、重放和回归测试。Python 脚本需要 Python 3.10 或更高版本。仅做设计和审查时无需安装仿真器。详见[安装与更新](plugins/rtl-coding/README.md#安装与更新)。

## dev-lifecycle-mgmt 0.3.1

- 新增中文显示名称「开发生命周期管理」和循环箭头图标。已有项目记录可继续使用，无需迁移。

## git-commit-zh 0.1.1

- 新增 Git 分支与 ZH 字母组合的图标。提交规则和调用方式保持不变。

## dev-lifecycle-mgmt 0.3.0

- 支持只读盘点项目文件，跨会话跟进工作，并合并提醒已中断满 168 小时的事项。需要 Node.js 24、Git 和支持 Hooks 与 MCP 的 Codex。安装或更新后请审核 5 个 Hook。

## git-commit-zh 0.1.0

- 可根据暂存区起草简体中文提交信息，复核已有提交，并在明确授权后执行本地提交。需要 Git 和支持插件的 Codex。
