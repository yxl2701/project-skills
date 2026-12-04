# 贯穿案例：两人同时认领一张工单

假设产品已确定“首位成功者成为所有者”。自己的重复操作成功，另一人竞争同一张单得到冲突。这个目录用同一条业务规则检验各专项的交接。SQLite 演练和 OpenSpec 规格可以独立运行。

| 专项 | 能拿来检查的产物 |
| --- | --- |
| 需求与架构 | [变更规格](openspec/changes/claim-ticket/specs/ticket-claim/spec.md)与[设计决定](openspec/changes/claim-ticket/design.md) |
| 视觉与前端 | [队列视觉规范](../../skills/project-ui-style/references/DESIGN-example.md)和[交互状态](../../skills/project-frontend/references/interaction.md) |
| 契约与后端 | [接口和错误样例](../../skills/project-api/references/claim-ticket.openapi.json)、[原子更新](../../skills/project-backend/references/claim.sql) |
| 数据和代码质量 | [旧数据迁移](../../skills/project-data/references/migration-rehearsal.md)、[并发回归评审](../../skills/project-code-quality/references/review-case.md) |
| 联调、文档与交付 | [用户验收记录](../../skills/project-integration/references/verification-record.md)、[按读者写说明](../../skills/project-docs/references/doc-patterns.md)、[待接入项](openspec/changes/claim-ticket/tasks.md) |

从集合根目录运行：

```bash
python3 examples/claim-ticket/check.py
```

演练使用标准库和临时 SQLite 文件，两条独立连接同时申领，检查胜者、失败返回和再读取的所有者。程序还校验示例返回码与错误码对应接口契约。身份通过测试对象注入，未启动 HTTP 服务或浏览器。迁移到自己的项目后，从真实入口额外验证 401、403、409 的显示、刷新后的状态和实际数据库的隔离级别。

本机已安装 OpenSpec 时可从本目录运行 `openspec validate claim-ticket --strict`。结构校验独立于可执行业务演练。

## 总工作流如何推进这个案例

以下是将案例接入真实项目的执行路线。此目录只包含规格与局部演练，真实页面、HTTP 服务和部署尚未实现；不能将路线表当作完成记录。

| 阶段 | Agent 的动作 | 通过条件与下一步 |
| --- | --- | --- |
| discovery | 核对首位成功者、本人重复、竞争冲突三条规则，确认目标项目现状 | 规则与验收可观察，进入 design |
| design | 对齐页面状态、契约、原子更新和历史记录；将接入任务放入已有 tasks | 前后端对同一输入约定一致，进入 build |
| build | 在目标项目实现服务端和调用方，运行局部演练并接通真实链路 | 实现任务完成且自测有证据，进入 verify |
| verify | 从真实入口以不同身份认领、冲突、重试、刷新读回，检查权限与旧行为 | 当前版本验收通过，进入 deliver |
| deliver | 更新运行说明，交付本地版本；仅在请求包含部署时推进发布 | 请求的交付形式可用，更新记录并结束 |

接手者先读 [tasks.md](openspec/changes/claim-ticket/tasks.md) 并核对代码。这个样例的局部演练通过时，真实接入仍待完成，应从 build 的接入任务继续，不能直接跳到“已部署”。

若验证发现两人都成功，返回 build 定位并修复原子更新；若用户新增“只有值班人员可认领”，返回 design 更新权限契约和场景，再实现并验收。若只请求规划，交付设计与任务后结束。若真实环境不可用，保留相应 blocked 状态，完成独立文档工作，恢复后先验环境与版本再跑未完成检查。
