# UI spec

Written before any site code, 2 Dec 2026.

## Audience and job

Readers who know sequential Monte Carlo: Frank Wood's group at UBC and anyone checking the q-paths paper. The page has one job: show what the paper reported for the linear schedule, how much of it we could replay, and what happened when we tested a rule for choosing q, then let the reader open any measured contrast, check its evidence and take a copy that a script can verify.

## Visual direction

The research object is an annealing schedule: ten temperatures from the prior to the posterior, a fixed number of Metropolis moves at each, and a particle set that either survives a step or collapses. That is a heat-treatment run, so the page borrows the shop record that travels with a batch through a furnace.

- Product: a record of one replication and one extension of the q-paths paper, for SMC researchers.
- Character: exact, sober, a little warm.
- World: a tempering shop. Steel-grey paper and blue-black ink, with the straw colour that steel takes on when it is tempered.
- Moment: the one measured chart, median error by arm on Pima, where our rule is the only row in straw.
- Signature: the soak staircase. The fixed linear schedule drawn as ten setpoint treads with M soak ticks on each tread. It heads the first screen and marks the M setting of each case on the bench.

Checked against the defaults before building: not cream paper with terracotta (the paper is cool steel grey and the accent is straw), no mono data labels (figures use tabular numerals in the text face), no uppercase eyebrows, no card grid of equal tiles, no gradients or glows.

## Type pairing

- Headings: PT Serif, falling back to Iowan Old Style, Georgia, serif. Weight 700 for h1 and h2 only, 400 elsewhere.
- Text, labels and controls: Avenir Next, falling back to Avenir, Segoe UI, system-ui, sans-serif. Weights 400 and 600.
- Figures: `font-variant-numeric: tabular-nums` in the text face for every number column.
- Scale (1.25 ratio, root 1rem): 0.8, 1, 1.25, 1.563, 1.953, 2.441 rem. h1 at 2.441rem on desktop, 1.953rem below 40rem. Body line height 1.6, headings 1.2. Reading measure capped at 68ch.

## Palette with contrast

All pairs are declared in `palette.json` and measured with `prt contrast` (22 of 22 pass).

| Role | Light | Dark | Lowest ratio |
|---|---|---|---|
| Paper | #f3f5f5 | #14191c | |
| Raised panel | #fbfcfc | #1c2327 | |
| Ink (body text, chart marks) | #1c2327 | #e5e9eb | 13.03 (text) |
| Secondary text | #47535a | #a7b2b8 | 7.23 (text) |
| Straw label text | #6b4e2b | #d2b38c | 6.98 (text) |
| Straw accent (marks only, never body text) | #a98560 | #c9a67c | 3.09 (ui) |
| Control border | #6c787f | #7f8c93 | 4.41 (ui) |

The accent #a98560 was claimed in the design registry before the build. It appears in three places only: the staircase, the rule's row in the chart and the selected case marker.

## Spacing

4px grid. Steps 4, 8, 12, 16, 24, 32, 48, 64. Panels pad 24, page edges 24 on phones and 32 on wider screens, 48 between sections, 12 inside a group. Every list row on the bench shares one height and one gap.

## Layout archetype

Furnace traveller card split. The first screen is two columns above 60rem: left, the question, what the paper's Table 1 shows and our result with its denominator; right, the staircase, the control medians and one saved case with one action. Below, in order: the paper (a disclosure), our extension (a disclosure), the comparison bench (the one application view, open), the measured chart, methods and limits, evidence, sources and licenses. Under 60rem everything stacks in that order. Label and value facts use `.pair-list`, rows of panels use `.stack-grid`, the chart sits in a focusable `.scroll-region`.

## Signature visualisation

The soak staircase, drawn from the schedule we ran: ten treads for the ten temperatures of the fixed linear schedule, each tread carrying M soak ticks (one or five Metropolis moves). It is decorative and hidden from assistive technology; its caption states the same facts in text. The measured chart is separate: median error on Pima per arm, M = 1 as an open ring and M = 5 as a filled dot joined by a line, on a log axis, values printed beside the marks.

## Control states

- Case list: native radio inputs inside labels, 44px rows; hover changes the surface one step, focus shows a 3px ink outline, the checked row gets a straw left rule and bold label.
- Compare select: native select, 44px, ink border.
- Buttons (Export, Play, Pause, Retry): 44px, ink fill with paper text; hover lightens the fill one step; focus shows a 3px outline offset 2px; disabled lowers contrast but stays readable and is never the only cue.
- Loading: `aria-busy` status line. Error: explained message and a Retry button.

## Motion

One finite, user-started walk-through on the chart: four steps, one per arm, 1.8 seconds each, with Pause; it stops when the tab is hidden. Under reduced motion the Play button is hidden and every caption is shown at once. No other animation; hover changes colour only.

## Copy tone

Plain statements with denominators. Each claim sits under a heading that names its own dataset and setting. The paper's result is stated as the paper states it. The replay differences are framed as a difference in library setup, in the paper section, not on the first screen. No exclamation marks, no hype words, sentence case everywhere, no trailing periods on labels or buttons.

## References used

1. Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), `references/signs.md`: the audit list for the screenshot review, and the rule of quiet chrome with one rich element, which made the chart the only place with colour.
2. The /ui skill's design-lead method: a token system and one signature, and its list of default looks to avoid, which ruled out cream with terracotta and mono labels.
3. Table 1 and Algorithm 1 of the q-paths paper (arXiv 2107.00745v1): the arm names, the row order of the chart (geometric, Algorithm 1, our rule, grid) and the setting words in every heading.
4. The temper colours that steel shows on heating (straw, brown, purple, blue), as a shop convention, not a sourced table: the straw accent and the steel-grey neutrals.
5. WCAG 2.2 success criteria 1.4.3 and 1.4.11: which pairs need 4.5 to 1 and which need 3 to 1, and that the straw accent is used only for marks, never for body text.
