import sys
import unittest
from pathlib import Path
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sitelib import ROOT, load_page, png_size, tracked_files  # noqa: E402

PAGES = ("index.html", "404.html")


def local_target(ref):
    """Map a local href/src to a repo path, or None for external or anchor refs."""
    parsed = urlparse(ref)
    if parsed.scheme or parsed.netloc or not parsed.path:
        return None
    return (ROOT / parsed.path.lstrip("/")).resolve()


class BridgePageIsNotAnAppTest(unittest.TestCase):
    """The page only points to the real app, so it must not offer to be installed."""

    def test_no_manifest_file(self):
        self.assertFalse((ROOT / "manifest.json").exists())

    def test_pages_do_not_link_a_manifest(self):
        for name in PAGES:
            if (ROOT / name).exists():
                self.assertEqual(load_page(name).find("link", rel="manifest"), [], name)

    def test_no_stale_app_icons_or_splash_assets(self):
        for name in ("icons", "splash"):
            self.assertFalse((ROOT / name).exists(), f"{name}/ is back")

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
        reachable = {ROOT / "index.html", ROOT / "404.html"}
        for name in PAGES:
            if (ROOT / name).exists():
                for _tag, ref in load_page(name).references():
                    target = local_target(ref)
                    if target is not None:
                        reachable.add(target)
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
