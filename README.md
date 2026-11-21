# Planning Before Create Skill

[![License: AGPL-3.0](https://img.shields.io/badge/license-AGPL--3.0-2563eb)](LICENSE)
[![Python](https://img.shields.io/badge/python-%3E%3D3.9-3776ab)](https://www.python.org)

**别一上来就写几百行提示词：一套帮你把经验稳妥做成 Skill、把越改越乱的老 Skill 砍掉冲突与死代码、并用零执行静态体检器提前兜底的设计与验收准绳。**

> 作者：阿祖不看 TVC（小红书同名）· [demyth.info](https://demyth.info) · [Lawyif@163.com](mailto:Lawyif@163.com)

---

## 一句话看懂：它帮你做什么

给 AI 写 Skill 最常踩两个坑：要么一拍脑袋堆砌几百条“注意/务必/严禁”，一跑起来条款互相打架；要么把本来该由 Python/Node 稳定处理的校验、路径、格式转换全丢给模型碰运气，改一次坏一片。

**Planning Before Create Skill** 让模型在写或改 Skill 之前先过一遍四维清单，并配了两把即装即用的机械小工具：

```text
你的需求（从零建新 Skill / 老 Skill 规则打架重构 / 局部小改不伤主流程）
  → 1. 先对齐「3+1」四维账本（目标、好坏判据、工具与模型分工、流程路线）
  → 2. 只建最小可用版本 / 或留好对照基线后集中删掉失效规则与孤儿引用
  → 3. 用 scaffold_skill.py 建规范入口，用 lint_skill.py 零执行扫描断链/YAML/语法/用例
```

---

## 什么是“3+1”？一分钟看懂设计清单

不用背概念，把一个靠谱 Skill 必须交代清楚的四个维度对照填完就行：

| 维度 | 它在问什么（白话） | 没想清会怎么翻车 |
| --- | --- | --- |
| **O · 目标** | 这个 Skill 解决什么真实问题、交付给谁用？ | 适用边界飘忽，模型什么请求都往里硬接 |
| **KR · 判据** | 拿到手长什么样算好？哪些典型偷懒算失败？ | 自检只会喊“已完成”，产出半成品充数 |
| **Tools · 工具** | 哪段靠机械脚本确定性执行，哪段留给专业判断？ | 模型手工拼 JSON/数行数频繁出错，或工具写死审美判断 |
| **Playbook · 路线** | 输入到交付有哪几步先后依赖、在哪交人审、怎么接下一棒？ | 多步协作失序，改完一处全流程不知回到哪重来 |

---

## 三种典型用法（直接抄这几句开始）

- **从零新建一个 Skill**
  ```text
  用 $planning-before-create-skill 帮我把「客户深访纪要提炼法」做成一个 Skill：
  先跟我对齐目标、好坏判据、哪些机械活该写成脚本，再给我做出最小可用版本跑通一个样例。
  ```
- **给越来越笨重的老 Skill 瘦身解冲突**
  ```text
  用 $planning-before-create-skill 帮我诊断这个 Skill：
  最近新增了几条规范后规则开始互相打架，请找出根因，清理被替代的废文件并给出精简重构方案。
  ```
- **局部小改不动大局**
  ```text
  用 $planning-before-create-skill 帮我只调整这个 Skill 的触发描述和输出例子，保持原有阶段流程不动，并跑静态检查确认没弄断链接。
  ```

---

## 工具能查什么，以及故意不查什么（透明边界）

内置两支独立工具（都在 `scripts/` 下，互不耦合）：

1. **`scaffold_skill.py`（建最小骨架）**：只写规范的 `SKILL.md` 带 YAML frontmatter，若目标目录已存在则拒绝覆写防误伤。
2. **`lint_skill.py`（只读零执行体检）**：**绝对不导入或执行被检查 Skill 里的代码**，可放心扫陌生仓库，检查五类硬问题：
   - YAML 元数据是否合法、`name` 是否与文件夹严格同名；
   - `SKILL.md` 及 `references/`、`stages/`、`docs/` 下的本地 Markdown 链接是否断链；
   - 是否遗留未填完的 `[TODO:...]` 骨架占位符；
   - 所有活动 `.py` 脚本能否通过语法编译（自动跳过 `archive/`、`tests/` 等存档）；
   - 如存在 `evals/evals.json`，校验评测集基本结构、去重 ID 与判据完整性。

> **清楚它的局限**：静态检查器通过，只代表“包装和结构没缺斤少两”——**它不判断外部 Skill 装没装、不运行脚本、也不保证业务逻辑好用**。业务效果仍需按 `evals/runbook.md` 拿真实典型任务跑通检验。

---

## 快速开始与安装

### 1. Codex / Claude Code / DSH 用户

```bash
npx skills add https://github.com/thePlannerIvan/planning-before-create-skill --skill planning-before-create-skill
```

或克隆到本地 Skill 目录：

```bash
git clone https://github.com/thePlannerIvan/planning-before-create-skill.git ~/.claude/skills/planning-before-create-skill
# 或
git clone https://github.com/thePlannerIvan/planning-before-create-skill.git ~/.codex/skills/planning-before-create-skill
```

### 运行时依赖

- 纯理论/指导模式**零依赖**直接对话使用；
- 运行静态体检器 `lint_skill.py` 需要 **Python 3.9+ 与 `PyYAML`**（见 `requirements.txt`）；`scaffold_skill.py` 仅用 Python 标准库。
- **外部前置与配套 Skill**（均不在本仓库内分发）：
  - 文档写作、信息分层与 `description` 指针规范：[`writing-for-agents`](https://github.com/mattpocock/skills)（来自 Matt Pocock 开源 Skill 集 `mattpocock/skills`，MIT License，Copyright (c) 2026 Matt Pocock）；
  - 深模块接口与 CLI 接缝设计：[`codebase-design`](https://github.com/mattpocock/skills/tree/main/skills/engineering/codebase-design)（同上，MIT License，Copyright (c) 2026 Matt Pocock）；
  - 人机协同审阅面公共接缝：[`planners-review-core`](https://github.com/thePlannerIvan/planners-review-core)（可选配套，实现 `Human-in-the-loop` 审阅闭环）。

---

<details>
<summary>开发者说明：CLI 命令参数、自测与目录结构（普通用户可忽略）</summary>

### 常用命令

```bash
# 安装检查器依赖
python3 -m pip install -r requirements.txt

# 新建最小 Skill 入口草稿
python3 scripts/scaffold_skill.py --name my-skill --desc "用途与触发场景" --target-dir /path/to/my-skill

# 对任意 Skill 做只读静态体检（退出码：0 通过 / 1 发现错误 / 2 缺 PyYAML）
python3 scripts/lint_skill.py /path/to/my-skill

# 运行本 Skill 自己的工具回归测试（临时目录自动清理）
python3 -m unittest discover -s tests -v
```

### 目录结构

```text
planning-before-create-skill/
├── SKILL.md                          # 共同准则、新建/升级主路与资源路由
├── references/
│   ├── skill-architecture.md         # 模块边界、接口与删除测试准则
│   ├── continuous-iteration.md       # 基于真实问题的减法与退役原则
│   └── maintenance-history.md        # 历史变更记录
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
- **商业支持**：团队 Skill 体系梳理、工程护栏定制或闭源商业授权，请联系 `Lawyif@163.com` 或访问 [demyth.info](https://demyth.info)，详见 [COMMERCIAL.md](COMMERCIAL.md)。
