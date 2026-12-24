# <img src="assets/planners-desk.svg" width="32" height="32" alt="" /> Planning Before Create Skill

[![License: AGPL-3.0](https://img.shields.io/badge/license-AGPL--3.0-2563eb)](LICENSE)
[![Python](https://img.shields.io/badge/python-%3E%3D3.9-3776ab)](https://www.python.org)

**别一上来就写几百行提示词：一套帮你把经验稳妥做成 Skill、给越改越乱的老 Skill 砍掉冲突与死代码、并用零执行静态体检器提前兜底的设计与验收准绳。**

> [Planner’s Desk](https://demyth.info/skills/) · 作者：阿祖不看 TVC（小红书同名）· [demyth.info](https://demyth.info) · [Lawyif@163.com](mailto:Lawyif@163.com)

---

<p align="center">
  <a href="https://demyth.info/skills/#planning-before-create-skill" title="在 Planner's Desk 展厅查看完整说明与安装">
    <img src="https://demyth.info/skills/media/planning-before-create-skill-preview-v4.webp" alt="Planning Before Create Skill 产品交互演示：把一次性 Prompt 炼成可靠 Skill" width="100%" />
  </a>
</p>

<p align="center">
  <em>把一次性 Prompt 炼成可靠 Skill：OKR 边界 · CLI 下沉 · 确定性门禁 · <a href="https://demyth.info/skills/#planning-before-create-skill">在 Planner's Desk 展厅查看完整说明与安装 ↗</a></em>
</p>

## 一句话看懂：它帮你做什么

给 AI 写 Skill 最常踩两个坑：要么一拍脑袋堆砌几百条“注意/务必/严禁”，一跑起来条款互相打架；要么把本来该由脚本稳定处理的校验、路径、格式转换全丢给模型碰运气，改一次坏一片。

**Planning Before Create Skill** 让模型在写或改 Skill 之前先对齐四维清单，并配了两把即装即用的机械小工具：

```text
你的需求（从零建新 Skill / 老 Skill 规则打架重构 / 局部小改不伤主流程）
  → 1. 先对齐 OKR / Tools / Playbook 四个维度（目标、好坏判据、工具与模型分工、流程路线）
  → 2. 只建最小可用版本 / 或留好对照基线后集中删掉失效规则与孤儿引用
  → 3. 一键生成规范骨架，并用只读静态检查器扫描断链、元数据、语法与评测用例
```

| 维度 | 它在问什么（白话） | 没想清会怎么翻车 |
| --- | --- | --- |
| **O · 目标** | 这个 Skill 解决什么真实问题、交付给谁用？ | 适用边界飘忽，模型什么请求都往里硬接 |
| **KR · 判据** | 拿到手长什么样算好？哪些典型偷懒算失败？ | 自检只会喊“已完成”，产出半成品充数 |
| **Tools · 工具** | 哪段靠机械脚本确定性执行，哪段留给专业判断？ | 模型手工拼 JSON/数行数频繁出错，或工具写死审美判断 |
| **Playbook · 路线** | 输入到交付有哪几步先后依赖、在哪交人审、怎么接下一棒？ | 多步协作失序，改完一处全流程不知回到哪重来 |

---

## 什么时候选我 vs 选别的 Skill

| 你的当下需求 | 用哪个 Skill | 分工 |
| --- | --- | --- |
| 从零把业务经验做成 Skill，或重构、瘦身、验收已有 Skill | **本 Skill (`planning-before-create-skill`)** | 负责四维设计准绳、脚本下沉接缝（Seam）与只读静态体检 |
| 想先理清一个陌生领域的专业术语与思维导图，还没到写 Skill 的阶段 | [`keywords`](https://github.com/thePlannerIvan/keywords) | 负责梳理领域杠杆词图谱与可复用知识地图 |
| 新写的 Skill 需要给人类提供“网页点选/修改/框选批注”的审阅交互界面 | 配合 [`planners-review-core`](https://github.com/thePlannerIvan/planners-review-core) | 本 Skill 负责架构设计，审阅面（Review Surface）与双宿主通信交给 `review-core` |

---

## 30 秒上手与安装

### 方式一：通用 Agent 平台（Claude Code / Codex / Antigravity / Cursor，零插件即用）

**安装提示词（直接发给你的 Agent）**：

```text
请帮我安装 planning-before-create-skill：使用 npx skills add 安装 https://github.com/thePlannerIvan/planning-before-create-skill，并按 requirements.txt 安装 PyYAML 供静态检查工具使用。
```

或自己手动在终端运行（纯对话设计模式零依赖；运行静态检查脚本需 Python 3.9+ 与 `PyYAML`）：

```bash
npx skills add https://github.com/thePlannerIvan/planning-before-create-skill --skill planning-before-create-skill -y
pip install -r requirements.txt
```

### 方式二：DSH（DeepSeek Harness 桌面端）用户

如果你使用 DeepSeek Harness（DSH），可以通过一键安装器 [Planners Form](https://github.com/thePlannerIvan/planners-form) 在设置页勾选安装 `planning-before-create-skill`；本 Skill 不依赖任何侧栏插件，在各平台使用体验一致。

### 装完怎么对 AI 开口？（直接复制）

- **从零新建一个 Skill**：
  ```text
  用 $planning-before-create-skill 帮我把「客户深访纪要提炼法」做成一个 Skill：
  先跟我对齐目标、好坏判据、哪些机械活该写成脚本，再给我做出最小可用版本跑通一个样例。
  ```
- **给越来越笨重的老 Skill 瘦身解冲突**：
  ```text
  用 $planning-before-create-skill 帮我诊断这个 Skill：
  最近新增了几条规范后规则开始互相打架，请找出根因，清理被替代的废文件并给出精简重构方案。
  ```

---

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

- [Planners Review Core](https://github.com/thePlannerIvan/planners-review-core) —— 为需要人工审阅的 Skill 提供双宿主审阅接缝（Review Seam）
- [Keywords](https://github.com/thePlannerIvan/keywords) —— 陌生领域的杠杆词图谱与交互地图生成器

## English Summary

Planning Before Create Skill provides an engineering framework (`OKR / Tools / Playbook`) for designing new Agent Skills and refactoring bloated ones without rule conflicts. It ships two zero-coupling CLI utilities—`scaffold_skill.py` and the read-only, zero-execution `lint_skill.py`—to enforce structural hygiene before real-world evals.
