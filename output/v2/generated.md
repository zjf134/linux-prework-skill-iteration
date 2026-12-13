# 《Linux内核原理与分析》第四周预习作业

## 内核怎样启动第一个用户态程序

第四周的归档实验用 GDB 跟踪 Linux 启动。我想回答的是，内核在哪里准备执行 `/init`，以及怎样在运行结果中确认 MenuOS 已经进入用户态。以下分析依据当时的实验记录和终端截图。

实验使用 VirtualBox 中的 Ubuntu 22.04、Linux 5.4.34 x86-64、QEMU 和 GDB。复现前需要准备 `bzImage`、同一次构建生成的带调试信息的 `vmlinux`，以及包含 `/init` 的 `rootfs.img`。QEMU 加载启动镜像，GDB 从 `vmlinux` 读取符号。启动时使用 `-S` 暂停来宾，并通过 `-gdb tcp:127.0.0.1:12359` 等待调试连接。 [启动参数与归档证据](../../inputs/week04/source-notes.md)

## 跟踪内核到 `/init`

在另一终端运行 `gdb linux-5.4.34/vmlinux`，连接 QEMU。下列断点按归档会话的顺序设置。每次停住后查看调用栈。

```gdb
target remote 127.0.0.1:12359
tbreak start_kernel
continue
bt 4
tbreak rest_init
continue
bt 4
tbreak kernel_init
continue
bt 4
tbreak run_init_process
continue
print init_filename
bt 4
detach
```

- 先停在 `start_kernel`，然后命中 `rest_init`。`rest_init` 的回溯包含 `arch_call_rest_init` 和 `start_kernel`，能把两个断点连到同一条启动路径。
- `kernel_init` 的回溯出现 `ret_from_fork`。结合启动流程可以看出，在 `rest_init` 创建任务之后，`kernel_init` 开始在新任务里运行。
- 到 `run_init_process` 时，`init_filename` 为 `"/init"`。这次断点记录了内核准备尝试执行的路径 `/init`。

![GDB 命中 start_kernel 和 rest_init，回溯可见 arch_call_rest_init](../../inputs/week04/images/lab3-02-gdb-start.png)

![GDB 在 run_init_process 处显示 init_filename 为 /init](../../inputs/week04/images/lab3-03-gdb-init.png)

在独立的一次启动记录中，MenuOS 中的 `version` 显示 `5.4.34`，`pid` 显示 `1`。菜单命令能执行，说明这次来宾已经运行用户态程序。GDB 记录回答了内核准备执行哪个程序，菜单记录回答了程序是否实际运行。 [两次运行的记录](../../inputs/week04/source-notes.md)

## 定位 GDB 找不到源码行的原因

GDB 加载旧版 `vmlinux` 时提示 `No debugging symbols found`。执行 `info line start_kernel` 后，显示 `No line number information available`。归档中匹配当前 `bzImage` 的 `vmlinux` 能显示 `init/main.c` 源码行，并命中预期的断点。遇到同类情况，可以先检查符号文件有没有调试信息，再核对它和启动镜像是否来自同一次构建。

![旧 vmlinux 缺少调试信息，无法显示 start_kernel 的源码行](../../inputs/week04/images/lab3-04-symbols.png)

## 作业范围

已核对云班课第四周活动与本人提交记录，实验范围采用归档中的《跟踪分析 Linux 内核的启动过程》。老师作业说明正文、教材对应段落和视频内容待核实。 [第四周云班课回执](https://www.mosoteach.cn/web/cc-detail/4A024A48-AF02-11F1-BAE9-A088C2A30E68/act/hw-result-list/FBF6592B-0F2B-4477-BFA9-6DB8BF67C9B8)
