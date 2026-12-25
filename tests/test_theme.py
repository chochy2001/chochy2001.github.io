import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sitelib import ROOT, load_page  # noqa: E402

PAGES = ("index.html", "404.html")


def style_of(name):
    text = (ROOT / name).read_text(encoding="utf-8")
    return "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", text, re.S))


def blocks(css):
    """Yield (media, selector, body) for flat rules and one level of @media."""
    for m in re.finditer(r"@media\s*([^{]+)\{((?:[^{}]|\{[^{}]*\})*)\}", css):
        for r in re.finditer(r"([^{}]+)\{([^{}]*)\}", m.group(2)):
            yield m.group(1).strip(), r.group(1).strip(), r.group(2)
    flat = re.sub(r"@media\s*[^{]+\{(?:[^{}]|\{[^{}]*\})*\}", "", css)
    for r in re.finditer(r"([^{}]+)\{([^{}]*)\}", flat):
        yield None, r.group(1).strip(), r.group(2)


def decls(body):
    return {
        k.strip(): v.strip()
        for k, v in (d.split(":", 1) for d in body.split(";") if ":" in d)
    }


def theme_tokens(css, dark):
    """Tokens in effect for a scheme: base :root first, dark overrides after."""
    tokens = {}
    wanted = [None] + (["dark"] if dark else [])
    for layer in wanted:
        for media, selector, body in blocks(css):
            if selector != ":root":
                continue
            is_dark = media is not None and "prefers-color-scheme: dark" in media
            if (layer is None and media is None) or (layer == "dark" and is_dark):
                tokens.update({k: v for k, v in decls(body).items() if k.startswith("--")})
    return tokens


def luminance(hex_color):
    channels = [int(hex_color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast(a, b):
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def rule(css, selector):
    found = {}
    for media, sel, body in blocks(css):
        if media is None and selector in [s.strip() for s in sel.split(",")]:
            found.update(decls(body))
    return found


class ThemeTest(unittest.TestCase):
    def pages(self):
        return [n for n in PAGES if (ROOT / n).exists()]

    def test_canvas_and_text_are_opaque_in_both_schemes(self):
        for page in self.pages():
            css = style_of(page)
            for name in ("html", "body"):
                r = rule(css, name)
                self.assertIn("background-color", r, f"{page}: {name} has no background-color")
                self.assertIn("color", r, f"{page}: {name} has no color")
            for dark in (False, True):
                t = theme_tokens(css, dark)
                for token in ("--bg", "--fg", "--link", "--visited", "--focus"):
                    self.assertRegex(
                        t.get(token, ""), r"^#[0-9a-fA-F]{6}$", f"{page} dark={dark} {token}"
                    )

    def test_text_and_links_reach_wcag_aa(self):
        for page in self.pages():
            css = style_of(page)
            for dark in (False, True):
                t = theme_tokens(css, dark)
                for fg in ("--fg", "--link", "--visited"):
                    self.assertGreaterEqual(
                        contrast(t[fg], t["--bg"]), 4.5, f"{page} dark={dark} {fg}"
                    )
                self.assertGreaterEqual(
                    contrast(t["--focus"], t["--bg"]), 3.0, f"{page} dark={dark} focus"
                )

    def test_links_have_visible_keyboard_focus(self):
        for page in self.pages():
            css = style_of(page)
            r = rule(css, "a:focus-visible")
            self.assertTrue(r.get("outline", "").startswith("2px solid"), f"{page}: {r}")
            self.assertIn("outline-offset", r)
            self.assertIn("color", rule(css, "a:visited"))

    def test_links_are_touch_sized(self):
        for page in self.pages():
            self.assertEqual(rule(style_of(page), "a").get("min-height"), "44px", page)

    def test_secondary_links_point_to_official_site(self):
        hrefs = {a.get("href") for a in load_page("index.html").find("a")}
        for expected in (
            "https://app.formulaeapps.com/",
            "https://formulaeapps.com/",
            "https://formulaeapps.com/privacidad/",
            "https://formulaeapps.com/terminos/",
            "https://formulaeapps.com/soporte/",
        ):
            self.assertIn(expected, hrefs)

    def test_theme_color_meta_follows_scheme(self):
        for page in self.pages():
            metas = load_page(page).find("meta", name="theme-color")
            self.assertEqual(
                {m.get("media") for m in metas},
                {"(prefers-color-scheme: light)", "(prefers-color-scheme: dark)"},
                page,
            )


if __name__ == "__main__":
    unittest.main()
