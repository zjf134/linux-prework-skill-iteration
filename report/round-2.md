# v1–v7 第二次技术复核

2026 年 12 月 20 日 · [九页报告](../output/pdf/AI-Skill-迭代开发总结报告.pdf) · [逐轮审阅](review.md) · [第一次报告归档](https://github.com/zjf134/linux-prework-skill-iteration/tree/final-report/report)

本轮复查已归档的七版指令、原稿和实验材料，沿用第十周原有七次试写。没有重新生成样本、重启虚拟机或代写人工批注。第二周《实验一》仍作为第一次预习。原仓库的 [10c938e](https://github.com/zjf134/linux-study-workspace/commit/10c938e27908082a3090098c5f2e9763dc132832) 和本仓库的 [第二周原稿](../handmade/homework1.md) 对应同一 Git 文件对象 `4cd97f6`。

## 对照课程的七项迭代要求

| 考察项 | 从原稿或日志能查到什么 | 可以下的结论与保留项 |
| --- | --- | --- |
| [v1 → v2 提炼方法](../feedback/v1-to-v2.md) | [轮转图](../inputs/week03/images/qemu-scheduling.png)中 PID 1 让出和恢复时计数均为 1250000000。[启动断点](../inputs/week04/images/lab3-03-gdb-init.png)中参数为 `/init`。 | 沿用《实验一》中“观察后验证”的写法。断点只说明内核准备尝试的路径，用户态能否运行另查 [菜单记录](../inputs/week04/source-notes.md)。 |
| [v2 → v3 反馈可执行](../feedback/v2-to-v3.md) | [旧符号文件](../inputs/week04/images/lab3-04-symbols.png)查不到行号，[另一构建](../inputs/week04/images/lab3-02-gdb-start.png)命中 `start_kernel` 的第 577 行。 | 先配对镜像与符号文件，再查 `info line start_kernel`。现有截图支持显示源码，缺少同命令复跑。 |
| [v3 → v4 课程术语](../feedback/v3-to-v4.md) | [i386](../inputs/week05/images/02-gdb-x86.png) 与 [AArch64](../inputs/week05/images/03-arm64.png) 的调用号分别为 20、172。[x86-64 内核](../inputs/week06/logs/kernel-gdb.txt)入口为 39，返回时 CS 变为 `0x33`，RIP 为 `0x44ebdb`。 | 调用号、服务返回值和任务切换分开核实。第五周的 ARM64 用户态模拟没有给出内核调用栈。 |
| [v4 → v5 自检](../feedback/v4-to-v5.md) | [截图 A](../inputs/week07/images/exec.png)的父子 PID 为 2141、2142，[跟踪 B](../inputs/week07/logs/exec-strace.txt)为 2862、2863。[换栈 C](../inputs/week07/logs/switch-gdb.txt)独立记录六次压栈。 | 两场分别核对同一子进程执行前后的 PID。第三场单算 6 × 8 = 48 字节，不能由它推断前两场的调度次序。 |
| [v5 → v6 边界](../feedback/v5-to-v6.md) | [菜单与宿主跟踪](../inputs/week08/images/03-menuos-exec.png)分别展示退出码 127 和 ENOENT。[调试图](../inputs/week08/images/04-gdb-entry.png)给出同场基址及偏移。 | 在目标文件系统分别查目标和解释器。动态 RIP 为 `0x7658e817b000 + 0x20290 = 0x7658e819b290`。换用菜单中的基址会算错。 |
| [v6 → v7 跨架构](../feedback/v6-to-v7.md) | [X2](../inputs/week09/logs/03-x86-stack.txt) 等待 16、切向 15，[A2](../inputs/week09/logs/06-arm64-stack.txt) 等待和切向均为 18。 | 两场都能复算载入值等于目标保存值。旧栈差为 48 和 0 字节，只适用于相应指令及观测位置。 |
| [v7 与 v1](../evaluation/results.md) | [v1](../evaluation/week10/v1.md)说明启动成功无法确认加速方式。[v3](../evaluation/week10/v3.md)补验证动作和上级配额判断。[v7](../evaluation/week10/v7.md)补课程知识点与页码、视频时间点。 | 同题覆盖数从 5/8 到 8/8。v3 至 v6 均为 7/8。去掉边界项 G 后首尾为 5/7 和 7/7。每版一次，无法估计重复试写的稳定性。 |

## 复核方法与结果

- **GitHub 与 Git**　用 GitHub 插件按 `skill-v1` 至 `skill-v7` 核对 21 份 Skill、设计说明及首次生成稿。GitHub 接口另核对原学习仓库文件、复测判据和成稿存档。已有提交与标签均保留。
- **Skill Creator**　将各版 `skill.md` 原样复制到各自临时目录，统一命名为 `linux-kernel-prework/SKILL.md`。七版均通过 `quick_validate.py`。格式验证只检查结构与元数据。复用 v7 时，“私交”应理解为在课程中私下提交。公开使用前需另查截图和身份信息。
- **归档比对**　[回归测试](../checks/test_iteration.py)逐项核对 89 个归档文件，包括基线 1 个、各版核心文件 21 个、反馈 6 个、每周材料 45 个、历史索引与指南 2 个、复测及分支实验 14 个。每周材料包括 7 份说明、26 张截图和 12 份日志。按仓库属性统一文本换行，原作业和 PNG 按字节比较。
- **内容复核**　逐张查看 26 张归档截图，结合说明、日志复算关键结果。[检查程序](../checks/verify_draft.py)覆盖七版原稿的 43 处本地引用。语义判定沿用[八项标准](../evaluation/criteria.md)，由 AI 对照原文核验。未新增成绩或人工评语。
- **报告**　PDF 提供九个章节书签，封面曲线的七个数据点跳到第 7 页。第 3 页可按版本打开原稿、按提交号查 Git 节点。四幅图由同一份 PDF 渲染到 Markdown。[报告检查](../checks/check_report.py)另行核对正文、评分矩阵、书签、链接和图表。

## 哪些错误以前会漏过

| 模拟错误 | 旧检查的局限 | 本轮验证办法 |
| --- | --- | --- |
| 用修复图替代轮转图，或对调两张仍然存在的图片 | 路径和 PNG 文件头都有效。 | 将归档原稿中的图与当周材料索引按原稿顺序对照。 |
| 在 v3 同题稿中把 cgroup 日志换成已经引用的 KVM 日志 | 引用总数仍大于三。 | 每份同题稿必须分别指向题目给定的三份日志，重复引用不补缺项。 |
| 将场次 A 的子 PID 改为 2863，或保留 X2 表格却把正文改成“先选了 16” | 原检查只对照场次 B 或 X2 表格。 | 按场次核对截图摘录、日志、表格和正文中登记的关键读数。 |

在内存副本中逐一替换。19 个正文错例和 8 个引用错例全部被识别，原有 13 个错例包含在内。另保留[错误基址实验](../evaluation/elf-experiment.md)，不重复计入 27 例。未登记的新题仍需单独核实。复查命令见[运行说明](../README.md)。

## 导出验收

九页均已渲染并逐页复读。PyMuPDF 和 pypdf 分别核对了页数与书签。共 47 个 GitHub 链接和 7 处文内跳转。第 8 页的新增、删除柱采用同一比例。第 5 页分列来宾退出码与宿主跟踪结果。

另在四份临时 PDF 中分别改错曲线跳转页、替换仓库引用、移除书签、抹去 X2 任务名。检查程序逐一报错。四份文件未入库，测试结果与前述 27 个预习稿错例分开计算。

`final-report-r2` 的 PDF 为 496339 字节，SHA-256 为 `f5a552bee025a0c8c8aaafbf62433a4b737447ea8eb150fa91d2f36279b7ef05`。再次导出时生成时间会改变。

## 仍需本人完成

[课程审阅入口](review.md)列出每份原稿和可以核对的问题。Phase 1 需要本人如实说明是否独立手写、具体困难和当时希望得到的帮助。Phase 3 至 9 需要七份带修改原因的本人修订稿及相应反馈。Phase 10 还需补入本人这次开发的实际收获。技术复核没有改变这些材料的状态。
