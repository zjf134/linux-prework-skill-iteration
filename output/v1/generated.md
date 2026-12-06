# 《Linux内核原理与分析》第三周预习作业

## 学习要点

第三章和配套视频把内核源码、启动和调试连在一起。`init/` 有启动入口，`arch/x86/` 有体系结构相关代码，`kernel/` 里可以找到进程调度等通用实现。编译得到的 `bzImage` 可以交给 QEMU 启动。需要跟踪执行路径时，可以用带符号的 `vmlinux` 连接 QEMU 的 GDB 接口。

第二周跟踪 `main → f → g` 时，返回地址和栈保存了接下来从哪里执行。第三周把这个问题放到四个任务上：**CPU 把一个任务切出去以后，它靠什么回到自己原来的位置？**

## 实验二 · 时间片轮转

历史实验在 VirtualBox 的 Ubuntu 22.04.3 中进行。采用 Linux 5.4.34 x86-64、mykernel 2.0 和 QEMU。配置内核后，将实验的 `mypcb.h`、`mymain.c` 和 `myinterrupt.c` 放入源码树的 `mykernel/`，编译并用串口查看日志。

```bash
make defconfig
make -j2
qemu-system-x86_64 -kernel arch/x86/boot/bzImage -nographic -m 512 \
    -append "console=ttyS0 earlyprintk=serial ignore_loglevel"
```

- `mypcb.h` 定义进程控制块（PCB），每个任务各有一份栈，PCB 记录恢复时用到的指令指针和栈指针。
- `mymain.c` 将 0、1、2、3 号任务连成环，先进入任务 0。任务循环定期检查调度标志，再调用 `my_schedule()` 让出 CPU。
- `myinterrupt.c` 的时钟处理函数每到第 100 个节拍的倍数检查并设置调度标志。执行切换时，`my_schedule()` 保存上一任务的栈指针和恢复位置，装入下一任务的栈，再用 `ret` 跳到它的入口或恢复位置。

### 运行观察

QEMU 的归档截图显示了 `1 → 2 → 3 → 0 → 1` 的完整轮转。任务 1 在 `loop 1250000000` 让出 CPU，轮到它时打印的 `resume` 仍是这个计数。这与代码中调用 `my_schedule()` 后接着执行的路径一致。截图内的调度请求从 9700 到 10300，每次增加 100 个节拍。节拍是发出请求的时间，实际切换发生在任务循环读到标志之后。

![历史 QEMU 日志中的任务轮转和恢复计数](../../inputs/week03/images/qemu-scheduling.png)

## 编译问题与结论

第一次构建在 `arch/x86/entry/thunk_64.o` 报 `objtool: missing symbol table`，终端显示 `MAKE1-EXIT=2`，没有得到启动镜像。归档中的 `thunkpatch.patch` 让该版本的 objtool 接受这个空目标文件缺少符号表的情况。应用补丁后重新执行构建，日志显示 `Kernel: arch/x86/boot/bzImage is ready (#1)`，随后才进入 QEMU 验证调度。 [mykernel 兼容问题记录](https://github.com/mengning/mykernel/issues/22)

![历史终端记录中的 objtool 报错](../../inputs/week03/images/build-error.png)

![应用兼容补丁后生成 bzImage 的历史终端记录](../../inputs/week03/images/build-fixed.png)

这个实验的关键是让任务回来接着执行。时钟中断发出调度请求，任务在检查点交出 CPU。切换代码借助各自的栈和保存的恢复地址，让同一段任务代码在不同的上下文中轮流运行。

## 资料来源

- [第三周作业题目、原实验源码和截图来源](../../inputs/week03/source-notes.md)
- [mykernel 2.0 项目说明](https://github.com/mengning/mykernel)
