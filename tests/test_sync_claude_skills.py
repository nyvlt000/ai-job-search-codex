import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "tools" / "sync_claude_skills.py"

PORTAL = """---
name: demo-search
version: 1.0.0
description: >
  Search demo portal.
  Second line.
context: fork
enabled: false  # toggle
allowed-tools: Bash(bun run .agents/skills/demo-search/cli/src/cli.ts *)
---

# Demo
"""


class SyncClaudeSkillsTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        (self.root / "tools").mkdir()
        shutil.copy(SCRIPT, self.root / "tools" / "sync_claude_skills.py")
        src = self.root / ".agents" / "skills" / "demo-search" / "SKILL.md"
        src.parent.mkdir(parents=True)
        src.write_text(PORTAL, encoding="utf-8")
        self.wrapper = self.root / ".claude" / "skills" / "demo-search" / "SKILL.md"

    def run_script(self, *args):
        return subprocess.run(
            [sys.executable, str(self.root / "tools" / "sync_claude_skills.py"), *args],
            capture_output=True,
            text=True,
        )

    def test_check_fails_when_wrapper_missing(self):
        self.assertEqual(self.run_script("--check").returncode, 1)

    def test_generates_wrapper_with_copied_frontmatter(self):
        self.assertEqual(self.run_script().returncode, 0)
        text = self.wrapper.read_text(encoding="utf-8")
        self.assertIn("name: demo-search", text)
        self.assertIn("  Second line.", text)
        self.assertIn("context: fork", text)
        self.assertIn("allowed-tools: Bash(bun run .agents/skills/demo-search/cli/src/cli.ts *)", text)
        self.assertNotIn("enabled:", text)
        self.assertNotIn("version:", text)
        self.assertIn(".agents/skills/demo-search/SKILL.md", text)
        self.assertEqual(self.run_script("--check").returncode, 0)

    def test_does_not_overwrite_hand_written_skill(self):
        self.wrapper.parent.mkdir(parents=True)
        self.wrapper.write_text("---\nname: demo-search\ndescription: mine\n---\n", encoding="utf-8")
        self.assertEqual(self.run_script().returncode, 1)
        self.assertIn("description: mine", self.wrapper.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
