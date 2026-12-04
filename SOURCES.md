# 开源来源与收录边界

这套集合包含 1 个总工作流、5 个阶段工作流、10 个专项能力，并随包附带 1 个上游原版 Skill。工作流的阶段推进和恢复规则由本集合编写。下面四项用于不同环节。前两列说明如何使用，最后一列区分本地原创与原版副本。

| 上游 | 在集合中的用途 | 收录形式 |
| --- | --- | --- |
| [Matt Pocock / skills](https://github.com/mattpocock/skills) | `project-code-quality` 把“测试公开行为”与“分别审查需求和工程标准”写成工单并发回归案例 | 原创中文流程和示例。上游方法入口为 [tdd](https://github.com/mattpocock/skills/tree/main/skills/engineering/tdd) 和[仓库中的代码评审条目](https://github.com/mattpocock/skills#readme) |
| [UI UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | `project-ui-style` 可调用已安装的本地检索脚本，筛选合适的风格、可用性与布局建议 | 包内提供调用方法、取舍规则与离线替代路径。检索程序与数据集由上游安装提供 |
| [VoltAgent / awesome-design-md](https://github.com/VoltAgent/awesome-design-md) | 把公开样本的排版、层级和色彩观察转化为本项目 `DESIGN.md` | 本地的设计规范是原创示例。参考集合与品牌素材可从上游索引查看 |
| [Fission-AI / OpenSpec](https://github.com/Fission-AI/OpenSpec) | `project-spec` 使用变更规格，选配 `openspec-apply-change` 执行已有变更 | 原版实施 Skill 由官方 CLI **2.2.0** 的 core profile、project scope、Claude 工具模板生成，逐字节复制；目录内附[原许可证](upstream/openspec-apply-change/LICENSE) |

OpenSpec 原版入口的 SHA-256 存于 [catalog.json](catalog.json)。本地可用 `openspec --version` 检查工具版本；升级原版时应重新生成、核对许可证与哈希。其余条目只介绍方法、链接及本项目独立编写的材料。团队已有上游工具时可直接配合本集合，无需同时加载同名副本。

各入口采用 [Agent Skills 标准格式](https://agentskills.io/specification)。工具发现目录见 [Codex](https://developers.openai.com/codex/skills/)、[Claude Code](https://code.claude.com/docs/en/skills) 和 [OpenCode](https://opencode.ai/docs/skills/)。
