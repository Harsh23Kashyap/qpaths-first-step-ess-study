# Unslop review

Checklist: `references/signs.md` from Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e). Screenshots opened as images: 3 of the 3 allowed.

1. `qa/screenshots/desktop-home.png`, QA run 2 (1440 px wide, read at full detail).
2. `qa/screenshots/tablet-text-200.png`, QA run 2 (768 x 11,403 px, shown to me at 135 px wide, so only the layout could be judged).
3. `qa/screenshots/phone-text-250.png`, QA run 4 (390 x 23,758 px, shown to me at 33 px wide, so not readable as an image).

## Signs found and fixed

All from the desktop screenshot unless stated.

- Clipped content: the chart label for the geometric path ("162.48 at both") ran past the right edge of the chart panel. Labels near the right edge now sit to the left of their mark.
- Spacing: the chart's row labels touched the left edge of the panel. They now start 16 px in.
- Template chrome: the status line "Saved results loaded" stayed visible under the masthead after loading. It now stays in the page for screen readers only. The first version of that fix (a 1 px box) tripped the QA check for squeezed text at 200% and 250% in run 3, so the box is now zero-sized.
- Copy: each walk-through caption repeated the arm's name ("geometric path. Geometric path: ..."). The name now appears once.
- Components: the disabled Pause button looked like a second filled primary button beside Play. It is now an outlined secondary button.
- Type: automatic hyphenation split short words in wide paragraphs ("ex-port", "li-brary", "set-tings"). Hyphenation now applies only below 40rem, where enlarged text needs it.
- Type: the h1 broke inside "q-path". The word now stays on one line.
- Visuals: the soak staircase, the page's signature, was drawn at 280 px inside a wider panel and read as a thin ruler. It now fills the panel width.
- Copy, found while checking headings against claims: on the bench, claim C6 (Pima and Sonar together) sat under a heading that names one dataset. The evidence heading for such a claim now says it covers both datasets.

## Signs checked and not found

Gradients, glows, blurred blobs, gradient text, emoji, sparkles, pill badges, uppercase tracked labels, weight 800 or 900 headings, italic emphasis, pulse or bounce animation, hover scaling, more than one primary action per group, placeholder or fake data, hype words, exclamation marks. The template-look check: the neutrals are tinted toward steel grey, not a default grey; the accent is a temper straw chosen from the study's world and claimed in the design registry; the headline uses this study's own nouns.

## Enlarged text

- Tablet at 200%: one column, nothing cut off or squeezed that could be seen at the size the image was shown.
- Phone at 250%: the page is 23,758 px tall (measured in the browser, with one h1). The full-page capture repeats the opening section about halfway down, the tiling artifact of very tall captures, so the image cannot show readability. For this size the evidence is the QA runner's measured checks in run 4: no horizontal page overflow and no text squeezed into a narrow column.
- Not checked by eye: the phone 250% page section by section, and the dark-scheme screenshot (axe on the dark scheme passed in run 4). To look, crop `qa/screenshots/phone-text-250.png` into sections of about 2,000 px, or rerun QA and open `qa/screenshots/desktop-dark.png`.

## QA after the fixes

QA run 4: 41 of 41 checks passed (`qa/qa-report.json`). Earlier reports are in `qa/history/`: run 1 failed 3 checks (squeezed text at 200% and 250%, page overflow at 250%), run 2 passed 41 of 41 before this review, and run 3 failed 2 checks (the 1 px status box).
