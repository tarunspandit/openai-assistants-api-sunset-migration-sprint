# Visual asset provenance

## Asset

- Editable source: `assets/assistants-api-migration-proof.svg`
- Distribution format: `assets/assistants-api-migration-proof.png`
- Canvas: 1200 × 630 pixels
- PNG profile: 8-bit sRGB TrueColor
- Intended use: repository preview, service listing image, and buyer-validation proof for the fixed **$195 OpenAI Assistants API Sunset Migration Sprint**
- Named cash event: one qualified buyer confirms scope and funds one $195 sprint through an existing owner-controlled payment or contracting path

## Originality and rights

The composition, layout, vector shapes, icons, typography treatment, and copy were created specifically for this repository on July 25, 2026. The asset contains no copied artwork, screenshots, logos, stock media, product UI, third-party fonts, or externally hosted resources. “OpenAI,” “Assistants API,” and “Responses API” appear only as factual text identifying the migration subject. The repository explicitly disclaims affiliation or endorsement.

The SVG uses only geometric primitives and system-font fallbacks. Both files are distributed under the repository’s MIT license.

## Source accuracy

The date **August 26, 2026** was reverified on July 25, 2026 against OpenAI’s official Assistants API documentation, which marks the API deprecated, gives that shutdown date, and directs integrations toward the Responses API migration path:

- https://platform.openai.com/docs/assistants/deep-dive/run-lifecycle

Commercial claims were checked against `README.md`, `OFFER.md`, `ACCEPTANCE_CRITERIA.md`, and `SOURCES.md`:

- price: $195 fixed;
- turnaround: two business days after funded start and receipt of a sanitized source snapshot;
- scope: one integration, up to 12,000 relevant source lines, one deployment target;
- proof deliverables: migration map, blockers, tools/files checklist, and test/rollout plan;
- safety boundary: no production credentials required.

Recheck official documentation before every paid start. The visual does not promise equivalent model behavior, Marketplace or production approval, uptime, cost savings, or deployment success.

## Accessibility

The SVG has `role="img"`, a linked `<title>`, and a detailed linked `<desc>`. The README supplies equivalent Markdown alt text. Information is not conveyed by color alone: every colored indicator is paired with text or a distinct symbol.

The validation script checks the following text/background contrast pairs against WCAG 2.1 AA’s 4.5:1 threshold for normal text:

- white on deep navy;
- slate body text on navy;
- light pink on burgundy;
- dark navy on cyan;
- dark navy on mint.

## Reproduction

Render from repository root with ImageMagick 7:

```sh
magick -background '#071426' assets/assistants-api-migration-proof.svg \
  -alpha off -depth 8 -strip \
  PNG24:assets/assistants-api-migration-proof.png
```

Then run:

```sh
python3 scripts/validate_visual_asset.py
```

The validator prints the exact SHA-256 hashes used for independent review. Rendering may differ if a platform substitutes different system fonts; the editable SVG remains the canonical source.
