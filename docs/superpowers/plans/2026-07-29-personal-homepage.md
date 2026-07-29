# Personal Homepage Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build and deploy a zero-dependency personal homepage for Alois Bělaška at `https://belaska.me/`.

**Architecture:** The site is a semantic static HTML document styled by one CSS file and identified by one SVG favicon. Standard-library Python tests enforce the copy, metadata, links, accessibility structure, palette, and deployment payload; Vercel serves only the three production assets from the repository root.

**Tech Stack:** HTML5, CSS, SVG, Python 3 standard library, Vercel CLI 58, Vercel personal scope `abelaska`

## Global Constraints

- Use the Vercel personal scope `abelaska`, not the `steadyfinch` team.
- Use Vercel project name `belaska-me` and production domain `belaska.me`.
- Production copy must be exactly `Alois Bělaška`, `Software architect · backend engineer · product builder`, and `How hard can it be?`.
- Contact destinations must be exactly `mailto:alois@belaska.me`, `https://github.com/abelaska`, and `https://www.linkedin.com/in/aloisbelaska`.
- Use the Quiet Signature hierarchy: name, professional descriptor, decorative rule, motto, then Email/GitHub/LinkedIn links.
- Use Copper & Linen colors exactly: background `#f4ede5`, primary text `#2a1d18`, secondary text `#725b50`, and link/focus accent `#963f25`.
- Use a single light palette with no automatic dark theme.
- Introduce no JavaScript, package manager, framework, runtime dependency, analytics, form, remote font, or third-party asset.
- Support keyboard interaction, WCAG AA text contrast, and viewport widths down to 320 pixels without horizontal scrolling.
- Preserve unrelated existing worktree changes; stage and commit only files named by each task.

## File Structure

- `index.html` — semantic page content, links, canonical metadata, and Open Graph metadata.
- `styles.css` — approved palette, centered responsive layout, typography, and interactive states.
- `favicon.svg` — self-contained Copper & Linen `A` monogram.
- `tests/test_site.py` — dependency-free structural, metadata, palette, contrast, and deployment-contract tests.
- `.vercelignore` — prevents design docs, tests, and local agent state from entering the deployment payload.

---

### Task 1: Semantic Homepage Content and Metadata

**Files:**

- Create: `tests/test_site.py`
- Create: `index.html`
- Create: `favicon.svg`

**Interfaces:**

- Consumes: The fixed content, URLs, hierarchy, and metadata from `docs/superpowers/specs/2026-07-29-personal-homepage-design.md`.
- Produces: A semantic document linked to `/styles.css` and `/favicon.svg`, plus a valid SVG asset. Task 2 supplies the referenced stylesheet.

- [ ] **Step 1: Write failing semantic, content, link, metadata, and favicon tests**

Create `tests/test_site.py` with:

```python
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
```

- [ ] **Step 2: Run the tests and verify the expected failure**

Run:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests/test_site.py -v
```

Expected: FAIL because `index.html` and `favicon.svg` do not exist.

- [ ] **Step 3: Implement the semantic HTML document**

Create `index.html` with:

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <meta name="description" content="Software architect, backend engineer, and product builder.">
    <meta name="theme-color" content="#f4ede5">

    <meta property="og:title" content="Alois Bělaška">
    <meta property="og:description" content="Software architect, backend engineer, and product builder.">
    <meta property="og:type" content="website">
    <meta property="og:url" content="https://belaska.me/">

    <title>Alois Bělaška</title>

    <link rel="canonical" href="https://belaska.me/">
    <link rel="icon" href="/favicon.svg" type="image/svg+xml">
    <link rel="stylesheet" href="/styles.css">
  </head>
  <body>
    <main class="profile">
      <h1>Alois Bělaška</h1>
      <p class="role">Software architect · backend engineer · product builder</p>

      <hr class="signature" aria-hidden="true">

      <p class="motto">How hard can it be?</p>

      <nav class="links" aria-label="Contact and profiles">
        <a href="mailto:alois@belaska.me">Email</a>
        <a href="https://github.com/abelaska">GitHub</a>
        <a href="https://www.linkedin.com/in/aloisbelaska">LinkedIn</a>
      </nav>
    </main>
  </body>
</html>
```

- [ ] **Step 4: Implement the self-contained favicon**

Create `favicon.svg` with:

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
  <rect width="64" height="64" rx="14" fill="#963f25"/>
  <path fill="#f4ede5" fill-rule="evenodd" d="M32 12 49 52h-8l-3.5-9h-11L23 52h-8l17-40Zm0 17-3 8h6l-3-8Z"/>
</svg>
```

- [ ] **Step 5: Run the semantic tests and verify they pass**

Run:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests/test_site.py -v
```

Expected: PASS, including the exact copy, metadata, link ordering, no-script check, and SVG validation.

- [ ] **Step 6: Commit the semantic page**

```bash
git add index.html favicon.svg tests/test_site.py
git commit -m "feat: add semantic personal homepage"
```

---

### Task 2: Copper & Linen Quiet Signature Styling

**Files:**

- Modify: `tests/test_site.py`
- Create: `styles.css`

**Interfaces:**

- Consumes: The classes `.profile`, `.role`, `.signature`, `.motto`, and `.links` from `index.html`.
- Produces: A centered, responsive Quiet Signature layout with exact palette variables and visible link focus states.

- [ ] **Step 1: Add failing CSS contract and contrast tests**

Add `import re` beside the existing imports, add `STYLES = ROOT / "styles.css"` beside the path constants, and add these helpers above `SiteMarkupTests`:

```python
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
```

Add these methods to `SiteMarkupTests`:

```python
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
```

- [ ] **Step 2: Run the tests and verify the CSS tests fail**

Run:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests/test_site.py -v
```

Expected: FAIL because `styles.css` does not exist.

- [ ] **Step 3: Implement the approved visual system**

Create `styles.css` with:

```css
:root {
  color-scheme: light;
  --background: #f4ede5;
  --foreground: #2a1d18;
  --muted: #725b50;
  --accent: #963f25;
  --separator: #b79888;
}

* {
  box-sizing: border-box;
}

html {
  min-width: 20rem;
  min-height: 100%;
  background: var(--background);
}

body {
  min-height: 100vh;
  min-height: 100svh;
  margin: 0;
  display: grid;
  place-items: center;
  padding: clamp(1.5rem, 5vw, 4rem);
  background: var(--background);
  color: var(--foreground);
  font-family: ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  text-rendering: optimizeLegibility;
}

.profile {
  width: min(100%, 44rem);
  text-align: center;
}

h1 {
  margin: 0;
  font-size: clamp(2.75rem, 9vw, 5.5rem);
  font-weight: 600;
  line-height: 0.95;
  letter-spacing: -0.05em;
}

.role {
  margin: 1rem 0 0;
  color: var(--muted);
  font-size: clamp(0.95rem, 2.3vw, 1.125rem);
  line-height: 1.6;
}

.signature {
  width: 2.375rem;
  margin: 2.25rem auto 1.75rem;
  border: 0;
  border-top: 1px solid var(--separator);
}

.motto {
  margin: 0;
  font-family: ui-serif, Georgia, Cambria, "Times New Roman", serif;
  font-size: clamp(1.125rem, 2.7vw, 1.375rem);
  font-style: italic;
  line-height: 1.5;
}

.links {
  margin-top: 2rem;
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 0.75rem 1.25rem;
}

a {
  border-radius: 0.125rem;
  color: var(--accent);
  font-size: 0.95rem;
  text-decoration-line: underline;
  text-decoration-thickness: 1px;
  text-underline-offset: 0.3em;
}

a:hover {
  color: var(--foreground);
  text-decoration-thickness: 2px;
}

a:focus-visible {
  outline: 3px solid var(--accent);
  outline-offset: 0.35rem;
}

@media (max-width: 30rem) {
  body {
    padding: 1.5rem;
  }

  h1 {
    font-size: clamp(2.5rem, 14vw, 4rem);
  }

  .signature {
    margin-top: 2rem;
  }
}
```

- [ ] **Step 4: Run the complete tests and verify they pass**

Run:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests/test_site.py -v
```

Expected: PASS. The computed ratios for foreground, muted text, and links are all at least 4.5:1 against linen.

- [ ] **Step 5: Commit the visual design**

```bash
git add styles.css tests/test_site.py
git commit -m "style: add Copper and Linen signature layout"
```

---

### Task 3: Deployment Payload, Local QA, and Personal-Scope Vercel Release

**Files:**

- Modify: `tests/test_site.py`
- Create: `.vercelignore`

**Interfaces:**

- Consumes: The completed `index.html`, `styles.css`, and `favicon.svg` production assets.
- Produces: A deployment payload containing only those production assets, a Vercel project named `belaska-me` under personal scope `abelaska`, a verified preview, and a production release assigned to `belaska.me`.

- [ ] **Step 1: Add a failing deployment-payload test**

Add `VERCELIGNORE = ROOT / ".vercelignore"` beside the other path constants, then add this method to `SiteMarkupTests`:

```python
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
```

- [ ] **Step 2: Run the tests and verify the deployment test fails**

Run:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests/test_site.py -v
```

Expected: FAIL because `.vercelignore` does not exist.

- [ ] **Step 3: Define the Vercel upload boundary**

Create `.vercelignore` with:

```gitignore
.claude/
.codex/
.remember/
.superpowers/
.worktrees/
docs/
tests/
```

- [ ] **Step 4: Run the full automated verification**

Run:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests/test_site.py -v
git diff --check -- .vercelignore tests/test_site.py
```

Expected: all tests PASS and `git diff --check` prints nothing.

- [ ] **Step 5: Serve and inspect the site locally**

Start the server from the repository root:

```bash
python3 -m http.server 4173 --bind 127.0.0.1
```

In another terminal, run:

```bash
curl --fail --silent --show-error http://127.0.0.1:4173/ | rg "Alois Bělaška|Software architect|How hard can it be"
curl --fail --silent --show-error --head http://127.0.0.1:4173/styles.css
curl --fail --silent --show-error --head http://127.0.0.1:4173/favicon.svg
```

Expected: the first command prints all three content lines and both asset requests return `HTTP/1.0 200 OK`. Open `http://127.0.0.1:4173/` and inspect at 1440×900 and 320×568: content stays visually centered, the descriptor wraps cleanly when necessary, no horizontal scrollbar appears, and Tab exposes a visible outline on Email, GitHub, and LinkedIn in that order. Stop the server after inspection.

- [ ] **Step 6: Commit the deployment boundary**

```bash
git add .vercelignore tests/test_site.py
git commit -m "chore: define static deployment payload"
```

- [ ] **Step 7: Confirm the authenticated personal Vercel scope**

Run:

```bash
NO_UPDATE_NOTIFIER=1 vercel --global-config /Users/lojza/Developer/belaska.me/.vercel/global --scope abelaska whoami
NO_UPDATE_NOTIFIER=1 vercel --global-config /Users/lojza/Developer/belaska.me/.vercel/global --scope abelaska projects ls
```

Expected: `whoami` prints `abelaska`; the project list is for scope `abelaska`, not `steadyfinch`.

- [ ] **Step 8: Create and link the personal-scope Vercel project**

Run:

```bash
NO_UPDATE_NOTIFIER=1 vercel --global-config /Users/lojza/Developer/belaska.me/.vercel/global --scope abelaska project add belaska-me
NO_UPDATE_NOTIFIER=1 vercel --global-config /Users/lojza/Developer/belaska.me/.vercel/global --scope abelaska link --yes --team abelaska --project belaska-me
```

Expected: Vercel creates `belaska-me` under the Personal scope and `.vercel/project.json` links the checkout to that project. If `belaska-me` already exists when this plan is executed, skip only the `project add` command and link the existing personal-scope project; never create a duplicate in another scope.

- [ ] **Step 9: Inspect the payload without deploying**

Run:

```bash
NO_UPDATE_NOTIFIER=1 vercel --global-config /Users/lojza/Developer/belaska.me/.vercel/global --scope abelaska deploy --dry --format=json --yes
```

Expected: the source-file list contains `index.html`, `styles.css`, and `favicon.svg`; it excludes `docs/`, `tests/`, `.claude/`, `.codex/`, `.remember/`, `.superpowers/`, and `.worktrees/`.

- [ ] **Step 10: Create and verify a preview deployment**

Run in one shell:

```bash
BELASKA_PREVIEW_URL=$(NO_UPDATE_NOTIFIER=1 vercel --global-config /Users/lojza/Developer/belaska.me/.vercel/global --scope abelaska deploy --yes)
curl --fail --silent --show-error "${BELASKA_PREVIEW_URL}/" | rg "Alois Bělaška|Software architect|How hard can it be"
```

Expected: the deployment completes successfully, `BELASKA_PREVIEW_URL` receives the exact URL printed by Vercel, and the response contains all three content lines.

- [ ] **Step 11: Add `belaska.me` to the personal project and inspect DNS requirements**

Run:

```bash
NO_UPDATE_NOTIFIER=1 vercel --global-config /Users/lojza/Developer/belaska.me/.vercel/global --scope abelaska domains add belaska.me belaska-me
NO_UPDATE_NOTIFIER=1 vercel --global-config /Users/lojza/Developer/belaska.me/.vercel/global --scope abelaska domains inspect belaska.me
```

Expected: `belaska.me` is assigned to the personal `belaska-me` project. Its nameservers are currently Cloudflare (`carioca.ns.cloudflare.com` and `pete.ns.cloudflare.com`), so Vercel will report the exact external DNS record required. If that record is not already present, pause and ask the user to apply the exact Vercel-provided record in Cloudflare; do not substitute a generic IP address. Re-run `domains inspect` after the DNS change until Vercel reports a valid configuration.

- [ ] **Step 12: Deploy to production and verify the custom domain**

Run:

```bash
NO_UPDATE_NOTIFIER=1 vercel --global-config /Users/lojza/Developer/belaska.me/.vercel/global --scope abelaska deploy --prod --yes
NO_UPDATE_NOTIFIER=1 vercel --global-config /Users/lojza/Developer/belaska.me/.vercel/global --scope abelaska domains inspect belaska.me
NO_UPDATE_NOTIFIER=1 vercel --global-config /Users/lojza/Developer/belaska.me/.vercel/global --scope abelaska certs ls
curl --fail --silent --show-error https://belaska.me/ | rg "Alois Bělaška|Software architect|How hard can it be"
```

Expected: the production deployment succeeds, `belaska.me` is valid, an SSL certificate covers the domain, and the public HTTPS response contains all three content lines.

- [ ] **Step 13: Run final repository verification**

Run:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests/test_site.py -v
git status --short
git log -3 --oneline
```

Expected: every test passes; only pre-existing unrelated local changes remain; the three task commits are visible at the top of the branch history.

## References

- Vercel CLI deployment: <https://vercel.com/docs/cli/deploying-from-cli>
- Vercel custom-domain setup: <https://vercel.com/docs/domains/set-up-custom-domain>
- Vercel default and custom ignored files: <https://vercel.com/docs/deployments/vercel-ignore>
