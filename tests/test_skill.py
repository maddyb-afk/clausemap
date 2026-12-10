import re
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from install_skill import destination  # noqa: E402


class SkillPackagingTests(unittest.TestCase):
    def test_clausemap_skill_has_portable_frontmatter_and_no_two_clause_focus(self):
        text = (ROOT / "skills/clausemap/SKILL.md").read_text(encoding="utf-8")
        self.assertRegex(text, r"\A---\nname: clausemap\ndescription: .+\n---\n")
        self.assertIn("any registered", text)
        self.assertNotIn("termination and limitation", text.casefold())

    def test_platform_destinations_share_the_same_skill_name(self):
        codex = destination("codex", "project", ROOT, "clausemap")
        claude = destination("claude", "project", ROOT, "clausemap")
        self.assertEqual(codex.relative_to(ROOT), Path(".agents/skills/clausemap"))
        self.assertEqual(claude.relative_to(ROOT), Path(".claude/skills/clausemap"))


if __name__ == "__main__":
    unittest.main()
