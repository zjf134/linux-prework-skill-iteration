# 第四周预习输入

## 已核实的范围

[云班课第四周预习作业](https://www.mosoteach.cn/web/cc-detail/4A024A48-AF02-11F1-BAE9-A088C2A30E68/act/hw-result-list/FBF6592B-0F2B-4477-BFA9-6DB8BF67C9B8) 的本人回执记录了提交的 Markdown 和 PDF。归档报告的实验题目是《跟踪分析 Linux 内核的启动过程》。老师的课程说明正文、教材具体段落和视频内容待核实。

## 环境和可复现条件

归档环境为 Ubuntu 22.04 虚拟机、Linux 5.4.34 x86-64、QEMU 和 GDB。下面的操作以已构建的 `bzImage`、同一次构建产出的带符号 `vmlinux` 和包含 `/init` 的 `rootfs.img` 为前提。

在原实验目录运行下列命令，可以重现截图中的 GDB 会话设置。配置为单 CPU，串口输出写入日志。端口是该截图场次用的 12359。

```bash
qemu-system-x86_64 -accel tcg -cpu core2duo \
  -icount shift=3,align=off,sleep=off -m 256M -smp 1 \
  -kernel linux-5.4.34/arch/x86/boot/bzImage -initrd rootfs.img \
  -append 'console=ttyS0 rdinit=/init nokaslr noapic panic=0' \
  -display none -monitor none -serial file:qemu-debug.log \
  -gdb tcp:127.0.0.1:12359 -S -no-reboot
```

另开终端用 `gdb linux-5.4.34/vmlinux` 加载符号并连接该端口。归档采集依次用了 `tbreak start_kernel`、`tbreak rest_init`、`tbreak kernel_init` 和 `tbreak run_init_process`，并通过 `bt 4` 和 `print init_filename` 记录结果。

| 归档材料 | 支持的现象 |
| --- | --- |
| [本次调试的前两个断点](images/lab3-02-gdb-start.png) | 命中 `start_kernel` 和 `rest_init`。后者的回溯中出现 `arch_call_rest_init`、`start_kernel`。 |
| [本次调试的后两个断点](images/lab3-03-gdb-init.png) | `kernel_init` 的回溯有 `ret_from_fork`。在 `run_init_process` 处打印 `init_filename` 显示 `"/init"`。 |
| [旧 vmlinux 的调试信息](images/lab3-04-symbols.png) | GDB 报 `No debugging symbols found`，用 `info line start_kernel` 查询不到行号。当前构建的截图则带有 `init/main.c` 的源码行。 |
| 独立的正常启动记录 | 在同一归档环境的另一场次中，MenuOS 的 `version` 返回 `5.4.34`，`pid` 返回 `1`。原启动截图含学号，此处摘录两个技术观察。 |
| 早期启动故障记录 | 曾在进入 `/init` 前出现 `IO-APIC + timer doesn't work!`。原报告记录在该 QEMU 配置中加入 `noapic` 后启动成功。 |

前三张图来自原项目的 Ubuntu xterm 归档，文件字节通过采集清单的 SHA-256 校验。独立启动记录与 GDB 截图来自不同场次。实验限定在原来的来宾与启动参数；这次 Skill 试用读取归档材料。
