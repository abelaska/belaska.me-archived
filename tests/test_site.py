from html.parser import HTMLParser
from pathlib import Path
import re
import unittest
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "index.html"
FAVICON = ROOT / "favicon.svg"
STYLES = ROOT / "styles.css"
VERCELIGNORE = ROOT / ".vercelignore"


def relative_luminance(hex_color):
    channels = [int(hex_color[index:index + 2], 16) / 255 for index in (1, 3, 5)]
    linear = [
        channel / 12.92
        if channel <= 0.04045
        else ((channel + 0.055) / 1.055) ** 2.4
        for channel in channels
    ]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast_ratio(first, second):
    lighter = max(relative_luminance(first), relative_luminance(second))
    darker = min(relative_luminance(first), relative_luminance(second))
    return (lighter + 0.05) / (darker + 0.05)


class DocumentProbe(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.start_tags = []
        self.elements = []
        self.text_chunks = []
        self.links = []
        self.meta = {}
        self.rel_links = {}
        self.html_lang = None
        self.charset = None
        self.title_chunks = []
        self._in_title = False
        self._active_link = None

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        self.start_tags.append(tag)
        self.elements.append((tag, attributes))

        if tag == "html":
            self.html_lang = attributes.get("lang")
        elif tag == "title":
            self._in_title = True
        elif tag == "meta":
            if attributes.get("charset"):
                self.charset = attributes["charset"]
            key = attributes.get("name") or attributes.get("property")
            if key:
                self.meta[key] = attributes.get("content")
        elif tag == "link":
            relation = attributes.get("rel")
            if relation:
                self.rel_links[relation] = attributes.get("href")
        elif tag == "a":
            self._active_link = {
                "href": attributes.get("href"),
                "target": attributes.get("target"),
                "text": [],
            }

    def handle_data(self, data):
        self.text_chunks.append(data)
        if self._in_title:
            self.title_chunks.append(data)
        if self._active_link is not None:
            self._active_link["text"].append(data)

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        elif tag == "a" and self._active_link is not None:
            label = " ".join("".join(self._active_link["text"]).split())
            self.links.append(
                (self._active_link["href"], label, self._active_link["target"])
            )
            self._active_link = None


class SiteMarkupTests(unittest.TestCase):
    def test_vercel_payload_excludes_nonproduction_directories(self):
        self.assertTrue(VERCELIGNORE.exists(), ".vercelignore must exist")
        entries = {
            line.strip().rstrip("/")
            for line in VERCELIGNORE.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.lstrip().startswith("#")
        }
        self.assertTrue(
            {
                ".claude",
                ".codex",
                ".remember",
                ".superpowers",
                ".worktrees",
                "docs",
                "tests",
            }.issubset(entries)
        )

    def load_styles(self):
        self.assertTrue(STYLES.exists(), "styles.css must exist")
        return STYLES.read_text(encoding="utf-8").lower()

    def test_css_uses_exact_approved_palette_with_aa_contrast(self):
        css = self.load_styles()
        expected = {
            "background": "#f4ede5",
            "foreground": "#2a1d18",
            "muted": "#725b50",
            "accent": "#963f25",
        }

        actual = {}
        for name, value in expected.items():
            match = re.search(rf"--{name}:\s*(#[0-9a-f]{{6}})", css)
            self.assertIsNotNone(match, f"missing --{name} CSS variable")
            actual[name] = match.group(1)
            self.assertEqual(actual[name], value)

        for name in ("foreground", "muted", "accent"):
            self.assertGreaterEqual(
                contrast_ratio(actual[name], actual["background"]),
                4.5,
                f"{name} must meet WCAG AA against the background",
            )

    def test_css_contains_layout_focus_and_mobile_contracts(self):
        css = self.load_styles()
        for requirement in (
            "min-height: 100svh",
            "place-items: center",
            ".profile",
            ".signature",
            ".links",
            "a:focus-visible",
            "@media (max-width: 30rem)",
        ):
            self.assertIn(requirement, css)

        for forbidden in ("@import", "url(", "transition:", "animation:", "prefers-color-scheme"):
            self.assertNotIn(forbidden, css)

    def load_document(self):
        self.assertTrue(INDEX.exists(), "index.html must exist")
        source = INDEX.read_text(encoding="utf-8")
        probe = DocumentProbe()
        probe.feed(source)
        probe.close()
        return source, probe

    def test_required_copy_and_semantic_hierarchy(self):
        source, probe = self.load_document()

        for tag in ("main", "h1", "p", "hr", "nav"):
            self.assertIn(tag, probe.start_tags)

        self.assertTrue(
            any(
                tag == "hr" and attributes.get("aria-hidden") == "true"
                for tag, attributes in probe.elements
            )
        )
        self.assertTrue(
            any(
                tag == "nav" and attributes.get("aria-label") == "Contact and profiles"
                for tag, attributes in probe.elements
            )
        )

        expected_copy = [
            "Alois Bělaška",
            "Software architect · backend engineer · product builder",
            "How hard can it be?",
        ]
        positions = [source.index(value) for value in expected_copy]
        self.assertEqual(positions, sorted(positions))

    def test_contact_links_are_exact_and_ordered(self):
        _, probe = self.load_document()
        self.assertEqual(
            probe.links,
            [
                ("mailto:alois@belaska.me", "Email", None),
                ("https://github.com/abelaska", "GitHub", None),
                ("https://www.linkedin.com/in/aloisbelaska", "LinkedIn", None),
            ],
        )

    def test_metadata_and_local_assets_are_exact(self):
        _, probe = self.load_document()
        self.assertEqual(probe.html_lang, "en")
        self.assertEqual(probe.charset, "utf-8")
        self.assertEqual("".join(probe.title_chunks).strip(), "Alois Bělaška")
        self.assertEqual(probe.meta["viewport"], "width=device-width, initial-scale=1")
        self.assertEqual(
            probe.meta["description"],
            "Software architect, backend engineer, and product builder.",
        )
        self.assertEqual(probe.meta["theme-color"], "#f4ede5")
        self.assertEqual(probe.meta["og:title"], "Alois Bělaška")
        self.assertEqual(
            probe.meta["og:description"],
            "Software architect, backend engineer, and product builder.",
        )
        self.assertEqual(probe.meta["og:url"], "https://belaska.me/")
        self.assertEqual(probe.meta["og:type"], "website")
        self.assertEqual(probe.rel_links["canonical"], "https://belaska.me/")
        self.assertEqual(probe.rel_links["stylesheet"], "/styles.css")
        self.assertEqual(probe.rel_links["icon"], "/favicon.svg")
        self.assertNotIn("script", probe.start_tags)

    def test_favicon_is_valid_self_contained_svg(self):
        self.assertTrue(FAVICON.exists(), "favicon.svg must exist")
        root = ET.parse(FAVICON).getroot()
        self.assertTrue(root.tag.endswith("svg"))
        source = FAVICON.read_text(encoding="utf-8").lower()
        self.assertIn("#963f25", source)
        self.assertIn("#f4ede5", source)
        self.assertNotIn("href=", source)


if __name__ == "__main__":
    unittest.main()
