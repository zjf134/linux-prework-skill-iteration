# 《Linux内核原理与分析》第五周预习作业

## 两种方式调用 `getpid`，怎样确认结果一致

这次预习围绕进程标识和系统调用。实验四比较同一进程内 libc 的 `getpid()` 和内嵌汇编返回的值，再观察 `fork()` 后父、子进程的局部变量。下面的数值和截图来自第五周的归档实验。

归档环境为 VirtualBox 中的 Ubuntu 22.04.3。i386 程序跑在 x86-64 Linux `6.8.0-138-generic` 来宾上。ARM64 部分用 AArch64 交叉工具链编译，再由 QEMU 用户态模拟器运行。 [环境、工具和源码](../../inputs/week05/source-notes.md)

## i386 · 从返回值对照到寄存器观察

在归档代码目录用 GCC 的 32 位开发环境构建，分别检查系统调用轨迹和指令前后的寄存器。

```bash
make build/getpid32
strace -e trace=getpid ./build/getpid32
gdb -q -nx -batch -x gdb32.gdb build/getpid32
```

第一场用 `strace` 跟踪。两个 `getpid()` 都返回 3098，程序打印 `PASS`。复现时，判据是同一次运行出现两条 `getpid()`、两次返回一致且程序正常退出。PID 以该次程序输出为准。

![i386 的 strace 记录两次 getpid 均返回 3098](../../inputs/week05/images/01-x86.png)

第二场由 GDB 启动。在 `int $0x80` 前，EAX 为调用号 20。回到下一条用户指令时，EAX 为结果 3117，与该场 libc 的返回值相符。两个断点的观察范围是用户态指令前后，内核入口内部的执行路径需要内核侧的跟踪证据。

![i386 GDB 显示 EAX 在调用前为 20、调用返回后为 3117](../../inputs/week05/images/02-gdb-x86.png)

## ARM64 · 观察调用号和返回值

用可用的 AArch64 交叉工具链运行 `make build/getpid-arm64`，再用 `qemu-aarch64 ./build/getpid-arm64` 执行。复现归档的 GDB 会话前，先按源文件目录的说明核对工具链路径和调试端口。 [ARM64 调试条件](../../inputs/week05/source-notes.md)

该场使用 `svc #0`，调用前 X8 为 172，返回后 X0 为 3139，与同场 libc 返回值一致。这条记录支持 AArch64 程序在 QEMU 用户态模拟下的调用约定。若要观察 ARM64 内核入口，还需准备运行 ARM64 内核的环境，在内核侧设置断点并取得回溯。

![ARM64 模拟记录 SVC 前的 X8 和返回后的 X0](../../inputs/week05/images/03-arm64.png)

## `fork()` 后地址相同，为什么值能不同

在归档代码目录执行 `make build/fork_memory`，再运行 `./build/fork_memory`。归档中父子进程打印了相同的虚拟地址。子进程将变量改为 28，父进程等待子进程结束后读到的仍是 18。以“子进程改值、父进程原值保留”为通过条件，可以核对私有数据的修改边界。这个实验看到的是各自虚拟地址空间中的值。写时复制的物理页变化需要另外的观测。

另一次用 `strace -f -e trace=clone,clone3,fork,vfork,wait4 ./build/fork_memory` 跟踪。该场记录显示带 `SIGCHLD` 的 `clone` 和用于等待子进程的 `wait4`。该结论以本机归档的 libc 和内核组合为限。

![父子进程的变量值与独立跟踪中的 clone、wait4](../../inputs/week05/images/04-fork.png)

## 待核对的课程材料

| 待核对事项 | 核对方法 | 完成标准 |
| --- | --- | --- |
| 第五周教师题面正文 | 从第五周活动查看教师的任务说明或附件，对照归档报告的实验四。 | 确认必须完成的实验项和附件类型，并记录原说明出处。 |
| 教材与课程视频 | 核对教材第 5 章的进程创建相关段落，并定位课程视频讲解系统调用入口的片段。 | 写明支撑“地址空间”和“入口观察范围”的教材小节及视频时间点。 |

[第五周云班课回执](https://www.mosoteach.cn/web/cc-detail/4A024A48-AF02-11F1-BAE9-A088C2A30E68/act/hw-result-list/813338E0-EED3-4719-AFE7-0C84AD1F5CCC)
