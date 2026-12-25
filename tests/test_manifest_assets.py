import re
import sys
import unittest
from pathlib import Path
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sitelib import ROOT, Page, load_manifest, load_page, png_size, tracked_files  # noqa: E402

HEX = re.compile(r"^#[0-9a-fA-F]{6}$")
PAGES = ("index.html", "404.html")


def local_target(ref):
    """Map a local href/src to a repo path, or None for external or anchor refs."""
    parsed = urlparse(ref)
    if parsed.scheme or parsed.netloc or not parsed.path:
        return None
    return (ROOT / parsed.path.lstrip("/")).resolve()


class ManifestTest(unittest.TestCase):
    def test_manifest_has_real_colors_and_name(self):
        m = load_manifest()
        self.assertRegex(m["background_color"], HEX)
        self.assertRegex(m["theme_color"], HEX)
        self.assertNotEqual(m["name"], "formulae_calculo_pro")
        self.assertNotIn(b"\r", (ROOT / "manifest.json").read_bytes())

    def test_manifest_icons_exist_with_declared_size(self):
        for icon in load_manifest()["icons"]:
            path = ROOT / icon["src"]
            self.assertTrue(path.is_file(), f"missing {icon['src']}")
            w, h = (int(n) for n in icon["sizes"].split("x"))
            self.assertEqual(png_size(path), (w, h), icon["src"])

    def test_favicon_is_at_least_32px(self):
        w, h = png_size(ROOT / "favicon.png")
        self.assertGreaterEqual(min(w, h), 32)


class ReferenceTest(unittest.TestCase):
    def test_every_local_reference_resolves(self):
        for name in PAGES:
            if not (ROOT / name).exists():
                continue
            for tag, ref in load_page(name).references():
                target = local_target(ref)
                if target is not None:
                    self.assertTrue(target.exists(), f"{name}: {tag} -> {ref}")

    def test_no_orphan_static_assets(self):
        reachable = {ROOT / "index.html", ROOT / "404.html", ROOT / "manifest.json"}
        for name in PAGES:
            if (ROOT / name).exists():
                for _tag, ref in load_page(name).references():
                    target = local_target(ref)
                    if target is not None:
                        reachable.add(target)
        for icon in load_manifest()["icons"]:
            reachable.add((ROOT / icon["src"]).resolve())
        assets = [
            f for f in tracked_files()
            if f.split("/")[0] not in ("tests", ".github")
            and not f.startswith(".")
            and f not in ("README.md", "version.json")
        ]
        orphans = [f for f in assets if (ROOT / f).resolve() not in reachable]
        self.assertEqual(orphans, [], "files nothing references")


if __name__ == "__main__":
    unittest.main()
