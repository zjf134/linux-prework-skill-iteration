# 《Linux内核原理与分析》第九周预习作业

## 父进程等子进程，CPU 下一步就一定运行它吗？

第 9 章“Linux 系统的软件结构”可以沿着一次命令往下读。Shell 组织命令，库接口发起请求，内核负责管理进程，最后由具体的机器指令保存和恢复现场。下面对照本周 [六组归档材料](../../inputs/week09/source-notes.md)。宿主侧用 `strace`，两个单核 QEMU 来宾分别运行 x86-64 Linux 5.4.34 和 ARM64 Linux 5.4.34-arm64-lab。

## 先从 Shell 的记录读出它等谁

在测试目录里准备两个文本文件，用 `strace -f` 跟踪 Bash 运行 `/bin/ls`，再打印 `shell continued`。父 Shell 18557 的 `clone` 返回 18558，子进程执行 `ls`，读取目录后输出两个文件名。父进程的 `wait4` 返回 18558，退出状态为 0。接下来带 `WNOHANG` 的检查才出现 `ECHILD`。把顺序连起来看，前面已经回收了这个子进程。

![L 场的两次等待结果与 Shell 继续执行的输出](../../inputs/week09/images/01-ls-flow.png)

这份记录能回答命令怎样执行和回收。要看调度器具体选择了谁，下面另用自建的 `init` 和 `probe` 观察来宾内核。这里不能把 Shell 的 PID 接到来宾的调用栈上。

## 等待对象和实际运行的任务

两套来宾都要准备匹配的内核镜像和 `vmlinux`。先在 `do_wait` 断下，再看 `schedule` 的回溯。x86-64 经过 `do_syscall_64`，ARM64 的调用栈出现 `__arm64_sys_wait4`，两边都可见 `kernel_wait4`、`do_wait` 和 `schedule`。原实验的 ARM64 调试器一度缺少 Python 支持文件，改用与该版 GDB 配套的数据目录后才取得回溯。

| 场次 | prev → next | 父进程等的 PID | 现场记录 |
| --- | --- | --- | --- |
| X1 | 1 → 16 | 16 | [x86-64 调度](../../inputs/week09/logs/02-x86-schedule.txt)中下一个任务恰好是子进程。 |
| X2 | 1 → 15 | 16 | [x86-64 换栈](../../inputs/week09/logs/03-x86-stack.txt)中 PID 15 叫 `kworker/u2:1`，其 mm 为空。 |
| A1 | 1 → 18 | 18 | [ARM64 调度](../../inputs/week09/logs/05-arm64-schedule.txt)中前后都叫 `lab-parent`，PID 不同。 |
| A2 | 1 → 18 | 18 | [ARM64 换栈](../../inputs/week09/logs/06-arm64-stack.txt)中可以核对实际的 SP。 |

![X1 调用栈从 wait4 进入 do_wait 和 schedule](../../inputs/week09/images/02-x86-schedule.png)

![X2 给出的下一任务为内核工作线程，等待对象仍是子进程](../../inputs/week09/images/03-x86-stack.png)

X2 是最有用的一行。父进程要等的是 16，调度器这次先选了 15，最后父进程仍然正常回收了 16。由此可见，等待条件决定父进程在等什么，实际下一任务要在调度现场确认。

## 两种架构都可以怎样验证换栈

先确认 ARM64 环境。ELF 头显示 AArch64，来宾启动行显示 aarch64，程序里的两种 `getpid` 方式都返回 18。这里有完整的 ARM64 内核和调试回溯，与只跑用户态程序的模拟环境不同。

![A0 的 AArch64 文件、指令与来宾内核运行结果](../../inputs/week09/images/04-arm64-platform.png)

![A1 的 ARM64 等待路径及同名任务的 PID 差别](../../inputs/week09/images/05-arm64-schedule.png)

将入口栈指针记为 old，保存到旧任务里的值记为 saved，装入 CPU 的指针记为 new，目标任务预存值记为 next。以下各行独立核对。

```text
X2  old=0xffffc90000007d50  saved=0xffffc90000007d20  new=next=0xffffc9000007be80
A2  old=0xffffff800f86fc10  saved=0xffffff800f86fc10  new=next=0xffffff800f72bec0
```

x86-64 的 `__switch_to_asm` 先压入六个 64 位寄存器，旧 RSP 和保存值之差为 0x30，即 48 字节。ARM64 的 `cpu_switch_to` 把 SP 经 x9 存入任务上下文，旧 SP 与保存值相等。执行 `mov sp, x9` 后，再读到目标栈指针。

![A2 从保存旧上下文到加载新 SP 的实际指令](../../inputs/week09/images/06-arm64-stack.png)

两边共同的判据是新栈指针等于目标任务保存的指针。换一轮运行，PID 和地址可以改变。若要沿用原断点，先看实际构建的反汇编，确认停在加载新栈之后、继续恢复之前。

## 材料范围

归档报告把第 9 章和视频中的 `ls` 例子连到上述实验。要核实课程讲义的完整路径，仍需取得第九周原题和视频，把 Shell 创建子进程、装载命令以及等待返回三处分别对到题目与视频时间点。上面的数据来自已有实验，未在本次整理时重新启动两套来宾。
