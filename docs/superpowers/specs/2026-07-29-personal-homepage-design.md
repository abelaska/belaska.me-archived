# Personal Homepage Design

## Goal

Create a single-page personal homepage for `https://belaska.me`. It should introduce Alois Bělaška, explain his professional focus, express a little personality, and provide direct links to email, GitHub, and LinkedIn. The site must remain intentionally minimal, responsive, accessible, fast, and easy to deploy on Vercel.

## Approved Visual Direction

The approved direction combines the **Quiet Signature** layout with the **Copper & Linen** palette.

The page fills the viewport and places one narrow content group at its visual center. Generous whitespace is part of the design. The hierarchy consists of the name, a professional descriptor, a short horizontal rule, the motto, and three contact/profile links. The rule provides a quiet editorial separation between professional context and personality.

The palette is:

- Background: linen `#f4ede5`
- Primary text: dark brown `#2a1d18`
- Secondary text: muted brown `#725b50`
- Links and focus accent: copper `#963f25`

Version one uses this single light palette. It does not add an automatic dark theme because the selected colors are an intentional part of the design.

Typography uses the native system sans-serif stack except for the motto, which uses the native serif stack in italics. The name is large and semibold with restrained negative letter spacing. The professional descriptor and links use smaller sizes while remaining comfortable to read. No web fonts, interface icons, photos, decorative patterns, or animation are required.

## Content

The visible content is fixed:

- Name: `Alois Bělaška`
- Professional descriptor: `Software architect · backend engineer · product builder`
- Motto: `How hard can it be?`
- Email: `mailto:alois@belaska.me`
- GitHub: `https://github.com/abelaska`
- LinkedIn: `https://www.linkedin.com/in/aloisbelaska`

The links appear in the order Email, GitHub, and LinkedIn beneath the motto. They use concise labels and visible underlines. Email opens the visitor's configured mail client; the profile links navigate normally in the same tab. No résumé, project list, or additional biography is included.

## Interaction and Accessibility

The document uses semantic `main`, heading, paragraph, separator, and navigation elements. The separator is decorative and hidden from assistive technology. All three links receive clear hover and keyboard-focus states. Focus must never rely on color alone, and all approved foreground colors must meet WCAG AA contrast against the linen background.

The layout remains centered at desktop widths and uses comfortable edge padding on narrow screens. It must work without horizontal scrolling at widths down to 320 pixels. Motion is unnecessary.

## Architecture

The production site consists of three hand-written files:

- `index.html` for semantic content and metadata
- `styles.css` for layout, palette, responsive rules, and interaction states
- `favicon.svg` for a simple palette-matched `A` monogram

There is no JavaScript, package manager, framework, dependency, build step, or runtime data flow. Vercel serves the repository root as a static site without a custom build configuration.

The HTML metadata includes:

- Page title: `Alois Bělaška`
- Description: `Software architect, backend engineer, and product builder.`
- Canonical URL: `https://belaska.me/`
- Basic Open Graph title, description, URL, and site type
- UTF-8 encoding and responsive viewport declaration
- Theme color matching the linen background

## Error Handling

The page has no forms, dynamic requests, or runtime state, so it needs no application error UI. External profile availability is outside the page's control. A failed external navigation remains standard browser behavior.

## Deployment

The repository will be connected to Vercel as a static project. No build command is required. The production project will use `belaska.me` as its custom domain, with `https://belaska.me/` declared as the canonical address.

## Verification

Before completion:

1. Serve the site locally and confirm it returns a successful response.
2. Inspect desktop and mobile layouts, including a 320-pixel-wide viewport.
3. Navigate every interactive element with the keyboard and confirm visible focus.
4. Verify the exact email, GitHub, and LinkedIn destinations.
5. Check approved text and link colors for WCAG AA contrast.
6. Check the HTML for structural and metadata errors.
7. Confirm the Vercel deployment succeeds and the deployed page renders correctly.

## Non-Goals

Version one excludes a blog, CMS, analytics, contact form, résumé, project gallery, theme switcher, automatic dark mode, JavaScript, and third-party assets.

## Acceptance Criteria

The work is complete when the approved content appears in the Quiet Signature layout with the Copper & Linen palette, the page is responsive and keyboard-accessible, the email and two profile links are correct, no runtime dependencies are introduced, and Vercel serves the site successfully.
