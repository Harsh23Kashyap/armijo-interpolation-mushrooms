# Unslop review

Checked against the Unslop signs list (references/signs.md, Damir Sokolovsky, CC BY 4.0, commit 620163e). Screenshots opened: 3 of 3 allowed (qa/screenshots/desktop-home.png, and the top of phone-text-250.png and tablet-text-200.png).

## Signs found and fixed

- Copy: the two control lines on the first screen repeated their own lead ("Control, lambda 0 on the same seeds: In the interpolating control..."). Fixed: each line now is the claim text alone.
- Type: automatic hyphenation split ordinary words on desktop ("dri-ves", "corrup-tions"). Fixed: hyphenation stays on only below 40rem, where columns are narrow.
- Layout: the byline wrapped with "2019" alone on the second line. Fixed with balanced wrapping.
- Earlier QA run (kept in qa/history): the rule span label "4.495 decades" was squeezed at 250% text and the page overflowed at 250% on a phone. Fixed: the span label is the number alone (the legend names the unit) and page padding is in px.

## Signs checked and absent

- Surfaces and color: no gradients, glows, blobs or neon borders. One neutral warm ramp, one green accent used on the Armijo cursor, backtrack ticks, the selected seed and the selected chart row.
- Type: headings at weight 500, sentence-case labels, no wide tracking, figures in one mono face with tabular figures.
- Icons and emoji: none.
- Spacing: 4px steps; cards share one padding.
- Components and charts: one measured chart (D per seed) with one highlight colour and a muted grid; no badges, no pills.
- Motion: one user-started step-through, finite, pausable, hidden under reduced motion; no load animation.

## Enlarged text

Both enlarged-text screenshots read cleanly: single column, no clipped words, no column squeezed to a few characters. The comparison table scrolls inside a named region at 250%.

## Not done

- A second screenshot pass after the last fix was not opened (cap of 3); the final QA run passed 39 of 39 checks after it.
