# 从《实验一》到 v7 的审阅索引

[总结报告](../output/pdf/AI-Skill-迭代开发总结报告.pdf)第 3 页按周次列出七版，第 7 页用同一题比较七版表现。下表按课程评分项整理，可从每项直接查到当时的指令、设计、反馈和观测记录。

## 七项迭代要求

| 评分项 | 改动与可核查的结果 | 版本记录 | 实验证据 |
| --- | --- | --- | --- |
| v1 → v2　从首次作业提炼写法 | 由《实验一》的参数、寄存器和退出码提炼“操作、现象、判断”。用两次启动分别验证内核准备执行的路径和用户程序运行情况。 | [v1](../skill/v1/skill.md) · [v2](../skill/v2/skill.md) · [反馈](../feedback/v1-to-v2.md) | [首次原稿](../handmade/homework1.md) · [启动记录](../inputs/week04/source-notes.md) |
| v2 → v3　可执行的反馈 | 将“查符号”具体到同一构建的 `vmlinux`、`info line start_kernel` 与源码行范围。归档图可核，重新运行仍待做。 | [v3](../skill/v3/skill.md) · [反馈](../feedback/v2-to-v3.md) | [旧文件](../inputs/week04/images/lab3-04-symbols.png) · [匹配文件](../inputs/week04/images/lab3-02-gdb-start.png) |
| v3 → v4　教材术语 | 同一 `getpid` 调用在 i386、AArch64 与 x86-64 上分别检查 EAX、X8 与 RAX，区分用户态模拟和内核断点。 | [v4](../skill/v4/skill.md) · [反馈](../feedback/v3-to-v4.md) | [两种用户环境](../inputs/week05/source-notes.md) · [内核现场](../inputs/week06/logs/kernel-gdb.txt) |
| v4 → v5　自检 | 对照保存的用户 IP 与返回 RIP，按六次压栈复算 48 字节。改错地址或栈差时测试须失败。 | [v5](../skill/v5/skill.md) · [反馈](../feedback/v4-to-v5.md) | [换栈日志](../inputs/week07/logs/switch-gdb.txt) · [错例](../checks/test_iteration.py) |
| v5 → v6　边界情况 | 对同一错误码分别检查目标和解释器。分开静态与动态 ELF 的第一条指令。 | [v6](../skill/v6/skill.md) · [反馈](../feedback/v5-to-v6.md) | [目标缺失](../inputs/week07/logs/exec-strace.txt) · [解释器及入口](../evaluation/elf-experiment.md) |
| v6 → v7　迁移 | x86-64 与 ARM64 保存旧栈的方式不同。两边都核对新栈指针与目标保存值是否一致。 | [v7](../skill/v7/skill.md) · [反馈](../feedback/v6-to-v7.md) | [两种架构的四次记录](../inputs/week09/source-notes.md) |
| v7 与 v1　首尾比较 | 同一题、同三段日志、八条预设判据。增加了加速方式的试验办法、配额边界和资料核对标准。 | [终版复核](../feedback/v7-final.md) · [指令差异](git-evolution.md) | [v1](../evaluation/week10/v1.md) · [v7](../evaluation/week10/v7.md) · [逐项结果](../evaluation/results.md) |

## Git 记录与复查

- [第二周原稿入库](https://github.com/zjf134/linux-prework-skill-iteration/commit/7db02e129077b7c7b61b7dd53228cf239519cbf8)保留了原文件。`phase1-baseline` 标识归档节点。独立完成情况、本人反思及 `phase1-handmade` 仍待核实和补充。
- [七版标签与报告版本](https://github.com/zjf134/linux-prework-skill-iteration/tags)按实际日期保留。[提交记录](https://github.com/zjf134/linux-prework-skill-iteration/commits/main/)中，12 月 6 日建档并试用 v1，12 月 13 日集中整理并试用 v2 至 v7，12 月 14 日首次导出，12 月 20 日复核与排版。上述时间均为 2026 年北京时间，与原课程作业的提交时间分开。
- [分支实验](../evaluation/elf-experiment.md)比较了两种入口判据。[测试程序](../checks/test_iteration.py)检查数值、引用与版本。[差异图](figures/diff.png)给出六次改版的增删行数。

## 七轮原稿审阅

点周次直达原稿中的对应段落。每行还附当周输入、设计和复查依据。问题由技术自查提出，七轮均待本人审阅。可逐版记录原句、改法及原因。

| Skill | 预习原稿 | 审阅时可以核对的问题 | 设计与依据 |
| --- | --- | --- | --- |
| [v1](../skill/v1/skill.md) | [第三周 · 学习要点](../output/v1/generated.md#学习要点) | 哪段课程笔记能支持开头对教材和视频的归纳？哪些话只来自实验？ | [输入](../inputs/week03/source-notes.md) · [设计](../skill/v1/changelog.md) · [反馈](../feedback/v1-to-v2.md) |
| [v2](../skill/v2/skill.md) | [第四周 · 调试信息](../output/v2/generated.md#定位-gdb-找不到源码行的原因) | 能否从截图判断哪一份镜像带有符号？还需要复跑哪条命令？ | [输入](../inputs/week04/source-notes.md) · [设计](../skill/v2/changelog.md) · [反馈](../feedback/v2-to-v3.md) |
| [v3](../skill/v3/skill.md) | [第五周 · 课程材料](../output/v3/generated.md#待核对的课程材料) | 有哪些课件或笔记可以补入？ARM64 的用户态记录能支持哪一步？ | [输入](../inputs/week05/source-notes.md) · [设计](../skill/v3/changelog.md) · [反馈](../feedback/v3-to-v4.md) |
| [v4](../skill/v4/skill.md) | [第六周 · 返回路径](../output/v4/generated.md#从调用号-39-到返回值-1) | 哪两处读数说明已经返回用户态？还缺什么才能说发生了调度切换？ | [输入](../inputs/week06/source-notes.md) · [设计](../skill/v4/changelog.md) · [反馈](../feedback/v4-to-v5.md) |
| [v5](../skill/v5/skill.md) | [第七周 · 两组 PID](../output/v5/generated.md#为什么两次执行的-pid-对不上) | 执行新程序与创建新进程，当时容易混淆的是哪一步？哪句话最需要改？ | [输入](../inputs/week07/source-notes.md) · [设计](../skill/v5/changelog.md) · [反馈](../feedback/v5-to-v6.md) |
| [v6](../skill/v6/skill.md) | [第八周 · 入口地址](../output/v6/generated.md#新程序从哪里开始执行) | 进一步解释动态版入口时，怎样说明为什么不能用菜单场次的基址？ | [输入](../inputs/week08/source-notes.md) · [设计](../skill/v6/changelog.md) · [反馈](../feedback/v6-to-v7.md) |
| [v7](../skill/v7/skill.md) | [第九周 · 调度对象](../output/v7/generated.md#等待对象和实际运行的任务) | X2 哪两行说明等待对象与实际下一任务不同？对照 v1，哪项改动最有用？ | [输入](../inputs/week09/source-notes.md) · [设计](../skill/v7/changelog.md) · [首尾对照](../evaluation/results.md) |

## 记录一次审阅

每次只处理一版。保留原稿，在副本中实际修改，并把原因紧跟在改动处。以下格式供本人填写。

```text
版本与审阅日期
原稿小节和原句
修改后的句子 [修改原因及对应证据]
希望下一版遵守的规则和核对办法
```

技术检查的结果见[第二次复核记录](round-2.md)。补审可以改变后续写法，原来的六份技术反馈保留原始时间和来源。

## 真实记录的归档方式

- 首次生成稿保留在各版本的 generated.md 中。由本人实际审阅后，把修订内容写入同目录 human-edited.md，改动处跟随方括号批注说明原因。若为事后补审，按实际时间记录，历史技术反馈与补审反馈分别归档。
- 第二周的独立完成情况和反思只能据实记录。个人写作经过、具体疑问、当时希望获得的帮助与后续设计之间的联系由本人书写。若原稿曾用 AI 辅助，不能把它改标成纯手工作业。
- [总结报告](final-analysis.md) 的最后一节引用已有的课程回顾。对这次 Skill 开发的个人体会待本人补充。
