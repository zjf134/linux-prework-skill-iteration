# 实验分支的入口判据对照

在 `codex/elf-boundaries` 中使用相同的 [第八周图 4](../inputs/week08/images/04-gdb-entry.png) 和 [GDB 记录](../inputs/week08/logs/gdb-transcript.txt)。对照对象是两个判据，计数单位是样本，未给 v5 补造错误稿件。

| 判据 | 静态样本 | 动态样本 |
| --- | --- | --- |
| 仅比较新 RIP 与主程序 AT_ENTRY | 相等 | 0x7658e819b290 与 0x4010d0 不同 |
| v6 按是否使用解释器分支 | 相等 | 0x7658e817b000 + 0x20290 等于新 RIP |

另将图 3 的解释器基址 0x7bf3a57db000 代入，得到 0x7bf3a57fb290，与调试场次的 RIP 不同。说明调试场次和菜单场次的地址不可混用。选择第二种规则并保留分支。复现时在仓库根执行 `python checks/verify_draft.py output/v6/generated.md`，自动检查依赖图 4 转录和 GDB 文本。
