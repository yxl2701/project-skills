# 从参考资料做产品决策

**UI UX Pro Max 用于查模式。** 当工具已经提供 `ui-ux-pro-max` 时，从它自己的目录执行搜索。下面以常见个人安装目录为例；安装在别处时用该 Skill 的实际路径。`-B` 避免在其目录写字节码。

```bash
python3 -B "$HOME/.agents/skills/ui-ux-pro-max/scripts/search.py" "operations dashboard clarity keyboard" --design-system
python3 -B "$HOME/.agents/skills/ui-ux-pro-max/scripts/search.py" "motion sensitivity" --domain ux -n 1
```

本机试跑第一条查询时，结果里出现了展示页的“Contact Sales”。值班人员正在处理告警，这个动作不属于他们的任务。保留可用的焦点与键盘建议，把行内主操作留给查看或认领，再按第二条命令单查可用性。检索结果随上游数据版本变化。

读取返回的建议，写下哪一项符合本项目和哪一项应舍弃。例如用户需在表内连续复核 40 行，“切换后焦点有明确去向”值得采纳，首屏展示大块介绍会挤占任务空间。离线且没有检索工具时，用项目实际内容对比两种版式并记录选择。

**awesome-design-md 用于比较成熟产品的设计记录。** 在目录中选与当前任务相关的一个样本。Linear 条目适合讨论对齐、对比与层级；Hugging Face 条目适合讨论技术内容的高密度浏览。营销站样本不能证明其产品内操作的效果。记录观察到的做法、适合本场景的理由、转成什么项目规则、通过哪张页面验证。品牌名称和视觉资产归各自所有。[目录与样本索引](https://github.com/VoltAgent/awesome-design-md)

| 场景 | 构图问题 | 候选策略 | 验证 |
| --- | --- | --- | --- |
| 运营工具 | 同时扫读多条状态，再执行一个动作 | 稳定列对齐、文字状态、主次操作相邻 | 用最长标题和窄视口，定位目标再完成操作 |
| 知识文章 | 连续读长段落，偶尔回到目录 | 独立正文行长、标题层级与页内导航 | 放入真实长文，检查可读性和目录返回位置 |
| 面向访客的展示页 | 快速理解用途并决定是否继续 | 用真实作品、演示或产品界面建立主视觉 | 让首次读者指出用途与下一步动作 |

初步选择后，把因果关系写进项目 `DESIGN.md`。外部样张和工具可用于比较，最终交付以实际页面为准。[UI UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill)
