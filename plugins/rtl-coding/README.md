# RTL Coding

<img src="skills/assets/rtl-coding.png" width="80" height="80" alt="RTL Coding">

[RTL Coding 1.6.0](skills/.codex-plugin/plugin.json) 提供 8 个可分别调用的 Skill。可以从一段 RTL、一张寄存器表或一份仿真日志开始，也可以让多个 Skill 围绕同一接口完成设计、审查与验证。

## 许可与来源

独立的 Python 脚本和 [SystemVerilog 检查器](skills/rtl-verification/assets/ordered_stream_checker.sv)采用 [AGPL-3.0-only](../../LICENSES/AGPL-3.0-only.txt)。Skill 指令和参考文档采用 [CC BY-SA 4.0](../../LICENSES/CC-BY-SA-4.0.txt)。[许可声明](../../LICENSE)也覆盖添加许可证之前的提交。

本插件参考了 lowRISC 的 Verilog 和设计验证风格指南，以及 OpenTitan 和 Doris 的工程资料。原材料保留各自的许可，详见[第三方来源、改编说明与署名](../../THIRD_PARTY_NOTICES.md)。

## 安装与更新

首次使用时，按[市场指南](../../README.md#通过-github-添加市场推荐)添加 **Leon Toolshed Release**。已添加该市场的用户可先[升级市场](../../README.md#升级)。在 Codex 插件页面选择 **RTL Coding** 并安装，或运行以下命令。

```sh
codex plugin add rtl-coding@leon-toolshed-release
codex plugin list --marketplace leon-toolshed-release --json
```

在 `installed` 中核对 `rtl-coding` 已启用，版本为 `1.6.0`。安装或更新后新开会话。如果已从其他来源安装同名插件，请只启用一份。后续升级请对照[更新记录](../../CHANGELOG.md#rtl-coding-160)核对版本。使用本地副本时请按[本地安装指南](../../README.md#本地安装备选)更新并重新安装。

## 依赖与配置

- 阅读、设计和代码审查只需支持插件的 Codex。说明 RTL 语言、顶层模块、时钟、复位、接口约定和允许修改的文件，按需提供器件型号、工具版本或报告。
- [定点参考模型](skills/rtl-fixed-point/scripts/fixed_point.py)和仿真辅助脚本使用 Python 3.10+ 标准库。可用 `python --version` 确认解释器。离线判读已有日志无需仿真许可。
- 运行 QuestaSim 时准备有效许可和项目所需的仿真库，将 `vlib`、`vlog`、`vsim` 所在目录加入 `PATH`，或通过 `--bin` 指定目录。可先用 `vsim -version` 核对工具版本。按[运行计划](skills/rtl-sim/references/01-run-plans.md)指定源文件顺序、顶层、时限和通过条件。使用 Vivado 导出的工程时还需核对[脚本和库映射](skills/rtl-sim/references/03-project-scripts.md)。

## 选择 Skill

在新会话中输入 `$` 搜索下表中的名称。组合使用时说明各阶段的交付物和执行范围。

| Skill | 适用任务 |
| --- | --- |
| [rtl-microarchitecture](skills/rtl-microarchitecture/SKILL.md) | 按逐拍收发轨迹推算吞吐率、延迟、反压缓冲深度与仲裁行为 |
| [rtl-fixed-point](skills/rtl-fixed-point/SKILL.md) | 推导位宽与误差，核对舍入、饱和、回绕和逐位参考值 |
| [rtl-registers](skills/rtl-registers/SKILL.md) | 设计 CSR 和 MMIO，核对寄存器表、RTL 和软件对字节使能、写一清零等行为的定义 |
| [rtl-coding-style](skills/rtl-coding-style/SKILL.md) | 按项目规范生成、审查和重构 Verilog-2001 或 SystemVerilog |
| [rtl-cdc-rdc](skills/rtl-cdc-rdc/SKILL.md) | 分析跨时钟域和跨复位域的传输、同步、复位释放及恢复条件 |
| [rtl-xilinx-fpga](skills/rtl-xilinx-fpga/SKILL.md) | 核对器件、原语、XPM、IP、约束与 Vivado 实现报告 |
| [rtl-verification](skills/rtl-verification/SKILL.md) | 从功能要求推导激励、独立参考值、检查器和覆盖目标，评估实际验证结果 |
| [rtl-sim](skills/rtl-sim/SKILL.md) | 判读日志，执行授权的仿真、故障定位、重放和回归 |

## 验证安装

确认上述 8 个名称均可选。以下只读示例无需项目文件或仿真器。

```text
$rtl-coding:rtl-fixed-point 只分析位宽。四对独立的 8 位有符号补码数各自相乘，
每个操作数有 7 位小数。将四个全精度乘积从零开始相加，中间不截位。
请给出累加结果的整数编码范围、最少总位数和小数位数，并解释正端点。
```

单个乘积的整数编码范围为 `[-16256, 16384]`。四个乘积之和为 `[-65024, 65536]`，保留 14 位小数。四对输入都取 `(-128, -128)` 时达到正端点，超过 17 位有符号数的上限 `65535`，因此最少需要 **18 位**。

## 联动示例

```text
$rtl-coding:rtl-microarchitecture $rtl-coding:rtl-verification
单时钟 ready/valid 通道按序一进一出，空队列不支持直通。
输出已有 A 等待接收。下游暂停后，上游还会成功送入 B 和 C，期间没有输出握手。
请逐拍推导最小存储容量，再设计停顿、恢复和数据篡改用例。
只给出计划、检查条件和覆盖目标，不修改文件，不启动仿真。
```

峰值应为 3 个在途数据，包含正在等待接收的 A。检查器应在停顿期间核对输出稳定性，恢复后核对 A、B、C 的交付顺序，并能检出故意修改的数据。

随附的[有序流检查器](skills/rtl-verification/assets/ordered_stream_checker.sv)适用于上述单时钟协议，要求先采样高有效同步复位，复位时取消全部未交付数据。若接口允许空队列直通、乱序或跨复位保留数据，请先调整检查规则。

需要实际运行时，将已检查的测试入口、种子、预期计数和超时交给 `$rtl-coding:rtl-sim`。再由 `$rtl-coding:rtl-verification` 对照计划核实哪些行为已发生、哪些检查已命中。功能仿真结果无法替代 STA、CDC/RDC 签核或板级验证。
