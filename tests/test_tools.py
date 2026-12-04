"""Behavior checks using disposable projects; never modifies installed user skills."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
CATALOG = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
DEFAULT_IDS = {entry["id"] for entry in CATALOG["skills"] if entry["default"]}
LAYOUTS = {"codex": ".agents/skills", "claude": ".claude/skills", "opencode": ".opencode/skills"}


class InstallerTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="project-skills-test-")
        self.addCleanup(self.temporary.cleanup)
        self.project = Path(self.temporary.name)

    def install(self, tool="codex", *extra):
        return subprocess.run(
            [sys.executable, str(ROOT / "tools/install.py"), tool, "--project", str(self.project), *extra],
            capture_output=True, text=True, encoding="utf-8",
        )

    def test_full_install_has_all_resources_and_reinstall_preserves_files(self):
        for tool, layout in LAYOUTS.items():
            with self.subTest(tool=tool):
                result = self.install(tool)
                self.assertEqual(result.returncode, 0, result.stderr)
                target = self.project / layout
                self.assertEqual({p.parent.name for p in target.glob("*/SKILL.md")}, DEFAULT_IDS)
                for entry in CATALOG["skills"]:
                    if not entry["default"]:
                        continue
                    source = (ROOT / entry["path"]).parent
                    for resource in source.rglob("*"):
                        if resource.is_file():
                            self.assertEqual((target / entry["id"] / resource.relative_to(source)).read_bytes(),
                                             resource.read_bytes())
                before = {str(p): p.stat().st_mtime_ns for p in target.rglob("*") if p.is_file()}
                self.assertEqual(self.install(tool).returncode, 0)
                after = {str(p): p.stat().st_mtime_ns for p in target.rglob("*") if p.is_file()}
                self.assertEqual(before, after)

    def test_dry_run_writes_nothing(self):
        result = self.install("codex", "--dry-run")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(list(self.project.iterdir()), [])

    def test_conflict_preserves_user_copy_and_prevents_partial_install(self):
        self.assertEqual(self.install("codex", "--only", "project-delivery").returncode, 0)
        target = self.project / LAYOUTS["codex"]
        modified = target / "project-delivery/SKILL.md"
        modified.write_text("Local user customization\n", encoding="utf-8")
        result = self.install()
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(modified.read_text(encoding="utf-8"), "Local user customization\n")
        self.assertEqual({p.name for p in target.iterdir()}, {"project-delivery"})

    def test_unknown_selection_writes_nothing(self):
        result = self.install("codex", "--only", "does-not-exist")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(list(self.project.iterdir()), [])

    def test_optional_upstream_is_selected_explicitly(self):
        result = self.install("codex", "--only", "openspec-apply-change")
        self.assertEqual(result.returncode, 0, result.stderr)
        target = self.project / LAYOUTS["codex"]
        self.assertEqual({p.name for p in target.iterdir()}, {"openspec-apply-change"})
        self.assertTrue((target / "openspec-apply-change/LICENSE").is_file())


class PublicFileChecks(unittest.TestCase):
    def test_detects_location_without_returning_sensitive_value(self):
        spec = importlib.util.spec_from_file_location("public_check", ROOT / "tools/check_public.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        fake_value = "ghp_" + "a" * 36
        result = module.findings("sample.md", fake_value)
        self.assertEqual(result, [("sample.md", 1, "GitHub token")])
        self.assertNotIn(fake_value, repr(result))
        self.assertEqual(module.findings("sample.md", "hello@example.com"), [])
        local_path = "/" + "home/" + "sample/projects"
        self.assertTrue(module.findings("sample.md", local_path))


if __name__ == "__main__":
    unittest.main()
