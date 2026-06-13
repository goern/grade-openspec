# Image Generation Prompt Template — Lage.Bonn

## Core Style Definition

Create an image in a **calm-technical situational-awareness style** — the visual language of a live operations dashboard, not a marketing poster. The aesthetic is restrained and editorial: mostly neutral surfaces, a single decisive accent, and precise geometric instrumentation. Think a modern monitoring console crossed with Swiss editorial design — serious, legible, real-time, never alarmist.

## Design Tokens (from `web/src/app.css`)

These are the actual CSS custom properties the Lage.Bonn dashboard renders with. Treat them as the source of truth; the site is adaptive (light/dark via `prefers-color-scheme`), so pick one mode per image and commit to it.

**Light Theme:**
- Background: `#ffffff` (pure white)
- Surface: `#fafafa` (near-white card)
- Surface 2: `#f4f4f5` (zinc-100)
- Border: `#e4e4e7` (zinc-200, hairline)
- Border Strong / Ink: `#18181b` (zinc-900)
- Text: `#18181b`
- Text Muted: `#71717a` (zinc-500)
- Text Faint: `#a1a1aa` (zinc-400)

**Dark Theme:**
- Background: `#09090b` (near-black)
- Surface: `#18181b` (zinc-900)
- Border: `#27272a` (zinc-800)
- Text: `#f4f4f5`
- Text Muted: `#a1a1aa`

**The one accent (use sparingly — it earns attention):**
- Accent: `#ff3b00` (electric orange-red) — live state, the dot in `Lage.Bonn`, the single thing the eye lands on

**Domain accents (only when the subject calls for them):**
- Traffic / warning: `#ff9f1c` (amber)
- Weather: `#0fb5ae` (teal)
- Status OK: `#22c55e` (green)
- Radar / pin iconography: `#f59e0b` + `#fbbf24` on deep navy `#0a1628`–`#1e3a5f`

**Rule of thumb:** ~90% neutral zinc surfaces, hairline borders, then exactly one accent doing the work. Resist a rainbow — the dashboard's authority comes from restraint.

## Typography Voice

The dashboard runs three families; echo them when an image carries text:
- **Display:** `Archivo`, weight 900, UPPERCASE, tight tracking (`-0.02em`) — headlines like `LAGE.BONN`
- **Body/UI:** `Source Serif 4` (a serif — distinctive in a tech context; keeps it editorial, not sterile)
- **Meta/labels:** `IBM Plex Mono`, UPPERCASE, wide tracking (`+0.12em`), small — panel titles, timestamps, coordinates

## Visual Style Characteristics

- **Line work:** Clean geometric vector; hairline strokes (1px feel) on neutral fills; sharp, intentional
- **Cards:** Content sits in rounded-rectangle "panels" (`border-radius: 0.75rem`) with a single hairline border and a faint surface fill — the core compositional unit
- **Complexity:** Instrument-dense but legible; every mark reads as data, not decoration
- **Tone:** Composed and authoritative with a quiet pulse of "live" — calm under load, never panicked
- **Iconography (from the favicon):** radar rings, crosshair ticks, a map-pin over the city, a dashed pulse ring, a glowing center dot — the situational-awareness vocabulary

## Technical Elements to Include

- Map-pin / locator over an abstracted Bonn (the Rhine bend, a stylized street grid)
- Radar sweep, concentric range rings, crosshair tick marks
- A "live" pulse dot in accent orange (`#ff3b00`)
- Panel cards laid out on a grid: weather, traffic, feed, source-status
- Small monospace data glyphs — timestamps, counts, coordinates — as texture
- Sparklines, gauges, and status dots (green/amber) as restrained data-viz

## Mood and Atmosphere

- **Operational calm** — the room stays quiet because the system is working
- **Real-time presence** — a single pulsing accent signals "this is live, now"
- **Civic seriousness** — a public situational picture for a city; trustworthy, not flashy
- **Editorial restraint** — negative space and one accent over visual noise

## Composition Guidelines

- Flat 2D or gentle 2.5D; favor a clean top-down/map perspective for the locator motif
- Anchor on one focal point (the pin, the pulse, the radar center); let neutral space breathe
- Use the panel-grid as a structural scaffold — aligned cards, consistent hairline borders
- Keep accent usage to a single element; everything else in the zinc neutral range
- Leave clear text-overlay space; the display face is uppercase Archivo

## Example Prompt Structure

```
[Calm-technical situational-awareness style], featuring [main subject — e.g. a radar-ringed
map-pin over an abstracted Bonn] arranged on [panel-grid composition]. Palette: zinc neutrals
(#ffffff/#fafafa/#18181b) with a single electric-orange accent (#ff3b00); hairline borders.
Iconography: radar rings, crosshair ticks, pulse dot. Typography: uppercase Archivo display,
IBM Plex Mono meta labels. Mood: operational calm, real-time, civic and trustworthy.
[Light or dark mode]. [Additional specifics].
```

## Anti-patterns to Avoid

- ❌ Multiple competing accent colors — one accent only; the rest is zinc
- ❌ Alarmist / red-alert emergency vibes — this is calm situational awareness, not a siren
- ❌ Cartoonish or clipart graphics; stock-photo realism
- ❌ Decorative noise that doesn't read as data
- ❌ Heavy gradients or glossy "corporate SaaS" sheen — keep surfaces flat and matte
- ❌ Sans-serif body text — the body voice is the Source Serif 4 serif

## Format Specifications

- **Aspect Ratio:** 16:9 for headers/OG images, 1:1 for social, favicon-style square for icons
- **Resolution:** Minimum 1920×1080 for headers
- **Mode consistency:** Within a *single* image, hold one mode. For on-site imagery, ship a **theme pair** (see below) so the image matches the visitor's `prefers-color-scheme`.
- **Text overlay space:** Leave clear areas for an uppercase Archivo title. For in-page heroes, render **no baked-in text** (image models render literal placeholder words) — leave clean negative space and overlay the real title in HTML.
- **Reference:** mirror the favicon (`web/src/lib/assets/favicon.svg`) — amber radar-pin on deep navy — for icon-scale work

## Theme Pairs (light + dark)

The dashboard is adaptive (`prefers-color-scheme`). On-site imagery must follow,
so generate **two renders of the same image — identical subject, composition,
and accent — swapping only the palette clause.** Keep everything else byte-identical
in the prompt so the pair reads as one image in two skins.

Swap only this clause:

- **Dark:** `dark mode. Palette: near-black background (#09090b), zinc-900 surfaces (#18181b), zinc-800 hairline borders (#27272a), light zinc text (#f4f4f5)`
- **Light:** `light mode. Palette: pure-white background (#ffffff), near-white surfaces (#fafafa and #f4f4f5), zinc-200 hairline borders (#e4e4e7), zinc-900 ink text (#18181b)`

The `#ff3b00` accent is **identical in both** — it earns attention in either mode.

**Delivery:** serve via `<picture>` + a `prefers-color-scheme` `<source>`; the `<img>`
fallback should be the light variant. Any HTML title overlaid on the hero must flip
color with the theme too (ink on light, light on dark).

**Reproducibility:** keep the prompt as a template with an `@@MODE_PALETTE@@` token and
generate both from it (see `scripts/datenmodell-hero.prompt.tmpl` +
`just update-datenmodell-images`). One prompt edits → both themes stay in lockstep.

> Generation note: `llm-openrouter` v0.6 bills image_tokens but **drops** the
> returned image (`message.images[]`). Use `scripts/gen-image.py`, which calls
> the OpenRouter REST endpoint directly and decodes the base64 PNG.
