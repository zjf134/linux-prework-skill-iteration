# 《Linux内核原理与分析》第六周预习作业

## GDB 为什么找不到 `system_call`

第六周的视频主题是系统调用的下半段。沿用上周的 `getpid`，这次要追到内核怎样接收请求、怎样把 PID 送回用户程序。教材第 6 章的可执行程序部分用 ELF 和 `execve` 做对照。以下数据来自[第六周归档](../../inputs/week06/source-notes.md)。

课程的 32 位示意图写的是 `int 0x80`、`system_call` 和 `iret`。拿着这个名字到 Linux 5.4.34 的 x86-64 符号文件中查，GDB 报 `No symbol "system_call" in current context.`。用 `info address entry_SYSCALL_64` 和 `info line __x64_sys_getpid` 重新查，就找到了入口和服务函数的位置。选断点前要先确认程序的调用约定和来宾内核。

![查找旧符号失败，64 位入口存在，下半部分是内核源码](../../inputs/week06/images/04-symbols.png)

## 从调用号 39 到返回值 1

Ubuntu 虚拟机自身运行 6.8 内核。实际调试的是 QEMU 启动的 5.4.34。准备同一构建的启动镜像、带符号的 `vmlinux` 和静态链接的 `/init`，归档脚本用 `bash prepare.sh` 制作根文件系统，再用 `python3 run_kernel.py` 接入 GDB。下面按[断点记录 A 至 H](../../inputs/week06/logs/kernel-gdb.txt)读这次调用。

| 观察点 | 同一次调试中看到的值 | 能回答的问题 |
| --- | --- | --- |
| `entry_SYSCALL_64` | RAX=39，CS=0x10 | 这次 x86-64 请求的调用号为 39。 |
| `do_syscall_64` | orig_ax=39，user_cs=0x33，user_ip=0x44ebdb | 内核保留了用户程序的返回位置。 |
| `__x64_sys_getpid` | `finish` 读到返回值 1 | 调用号用于选择服务，服务返回的 PID 是 1。 |
| `sysretq` 前后 | CS 从 0x10 变到 0x33，RIP=0x44ebdb，RAX=1 | 返回位置与保存的用户 IP 相符，程序拿到了 PID。 |

源码中 `_TIF_NEED_RESCHED` 成立时有调用 `schedule()` 的分支。这个条件说明返回前可能处理调度请求。上表只证明这一次返回到了用户态。要确定是否换了任务，还得记录切换函数中的前后任务。

## ELF 的入口在哪里

在 Ubuntu 中对 `exec_demo.o` 和非 PIE 可执行程序分别执行 `readelf -h`，类型依次是 REL 和 EXEC。用 `nm` 对照符号，程序头给出的入口 `0x4011b0` 对应 `_start`，`main` 则在 `0x401296`。动态版本还声明了 `/lib64/ld-linux-x86-64.so.2`。仅凭主程序的入口字段，不能断定加载后 CPU 首先执行哪一条用户态指令。

![ELF 文件类型、动态解释器与 _start 和 main 的地址](../../inputs/week06/images/02-elf.png)

另用 `strace -f -e trace=clone,execve,wait4 ./build/exec_demo` 运行示例。子进程执行前后都打印 PID 2798，执行后出现新参数 `child`。父进程 2797 回收子进程后，尝试执行不存在的路径，得到 `-1 ENOENT` 并继续处理错误。前一条记录显示映像已替换，后一条说明失败时旧程序仍可处理返回值。

![子进程前后 PID 一致，父进程尝试缺失目标得到 ENOENT](../../inputs/week06/images/03-exec.png)

## 还需核对

旧题面给出了章节和视频名称。若要直接引用课程表述，需要找到第 6 章关于可执行文件入口的小节，以及视频对 32 位返回路径的讲解，分别记下小节与时间点。现在的结论以已有文件、源码节选和调试记录为限。
