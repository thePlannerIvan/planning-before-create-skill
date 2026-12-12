"""Regression tests for observable scaffold and static-validator behavior."""
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("lint_skill", ROOT / "scripts/lint_skill.py")
lint = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lint)


class ToolsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.skill = self.base / "sample"
        self.skill.mkdir()
        self.write("SKILL.md", "---\nname: sample\ndescription: Sample capability\n---\n# Sample\n")

    def write(self, name, text):
        path = self.skill / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def check(self):
        return lint.lint_skill(self.skill)

    def scaffold(self, name="new-skill", desc="Description: with colon\nand newline"):
        return subprocess.run([sys.executable, "-B", str(ROOT / "scripts/scaffold_skill.py"),
                               "--name", name, "--desc", desc,
                               "--target-dir", str(self.base / name)], capture_output=True, text=True)

    def test_minimal_skill_is_valid(self):
        self.assertEqual(self.check(), [])

    def test_scaffold_only_creates_entry_and_roundtrips_description(self):
        self.assertEqual(self.scaffold().returncode, 0)
        out = self.base / "new-skill"
        self.assertEqual([x.name for x in out.iterdir()], ["SKILL.md"])
        fm = lint.parse_frontmatter((out / "SKILL.md").read_text())
        self.assertEqual(fm["description"], "Description: with colon\nand newline")
        self.assertTrue(any("骨架标记" in e for e in lint.lint_skill(out)))

    def test_scaffold_defaults_to_cwd_child_without_private_library_prefix(self):
        res = subprocess.run(
            [
                sys.executable,
                "-B",
                str(ROOT / "scripts/scaffold_skill.py"),
                "--name",
                "cwd-skill",
                "--desc",
                "Created in current directory",
            ],
            cwd=str(self.base),
            capture_output=True,
            text=True,
        )
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertTrue((self.base / "cwd-skill" / "SKILL.md").is_file())
        self.assertFalse((self.base / "02-skills-library").exists())
        self.assertNotIn("02-skills-library", (ROOT / "scripts/scaffold_skill.py").read_text(encoding="utf-8"))

    def test_existing_directory_is_preserved_without_prompt(self):
        before = (self.skill / "SKILL.md").read_bytes()
        self.assertNotEqual(self.scaffold("sample").returncode, 0)
        self.assertEqual(before, (self.skill / "SKILL.md").read_bytes())

    def test_invalid_name_creates_nothing(self):
        self.assertNotEqual(self.scaffold("Bad_Name").returncode, 0)
        self.assertFalse((self.base / "Bad_Name").exists())

    def test_malformed_yaml_fails(self):
        self.write("SKILL.md", "---\nname: sample\ndescription: [unclosed\n---\n")
        self.assertTrue(any("YAML" in e for e in self.check()))

    def test_folded_yaml_works(self):
        self.write("SKILL.md", "---\nname: sample\ndescription: >-\n  Useful capability\n  for a real task\n---\n")
        self.assertEqual(self.check(), [])

    def test_name_mismatch_fails(self):
        self.write("SKILL.md", "---\nname: wrong\ndescription: useful\n---\n")
        self.assertTrue(any("目录名" in e for e in self.check()))

    def test_sibling_file_cannot_satisfy_local_reference(self):
        sibling = self.base / "sibling/references/missing.md"
        sibling.parent.mkdir(parents=True)
        sibling.write_text("not local")
        with (self.skill / "SKILL.md").open("a") as out:
            out.write("Read [guide](references/missing.md).\n")
        self.assertTrue(any("missing.md" in e for e in self.check()))

    def test_monorepo_sibling_cannot_downgrade_broken_local_markdown_links(self):
        monorepo = self.base / "monorepo"
        (monorepo / "GLOSSARY-MAP.md").parent.mkdir(parents=True)
        (monorepo / "GLOSSARY-MAP.md").write_text("# Map\n", encoding="utf-8")

        sib = monorepo / "00-system" / "planners-fact-check"
        (sib / "references").mkdir(parents=True)
        (sib / "SKILL.md").write_text(
            "---\nname: planners-fact-check\ndescription: Fact check\n---\n# Fact Check\n",
            encoding="utf-8",
        )
        (sib / "GLOSSARY.md").write_text("# Glossary\n", encoding="utf-8")
        (sib / "references" / "shared.md").write_text("# Shared\n", encoding="utf-8")

        cur = monorepo / "06-agent-productivity" / "my-skill"
        cur.mkdir(parents=True)
        (cur / "SKILL.md").write_text(
            "---\nname: my-skill\ndescription: Local skill\n---\n# My Skill\n"
            "See [词表](GLOSSARY.md) and [参考](references/shared.md).\n",
            encoding="utf-8",
        )
        warnings = []
        errors = lint.lint_skill(cur, warnings)
        self.assertTrue(any("GLOSSARY.md" in e for e in errors), f"Expected GLOSSARY.md error, got errors={errors}, warnings={warnings}")
        self.assertTrue(any("references/shared.md" in e for e in errors), f"Expected references/shared.md error, got errors={errors}, warnings={warnings}")
        self.assertFalse(any("planners-fact-check" in w for w in warnings), warnings)

        # Explicit cross-skill pointer naming the sibling skill DOES emit REVIEW warning instead of error
        (cur / "SKILL.md").write_text(
            "---\nname: my-skill\ndescription: Local skill\n---\n# My Skill\n"
            "See [核查词表](../planners-fact-check/GLOSSARY.md).\n",
            encoding="utf-8",
        )
        warnings = []
        errors = lint.lint_skill(cur, warnings)
        self.assertEqual(errors, [])
        self.assertTrue(any("planners-fact-check" in w for w in warnings), warnings)

    def test_standalone_skill_never_walks_unmarked_grandparent_directory(self):
        fake_home = self.base / "fake-home"
        solo = fake_home / "projects" / "solo-skill"
        (fake_home / "unrelated-repo" / "sub").mkdir(parents=True)
        (fake_home / "unrelated-repo" / "sub" / "SKILL.md").write_text(
            "---\nname: sub\ndescription: sub\n---\n", encoding="utf-8"
        )
        solo.mkdir(parents=True)
        (solo / "SKILL.md").write_text(
            "---\nname: solo-skill\ndescription: Solo\n---\n# Solo\n"
            "Broken [other](../sub/SKILL.md).\n",
            encoding="utf-8",
        )
        orig_iterdir = Path.iterdir
        walked = []

        def spy_iterdir(p):
            walked.append(p.resolve())
            return orig_iterdir(p)

        from unittest import mock
        with mock.patch.object(Path, "iterdir", spy_iterdir):
            warnings = []
            errors = lint.lint_skill(solo, warnings)
        self.assertNotIn(fake_home.resolve(), walked)
        self.assertTrue(any("../sub/SKILL.md" in e for e in errors), errors)

    def test_explicit_external_skill_path_is_not_treated_as_local(self):
        with (self.skill / "SKILL.md").open("a") as out:
            out.write("Use `other-skill/scripts/action.py` when installed.\n")
        self.assertEqual(self.check(), [])

    def test_missing_code_example_is_flagged_without_claiming_it_exists(self):
        with (self.skill / "SKILL.md").open("a") as out:
            out.write("For example, `assets/example.png`.\n")
        warnings = []
        self.assertEqual(lint.lint_skill(self.skill, warnings), [])
        self.assertTrue(any("assets/example.png" in w for w in warnings))

    def test_relative_markdown_links_resolve_from_document(self):
        self.write("references/guide.md", "Read [detail](detail.md).")
        self.write("references/detail.md", "A detail.")
        self.assertEqual(self.check(), [])
        (self.skill / "references/detail.md").unlink()
        self.assertTrue(any("detail.md" in e for e in self.check()))

    def test_code_fences_and_inline_code_markdown_links_are_ignored(self):
        self.write(
            "SKILL.md",
            "---\nname: sample\ndescription: Sample capability\n---\n# Sample\n"
            "Inline example `[example](nonexistent-inline.md)` and ``![img](nonexistent-inline.png)``.\n\n"
            "```markdown\n"
            "[fenced link](nonexistent-fenced.md)\n"
            "![fenced image](nonexistent-fenced.png)\n"
            "```\n\n"
            "~~~\n"
            "[tilde link](nonexistent-tilde.md)\n"
            "~~~\n",
        )
        self.assertEqual(self.check(), [])

    def test_local_image_links_and_query_or_title_targets_are_validated(self):
        self.write("references/guide.md", "# Guide\n")
        self.write("assets/diagram.png", "PNG")
        self.write("assets/with space.png", "PNG")
        self.write(
            "SKILL.md",
            "---\nname: sample\ndescription: Sample capability\n---\n# Sample\n"
            "Read [guide](references/guide.md?version=2#top \"Guide Title\").\n"
            "See ![diagram](assets/diagram.png?raw=1 'Diagram') and ![](<assets/with space.png> \"Spaced\").\n"
            "Missing ![broken](assets/missing-image.png).\n",
        )
        errors = self.check()
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("assets/missing-image.png", errors[0])

    def test_self_repo_passes_lint_and_terminology_hygiene(self):
        warnings = []
        self.assertEqual(lint.lint_skill(ROOT, warnings), [])
        forbidden = ("source-index", "工程护栏", "模块边界", "工具边界", "02-skills-library", "审阅页")
        for rel in (
            "SKILL.md",
            "README.md",
            "references/skill-architecture.md",
            "references/continuous-iteration.md",
            "scripts/lint_skill.py",
            "scripts/scaffold_skill.py",
            "evals/evals.json",
        ):
            text = (ROOT / rel).read_text(encoding="utf-8")
            for bad in forbidden:
                self.assertNotIn(bad, text, f"{rel} still contains forbidden term {bad!r}")

    def test_python_is_never_executed_even_with_guard(self):
        marker = self.base / "marker"
        self.write("scripts/probe.py", "from pathlib import Path\nPath(" + repr(str(marker))
                   + ").write_text('executed')\nif __name__ == '__main__':\n    pass\n")
        self.assertEqual(self.check(), [])
        self.assertFalse(marker.exists())
        self.assertFalse(list(self.skill.rglob("*.pyc")))

    def test_nested_python_syntax_is_checked(self):
        self.write("helpers/nested/bad.py", "def broken(\n")
        self.assertTrue(any("bad.py" in e for e in self.check()))

    def test_archived_code_is_excluded(self):
        self.write("archive/old.py", "def broken(\n")
        self.assertEqual(self.check(), [])

    def test_bad_eval_shapes_report_errors_without_crashing(self):
        for blob in [None, 1, True, "text", [], [None], {"evals": [1]}, {"evals": [{"id": []}]}]:
            with self.subTest(blob=blob):
                self.write("evals/evals.json", json.dumps(blob))
                self.assertTrue(self.check())

    def test_eval_routes_are_domain_specific(self):
        self.write("evals/evals.json", json.dumps({"evals": [{"id": "one", "prompt": "Do task",
                   "route_expected": "audio-repair", "expectations": ["Output plays correctly"]}]}))
        self.assertEqual(self.check(), [])

    def test_skill_root_relative_eval_files_are_supported(self):
        self.write("evals/evals.json", json.dumps([{"id": "one", "prompt": "Do task",
                   "must_do": ["Result"], "files": ["SKILL.md"]}]))
        self.assertEqual(self.check(), [])

    def test_route_only_is_not_acceptance_criteria(self):
        self.write("evals/evals.json", json.dumps([{"id": "one", "prompt": "Do task", "route_expected": "create"}]))
        self.assertTrue(any("判据" in e for e in self.check()))

    def test_duplicate_ids_and_missing_fixtures_fail(self):
        case = {"id": "one", "prompt": "Do task", "must_do": ["Result"], "files": ["fixtures/missing.md"]}
        self.write("evals/evals.json", json.dumps([case, case]))
        errors = self.check()
        self.assertTrue(any("重复" in e for e in errors))
        self.assertTrue(any("样本不存在" in e for e in errors))


if __name__ == "__main__":
    unittest.main()
