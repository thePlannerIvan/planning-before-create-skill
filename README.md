# <img src="assets/planners-desk.svg" width="32" height="32" alt="" /> Planning Before Create Skill

[![License: AGPL-3.0](https://img.shields.io/badge/license-AGPL--3.0-2563eb)](LICENSE)
[![Python](https://img.shields.io/badge/python-%3E%3D3.9-3776ab)](https://www.python.org)

把重复工作写成可复用的 Skill，分清哪些步骤需要人工确认，哪些可以交给脚本检查。

> 用 $planning-before-create-skill 为整理会议纪要设计一个 Skill，先列输入、输出和验收例子。

需要 writing-for-agents，设计工具接口和词表时分别用 codebase-design 与 domain-modeling。静态检查需要 Python 3.9+ 和 PyYAML。

## 接入工作台

以 Core 自带的示例为起点，保留页面自己的业务逻辑。用 DSH 的 review_open 或在原对话执行 `node "<Core>/scripts/review-host.mjs" open "<surface>/review-surface.json" --bind-origin --no-open` 并展示返回的地址。每次正式提交生成一个新编号，写入和唤醒共用编号。

```js
const submissionId = crypto.randomUUID()
const saved = await bridge.write(payload, { submissionId })
if (saved.ok) await bridge.wake({ submissionId, unit: "draft-1" })
```

草稿只暂存。核对原对话认领、产物变化和同批完成回执。无绑定时提供可复制的反馈，结果不明时保留编号供核对，避免重复发送。

## 安装

> 请在当前项目用 npx skills add 从 github.com/thePlannerIvan 下的同名仓库安装 planning-before-create-skill，确认助手能读取每个 SKILL.md。从 github.com/mattpocock/skills 补装 writing-for-agents、codebase-design 和 domain-modeling。

```sh
npx skills add https://github.com/thePlannerIvan/planning-before-create-skill --skill planning-before-create-skill -y
npx skills add https://github.com/mattpocock/skills --skill writing-for-agents codebase-design domain-modeling -y
```

从项目目录运行，需要 npx。若助手未识别名称，核对安装位置并新开会话。DeepSeek Harness 用户可在 [Planners Form](https://github.com/thePlannerIvan/planners-form) 勾选本工具。三项外部前置工具需按上方命令另装。

[Planner’s Desk](https://demyth.info/skills/#planning-before-create-skill) · 阿祖不看 TVC · [demyth.info](https://demyth.info) · [Lawyif@163.com](mailto:Lawyif@163.com)

<details>
<summary>开发者说明：CLI 工具、职责接缝、目录结构与测试（普通用户可忽略）</summary>

### 两把独立小工具与职责接缝

1. **`scripts/scaffold_skill.py`（建最小骨架，仅用 Python 标准库）**：只写规范的 `SKILL.md` 带 YAML frontmatter，若目标目录已存在则拒绝覆写防误伤。
2. **`scripts/lint_skill.py`（只读零执行体检，需 `PyYAML`）**：**绝对不导入或执行被检查 Skill 里的代码**，可放心扫陌生仓库，检查五类硬问题：YAML 元数据与目录同名性、`SKILL.md` / `references/` / `stages/` / `docs/` 本地链接断链、遗留 `[TODO:...]` 占位符、活动 `.py` 语法编译以及 `evals/evals.json` 结构完整性。

*(注意：静态检查通过只代表“包装和结构没缺斤少两”，不运行脚本也不证明业务逻辑好用；业务效果仍需按 `evals/runbook.md` 跑真实样例验收。)*

### 外部前置与配套 Skill

- 文档写作、信息分层与 `description` 指针规范：[`writing-for-agents`](https://github.com/mattpocock/skills)（MIT，Copyright (c) 2026 Matt Pocock）
- 深模块接口与 CLI 接缝设计：[`codebase-design`](https://github.com/mattpocock/skills/tree/main/skills/engineering/codebase-design)（MIT，Copyright (c) 2026 Matt Pocock）
- 业务领域词表（`GLOSSARY.md`）与架构裁决（`docs/adr/`）：[`domain-modeling`](https://github.com/mattpocock/skills/tree/main/skills/engineering/domain-modeling)（MIT，Copyright (c) 2026 Matt Pocock）
- 人机协同审阅面公共接缝：[`planners-review-core`](https://github.com/thePlannerIvan/planners-review-core)（可选配套）

### 常用 CLI 与自测

```bash
# 安装检查器依赖
python3 -m pip install -r requirements.txt

# 新建最小 Skill 入口草稿
python3 scripts/scaffold_skill.py --name my-skill --desc "用途与触发场景" --target-dir /path/to/my-skill

# 对任意 Skill 做只读静态体检（退出码：0 通过 / 1 发现错误 / 2 缺 PyYAML）
python3 scripts/lint_skill.py /path/to/my-skill

# 运行本 Skill 自己的工具回归测试
python3 -m unittest discover -s tests -v
```

### 目录结构

```text
planning-before-create-skill/
├── SKILL.md                          # 共同准则、新建/升级主路与资源路由
├── requirements.txt                  # PyYAML>=6.0,<7
├── references/
│   ├── skill-architecture.md         # 模块接缝（Seam）、接口与删除测试准则
│   └── continuous-iteration.md       # 基于真实问题的减法与退役原则
├── scripts/
│   ├── scaffold_skill.py             # 最小入口脚手架
│   └── lint_skill.py                 # 只读静态检查器
├── evals/                            # 评测样例与 runbook.md
└── tests/test_tools.py               # 脚手架与检查器回归测试
```

</details>

---

## 品牌边界、开源协议与商业合作

- **许可协议**：以 [AGPL-3.0-only](LICENSE) 发布，允许商业使用；修改版或通过网络提供的服务须公开对应源码。
- **署名边界**：出处保留在 [NOTICE](NOTICE) 与规范文档中，不强制写入最终客户交付物；品牌与二开要求见 [TRADEMARK.md](TRADEMARK.md)。
- **商业支持**：团队 Skill 体系梳理、工程门禁定制或闭源商业授权，请联系 `Lawyif@163.com` 或访问 [demyth.info](https://demyth.info)，详见 [COMMERCIAL.md](COMMERCIAL.md)。

## 相关项目

- [Planners Review Core](https://github.com/thePlannerIvan/planners-review-core) —— 为需要人工审阅的 Skill 提供桌面原对话反馈与处理回执。静态 HTML 另配 [Planners Annotate](https://github.com/thePlannerIvan/planners-annotate)
- [Keywords](https://github.com/thePlannerIvan/keywords) —— 陌生领域的杠杆词图谱与交互地图生成器

## English Summary

Planning Before Create Skill provides an engineering framework (`OKR / Tools / Playbook`) for designing new Agent Skills and refactoring bloated ones without rule conflicts. It ships two zero-coupling CLI utilities—`scaffold_skill.py` and the read-only, zero-execution `lint_skill.py`—to enforce structural hygiene before real-world evals.
