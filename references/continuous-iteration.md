# 迭代与减法

用于规则冲突、Sediment（失效沉积）清理、证据积累后的集中升级，以及设计演进时的旧规则退役。文档层面的修剪（Information hierarchy、Single source of truth、No-ops 剔除）直接按 [`writing-for-agents` (`mattpocock/skills`)](https://github.com/mattpocock/skills) 的 `Pruning` 执行。

## 从证据到归因修改

先核对真实输入、错误产物或用户纠正，区分单次偶发情境与可复现缺陷，按根因落刀：

| 缺陷根因 | 落刀位置 |
|---|---|
| 机械计算、格式或状态错误 | 修 Deep-module CLI 工具或补确定性 `check`（`Check-before-prose`） |
| 模型语义误判或提前收工（Premature completion） | 提高对应步骤 Completion criterion 的 Clarity / Demand，或补正反例 |
| 路线僵化、半成品无法切入 | 重构 `Non-linear playbook` 的跳步、重入与往返条件 |
| 该触发没触发，或误触发 | 按 `writing-for-agents` 的 `Context pointers` 重写 `description`（前置 Leading words，一分支一触发词） |
| 术语晦涩、人机难懂或跨 Skill 撞车 | 先按 `domain-modeling` 校准 `GLOSSARY.md`（跨 Skill 同步 `GLOSSARY-MAP.md`），找到准确的 leading words，再对齐 `SKILL.md` 与参考文档 |

确认可复现的缺陷后直接优化进新版 Skill；重大、难逆的架构取舍按 `domain-modeling` 记入 `docs/adr/`（既有 ADR 保留历史决策，业务关键词随 `GLOSSARY.md` 同步更新）。相关项目测试全部跑通后，再以旧产物为基线一次性集中更新 Skill。

## 减法审计（Subtractive Audit）

精简的目标是**移除遮蔽主线的噪声，同时完整保留核心工作能力**：

- **保留核心工作流（Preserve legwork & workflow）**：精简后仍须完整保留从输入到交付的可执行步骤、每步的 Completion criterion、工具的调用时机与结果消费、查知识库的指针，以及核心审阅界面的完整人机回路（`Human-in-the-loop`，如 [`planners-review-core`](https://github.com/thePlannerIvan/planners-review-core)）。
- **字段与结构合并**：删减数据或文档字段前，先核对其承载的专业判断。重复表达同一主张的字段直接合并；但支撑理由与证据边界必须留有表达位置（例如方案主线简化为“每页一句主张 + 两三条可展开的支撑判断”，不能把支撑判断砍成“消费者分析/优化建议”这类空洞栏目名）。
- **代码引用核查**：删除文件、函数或规则前，全文检索实际调用链与 `import`（例如某内部模块虽未在 `SKILL.md` 提及，但被主脚本 `import`，属有效实现而非死代码）。

## 设计演变与旧规则退役（Deprecation Sweep）

当用户确认新设计时，执行彻底的单向替换：

1. **单一权威归属**：将现行有效行为写入负责该能力的模块（跨 Skill 公共能力归公共模块持有，调用方只留 Context pointer）。
2. **全链路清扫**：沿调用链直接删除已被替代的旧说明、`GLOSSARY.md` 中的退役墓碑节、旧代码分支、模板、默认配置和 `evals` 用例，以现行设计为唯一真源（例如审阅模块改为“编辑自动保存”后，同步把调用方残留的“点击保存按钮”与对应旧测试清干净）。历史决策保留在 `docs/adr/` 与 git 历史中（既有 ADR 保留原裁决，仅同步替换已更名的业务关键词）；确需保留的兼容分支隔离到显式旧入口，不污染默认路径。
3. **防回归锚定**：对曾反复回退的设计，在 `evals` 中同时断言“新行为生效”与“已退役行为不再出现”。

## 验证报告

局部修补验证受影响分支；结构与减法重构使用真实输入做升级前后的产物对照。交付时如实列出删除项、保留依据及未执行项（未跑的联合验证明确标为待验证）。
