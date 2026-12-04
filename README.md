# Project Skills · 项目工程技能集

[![Validate collection](https://github.com/yxl2701/project-skills/actions/workflows/validate.yml/badge.svg)](https://github.com/yxl2701/project-skills/actions/workflows/validate.yml)

Agent-facing workflows for building, verifying and delivering software projects.

本仓库的读者是执行项目任务的 Agent。先读取 [AGENTS.md](AGENTS.md)，再通过 [catalog.json](catalog.json) 选择任务匹配的入口。集合包含 1 个总工作流、5 个阶段工作流、10 个专项能力和 1 个选配上游原版。各 `SKILL.md` 包含执行前输入、执行步骤、完成条件、失败处理和返回产物。

## 调用顺序

1. 匹配任务。纯界面风格使用 `project-ui-style`，组件交互使用 `project-frontend`，代码评审、性能优化、精简和边界排查使用 `project-code-quality`，文档产出使用 `project-docs`。涉及多个层的实现从 `project-delivery` 进入。
2. 读取所选 Skill 正文，按需加载其引用。输入从目标项目读取，输出写入本次任务指定的项目文件或用户要求的回复格式。
3. 执行步骤并验证对应完成条件。规划、评审、实现三种工作模式按本次请求选择。实现任务以落地的代码和运行结果交付。
4. 涉及另一层时传递产物和约束，再调用对应专项。将已验证、未验证与阻塞状态落实到具体结果。

## 完整工程工作流

完整项目从 `project-delivery` 进入，按现状决定起点。已有且有效的成果可复用，短任务可压缩阶段。普通阶段切换直接推进，直至本次目标完成或确有阻塞。

| 阶段 | 执行入口 | 交给下一阶段的产物 |
| --- | --- | --- |
| 理解与调研 | [workflow-discovery](skills/workflow-discovery/SKILL.md) | 目标、现状、验收与关键约束 |
| 设计与拆解 | [workflow-design](skills/workflow-design/SKILL.md) | 协调后的方案、契约与有序任务 |
| 实现与自测 | [workflow-build](skills/workflow-build/SKILL.md) | 实际实现、自测证据和验收入口 |
| 验收与修正 | [workflow-verify](skills/workflow-verify/SKILL.md) | 需求覆盖证据和缺陷关闭结果 |
| 交付与维护 | [workflow-deliver](skills/workflow-deliver/SKILL.md) | 可用产物、文档、发布状态与维护入口 |

实现问题回到实现，契约问题回到设计，规则不清回到调研。修正后重新验收受影响范围。仅规划时在方案交付后结束，仅评审时交付发现与证据。接手或中断恢复遵循[续接规则](skills/project-delivery/references/continuity.md)，阶段关系另有[机器可读定义](skills/project-delivery/references/workflow.json)。这些是 Agent 执行指令，流程由宿主 Agent 推进。

专项覆盖需求架构、UI 风格、前端、接口、后端、数据、代码质量、联调、文档与发布。风格只设方向性默认值，具体技术栈和视觉方案依据目标项目。开源内容的使用方式与来源见 [SOURCES.md](SOURCES.md)。

## 文件职责

| 路径 | Agent 用途 |
| --- | --- |
| [catalog.json](catalog.json) | 检索触发条件、入口路径、相关专项和依赖 |
| `skills/<id>/SKILL.md` | 执行当前专项 |
| `skills/<id>/references/` | 按正文指引读取样例或进一步决策依据 |
| `upstream/` | 在满足依赖时调用选配上游原版 |
| [SOURCES.md](SOURCES.md) | 核对上游来源、收录方式和维护边界 |
| [examples/claim-ticket/README.md](examples/claim-ticket/README.md) | 检查跨专项的产物如何对齐同一业务规则 |

## 安装到本机 Agent

仅在用户要求将集合安装到目标工具时执行。先读取目标目录状态，在集合根目录运行。Python 3.8+。参数 `--project` 后填写已经存在的项目目录；`--user` 则表示在本机该工具的用户级目录使用。选择其一。将示例路径替换为已确认的目标项目路径。

```bash
git clone https://github.com/yxl2701/project-skills.git
cd project-skills
python3 tools/install.py codex --project ~/Projects/your-app --dry-run
python3 tools/install.py codex --project ~/Projects/your-app
python3 tools/install.py claude --project ~/Projects/your-app --only project-ui-style project-frontend
python3 tools/install.py opencode --user --only project-code-quality project-docs
```

| 工具 | 项目级发现目录 | 用户级发现目录（Linux） |
| --- | --- | --- |
| Codex | `.agents/skills/` | `~/.agents/skills/` |
| Claude Code | `.claude/skills/` | `~/.claude/skills/` |
| OpenCode | `.opencode/skills/` | `$XDG_CONFIG_HOME/opencode/skills/`，默认 `~/.config/opencode/skills/` |

默认复制总工作流、5 个阶段工作流、10 个专项能力及其参考文件。指定 `--only openspec-apply-change` 可单独复制选配原版。相同副本会跳过，遇到内容不同的同名目录会在写入前列出冲突。副本后续独立于此源目录，升级时先比较已有改动。OpenCode 也能发现兼容的 `.agents/skills` 和 `.claude/skills` 目录。通常同一个项目安装一次即可。

## 看一个贯穿案例

[两人同时认领一张工单](examples/claim-ticket/README.md)把真实约束贯穿到设计规范、前端状态、接口契约、后端事务、测试及文档。它包括可直接运行的数据库演练，并标明哪部分要等接入真实应用后再验收。

```bash
python3 tools/check_suite.py
python3 examples/claim-ticket/check.py
```

已安装 OpenSpec 时，在 `examples/claim-ticket` 目录运行 `openspec validate claim-ticket --strict`，可单独检查示例的规格结构。

## 调用示例

安装后，让宿主通过 Skill 标识加载正文。以下以 Codex 的调用形式为例；其他工具可按名称查找。

```text
使用 $project-delivery 接手当前项目，核对已有进度，完成本次功能并验证。
使用 $project-delivery 只做规划，产出可实施的任务和验收条件。
使用 $project-code-quality 仅评审当前改动，给出问题、证据和修正建议。
使用 $project-code-quality 优化当前模块，先测量瓶颈，再实施并回归，报告实际收益与代价。
```

对“大幅提速、减少代码、全面排查、重新打磨”等请求，`project-code-quality` 会建立基线、保护约定行为、按影响推进并验证实际收益。深入方法见[优化与审查方法](skills/project-code-quality/references/optimization-review.md)。数值目标需实测，审查需说明覆盖范围，达到约定验收后停止。

无需将所有技能全文放入项目指令。主工作流按需加载当前阶段，再加载所需专项。技能描述执行方法，不绑定特定模型、Web 框架或多 Agent 架构。

## 验证与维护

GitHub Actions 配置运行集合校验、安装回归和业务演练。本地也可按 [CONTRIBUTING.md](CONTRIBUTING.md) 运行相同检查。安装检查覆盖三个工具的文件布局、完整资源、重复安装和冲突保护；它不等同于在三个宿主中实际运行模型。工单示例是数据库与契约演练，真实 HTTP 和浏览器链路需在目标项目验收。

## 许可证与来源

原创流程、工具和示例采用 [MIT License](LICENSE)。选配的 OpenSpec 原版保留其 [MIT 许可证与署名](upstream/openspec-apply-change/LICENSE)。其他参考的使用方式见 [SOURCES.md](SOURCES.md)。本集合独立维护。
