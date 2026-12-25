"""Shared helpers for the static site contract tests (standard library only)."""
import json
import struct
import subprocess
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def png_size(path):
    data = Path(path).read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", f"{path} is not a PNG"
    return struct.unpack(">II", data[16:24])


class Page(HTMLParser):
    """Collects the tags a browser would act on."""

    def __init__(self, text):
        super().__init__()
        self.tags = []
        self.title = ""
        self._in_title = False
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))
        if tag == "title":
            self._in_title = True

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._in_title:
            self.title += data

    def find(self, tag, **attrs):
        return [
            a for t, a in self.tags
            if t == tag and all(a.get(k) == v for k, v in attrs.items())
        ]

    def meta(self, name):
        found = self.find("meta", name=name)
        return found[0].get("content") if found else None

    def references(self):
        out = []
        for tag, a in self.tags:
            for key in ("href", "src"):
                if key in a:
                    out.append((tag, a[key]))
        return out


def load_page(name):
    return Page((ROOT / name).read_text(encoding="utf-8"))


def load_manifest():
    return json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))


def tracked_files():
    out = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard"], cwd=ROOT, check=True, capture_output=True, text=True
    ).stdout
    return [line for line in out.splitlines() if line]
