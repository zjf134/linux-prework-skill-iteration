# 云班课历史作业样例

2026 年 12 月 13 日在 Edge 核对了本人 30 条「已参与」记录。语料包含 29 份 Markdown 正文和 1 张环境安装照片。第二周《实验一》是第 1 次预习。第一周的活动可作为工具与环境示例。第十二周预习当时尚未显示「已参与」。

本人记录是各条目归属、提交状态和已显示分数的来源。大多数正文用本人附件名和 Ubuntu 项目中的报告匹配，部分同名本地正文可能经过后续修改。Markdown 选做、Linux 命令实践和安装环境照片直接取自本人云班课附件。仍在进行的七项使用当时页面可见的参与状态。

## 十次已交预习

| 云班课记录 | 本人提交或状态 | 分数 | 可供 Skill 参考的写法与证据 |
| --- | --- | --- | --- |
| [第二周预习作业](https://www.mosoteach.cn/web/cc-detail/4A024A48-AF02-11F1-BAE9-A088C2A30E68/act/hw-result-list/18756018-CF07-4084-B2A2-2F8E1D5C59EA) | 2026-09-27 20:55 | 9/10 | 用 GDB 在 `main`、`f`、`g` 入口观察栈。用终端退出码 56 对照 `42 + 13 + 1`，再解释参数、返回地址和返回值。 |
| [第三周预习作业](https://www.mosoteach.cn/web/cc-detail/4A024A48-AF02-11F1-BAE9-A088C2A30E68/act/hw-result-list/3B6B315B-0BA6-4B54-B6ED-1084D7E83E0D) | 2026-10-11 20:55 | 9/10 | 用 `thunk_64.o` 的报错定位构建失败，补丁后用 `bzImage` 生成记录和 QEMU 轮转日志分别验证构建和运行。 |
| [第四周预习作业](https://www.mosoteach.cn/web/cc-detail/4A024A48-AF02-11F1-BAE9-A088C2A30E68/act/hw-result-list/FBF6592B-0F2B-4477-BFA9-6DB8BF67C9B8) | 2026-10-18 18:02 | 10/10 | 用 QEMU 与 GDB 跟踪 `start_kernel`、`rest_init` 和 `/init` 的启动。把关键断点各自对应到启动流程的一步。 |
| [第五周预习作业](https://www.mosoteach.cn/web/cc-detail/4A024A48-AF02-11F1-BAE9-A088C2A30E68/act/hw-result-list/813338E0-EED3-4719-AFE7-0C84AD1F5CCC) | 2026-10-25 17:12 | 10/10 | 用库函数、x86 系统调用入口和 ARM64 `svc` 对比 `getpid`。在叙述里标明发行版内核、阅读源码和 ARM64 用户态模拟所对应的环境。 |
| [第六周预习作业](https://www.mosoteach.cn/web/cc-detail/4A024A48-AF02-11F1-BAE9-A088C2A30E68/act/hw-result-list/F4730ABE-F5FE-457F-AB2E-5BBD1818D56F) | 2026-11-01 19:01 | 10/10 | 用 `getpid` 串起入口、内核服务与返回用户态，再用 ELF 和 `execve` 实验扩展。教材和视频材料取得不全时，原报告明确了学习证据的范围。 |
| [第七周预习作业](https://www.mosoteach.cn/web/cc-detail/4A024A48-AF02-11F1-BAE9-A088C2A30E68/act/hw-result-list/7F0A1C84-5C0B-48D2-A45E-3223E3F3B160) | 2026-11-08 21:33 | 10/10 | 先检查 `execve` 成功时是否替换进程映像，再用不存在的目标观察 `ENOENT`。讨论进程切换时补上独立的内核观察。 |
| [第八周预习作业](https://www.mosoteach.cn/web/cc-detail/4A024A48-AF02-11F1-BAE9-A088C2A30E68/act/hw-answer/9B54A5DA-D940-4B5F-866D-5BBCB442D51A) | 已参与 | 待核实 | 用编译阶段产物、ELF 信息与解释器路径诊断‘文件存在却报 ENOENT’，再用 GDB 观察装载后的用户态入口。 |
| [第九周预习作业](https://www.mosoteach.cn/web/cc-detail/4A024A48-AF02-11F1-BAE9-A088C2A30E68/act/hw-answer/494CBB87-263E-45B2-AD5A-D6F1E45AEE23) | 已参与 | 待核实 | 在 x86-64 和 ARM64 的记录里对照父进程等待与调度。`strace` 的命令执行轨迹和 GDB 的内核栈证据各自引用对应运行。 |
| [第十周预习作业](https://www.mosoteach.cn/web/cc-detail/4A024A48-AF02-11F1-BAE9-A088C2A30E68/act/hw-answer/4CB2CBBF-894F-4F96-94C6-48901BC6B7B9) | 已参与 | 待核实 | 用 CPU 标志和 `/dev/kvm` 核实来宾环境的 KVM 条件。用 PID namespace 和 cgroup 的观察说明隔离与资源限制。 |
| [第十一周预习作业](https://www.mosoteach.cn/web/cc-detail/4A024A48-AF02-11F1-BAE9-A088C2A30E68/act/hw-answer/591D8B69-3F9F-4E42-9AC7-817AC90FE242) | 已参与 | 待核实 | 从自己的文件读失败、目录可列出但文件不可读等现象解释访问控制。核对当前进程的 AppArmor 状态再描述实际约束。 |

## 实验、课上测试与选做

| 云班课记录 | 本人提交或状态 | 分数 | 可供 Skill 参考的写法与证据 |
| --- | --- | --- | --- |
| [安装Linux操作系统，学习Linux基础（必做）](https://www.mosoteach.cn/web/cc-detail/4A024A48-AF02-11F1-BAE9-A088C2A30E68/act/hw-result-list/A9C288B0-476B-47B0-ADA6-DF2153070207) | 2026-09-22 22:56 | 10 | 提交了一张 VirtualBox 中 Ubuntu 桌面已启动的照片。适合示范如何用一张图证明环境就绪，其他系统信息需另有证据。 |
| [课上测试：Linux命令实践（AI）](https://www.mosoteach.cn/web/cc-detail/4A024A48-AF02-11F1-BAE9-A088C2A30E68/act/hw-result-list/ADFD2A17-458D-462F-9EB2-6DC4BFEBE79C) | 2026-09-21 09:47 | 10 | 以常用命令为小节，记录选项用途和终端现象。保留 `ls *.txt` 在当前目录没有匹配项的失败示例。 |
| [Markdown学习（选做）](https://www.mosoteach.cn/web/cc-detail/4A024A48-AF02-11F1-BAE9-A088C2A30E68/act/hw-result-list/D7D98949-1288-44B3-8F0E-79FE4AC3FB4A) | 2026-09-20 19:06 | 9 | 用标题、代码块和示例演示 Markdown，再用 CRISP 补齐上下文、角色、任务、具体要求和目标。 |
| [课上测试：C编程工具测试（AI）](https://www.mosoteach.cn/web/cc-detail/4A024A48-AF02-11F1-BAE9-A088C2A30E68/act/hw-result-list/A678D5C5-BBF3-48E5-9295-A9BC964CB5A1) | 2026-10-12 11:38 | 10 | 用 hello 分步编译、大小端判断、库制作和 Makefile 串联工具。结合实际构建输出解释重复目标规则等问题。 |
| [main 参数](https://www.mosoteach.cn/web/cc-detail/4A024A48-AF02-11F1-BAE9-A088C2A30E68/act/hw-result-list/DC21A28B-4777-416F-9606-93C9058731D3) | 2026-10-12 12:01 | 15 | 用实际命令行参数和输出说明 `argc` 与 `argv`，用终端记录对照参数位置和用户传入值。 |
| [MenuOS扩展](https://www.mosoteach.cn/web/cc-detail/4A024A48-AF02-11F1-BAE9-A088C2A30E68/act/hw-result-list/7D2EE1D7-7824-45C2-BCEE-93D69FAE5B84) | 2026-10-19 09:29 | 10 | 先注册 `hello`，再重建文件系统，通过 qmenu 实际执行命令验证。交付中补充构建与运行的独立截图。 |
| [反汇编](https://www.mosoteach.cn/web/cc-detail/4A024A48-AF02-11F1-BAE9-A088C2A30E68/act/hw-result-list/9B8DCA9D-7841-44E9-95E9-C39D2B6871F0) | 2026-10-20 23:24 | 15 | 在 ARM64 上依次验证汇编程序、C 与汇编互调、GDB 寄存器和调用栈。把 AArch64 现象放在相应架构约定下解释。 |
| [内核编译与系统调用](https://www.mosoteach.cn/web/cc-detail/4A024A48-AF02-11F1-BAE9-A088C2A30E68/act/hw-result-list/6AF4005C-1581-4A45-8026-7E43C53E69DF) | 2026-11-01 00:23 | 15 | 先核对位数、来宾内核和实验环境，再记录构建、切换到目标内核、验证返回值及错误码的过程。 |
| [模块与系统调用](https://www.mosoteach.cn/web/cc-detail/4A024A48-AF02-11F1-BAE9-A088C2A30E68/act/hw-result-list/77AF6659-698A-4882-96AC-E243E3E49C9C) | 2026-11-02 09:19 | 15 | 用加载、输出和卸载日志验证外部模块。已有系统调用在与它匹配的实验内核中另行验证。 |
| [AI 时代的高效自学实践](https://www.mosoteach.cn/web/cc-detail/4A024A48-AF02-11F1-BAE9-A088C2A30E68/act/hw-result-list/E2E575AC-392C-4CF9-8333-E9AAC5E56B07) | 2026-11-08 22:25 | 5 | 用具体问题调用 OpenCode 两种 Skill，比较解释与 HTML 产物，并为可计算的例子补独立验证。 |
| [visual studio下动态链接库的制作](https://www.mosoteach.cn/web/cc-detail/4A024A48-AF02-11F1-BAE9-A088C2A30E68/act/hw-result-list/90FB59C8-28D9-4992-8665-5F634909C7CD) | 2026-11-14 23:52 | 15 | 同一套源文件分别在 VS2017 与 Ubuntu 生成动态库。除了计算结果，还检查程序确实加载了共享库。 |
| [visual studio下静态链接库的制作](https://www.mosoteach.cn/web/cc-detail/4A024A48-AF02-11F1-BAE9-A088C2A30E68/act/hw-result-list/14569161-34D7-4C45-B041-5EA46C824B27) | 2026-11-15 09:21 | 15 | 用归档成员、库符号、可执行文件依赖和除零条件断点验证静态链接及异常分支。 |
| [myshell](https://www.mosoteach.cn/web/cc-detail/4A024A48-AF02-11F1-BAE9-A088C2A30E68/act/hw-result-list/85994C4D-6D37-45D3-9569-31503CB6DBA4) | 2026-11-22 19:06 | 10 | 用 `fork`、`execvp`、`wait` 跑命令，再用 `cd`、`false` 和 `exit` 验证工作目录与退出码。 |
| [wait,waitpid学习测试](https://www.mosoteach.cn/web/cc-detail/4A024A48-AF02-11F1-BAE9-A088C2A30E68/act/hw-result-list/A2518B3E-B9F8-43AD-8CED-0DCAE3551F3D) | 2026-11-22 19:08 | 10 | 用退出、停止和继续等场景验证 `wait` 状态宏。先区分进程 PID 与通过参数写回的状态字。 |
| [实现cp](https://www.mosoteach.cn/web/cc-detail/4A024A48-AF02-11F1-BAE9-A088C2A30E68/act/hw-result-list/F538E074-E825-45DC-B720-84176B5F1B23) | 2026-11-22 19:08 | 10 | 用带系统调用分类的手册查询找出相关接口，写伪代码后运行复制，结合截图和输出验证结果。 |
| [实现who](https://www.mosoteach.cn/web/cc-detail/4A024A48-AF02-11F1-BAE9-A088C2A30E68/act/hw-result-list/81F7440D-CC74-494F-A33B-7CD5AACA8266) | 2026-11-22 19:09 | 10 | 让 `mywho` 与系统 `who` 做逐字节对照，并检查时间格式、空输入或异常记录的行为。 |
| [批处理](https://www.mosoteach.cn/web/cc-detail/4A024A48-AF02-11F1-BAE9-A088C2A30E68/act/hw-result-list/B5E31012-F36C-47B1-B63A-CD7148F19245) | 2026-11-23 09:38 | 15 | 在 Windows 和 Linux 上验证两文件交替输出。用长度不等和大文件用例检查较长文件的尾部是否被保留。 |
| [外设驱动程序设计](https://www.mosoteach.cn/web/cc-detail/4A024A48-AF02-11F1-BAE9-A088C2A30E68/act/hw-answer/7875467C-AEF8-4E24-A089-295FF3C2CB60) | 已参与 | 待核实 | 从 MarkdownFlow 的提示词、预览到虚拟机验证讲义代码。记录代码订正，留下模块编译与加载证据。 |
| [外设驱动程序设计-1](https://www.mosoteach.cn/web/cc-detail/4A024A48-AF02-11F1-BAE9-A088C2A30E68/act/hw-answer/F0D411E6-5A93-4606-94D8-430B6A0349CC) | 已参与 | 待核实 | 用三张康奈尔笔记图串起设备文件、驱动实现和验证问题。报告的阅读小结对应教材小节。 |
| [外设驱动程序设计-2](https://www.mosoteach.cn/web/cc-detail/4A024A48-AF02-11F1-BAE9-A088C2A30E68/act/hw-answer/0389B117-A3BB-446C-A5FC-483803713861) | 已参与 | 待核实 | 从 Kbuild、加载、节点到卸载逐段验证字符设备。用第二次短写只读出 `OK` 后到达 EOF 验证有效长度。 |

原始第二周记录及 Git 来源见 [第一份预习的来源](../../handmade/README.md)。第三周的历史实验截图和可复用的证据说明见 [第三周输入](../week03/source-notes.md)。
