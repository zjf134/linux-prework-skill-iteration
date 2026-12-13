# 七轮原稿审阅

每行打开对应原稿、输入与设计说明。以下是便于核对的问题，均由技术自查提出。未替本人选择要改的地方。审阅时指出要改的段落、希望改成什么和原因即可。

| 版本 | 原稿与证据 | 值得核对的地方 |
| --- | --- | --- |
| [v1](../skill/v1/skill.md) | [第三周](../output/v1/generated.md) · [输入](../inputs/week03/source-notes.md) | 教材和视频的说法是否有学习笔记支持？调度请求与实际换栈是否讲清？ |
| [v2](../skill/v2/skill.md) | [第四周](../output/v2/generated.md) · [输入](../inputs/week04/source-notes.md) | 怎样交代调试镜像和独立启动两场记录？ |
| [v3](../skill/v3/skill.md) | [第五周](../output/v3/generated.md) · [输入](../inputs/week05/source-notes.md) | 哪个调用约定最需要解释？ARM64 部分还缺哪种验证？ |
| [v4](../skill/v4/skill.md) | [第六周](../output/v4/generated.md) · [输入](../inputs/week06/source-notes.md) | 哪些步骤最能说明系统调用怎样返回？哪部分可以进一步精简？ |
| [v5](../skill/v5/skill.md) | [第七周](../output/v5/generated.md) · [输入](../inputs/week07/source-notes.md) | 对 PID 和换栈的解释是否符合自己当时的理解？ |
| [v6](../skill/v6/skill.md) | [第八周](../output/v6/generated.md) · [输入](../inputs/week08/source-notes.md) | 如何解释文件存在仍然失败？哪些检查应在来宾中另做？ |
| [v7](../skill/v7/skill.md) | [第九周](../output/v7/generated.md) · [输入](../inputs/week09/source-notes.md) | 从等待对象到实际下一任务的推理是否充分？对照 v1 哪个改动最有用？ |

## 真实记录的归档方式

- 首次生成稿保留在各版本的 generated.md 中。由本人实际审阅后，把修订内容写入同目录 human-edited.md，改动处跟随方括号批注说明原因。若为事后补审，按实际时间记录，历史技术反馈与补审反馈分别归档。
- 第二周的独立完成情况和反思只能据实记录。个人写作经过、具体疑问、当时希望获得的帮助与后续设计之间的联系由本人书写。若原稿曾用 AI 辅助，不能把它改标成纯手工作业。
- [总结报告](final-analysis.md) 的最后一节引用已有的课程回顾。对这次 Skill 开发的个人体会待本人补充。
