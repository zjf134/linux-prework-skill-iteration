# 第三周预习输入

## 题目和已有作业

- [云班课第三周预习作业](https://www.mosoteach.cn/web/cc-detail/4A024A48-AF02-11F1-BAE9-A088C2A30E68/act/hw-result-list/3B6B315B-0BA6-4B54-B6ED-1084D7E83E0D) 指向 [老师的周作业说明](https://blog.csdn.net/rocflytosky/article/details/120480895)。本轮核对到了活动原名和课程说明链接，周作业说明正文的 Web 提取未成功。
- 原项目 [第三周预习报告](https://github.com/zjf134/linux-study-workspace/blob/10c938e27908082a3090098c5f2e9763dc132832/shared/lab2/output/%E5%AD%A6%E5%8F%B7%E3%80%8ALinux%E5%86%85%E6%A0%B8%E5%8E%9F%E7%90%86%E4%B8%8E%E5%88%86%E6%9E%90%E3%80%8B%E7%AC%AC%E4%B8%89%E5%91%A8%E4%BD%9C%E4%B8%9A.md) 记录了教材第 3 章、对应周视频和蓝桥云课实验二，主题是 Linux 内核源码与调试环境以及简单的时间片轮转内核。
- 云班课本人历史记录显示 2026-10-11 20:55 提交 Markdown、PDF 和博客链接，老师评分 9/10。本轮输出用于检验 Skill v1。

## 实验材料

实验记录使用 VirtualBox 中的 Ubuntu 22.04.3，采用 Linux 5.4.34 x86-64、mykernel 2.0 和 QEMU。 [mykernel 2.0 项目说明](https://github.com/mengning/mykernel)记录了版本、构建方式以及时钟中断与普通代码的运行环境。 [蓝桥云课实验二](https://www.lanqiao.cn/courses/195/learning/?id=659) 是历史报告引用的实验入口。

[历史源码与补丁目录](https://github.com/zjf134/linux-study-workspace/tree/10c938e27908082a3090098c5f2e9763dc132832/shared/lab2/output/attachments) 中的材料：

- `mypcb.h` 设置 4 个任务，各有内核栈、保存的指令指针以及保存的栈指针。由 `next` 连接。
- `mymain.c` 初始化环形链表和任务 0。任务循环每隔固定循环次数检查调度标志，等待再次运行后从 `my_schedule()` 调用处返回并打印 `resume`。
- `myinterrupt.c` 用 100 个时钟节拍作为设置调度标志的周期，已有请求时不会重复置位。实际换栈在任务循环调用的 `my_schedule()` 中进行。
- `error-objtool-excerpt.txt` 记录 `thunk_64.o` 的 `objtool: missing symbol table` 和构建失败。`thunkpatch.patch` 调整该旧版本在 ELF 缺少符号表时的行为。 [上游同类兼容问题及修复说明](https://github.com/mengning/mykernel/issues/22)

## 历史截图

以下 PNG 来自原仓库提交 `10c938e` 下的 `shared/lab2/output/images/`，以 Git blob 校验原图字节。构建截图中包含当时终端里已有的说明文字。

| 本项目所用文件 | 原文件 | 可观察到的事实 |
| --- | --- | --- |
| [build-error.png](images/build-error.png) | `exp2-1.png` | 目标文件报错，`MAKE1-EXIT=2`，预期的 `bzImage` 尚未生成。 |
| [build-fixed.png](images/build-fixed.png) | `exp2-2.png` | 应用兼容补丁后，日志显示 `Kernel: arch/x86/boot/bzImage is ready (#1)`。 |
| [qemu-scheduling.png](images/qemu-scheduling.png) | `exp2-4.png` | 日志显示 `1 → 2 → 3 → 0 → 1`，并有如 `pid 1: yield at loop 1250000000` 到同一任务恢复时的相同计数。可见的时间片请求节拍从 9700 至 10300，每次递增 100。 |
