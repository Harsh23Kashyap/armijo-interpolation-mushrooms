# UI spec: Painless Stochastic Gradient, interpolation ablation

## Audience and job

Readers who know stochastic optimization (the professor, his students, an admissions reader with an ML background). In under a minute they should learn the question, what the paper showed on mushrooms, what we reproduced, what our lambda ablation measured, and be able to open one seed's numbers, compare two seeds and export a checked seed sheet.

## Direction

- Product: a study page that shows, seed by seed, how far SGD with a stochastic Armijo line search and default Adam end from the optimum, with and without an L2 term that breaks interpolation.
- Character: exact, unhurried, a little workshop-like.
- World: a machinist's decade rule and the backtracking line search itself. Every result here is a distance on a log10 scale, counted in decades, and the line search is a step that is tried, shrunk by 0.9 and accepted.
- Moment: the decade rule card for the saved seed. One rule per lambda setting, two cursors (SGD + Armijo in green, Adam in graphite) and the span between them labelled in decades.
- Signature: the decade rule with backtrack ticks. Each rule carries short ticks that shrink by the factor 0.9 toward the accepted cursor, drawn once, the same everywhere the rule appears.

## Type pairing

Iowan Old Style for headings and body text (system stack: "Iowan Old Style", "Palatino Linotype", Georgia, serif). Futura for labels and controls ("Futura", "Century Gothic", "Trebuchet MS", sans-serif) at weight 500, sentence case. SF Mono for figures and evidence paths (ui-monospace, "SF Mono", Menlo, monospace) with tabular figures.

## Palette with contrast

Warm paper neutrals with one green accent, the colour of an accepted step. Light: background #f6f3ec, raised #fffdf8, ink #1e1b16, secondary #4d473d, muted #5f584c, hairline ink at 10%. Accent #009848 for marks and lines only (3:1 or better against the paper), accent text #006a32 for links and the key figure. Adam marks use graphite #4d473d. Dark: background #17140f, raised #211d17, ink #eee9df, secondary #c4bcad, accent #2bb85e, accent text #6fd88f. Every pair is in palette.json and checked by `prt contrast`.

## Spacing

4px grid. Page edges 24 (phone) to 32 (desktop). Cards 20 padding. 8 inside groups, 24 between groups, 48 between sections.

## Layout archetype

Decade rule workbench. First screen is an asymmetric split: question, the paper's result, our finding with its denominator and the control, and one action on the left; the saved seed 0 rule card on the right. Then two half sections side by side on wide screens: "The paper, mushrooms with RBF bandwidth 0.5" and "Our study, lambda 0 against lambda 1e-6". Then one application view, the seed bench: seed list, evidence sheet, compare picker, step-through and export, with the one measured chart (per-seed D against the 1 decade target). Then closed disclosures for methods, reproduction attempts, limits, evidence and sources and licenses.

## Signature visualisation

An SVG decade rule from 1e-6 to 1e0 with one major tick per decade. Cursors sit at log10 of each optimizer's gap to f*. The span between them is the advantage A in decades. The ablation result D is the difference between the lambda 0 span and the lambda 1e-6 span, so the reader sees the span shrink from about 4.5 decades to under 1.

## Control states

Buttons and seed options: rest (hairline border), hover (raised surface step), focus (3px outline in ink), selected (green left rule plus aria-pressed or aria-current), disabled (muted text). Minimum 44px.

## Motion

One user-started step-through over the three seeds, 900 ms per seed, finite, pausable, paused on hidden tabs. Under reduced motion the Play button is hidden and all seeds stay listed statically. No load animation.

## Copy tone

Plain declarative sentences with denominators. Every number comes from claims.json through data.json. No exclamation marks, no hype, sentence-case labels.

## References used

1. The paper's own Figure 3 left (log-scale training loss against iterations): decided the log10 axis and that distances are read in decades.
2. A machinist's steel rule with engraved decade marks: decided the hairline ticks, the mono figures and the single accent cursor.
3. Edward Tufte's small multiples: decided one rule per lambda setting, stacked on the same axis so the spans compare directly.
4. Unslop signs list (Damir Sokolovsky, CC BY 4.0): decided quiet chrome, one accent used on one mark per rule, no uppercase tracked labels.
