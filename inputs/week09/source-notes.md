# 第九周输入 · 从 Shell 到双架构调度

[云班课参与记录](https://www.mosoteach.cn/web/cc-detail/4A024A48-AF02-11F1-BAE9-A088C2A30E68/act/hw-answer/494CBB87-263E-45B2-AD5A-D6F1E45AEE23) 表明当时已参与。范围来自当周本地报告、[实验 890](https://www.lanqiao.cn/courses/195/learning/?id=890&compatibility=false) 的原引用和实验说明。第 9 章《Linux 系统的软件结构》与执行过程相关视频围绕 Shell、系统调用和任务切换展开。没有以参与状态代替教师题面全文或成绩。

| 场次 | 图片和终端记录 | 观察重点 |
| --- | --- | --- |
| L | [图 1](images/01-ls-flow.png) · [原文](logs/01-ls-flow.txt) | Ubuntu 侧 Shell 执行 ls、等待、再次检查子进程。 |
| X1 | [图 2](images/02-x86-schedule.png) · [原文](logs/02-x86-schedule.txt) | x86-64 来宾第一次观察 do_wait 到 schedule，由 1 切向 16。 |
| X2 | [图 3](images/03-x86-stack.png) · [原文](logs/03-x86-stack.txt) · [完整 GDB](logs/x86_64-gdb.txt) | 另一次 next 为 15，父进程等的子进程仍是 16。 |
| A0 | [图 4](images/04-arm64-platform.png) · [原文](logs/04-arm64-platform.txt) | AArch64 ELF、完整 ARM64 来宾、getpid 和回收。 |
| A1 | [图 5](images/05-arm64-schedule.png) · [原文](logs/05-arm64-schedule.txt) | ARM64 等待路径、同名任务、不同 PID。 |
| A2 | [图 6](images/06-arm64-stack.png) · [原文](logs/06-arm64-stack.txt) · [完整 GDB](logs/arm64-gdb.txt) | cpu_switch_to 保存 SP，执行 mov sp, x9 后载入目标值。 |

上述六组分开引用，即使若干 PID 或地址相同也不拼接场次。图和 GDB 文件取自 Ubuntu 项目当周归档，六份编号终端文本取自该实验的采集目录并逐图对照。仅整理换行和行末空白。归档环境为 Ubuntu 22.04、QEMU 单 vCPU、x86-64 Linux 5.4.34 和 ARM64 Linux 5.4.34-arm64-lab。后者使用 virt、cortex-a57 和 gdb-multiarch。原实验为两种架构分别编译相同的 init、probe，保留匹配的 vmlinux、镜像与独立 initramfs。

历史命令的工作目录是原实验 lab，环境变量指向各自构建树。未在本次复核期间重跑内核。

```bash
bash build.sh x86_64
bash build.sh arm64
python3 run_lab.py x86_64 gdb --kernel-dir "$X86_KERNEL" --view schedule
python3 run_lab.py x86_64 gdb --kernel-dir "$X86_KERNEL" --view switch
python3 run_lab.py arm64 gdb --kernel-dir "$ARM_KERNEL" --view schedule
python3 run_lab.py arm64 gdb --kernel-dir "$ARM_KERNEL" --view switch
```
