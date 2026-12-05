# Unslop review

Review list: unslop by Damir Sokolovsky, references/signs.md (CC BY 4.0, commit 620163e). Screens looked at as images: qa/screenshots/desktop-home.png and a 2600 px slice of qa/screenshots/phone-text-250.png (2 of the 3 allowed; the tablet 200 percent screenshot was checked by the QA overflow and narrow-column checks only, not by eye).

## Audit of the first build

Light slop. No gradients, glows, gradient text, emoji, badges, pills, uppercase tracked labels, pulsing elements or hype copy were found. Signs found and fixed:

- Components, chart: the mean rule in the dot strip sat at the wrong position and the compare table showed the prompt count instead of the mean over 40 prompts, because the code read the wrong display value of claim C2. Fixed by reading the 0.148 value; both now match claims.json.
- Spacing: on the phone at 250 percent text the saved-example rows squeezed the response text into a narrow column (QA flagged it). Fixed by letting each row wrap: tally, then text, then rating.
- Visuals: the vote tally ticks were sized in px, so at 250 percent text they stayed tiny beside large text. Fixed by sizing ticks in rem so the signature grows with the text.
- Spacing: on the phone the bordered saved-example and evidence panels cost about 40 px of width at 250 percent text. Fixed with smaller padding and top and bottom rules only under 30rem.
- Motion: the reduced-motion path left the play button visible because the button display rule overrode the hidden attribute. Fixed with a global hidden rule.
- Layout shift: the footer jumped when the data loaded (Lighthouse CLS 0.28 mobile). Fixed by giving main a full viewport minimum height.
- Components, bench: the evidence sheet opened on the response in dataset order, at the bottom of the table. It now opens on the top-rated response.

## Direction kept

Tally sheet on ballot paper, one olive ink accent (#6a5a00 light, #d4bd4a dark), Gill Sans headings at weights 400 and 500, Georgia text, Menlo figures. The one rich element is the vote tally; the chart uses neutral dots with the accent only on the prompt open in the bench.

## QA runs

First run: 5 of 40 checks failed (narrow column at 200 and 250 percent text, reduced motion, Lighthouse CLS on mobile and desktop); the report is in qa/history. Second run after fixes: 40 of 40 passed. Third run after the Unslop fixes above: 40 of 40 passed.
