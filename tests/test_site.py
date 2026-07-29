from html.parser import HTMLParser
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "index.html"
FAVICON = ROOT / "favicon.svg"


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
