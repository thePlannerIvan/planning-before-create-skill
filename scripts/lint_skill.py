#!/usr/bin/env python3
"""Read-only structural checks. Never imports or executes the inspected Skill."""
from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
from pathlib import Path, PurePosixPath

SKIP_DIRS = {".git", ".venv", "venv", "node_modules", "__pycache__",
             "archive", "_archive", "tests", "fixtures", "vendor", "lib"}
PATH_PATTERN = re.compile(r"(?<![\w/.-])(?:references|scripts|assets|helpers|evals)/[\w./-]+")
CROSS_SKILL_PATTERN = re.compile(
    r"(?<![\w/.-])([a-z0-9]+(?:-[a-z0-9]+)+)/((?:references|scripts|assets|helpers|evals)/[\w./-]+|(?:SKILL|GLOSSARY)\.md)"
)
MONOREPO_MARKERS = ("GLOSSARY-MAP.md", "PUBLISHING.md", "validate_library.py", ".skills-library-manifest.json")
CATEGORY_DIR_PATTERN = re.compile(r"\d{2}-[a-z0-9]+(?:-[a-z0-9]+)*")
PLACEHOLDER = re.compile(r"\[TODO:[^\]\n]*\]")


def active(path, root):
    return not path.is_symlink() and not (set(path.relative_to(root).parts) & SKIP_DIRS)


def parse_frontmatter(text):
    import yaml
    match = re.match(r"\A---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|$)", text, re.S)
    if not match:
        raise ValueError("缺少完整的 YAML frontmatter")
    try:
        data = yaml.safe_load(match.group(1))
    except yaml.YAMLError as exc:
        raise ValueError(f"YAML 无效：{exc}") from exc
    if not isinstance(data, dict):
        raise ValueError("frontmatter 必须是字段映射")
    return data


MARKDOWN_REF_PATTERN = re.compile(
    r"!?\[[^\]\n]*\]\((<[^>\n]+>(?:\s+[^)\n]+)?|(?:[^()\n]|\([^()\n]*\))+)\)"
)
FENCE_OPEN_PATTERN = re.compile(r"^[ \t]{0,3}(`{3,}|~{3,})")


def _strip_fenced_code_blocks(text: str) -> str:
    out = []
    fence_char = ""
    fence_len = 0
    for line in text.splitlines():
        if not fence_char:
            m = FENCE_OPEN_PATTERN.match(line)
            if m:
                token = m.group(1)
                fence_char = token[0]
                fence_len = len(token)
                continue
            out.append(line)
        else:
            stripped = line.strip()
            if stripped.startswith(fence_char * fence_len) and set(stripped) == {fence_char}:
                fence_char = ""
                fence_len = 0
    return "\n".join(out)


def _strip_code_for_links(text: str) -> str:
    no_fences = _strip_fenced_code_blocks(text)
    return re.sub(r"(`+)([\s\S]*?)\1", " ", no_fences)


def _clean_markdown_target(raw_target: str) -> str:
    raw = raw_target.strip()
    if not raw:
        return ""
    if raw.startswith("<") and ">" in raw:
        target = raw[1 : raw.index(">")].strip()
    else:
        target = re.split(r"""\s+(?=["'(])""", raw, maxsplit=1)[0].strip()
    if not target or re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", target) or target.startswith(("/", "#")):
        return ""
    return target.split("#", 1)[0].split("?", 1)[0].strip()


def references(text):
    """Explicit Markdown links/images and conventional local paths; not a call graph."""
    prose = _strip_code_for_links(text)
    for raw_target in MARKDOWN_REF_PATTERN.findall(prose):
        target = _clean_markdown_target(raw_target)
        if target:
            yield target, False
    for target in PATH_PATTERN.findall(_strip_fenced_code_blocks(text)):
        # Generic directory names and patterns are not concrete file references.
        if Path(target).suffix:
            yield target.rstrip("."), True


def check_evals(path, warnings=None):
    errors = []
    try:
        blob = json.loads(path.read_text(encoding="utf-8"))
    except (ValueError, OSError) as exc:
        return [f"evals JSON 无效：{exc}"]
    # `cases` 是库内已有的等价写法（planners-bypage / planners-board 用它），
    # 两种键都接受；形状校验不变。
    cases = (blob.get("evals") or blob.get("cases")) if isinstance(blob, dict) else blob
    # 顶层 judge（模型评分表）本身就是判据：用例只要给出场景，不必逐条重复 must_do。
    judged_externally = isinstance(blob, dict) and bool(blob.get("judge"))
    if not isinstance(cases, list) or not cases:
        return ["evals 必须是非空数组或包含非空 evals 数组的对象"]
    ids = set()
    for index, case in enumerate(cases):
        label = f"evals[{index}]"
        if not isinstance(case, dict):
            errors.append(f"{label} 必须是对象")
            continue
        eid = case.get("id")
        if not isinstance(eid, (str, int)) or isinstance(eid, bool) or not str(eid).strip():
            errors.append(f"{label} 缺少有效 id")
        elif str(eid) in ids:
            errors.append(f"{label} id 重复：{eid}")
        else:
            ids.add(str(eid))
        if not isinstance(case.get("prompt"), str) or not case["prompt"].strip():
            errors.append(f"{label} 缺少非空 prompt")
        meaningful = False
        for key in ("must_do", "must_not_do", "expectations", "assertions"):
            if key in case:
                value = case[key]
                if not isinstance(value, list) or any(not isinstance(v, str) or not v.strip() for v in value):
                    errors.append(f"{label}.{key} 必须是非空字符串组成的数组")
                elif value:
                    meaningful = True
        for key in ("expected_behavior_change", "expected_output"):
            if key in case:
                value = case[key]
                if not isinstance(value, str) or not value.strip():
                    errors.append(f"{label}.{key} 必须是非空字符串")
                else:
                    meaningful = True
        if not meaningful and not judged_externally:
            errors.append(f"{label} 缺少可观察的验收判据")
        if "files" in case:
            files = case["files"]
            if not isinstance(files, list) or any(not isinstance(f, str) or not f.strip() for f in files):
                errors.append(f"{label}.files 必须是路径字符串数组")
            else:
                for filename in files:
                    if filename.startswith("workspace:"):
                        # 显式声明「在 Skill 目录之外」的样本：只能人工核对，不能判死。
                        if warnings is not None:
                            warnings.append(f"{label} 样本在 Skill 之外，未核对：{filename}")
                        continue
                    if not any((base / filename).exists() for base in (path.parent, path.parent.parent)):
                        errors.append(f"{label} 样本不存在：{filename}")
    return errors


def _extract_cross_skill_link(doc_parent: Path, root: Path, target: str):
    """Return (other_skill, subpath) only when a relative link escapes `root` into another skill."""
    inside_parts = list(doc_parent.relative_to(root).parts)
    outside_parts = []
    up_count = 0
    for seg in PurePosixPath(target).parts:
        if seg in ("", "."):
            continue
        if seg == "..":
            if inside_parts:
                inside_parts.pop()
            elif outside_parts:
                outside_parts.pop()
            else:
                up_count += 1
        else:
            if up_count == 0:
                inside_parts.append(seg)
            else:
                outside_parts.append(seg)
    if up_count == 1 and len(outside_parts) >= 2:
        return outside_parts[0], "/".join(outside_parts[1:])
    if up_count == 2 and len(outside_parts) >= 3:
        return outside_parts[1], "/".join(outside_parts[2:])
    return None


def _forbidden_walk_root(candidate: Path) -> bool:
    try:
        resolved = candidate.resolve()
    except OSError:
        return True
    if resolved == resolved.parent or resolved.name.startswith("."):
        return True
    protected = set()
    for base in (Path.home(), Path(tempfile.gettempdir())):
        try:
            b = base.resolve()
            protected.add(b)
            protected.update(b.parents)
        except OSError:
            continue
    return resolved in protected


def _is_skill_monorepo(root: Path) -> bool:
    library = root.parent.parent
    if _forbidden_walk_root(library):
        return False
    if any((library / marker).exists() for marker in MONOREPO_MARKERS):
        return True
    return bool(CATEGORY_DIR_PATTERN.fullmatch(root.parent.name))


def _sibling_has_file(root: Path, skill_name: str, subpath: str) -> bool:
    """Only check a named sibling Skill inside a verified flat skills dir or skill monorepo."""
    if not skill_name or skill_name == root.name or not subpath:
        return False
    probe = Path(subpath.rstrip("."))
    flat_parent = root.parent
    if not _forbidden_walk_root(flat_parent) and (
        flat_parent.name == "skills" or (flat_parent / ".skills-library-manifest.json").is_file()
    ):
        cand = flat_parent / skill_name
        if cand != root and (cand / "SKILL.md").is_file() and (cand / probe).exists():
            return True
    if not _is_skill_monorepo(root):
        return False
    library = root.parent.parent
    try:
        groups = [g for g in library.iterdir() if g.is_dir() and not g.name.startswith((".", "_"))]
    except OSError:
        return False
    for group in groups:
        cand = group / skill_name
        try:
            if cand != root and (cand / "SKILL.md").is_file() and (cand / probe).exists():
                return True
        except OSError:
            continue
    return False


def lint_skill(skill_path, warnings=None):
    root = Path(skill_path).resolve()
    warnings = [] if warnings is None else warnings
    errors = []
    if not root.is_dir():
        return [f"Skill 目录不存在：{root}"]
    entry = root / "SKILL.md"
    if not entry.is_file():
        return ["缺少 SKILL.md"]
    try:
        text = entry.read_text(encoding="utf-8")
        fm = parse_frontmatter(text)
        name = fm.get("name")
        if not isinstance(name, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name) or len(name) > 64:
            errors.append("name 必须是 1–64 字符的 kebab-case 名称")
        elif name != root.name:
            errors.append("name 与目录名不一致")
        if not isinstance(fm.get("description"), str) or not fm["description"].strip():
            errors.append("description 必须是非空字符串")
    except (ValueError, OSError) as exc:
        errors.append(f"SKILL.md：{exc}")
    scan_roots = [root / name for name in ("references", "stages", "docs")]
    docs = [entry] + sorted(
        doc for scan_root in scan_roots if scan_root.is_dir() for doc in scan_root.rglob("*.md")
    )
    for doc in docs:
        if not active(doc, root) or doc.name == "maintenance-history.md":
            continue
        # 历史记录里的路径只解释当时怎么做的，不是现行引用，扫进来全是噪声。
        if "history" in doc.relative_to(root).parts:
            continue
        try:
            content = doc.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            errors.append(f"无法读取 {doc.relative_to(root)}：{exc}")
            continue
        if PLACEHOLDER.search(content):
            errors.append(f"{doc.relative_to(root)} 有未填写的骨架标记")
        missing = set()
        for target, conventional in references(content):
            if not target:
                continue
            if not conventional:
                cross = _extract_cross_skill_link(doc.parent, root, target)
                if cross and _sibling_has_file(root, cross[0], cross[1]):
                    # 显式跨 Skill 引用（如 review-core、fact-check 等公共件）记为人工复核提示。
                    warnings.append(f"{doc.relative_to(root)} 引用的 {target} 不在本 Skill，属 {cross[0]}")
                    continue
            # Markdown links are relative to their document; bare conventional paths are Skill-root-relative.
            resolved = (root if conventional else doc.parent) / target
            if resolved.exists():
                continue
            if conventional:
                warnings.append(f"{doc.relative_to(root)} 代码中的路径需核对（可能是示例或外部路径）：{target}")
            else:
                missing.add(target)
        for other_skill, subpath in CROSS_SKILL_PATTERN.findall(content):
            clean_sub = subpath.rstrip(".")
            if _sibling_has_file(root, other_skill, clean_sub):
                warnings.append(f"{doc.relative_to(root)} 引用的 {other_skill}/{clean_sub} 不在本 Skill，属 {other_skill}")
        errors.extend(f"{doc.relative_to(root)} 本地引用不存在：{ref}" for ref in sorted(missing))
    for script in sorted(root.rglob("*.py")):
        if not active(script, root):
            continue
        try:
            compile(script.read_bytes(), str(script), "exec")
        except (SyntaxError, ValueError, OSError) as exc:
            errors.append(f"{script.relative_to(root)} 语法检查失败：{exc}")
    eval_file = root / "evals/evals.json"
    if eval_file.is_file():
        errors.extend(check_evals(eval_file, warnings))
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", help="Skill 根目录；退出码 0=结构项通过，1=发现错误，2=缺少依赖")
    args = parser.parse_args()
    warnings = []
    try:
        errors = lint_skill(args.path, warnings)
    except ModuleNotFoundError as exc:
        if exc.name != "yaml":
            raise
        print("ERROR: 缺少 PyYAML；请在所用 Python 环境中安装 requirements.txt 中的依赖。", file=sys.stderr)
        return 2
    for warning in sorted(set(warnings)):
        print(f"REVIEW: {warning}")
    for error in errors:
        print(f"ERROR: {error}")
    if errors:
        print(f"结构检查未通过：{len(errors)} 项错误。")
        return 1
    if warnings:
        print(f"静态检查未发现确定错误；{len(set(warnings))} 处路径需要人工核对。")
    else:
        print("所检查的静态结构项通过。")
    print("未执行脚本，也未验证架构与业务效果。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
