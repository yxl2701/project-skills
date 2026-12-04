# 维护集合

先读 [AGENTS.md](AGENTS.md)。让每项修改解决一个实际执行问题，并保持整套工作流可续接。

1. 修改对应 `SKILL.md` 的触发条件、步骤、产物或完成条件。只把当前阶段必要的信息放进正文，进一步资料放在同目录 `references/`。
2. 同步 [catalog.json](catalog.json) 和 `agents/openai.yaml`。阶段关系变化时同步总入口与其 `references/workflow.json`。新增能力应说明何时调用、交给谁、失败后怎么继续。
3. 用一个具体场景走查；注明是静态检查、模拟演练还是实际项目执行。不要把一种检查表述成另一种验证。
4. 运行下面的检查。工具仅使用 Python 标准库；公开文件检查另需 Git。

```bash
python3 tools/check_suite.py
python3 tools/check_public.py
python3 -m unittest discover -s tests -v
python3 examples/claim-ticket/check.py
```

公开文件检查只检查 Git 已跟踪或已暂存的文件，提交新增文件前先暂存，再检查。它能识别常见密钥格式、个人绝对路径和非公开邮箱，不能代替阅读差异及确认提交身份。排除本地凭据、聊天记录、项目私有数据、运行日志和机器配置。使用 GitHub 提供的 noreply 邮箱作为公开提交邮箱。

引入第三方原文时保留来源、许可证和版本；修改原版条目时重新核对其指纹。方法借鉴与原版收录在 [SOURCES.md](SOURCES.md) 中分别说明。此集合的原创部分使用 [MIT](LICENSE)，上游文件保留原有署名和许可证。
