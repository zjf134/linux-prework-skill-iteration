# 第八周输入 · ELF 装载与一般执行过程

[云班课参与记录](https://www.mosoteach.cn/web/cc-detail/4A024A48-AF02-11F1-BAE9-A088C2A30E68/act/hw-answer/9B54A5DA-D940-4B5F-866D-5BBCB442D51A)及 Ubuntu 当周题目提到教材第 8 章、视频《Linux 内核的实质和 Linux 系统的一般执行过程》和[实验 845](https://www.lanqiao.cn/courses/195/learning/?id=845&compatibility=false)。历史题目强调实操、问题、解决办法和匿名截图。采用本地 Ubuntu 22.04、x86-64 QEMU 单 vCPU 来宾、Linux 6.8.0-138-generic、MenuOS 的归档结果。

| 场次 | 文件 | 可见内容 |
| --- | --- | --- |
| 构建 | [图 1](images/01-elf-build.png) | 预处理、汇编、目标文件与两个入口。 |
| 库加载 | [图 2](images/02-linking.png) | DT_NEEDED、RUNPATH、dlopen 与加载器输出。 |
| 菜单与宿主复查 | [图 3](images/03-menuos-exec.png) | 来宾分别执行成功和失败，宿主另用 test、readelf 和 strace 检查同一构建样本的缺失解释器。 |
| 调试 | [图 4](images/04-gdb-entry.png)和 [GDB 原文](logs/gdb-transcript.txt) | 静态、动态两个 pt_regs。图末尾还有相应场次的串口辅助向量和解释器入口，原始 GDB 文本没有辅助向量。 |
| 事件 | [图 5](images/05-sched-switch.png) | 依事件时间辨别 fork、切换、exec 与退出。 |

旧项目的 `build.sh` 给失败样本指定 `/missing/ld-linux.so.2`，文件系统只打包正常解释器。`run_qemu.py` 在调试场次读同一轮串口的 AT_ENTRY 和 AT_BASE，再用 readelf 取出解释器入口核对。图像按原字节复制，日志仅规范换行与行尾空白。以下三行从图 4 末尾转录，供复算。归档中图 3 的地址不能代入该公式。

```text
static:  RIP=0x401620 = AT_ENTRY, AT_BASE=0
dynamic: RIP=0x7658e819b290 = AT_BASE 0x7658e817b000 + ld.so entry 0x20290
         main program AT_ENTRY=0x4010d0
```
