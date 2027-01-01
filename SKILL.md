---
name: planning-before-create-skill
description: 设计、重构或验收 Skill 的工程架构时使用：规划 OKR / Tools / Playbook 分工、下沉 Deep-module CLI、搭建人机审阅闭环、执行旧设计退役清理（Deprecation sweep），或跑静态 lint 与行为验收。
---

# Skill 工程设计与验收

> 来源：阿祖不看 TVC · [demyth.info](https://demyth.info) · `Lawyif@163.com`。保留 Skill 的来源识别；最终客户交付物的署名按项目约定处理。

**硬前置**：文档写作、指针、信息分层与修剪先加载 `writing-for-agents`（含 `SKILL-MECHANICS.md`）；封装脚本工具先加载 `codebase-design`；建立或校准业务词表先加载 `domain-modeling`。

本 Skill 负责工程架构、工具接缝（Seam）、人机交互闭环、演进退役与行为验收。

## 工程设计准则

- **架构骨架与三段无重复分工（`OKR` / `Tools` / `Playbook`）**：采用该结构的 Skill 严格单一归属，不在三段间重复抄写同一规则或参数：
  - **`OKR`（目标与核心边界）**：只写解决什么真实问题、交付什么产物、核心边界与可观察质量底线；CLI 参数、脚本细节与 JSON 字段留给 `Tools` 与 `--help`。
  - **`Tools`（工具层）**：只写命令、用途、调用时机（Seam）与输出消费；流程策略留在 `Playbook`，参数与 Schema 细节留给 `--help` 或按需参考（Environment as truth）。
  - **`Playbook`（执行路线）**：写有序步骤、该步必读参考指针、可核验的 Completion criteria，以及继续、回退、交接或**半成品重入（Mid-stream resumption）**条件；简单 Skill 保持单文件 `SKILL.md`。
- **精准选词与词表对齐（`Leading Words` & `GLOSSARY`）**：
  - 主动寻找模型和人都能一眼抓准的 **leading words**（可自由使用精准的中英文术语，以有效唤起专业先验为准），直接用目标领域的真实业务语言写 Skill。
  - Skill 拥有 `GLOSSARY.md` 时，业务词以 `GLOSSARY.md` 为唯一真源，`SKILL.md` 与参考文档严格与之对齐；仅在多 Skill 仓库中，跨 Skill 共享词同步对齐库级 `GLOSSARY-MAP.md`。
- **判断与工具分工（`Judgment vs. Deep-module CLI`）**：领域判断、权衡与启发式规则留给模型；高频重复或容易漂移的程序性工作（格式转换、状态装配、页面生成、确定性校验）按 `codebase-design` 下沉为 **Deep-module CLI**，模块切分、接缝与完成线见 [模块与工具设计](references/skill-architecture.md)。
- **检查先于叮嘱（`Check-before-prose`）**：同一纠正出现第二次，先写成确定性检查（`check`），或收紧 Interface 直接去掉错误选项；无法机械判断的语义规则才留在正文里。每个项目收束为一条 `check` 命令，报清「错在哪、怎么改」；会误报又无人维护的检查直接删除。
- **人机回路（`Human-in-the-loop`）**：需要人直接编辑、取舍或拍板的工作，设计清晰审阅交互并封装为工具（工作台复用 `planners-review-core`，独立 HTML 批注选装 `planners-annotate`），在 Playbook 中跑通四步闭环：生成并打开审阅界面 → 人编辑、批注或拍板 → 反馈回到对话 → 模型更新同一产物并继续审阅，并在需人工拍板的步骤明确停顿等待确认。
- **对齐与实测验收（`Verify by artifact`）**：先读现有材料，只追问影响结果的缺口；已有明确授权直接执行。以真实输入跑出的产物、CLI 退出码和行为用例判定完成。

## 新建 Skill

从真实请求或样本提炼 `OKR / Tools / Playbook`，按 `SKILL-MECHANICS.md` 选定触发模式（Model-invoked 或 `disable-model-invocation: true`）。先跑通一个代表性任务的最小可用版本，再按实际方差下沉 Deep-module CLI 或拆出按需参考文档。

- **完成判据**：代表性真实样本已跑通产出可用结果，且 `python3 scripts/lint_skill.py <skill目录>` 退出码为 `0`。

## 升级 Skill

先复现当前行为与真实缺陷，区分**局部修补**与**结构重构**。局部修补只验证受影响分支；结构重构先留存旧产物基线，完成相关项目测试后再集中更新。

每次升级同步执行 **旧设计退役清扫（`Deprecation sweep`）**，按 [迭代与减法](references/continuous-iteration.md) 彻底删除已被替代的文档、墓碑节、代码分支与旧用例，删文件前先核查代码引用链。

- **完成判据**：受影响分支或前后产物对照已实测通过、已退役内容清扫完毕，且 `python3 scripts/lint_skill.py <skill目录>` 退出码为 `0`。

## 按需调用

| 当前场景 | 动作 |
|---|---|
| 划分三段信息落位、设计 Deep-module CLI Seam 或跨系统状态交接 | 读 [模块与工具设计](references/skill-architecture.md)（同步加载 `codebase-design`） |
| 规则冲突、Sediment 清理、积累证据集中升级或旧设计退役 | 读 [迭代与减法](references/continuous-iteration.md) |
| 新建目录需生成最小 `SKILL.md` 入口 | 运行 `python3 scripts/scaffold_skill.py --help` |
| 静态校验 frontmatter、断链、Python 语法与 `evals` 结构 | 运行 `python3 scripts/lint_skill.py <skill目录>` |
| 修改本 Skill 后做黑盒行为回归 | 按 [行为验收](evals/runbook.md) 跑受影响的用例 |

交付时报告改动项、实测结果与未覆盖边界；发布与多端同步遵循所在仓库的发布门禁。
