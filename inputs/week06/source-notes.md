# 第六周输入 · 从调用返回到程序装载

[云班课第六周回执](https://www.mosoteach.cn/web/cc-detail/4A024A48-AF02-11F1-BAE9-A088C2A30E68/act/hw-result-list/F4730ABE-F5FE-457F-AB2E-5BBD1818D56F) 记录历史提交。Ubuntu 项目当周题面指定《庖丁解牛 Linux 操作系统分析》第 6 章、视频《扒开系统调用的三层皮？（下）》和 [配套实验 758](https://www.lanqiao.cn/courses/195/learning/?id=758&compatibility=false)，重点写遇到的问题和解决办法。当周曾要求精简叙述，实验步骤写具体。历史报告注明教材、视频未完整取得。本次只生成迭代用 Markdown 原稿。

原 Ubuntu 虚拟机为 x86-64 Linux 6.8.0-138-generic。在其中用 QEMU 启动 Linux 5.4.34，配套同次构建的 `bzImage`、带调试信息的 `vmlinux`、静态 `/init` 和 initramfs。归档目录的 `bash prepare.sh` 与 `python3 run_kernel.py` 负责构建及调试。读取旧的 [源码和说明](https://github.com/zjf134/linux-study-workspace/tree/10c938e27908082a3090098c5f2e9763dc132832/ObsidianVault/第六周作业-系统调用与ELF/code) 时注意更换本机路径。课程 i386 示意路径来自旧说明，与 x86-64 实测分开。

| 编号 | 原始材料 | 可复查内容 |
| --- | --- | --- |
| K | [内核 GDB 记录](logs/kernel-gdb.txt) | A 到 H 段记录调用号、入口、返回值、保存的用户 IP 和返回现场。 |
| E | [ELF 输出](images/02-elf.png) | 非 PIE 文件与目标文件、解释器、两个符号地址。 |
| X | [execve 跟踪](images/03-exec.png) | 同一子进程运行新分支，父进程等待并尝试不存在的目标。 |
| S | [旧符号与源码分支](images/04-symbols.png) | 符号查询和返回前工作检查。 |

原项目四张终端截图均与采集清单 SHA-256 及 `10c938e` 的 Git 对象相符。图 K 含个人标识，项目改用相应的完整 GDB 文本。其余三张沿用原图。文本只统一换行或清除行末空格。
