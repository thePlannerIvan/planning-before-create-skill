# 模块与工具设计

在需要为 Skill 下沉工具脚本、切分多模块职责或设计跨系统交接时读取。深模块与接缝的完整词汇表见 [`codebase-design` (`mattpocock/skills`)](https://github.com/mattpocock/skills/tree/main/skills/engineering/codebase-design)。

## 用 Deep Module 封装程序性工作

- **深模块（`Depth` & `Leverage`）**：把 Skill 中固定、高频的程序性工作（数据清洗、排版装配、审阅面启动、门禁校验）收进一个高内聚模块。对外只暴露极窄的 CLI **Interface**，把繁琐校验、格式拼装和容错藏进 **Implementation**。
- **接缝与契约（`Seam` & `Interface`）**：明确谁提供输入、谁消费输出，以及失败信号（非零退出码 + 可操作的 stderr 诊断）。只在实际存在变化或复用的位置设 Seam；参数与配置细节留给 CLI `--help`（Environment as truth），文档只写用途与调用时机。
- **局部性（`Locality`）**：同一确定性规则由代码或配置单一持有；`SKILL.md` 只写调用意图与时机，不把代码逻辑用自然语言复述一遍。
- **删除测试（`Deletion test`）**：假想删掉该工具或模块——如果复杂度凭空消失，说明它是多余的薄包装（Shallow pass-through），直接删掉；如果复杂度被迫散落回 N 处 Prompt 或调用方，说明它赚回了维护成本。
- **词表与实现分层**：面向业务与协作的概念沉淀进 `GLOSSARY.md`（按 `domain-modeling` 保持不含实现细节）；脚本内部机制、CLI 选项与模块结构留在代码和本类架构参考中。

## 工具的完成线（Completion Criteria）

1. **真实调用者**：工具有明确的 Playbook 步骤消费其输出，无悬空脚本。
2. **正反例实测**：在测试环境中用代表性成功样本与失败样本（空值、缺列、非法格式）实际执行通过；静态语法编译通过不代表功能正确。
3. **最小持久化状态**：短任务状态留在上下文中；仅当跨会话恢复、版本比对或高成本交接需要时，才落盘最小可恢复状态，字段完全由实际下游消费方决定。

## 架构记录与本 Skill 工具边界

单一入口能讲清的 Skill 不额外建架构文档；多模块协同难以在入口一眼看清时，才在 `references/` 下建立架构说明并用 Context pointer 挂载。

本 Skill 自带的两个 CLI 互不调用：`scaffold_skill.py` 只生成最小入口且拒绝覆盖已有目录；`lint_skill.py` 只做只读静态检查（不导入、不执行被检代码）。回归测试位于 `tests/test_tools.py`。
