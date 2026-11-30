# Release review skill handoff

> Superseded. This is the original spec for the v15 template. The skill now builds the later design in `release_review_demo_reference.pptx`: a strategy slide, an initiative ranking by goal priority and total feature Value, initiative pages with feature cards, an Aha! fix list, and a feature appendix. The `roadmap_review_build.py` and v15 deck this file mentions are no longer in the repo. Kept for the history of the decisions.

As of November 28, 2026. This hands the BMC release review template (v15) to a Claude Code session so it can build a skill that turns an Aha! report link into a finished deck.

## What comes with this handoff

- `roadmap_review_build.py` is the script that builds the v15 template. Every position, size, color, and slide function the deck uses is in it. It builds placeholder content today, and the skill's job is to feed it real data.
- `BMC Roadmap Release Review Template v15.pptx` is the approved look. Treat it as the visual reference when checking renders.
- This file is the spec. The section "Prompt for Claude Code" is written to be pasted in as the first message.

## What you do

1. Copy the 3 files into the Claude Code project, in a folder such as `release-review/`.
2. Confirm the session has the bmc-deck skill and the BMC Aha! connector. The build script needs bmc-deck's `scripts` folder, passed as `BMC_DECK_SCRIPTS`.
3. Paste the prompt below, with one real Aha! report link to build against.
4. Answer the open decisions it asks you (listed at the end of this file) before it writes the skill.
5. Review the first generated deck against v15, then have it save the skill.

## Prompt for Claude Code

Create a project skill named `release-review` that takes an Aha! report link (`aha.io/bookmarks/custom_pivots/...`) and builds a BMC release review deck from it. Use the skill-creator skill if it is available. Read `roadmap_review_build.py` and this file in full first, and build the reference template once with bmc-deck's `render.sh` so you have seen the target.

### Purpose of the deck

The deck is a release review. Each product leader presents their plans for the upcoming release to the VP of Product Management, who should finish with enough information to stack-rank everyone's initiatives. The deck ladders Vision > Goals > Initiatives > Features, so every feature ties back to a goal.

### Pipeline

1. Read the report through the Aha! connector. Get the report's columns before its data, and stop with a clear message if a required column is missing, naming the column to add to the report.
2. Normalize the rows into one data file (`release.json`): the vision, the goals in priority order, the initiatives in rank order with their goal, and the features under each initiative.
3. Refactor `roadmap_review_build.py` into a builder that reads `release.json`. Keep the slide functions and their geometry as they are and replace the placeholder constants (`GOALS`, `RANKED`, `P4` to `P7`, and the bracketed placeholder strings) with the data.
4. Build, render with bmc-deck's `render.sh`, read the contact sheet, and fix overflow before delivering.
5. Deliver the `.pptx` and a PDF of it. Save each change as a new version (v1, v2), never overwriting.

### Data the deck needs

| Level | Fields |
|---|---|
| Product area | name, release name, vision statement, supporting line |
| Goal | name, priority, outcome in one line, measure (metric, baseline, target, date) |
| Initiative | name, goal, overall rank, outcome in one line, rationale for its rank, link to the Aha! record |
| Feature | name, initiative, product, persona, PM owner, Value (1 to 5), Engineering size (XS to XL), problem, solution, evidence, link to the Aha! record |

Value and Engineering size are the two single-select fields on the Control-M feature layout. Confirm the exact column names against the report before relying on them.

### Slides, in order

1. Cover: product area and "release review", release name and month. The build script's cover still reads "roadmap review", so change it when you refactor.
2. Vision: dark, centered two-line statement with the second line in orange, and a supporting line.
3. Strategy: dark, no footer, titled "Our strategy to realize our vision". The vision in a box across the top and one pillar per goal in priority order, each with a "Priority N" label, name, outcome, and measure. A fading rule runs from "Highest priority" to "Lowest".
4. Initiatives under each goal: light gray, one column per goal, initiative names with a one-line description. Nothing about rank or priority on this slide.
5. All initiatives in priority order: light gray table with rank, initiative, why it ranks here, goal, and the feature count as a number only.
6. For each initiative, in overall rank order: an initiative detail slide, then one feature detail slide per feature in rank order.
7. Last slide: the 2x2 guide ("Features rank on value against effort").

### Rules decided for this template

- Dark slides are the cover, vision, and strategy only. Every other slide is on the light gray (BMC Cloud). No white backgrounds and no dark backgrounds or dark headers on initiative or feature slides.
- Initiative detail slides have a header in a pale tint of the goal's color (10.5%) with a 1-point rule in the goal's color under it. Feature detail slides have no header band. This difference is how the reader tells them apart.
- Initiative and feature slides carry no BMC footer. The bottom-left holds the link to the Aha! record, as a real hyperlink, with no "Aha!" label and no record ID or workspace prefix shown.
- The 2x2 is supporting content. It sits in a small white card with pale quadrants, never in a dark panel. On initiative slides it is small so the feature table has room for long names.
- 2x2 thresholds: Value 4 and 5 is high, Value 1 to 3 is low. XS, S, and M is low effort, L and XL is high effort.
- Feature rank within an initiative follows the 2x2: quick wins, then big bets, then fill-ins, then reconsider.
- On feature slides the facts read product, persona, PM owner, then Value and Engineering size. Value is 5 numbered circles with the score's circle filled.
- Initiative slides show the outcome and no rationale line. The rationale lives on slide 5.
- Do not show feature status anywhere.
- Orange marks the initiative's rank, the feature's dot on the 2x2, and the level label in the breadcrumb. Goal colors are medium blue, plum, lilac, and electric blue, fixed per goal across the deck.
- The number of goals is not fixed. Size the pillars and columns to the number in the data.
- No person is named in the deck except in the PM owner fields.

### Nothing invented

- Every word and number on a slide comes from the Aha! report. Where a field is empty, show it as missing (for example "Not in Aha!") and list every gap in a short report after the build.
- Problem, solution, and evidence come from the feature's own fields or PRD. Summarize to fit the slide and do not add claims the record does not make.
- A feature with no Value or no Engineering size does not get a dot. Put it in a "Not on the 2x2 yet" group at the bottom of the initiative's table.
- If initiatives have not been ranked, use the report's order and mark slide 5 "Illustrative order".

### Limits to handle

- An initiative slide fits 7 features. Past that, continue the table on a second slide with the same header.
- The goal palette has 4 colors. A fifth or sixth goal needs colors chosen (see open decisions).
- On the small 2x2, features with the same Value and size land on the same spot. Offset them so every number is readable.
- Titles are one line. Shorten a long initiative or feature name on the title and keep the full name in the table or the notes.

### Verify before delivering

- Build with no lint errors from `save()`.
- Render and check every slide for text overflow, overlapping dots, and empty placeholders.
- Compare one initiative slide and one feature slide against v15 for layout drift.
- Check that the feature counts on slide 5 match the number of feature slides under each initiative.

## Open decisions for Chris

The Claude Code session should ask these before writing the skill.

1. Which Aha! fields hold the vision statement, the goal priority, and the goal measure, or are they entered by hand per deck?
2. Which field holds the initiative's overall rank, and which holds the rationale for it?
3. Where do persona and evidence come from on a feature?
4. Which 2 colors do a fifth and sixth goal use?
5. Within a quadrant, how are ties ordered? The template assumes higher Value first, then smaller size.
6. Does the last slide, the 2x2 guide, stay in every generated deck?
