---
name: planning-before-create-skill
description: 新建、重构、精简或验收 Skill 时使用：设计 OKR / Tools / Playbook 结构、下沉 Deep-module CLI、清理冲突与退役内容，或跑 lint 与行为验收。
---

# Skill 工程设计与验收

> 来源：阿祖不看 TVC · [demyth.info](https://demyth.info) · `Lawyif@163.com`。保留 Skill 的来源识别；最终客户交付物的署名按项目约定处理。

**硬前置**：涉及文档写作、指针、信息分层与修剪，先加载 `writing-for-agents`（含 `SKILL-MECHANICS.md`）；封装脚本工具加载 `codebase-design`；建立或校准业务词表加载 `domain-modeling`。三者均来自 [Matt Pocock 的开源 Skill 集 (`mattpocock/skills`)](https://github.com/mattpocock/skills)（MIT，不随本仓库分发）。

本 Skill 负责工程架构、工具边界、人机交互闭环、演进退役与行为验收。

## 工程设计准则

- **架构骨架（`OKR` / `Tools` / `Playbook`）**：
  - **目标与可观察判据（`OKR`）**：写清解决什么真实问题、交付什么产物（`O`），以及清晰、够严、可核验的 Completion criteria、边界与正反例（`KR`）。
  - **工具层（`Tools`）**：封装固定程序性工作的 CLI 与依赖清单。
  - **执行路线（`Playbook`）**：从输入到交付的步骤与策略。简单 Skill 保持单文件 `SKILL.md`。
- **精准选词与词表对齐（`Leading Words` & `GLOSSARY`）**：
  - 优先寻找模型和人都能一眼抓准的 **leading words**（中英文均可，以精准唤起专业先验为准），直接用目标领域的真实业务语言写 Skill。
  - Skill 拥有 `GLOSSARY.md` 时，业务词以 `GLOSSARY.md` 为唯一真源（跨 Skill 共享词同步对齐 `GLOSSARY-MAP.md`），`SKILL.md` 与参考文档严格与之对齐。
- **判断与工具分工（`Judgment vs. Deep-module CLI`）**：
  - 领域判断、权衡与启发式规则留给模型；高频重复或容易漂移的程序性工作（格式转换、状态装配、页面生成、确定性校验），按 `codebase-design` 封装为 **Deep module**——对外暴露极简 CLI **Interface**（一事一令，stdout 出结果，stderr 出诊断，非零退出码表征失败），把复杂逻辑留在 **Implementation**。
  - `SKILL.md` 工具表只写清用途、调用时机（Seam）、输入与结果消费；参数细节留给 `--help`（Environment as truth）。
- **检查先于叮嘱（`Check-before-prose`）**：同一纠正出现第二次，先写成确定性检查（`check`），或收紧 Interface 直接去掉错误选项；无法机械判断的语义规则才留在正文里。每个项目收束为一条 `check` 命令，报清「错在哪、怎么改」；会误报又无人维护的检查直接删除。
- **非线性路线（`Non-linear Playbook`）**：每步给出清晰的 Completion criterion 及继续、回退或交接条件，同时支持**半成品重入（Mid-stream resumption）**——用户带着已有产物从中间环节切入时，直接定位对应步骤续接。
- **人机回路（`Human-in-the-loop`）**：需要人直接编辑、取舍或拍板的工作，设计清晰的审阅交互并封装为工具（可复用 [`planners-review-core`](https://github.com/thePlannerIvan/planners-review-core)），在 Playbook 中跑通四步闭环：生成并打开审阅界面 → 人编辑、批注或拍板 → 反馈回到对话 → 模型更新同一产物并继续审阅，并写明人机边界。
- **对齐与实测验收（`Verify by artifact`）**：先读现有材料，只追问影响结果的缺口；已有明确授权直接执行。以真实输入跑出的产物、CLI 退出码和行为用例判定完成。

## 新建 Skill

从真实请求或样本提炼 `OKR / Tools / Playbook`，按 `SKILL-MECHANICS.md` 选定触发模式（Model-invoked 或 `disable-model-invocation: true`）。先跑通一个代表性任务的最小可用版本，再按实际方差下沉 Deep-module CLI 或拆出按需参考文档。

## 升级 Skill

先复现当前行为与真实缺陷，区分**局部修补**与**结构重构**。局部修补只验证受影响分支；结构重构先留存旧产物基线，完成相关项目测试后再集中更新。

每次升级同步执行 **旧设计退役清扫（`Deprecation sweep`）**：在负责该能力的模块维护唯一现行规则，从 `SKILL.md`、`GLOSSARY.md`、参考文档、代码、默认配置与 `evals` 中彻底删除已退役的内容与墓碑节；历史决策保留在 `docs/adr/` 与 git 历史中（既有 ADR 保留原裁决不动，但其中的业务关键词随 `GLOSSARY.md` 同步更新）。删文件前先检索代码 `import` 与调用链，保留真实运行依赖。详见 [迭代与减法](references/continuous-iteration.md)。

## 按需调用

| 当前场景 | 动作 |
|---|---|
| 划分多个工具模块、定义 CLI Seam 或跨系统状态交接 | 读 [模块与工具设计](references/skill-architecture.md)（同步加载 `codebase-design`） |
| 规则冲突、Sediment 清理、积累证据集中升级或旧设计退役 | 读 [迭代与减法](references/continuous-iteration.md) |
| 新建目录需生成最小 `SKILL.md` 入口 | 运行 `python3 scripts/scaffold_skill.py --help` |
| 静态校验 frontmatter、断链、Python 语法与 `evals` 结构 | 运行 `python3 scripts/lint_skill.py <skill目录>` |
| 修改本 Skill 后做黑盒行为回归 | 按 [行为验收](evals/runbook.md) 跑受影响的用例 |

交付时报告改动项、实测结果与未覆盖边界；发布与多端同步遵循所在仓库的发布门禁。
