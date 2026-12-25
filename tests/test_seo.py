import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sitelib import ROOT, load_page  # noqa: E402

APP = "https://app.formulaeapps.com/"
SITE = "https://formulaeapps.com/"


class IndexMetaTest(unittest.TestCase):
    def test_index_is_not_indexed_but_links_are_followed(self):
        self.assertEqual(load_page("index.html").meta("robots"), "noindex, follow")

    def test_index_has_a_description(self):
        text = load_page("index.html").meta("description")
        self.assertTrue(text and len(text) >= 30, text)

    def test_no_site_wide_robots_txt(self):
        # The origin also serves project pages such as /Neovim-Vim_Configuration/.
        self.assertFalse((ROOT / "robots.txt").exists())


class NotFoundPageTest(unittest.TestCase):
    def setUp(self):
        self.assertTrue((ROOT / "404.html").is_file(), "404.html is missing")
        self.page = load_page("404.html")

    def test_is_spanish_and_titled(self):
        self.assertEqual(self.page.find("html")[0].get("lang"), "es")
        self.assertIn("Formulae Pro", self.page.title)

    def test_is_not_indexed(self):
        self.assertEqual(self.page.meta("robots"), "noindex, nofollow")
        self.assertTrue(self.page.meta("description"))

    def test_offers_a_way_out(self):
        hrefs = {a.get("href") for a in self.page.find("a")}
        self.assertIn(APP, hrefs)
        self.assertIn(SITE, hrefs)

    def test_assets_resolve_from_any_depth(self):
        # GitHub Pages serves this file for /a/b/c, so relative URLs would break.
        for tag, ref in self.page.references():
            if not ref.startswith(("https://", "#")):
                self.assertTrue(ref.startswith("/"), f"{tag} {ref} is relative")


if __name__ == "__main__":
    unittest.main()
