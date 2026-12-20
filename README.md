# 《Linux 内核原理与分析》预习作业 Skill 迭代

[九页报告 PDF](output/pdf/AI-Skill-迭代开发总结报告.pdf) · [按七项要求查证据](report/review.md) · [初始作业](handmade/homework1.md) · [v7 终版](skill/v7/skill.md) · [报告源稿](report/final-analysis.md)

第一周未上课，第二周的《实验一》作为第一次预习。本项目从当时的函数调用实验提炼写法，用第三至第九周的归档材料试写七次，再把七版 Skill 分别用于第十周的同一道题。每个版本均为 Markdown 指令，保留首次输出和改动说明。

**阅读顺序**　报告第 2 页介绍《实验一》与 v1。第 3 页的周次、反馈及提交号可以直接点击。第 4 至 6 页展示实验记录，第 7 页给出同题比较，第 8 页说明检查方法，第 9 页列出学习记录和未完成事项。

## 课程要求与材料位置

| 阶段 | 核对入口 | 当前记录 |
| --- | --- | --- |
| Phase 0 环境 | [运行方式](#运行方式) · [Git 提交](https://github.com/zjf134/linux-prework-skill-iteration/commits/main/) | 作业仓库公开，原学习仓库保持私有。 |
| Phase 1 首次预习 | [原稿与来源](handmade/README.md) | `phase1-baseline` 对应原文件。独立手写情况待本人确认，反思与 `phase1-handmade` 尚缺。 |
| Phase 2 初始 Skill | [指令](skill/v1/skill.md) · [设计](skill/v1/changelog.md) | 从参数、寄存器和退出码的对应关系提炼验证步骤。 |
| Phase 3 至 9 迭代 | [逐版审阅](report/review.md) · [六次反馈](#七版原稿) · [终版复核](feedback/v7-final.md) | 七版原稿可查，现有反馈来自技术复核。七份有原因批注的人工修改稿待本人完成。 |
| Phase 10 总结 | [曲线](report/figures/curve.png) · [同题结果](evaluation/results.md) · [历史学习记录](report/learning-records.md) | 记录了变化与局限。个人迭代体会待补。 |

## 七版原稿

| 版本 | 预习主题 | 依据与设计 | 记录 |
| --- | --- | --- | --- |
| [v1](skill/v1/skill.md) | [第三周 · 时间片轮转](output/v1/generated.md) | [证据](inputs/week03/source-notes.md) · [设计](skill/v1/changelog.md) | [v1 到 v2](feedback/v1-to-v2.md) |
| [v2](skill/v2/skill.md) | [第四周 · 内核启动](output/v2/generated.md) | [证据](inputs/week04/source-notes.md) · [设计](skill/v2/changelog.md) | [v2 到 v3](feedback/v2-to-v3.md) |
| [v3](skill/v3/skill.md) | [第五周 · getpid 与 fork](output/v3/generated.md) | [证据](inputs/week05/source-notes.md) · [设计](skill/v3/changelog.md) | [v3 到 v4](feedback/v3-to-v4.md) |
| [v4](skill/v4/skill.md) | [第六周 · 内核返回路径](output/v4/generated.md) | [证据](inputs/week06/source-notes.md) · [设计](skill/v4/changelog.md) | [v4 到 v5](feedback/v4-to-v5.md) |
| [v5](skill/v5/skill.md) | [第七周 · 执行与换栈](output/v5/generated.md) | [证据](inputs/week07/source-notes.md) · [设计](skill/v5/changelog.md) | [v5 到 v6](feedback/v5-to-v6.md) |
| [v6](skill/v6/skill.md) | [第八周 · ELF 解释器](output/v6/generated.md) | [证据](inputs/week08/source-notes.md) · [设计](skill/v6/changelog.md) | [v6 到 v7](feedback/v6-to-v7.md) |
| [v7](skill/v7/skill.md) | [第九周 · 双架构调度](output/v7/generated.md) | [证据](inputs/week09/source-notes.md) · [设计](skill/v7/changelog.md) | [v7 终版复核](feedback/v7-final.md) |

## 运行方式

将项目根目录交给支持文件读取的 AI，指定一个版本和材料目录。下面的试用会把新文件存到临时目录，保留首次归档的输出。

> 按照 skill/v7/skill.md 工作，阅读 inputs/week09/source-notes.md 和对应实验记录。解释父进程等待谁、CPU 实际切向谁，以及两种架构如何核对新栈。用中文生成 tmp/replay/generated.md，引用图片时用相对路径。保留待补项，交给我审阅。

如需按已安装的 Codex Skill 调用，将所选的 `skill.md` 复制为 `linux-kernel-prework/SKILL.md` 后再安装。按需从[历史作业索引](inputs/history/coursework.md)和[样例使用方法](inputs/history/skill-guidance.md)挑选写法。独立使用时可只提供当周题面及记录。

## 怎样检查结果

完整克隆本仓库，保留标签和提交记录。在根目录使用 Git 和 Python 3.9 以上版本。下列检查只读取归档文件，不会重启虚拟机。

```bash
python -X utf8 checks/verify_draft.py
python -X utf8 checks/test_iteration.py
python -X utf8 checks/check_submission.py
git diff skill-v1:skill/v1/skill.md skill-v7:skill/v7/skill.md
```

`check_submission.py` 汇总当前 Git 记录、标签、反思和批注文件。它只检查文件和可辨认的格式，不能判断作者身份。颜色批注、具体修改理由和个人体会需人工核实。已复核 89 份归档材料和七份原稿的 43 处本地引用。

[同题判据](evaluation/criteria.md)在复测前提交。各版各生成一次，八项语义判据的[覆盖数](evaluation/results.md)为 5、5、7、7、7、7、8。语义由 AI 核对，脚本验证表中计算、原稿、输入、标签、链接与已登记实验关系。19 个正文错例与 8 个引用错例只在内存副本中测试。新题采用其他表达形式时，数值规则需要按实际材料另行登记。

[实验分支的对照](evaluation/elf-experiment.md)保留了两个入口判据及一个错误基址的计算。[Git 差异](report/git-evolution.md)给出相邻版本的增删行数和首尾全文差异。行数只描述文本改动。

## 导出报告

实验报告版采用 Letter 纸张、宋体正文、黑体标题和居中页码。四张图表和三张既有实验截图均附图号与说明。PDF 与 Markdown 使用相同的归档材料。核对本次发布用 Python 3.10 或以上版本及 PyMuPDF，直接在完整克隆中运行以下命令。`--release` 会把 PDF 和 `final-report-r4` 标签里的文件逐字节比较，并核实报告中每个文件和提交链接的目标。

```bash
python -m pip install pymupdf
python -X utf8 checks/check_report.py --release
```

重新导出时另需 ReportLab 和宋体、黑体、Times New Roman 和 Consolas 字体。默认读取 Windows 字体目录，可用 `PREWORK_FONTS` 指定字体目录。脚本读取源稿、同题结果、版本标签及 Git 差异，同时刷新四张图表，三张原始截图直接取自对应周次的输入目录。本次使用 ReportLab 5.0.1 和 PyMuPDF 1.28.2。新导出的 PDF 含本次生成时间，内容复查时省略 `--release`。

```bash
python -m pip install reportlab
python -X utf8 report/build_report.py
python -X utf8 checks/check_report.py
```

## 报告版本和访问范围

[按课程要求整理版](https://github.com/zjf134/linux-prework-skill-iteration/tree/final-report-r4/output/pdf) · [实验报告版式](https://github.com/zjf134/linux-prework-skill-iteration/tree/final-report-r3/output/pdf) · [第二次技术复核](https://github.com/zjf134/linux-prework-skill-iteration/tree/final-report-r2/output/pdf) · [首次导出](https://github.com/zjf134/linux-prework-skill-iteration/tree/final-report/output/pdf)

`skill-v1` 至 `skill-v7` 对应各版原稿。`final-report` 保留首次报告节点，当前 PDF 使用 `final-report-r4`。新报告中的直接链接均指向本公开仓库。历史输入中有些来源指向原学习仓库或云班课，需要原有权限。复查本文所用记录可直接读各周已归档的材料。

人工审阅时应保留 `generated.md`，把实际修改写入对应目录的 `human-edited.md`，在修改处说明原因。按实际时间记录补审，原有技术反馈和历史作业分开保留。
