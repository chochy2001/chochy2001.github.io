import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sitelib import ROOT  # noqa: E402


class RepoFilesTest(unittest.TestCase):
    def test_jekyll_is_disabled(self):
        self.assertTrue((ROOT / ".nojekyll").is_file())

    def test_readme_names_the_canonical_domains(self):
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        for needle in (
            "https://app.formulaeapps.com/",
            "https://formulaeapps.com/",
            "Neovim-Vim_Configuration",
        ):
            self.assertIn(needle, text)

    def test_readme_paths_exist(self):
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        listed = re.findall(r"`((?:[\w.-]+/)*[\w.-]+\.(?:html|json|png|yml|py|md))`", text)
        self.assertTrue(listed, "README lists no files")
        for path in listed:
            self.assertTrue((ROOT / path).exists(), f"README mentions missing {path}")

    def test_ci_runs_this_suite_on_pull_requests_and_main(self):
        workflows = list((ROOT / ".github" / "workflows").glob("*.yml"))
        self.assertTrue(workflows, "no workflow")
        text = "\n".join(w.read_text(encoding="utf-8") for w in workflows)
        self.assertIn("pull_request:", text)
        self.assertIn("unittest discover -s tests", text)


if __name__ == "__main__":
    unittest.main()
