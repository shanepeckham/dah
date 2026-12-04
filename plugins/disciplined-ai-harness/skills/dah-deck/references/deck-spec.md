# Deck spec

A deck spec is one JSON file. `scripts/build_deck.py` renders it as a 16:9 deck and prints its findings as JSON. See `assets/deck.json` for a complete example.

## Deck fields

| Field | Required | Meaning |
|---|---|---|
| `slides` | yes | Ordered list of slide objects |
| `title` | no | Deck name, used only for the file |
| `footer` | no | Footer text on content slides, such as a sensitivity label |
| `flag_note` | no | Footer text added when a KPI has `flag: true`. Default: "† Confirm this value before presenting" |
| `theme` | no | Overrides for `font`, `accent`, `background`, `panel`, `highlight`, `text`, `muted` (6-digit hex) and `tiles` (list of hex) |

## Slide layouts

Every slide may carry `notes` (speaker notes). Content slides also take `title`, an optional `subtitle` and an optional `tag` (a small label above the title).

| `layout` | Fields | Use for |
|---|---|---|
| `title` | `title`, `subtitle` | Cover |
| `section` | `title`, `subtitle` | Divider |
| `bullets` | `bullets` (strings; a nested list gives sub-points) | One message with support |
| `two-column` | `left`, `right`, each `{heading, bullets}` | Comparisons and options |
| `table` | `columns`, `rows` (lists of equal length) | Small matrices |
| `kpis` | `kpis` (`{value, label, flag}`), `caption` | Headline numbers |
| `flagship` | `before {heading, points}`, `after {heading, steps [{title, text}], brought}`, `kpis` | Before-and-after customer or use-case story |

## Findings

| Severity | Examples | Action |
|---|---|---|
| `error` | Text overflow after shrinking, missing title or required field, unknown layout, shape off the slide, restricted term on a slide, table row width mismatch | Fix and rebuild |
| `warning` | Content slide with no speaker notes | Add notes, or say why none are needed |

Text fit is an estimate from character counts. Fonts that render wider than average can still clip, so a visual check is still needed.

`--deny "Term A,Term B"` reports any listed term that appears in visible slide text, the footer or the flag note. Speaker notes are not checked, so use them for names that must stay off the slides.

`--extract existing.pptx` prints an outline spec with one `bullets` slide per slide, including the title, body lines and notes. Use it as the starting point for update or cleanup work, then choose the right layout for each slide.
