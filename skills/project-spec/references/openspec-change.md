# 从一条业务规则写出 OpenSpec 变更

先检查 `openspec/config.yaml`、已有 `openspec/specs/` 与当前活动变更。不同项目使用的 schema 可不同。在项目根目录执行 `openspec list --json` 查看当前活动变更，针对某一项用 `openspec status --change <变更名> --json`。CLI 缺失时仍可读写项目现有 Markdown，用下方形状讨论行为。

假设产品已决定：同一工作区里，第一位认领者保有工单。自己重复操作返回当前结果。其他人同时认领时应看见冲突。

| 默认 spec-driven 文件 | 这个例子写什么 |
| --- | --- |
| `openspec/changes/claim-ticket/proposal.md` | 谁需要认领、成功带来什么、影响哪些现有入口 |
| `specs/ticket-claim/spec.md`（在该变更下） | 所有者的行为规则，自己重试、另一人竞争两种场景 |
| `design.md` | 服务端条件写入，冲突后重新取数，现有客户端的兼容方式 |
| `tasks.md` | 从一个可复验的认领操作开始，再补并发、失败反馈和回归 |

下面的 Markdown 片段使用默认 schema 的场景标题和规范关键字，可放入相应变更的规格文件。

```markdown
## ADDED Requirements

### Requirement: Exclusive ticket claim
The system SHALL allow only one owner per ticket within a workspace.

#### Scenario: Another operator claims an owned ticket
- **WHEN** a second operator claims a ticket already owned by the first
- **THEN** the operation reports a conflict and retains the first owner
```

在真实项目运行 `openspec validate claim-ticket --strict`。通过表示规格结构满足当前校验器；实际业务行为仍由实现与联调用例证明。切换到实施阶段时，已安装的 `openspec-apply-change` 可按现有 tasks 推进。
