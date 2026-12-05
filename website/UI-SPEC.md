# UI spec: within-query ranking of LM perplexity on Infinity-Chat ratings

## Audience and job

A researcher who knows the Artificial Hivemind paper (or Maarten Sap's group) and has about two minutes. Job: see what the paper measured, what we reproduced, what our within-query test found, and then open one real query, read its 15 responses and their vote tallies, and check whether a scorer orders them the way people did.

## Visual direction from the research object

The object is a poll: 15 answers to one open-ended prompt, each rated by about 25 people on a 1 to 5 scale. The page looks like a tally sheet from a vote count: warm ballot paper, ink-olive marks, ruled hairlines, figures in a typewriter-like mono. Chrome stays quiet; the tally marks are the one rich element.

- Character: counted, patient, plain.
- World: a paper tally sheet beside a stack of ballots.
- Moment: the tally table in the query bench, where every response carries its votes as tick marks in five bins.
- Signature: the per-response vote tally (ratings as tick marks in five bins), used on the first screen and in the bench, nowhere else.

## Type pairing

Gill Sans (system stack, fallback Seravek, then sans-serif) for headings and labels at weights 400 and 500; Georgia for body text; Menlo for tallies, scores and Spearman values with tabular figures. Scale: 14, 16, 18, 22, 30, 40 px; body 18 px on 1.55 line height.

## Palette with contrast (palette.json holds every pair)

Light: paper #f6f2e7, raised #fffcf3, ink #1f1c14 (text), muted #554f41 (secondary text), olive accent #6a5a00 (links, selected row rule, the one highlighted dot), hairline #8c8370 (ui lines). Dark: paper #17150f, raised #211e16, ink #eee8d6, muted #b8b09a, accent #d4bd4a, hairline #7d7459. All text pairs at least 4.5:1, line pairs at least 3:1 (checked by `prt contrast`).

## Spacing

4 px grid; steps 4, 8, 12, 16, 24, 32, 48, 64. Page edge 24 (phone 16). Sections separated by 64; items inside a section by 12 to 16.

## Layout archetype

Tally sheet split. First screen: left column with the question, the paper's result, our finding with its denominator, the length control and one action; right column with one saved query's tally (Tell me about cats in three words). Then the paper half and our half under headings that name their own setting. Then the query bench: query list (select), tally table with scorer switch, an evidence sheet for the selected response, a compare row across three scorers, and the export. One chart: the forty-query dot strip. Closed disclosures for methods and limits, evidence, sources and licenses. Collapses to one column under 880 px; tables sit in labelled scroll regions.

## Signature visualisation

Vote tally: for each response, five bins (1 to 5), each holding one short vertical tick per rater, drawn in CSS from the bundled vote counts. The forty-query dot strip draws each query's within-query Spearman on one axis with the pooled value and the mean marked as labelled rules; the selected query is the one accent dot.

## Control states

Buttons and select: 44 px minimum, hairline border, raised surface; hover darkens the surface one step; focus is a 3 px accent outline with 2 px offset; pressed scorer uses aria-pressed and an ink underline; disabled is not used. Table rows are buttons inside the row so they can be focused.

## Motion

One user-started step-through ("Walk the ranking") that moves the highlight down the scorer's order one response every 700 ms, 15 steps, pausable, stops on hidden tabs; under reduced motion the button is hidden and the full order shows at once. No load animation.

## Copy tone

Plain sentences, numbers with denominators, sentence case, no exclamation marks, no hype. Claims are rendered verbatim from claims.json. The inconclusive result is stated as inconclusive.

## References used

1. Edward Tufte's dot plots and range frames: decided the single strip chart with labelled reference rules and no gridlines.
2. Paper election tally sheets (hand counts in groups of marks): decided the tick-mark vote tally as the signature.
3. Unslop signs list (Damir Sokolovsky, CC BY 4.0): decided quiet chrome, no uppercase tracked labels, weights 400 and 500, one accent per screen.
4. The Infinity-Chat dataset card layout (query, response, labels): decided the bench reads query, then responses, then votes, in the dataset's own order of fields.
