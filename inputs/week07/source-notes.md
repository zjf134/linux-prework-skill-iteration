# 第七周输入 · 执行与切换

[第七周云班课回执](https://www.mosoteach.cn/web/cc-detail/4A024A48-AF02-11F1-BAE9-A088C2A30E68/act/hw-result-list/7F0A1C84-5C0B-48D2-A45E-3223E3F3B160) 与 Ubuntu 项目当周题目对应。第 7 章、视频《进程的执行和进程的切换》、[实验六 808](https://www.lanqiao.cn/courses/195/learning/?id=808&compatibility=false)。历史作业提交时要求兼顾教材、视频和实验，重点写问题及解决过程。当周本人曾要求补充预习中的理解困难。这里保留该需求，个人感受以当周记录为限。

| 场次 | 来源 | 归档事实 |
| --- | --- | --- |
| A | [终端截图](images/exec.png) | `./exec_demo` 的父进程 2141、子进程 2142。新分支收到 child，回收成功，随后父进程得到 ENOENT。 |
| B | [另一份跟踪文本](logs/exec-strace.txt) | `./build/exec_demo` 的父进程 2862、子进程 2863。在同一场次核对 exec 前后、wait4 和退出码。 |
| C | [内核栈图](images/switch.png) 与 [GDB 文本](logs/switch-gdb.txt) | Linux 5.4.34 x86-64 QEMU 启动阶段，PID 0 到 1。保留入口 RSP、保存值及加载值。图和文本观测相符，不能用于确定 A 或 B 的调度顺序。 |

来自 Ubuntu 项目第七周报告目录的本地归档。图像按原字节复制，日志仅规范换行和行尾空白。本次没有重启虚拟机。课程正文和视频时间点未随日志保存。
