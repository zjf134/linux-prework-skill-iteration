# 第五周预习输入

[第五周云班课回执](https://www.mosoteach.cn/web/cc-detail/4A024A48-AF02-11F1-BAE9-A088C2A30E68/act/hw-result-list/813338E0-EED3-4719-AFE7-0C84AD1F5CCC) 显示本人原作业已提交。根据原归档报告，实验四比较 libc API 与 C 内嵌汇编调用 `getpid`，并观察 `fork` 后父子进程的局部变量。原归档对应教材第 5 章的进程描述与创建，以及课程视频的系统调用入口主题。回执可核实提交，教师题面原文、教材页码和视频位置仍待核对。

## 环境和命令条件

历史实验在 VirtualBox 中的 Ubuntu 22.04.3 进行。i386 二进制在来宾的 x86-64 Linux `6.8.0-138-generic` 运行。参考的 Linux 5.4.34 源码属于另一个版本。AArch64 静态可执行文件由交叉工具链编译，使用 QEMU 用户态模拟运行。 [归档实验源码、Makefile 和调试脚本](https://github.com/zjf134/linux-study-workspace/tree/10c938e27908082a3090098c5f2e9763dc132832/ObsidianVault/%E7%AC%AC%E4%BA%94%E5%91%A8%E4%BD%9C%E4%B8%9A-%E7%B3%BB%E7%BB%9F%E8%B0%83%E7%94%A8/code)

- i386 需要 GCC 的 32 位开发环境、`strace` 和 GDB。在归档代码目录中先执行 `make build/getpid32`，再执行 `strace -e trace=getpid ./build/getpid32` 或使用 `gdb32.gdb`。两条命令会各启动一个进程。
- ARM64 需要 AArch64 静态交叉编译环境、`qemu-aarch64` 和 `gdb-multiarch`。归档中的 `trace-arm.sh` 依赖本机交叉工具链设置，复现时确认脚本的工具链路径、`logs/` 目录、GDB 数据目录和调试端口。
- 父子进程样例用 `make build/fork_memory` 生成程序。直接运行可比较变量地址与值。另用 `strace -f -e trace=clone,clone3,fork,vfork,wait4 ./build/fork_memory` 检查本机观察到的调用。

## 归档运行记录

| 图片 | 同一场次内的观察 |
| --- | --- |
| [i386 的 strace](images/01-x86.png) | 两次 `getpid()` 均返回 3098。libc 与内嵌汇编结果相同，程序输出 PASS。 |
| [i386 的 GDB](images/02-gdb-x86.png) | 另一场运行在两侧的用户态断点看到 `int 0x80` 前 EAX=20、返回后 EAX=3117。同场的 libc 与内嵌汇编结果均为 3117。 |
| [ARM64 用户态模拟和 GDB](images/03-arm64.png) | `svc #0` 前 X8=172，返回后 X0=3139。同场的两种调用均返回 3139。证据范围是模拟的用户态指令与寄存器观察。 |
| [fork 的地址、变量值和跟踪](images/04-fork.png) | 直接运行时显示父子进程的虚拟地址相同，分别保留 18 和 28。后续独立的跟踪运行显示本机使用 `clone` 和 `wait4`。记录没有直接观察物理页。 |

四张终端原图来自 Ubuntu 项目，复制时以归档提交 `10c938e` 的内容进行核对。此次生成使用的是已有材料。
