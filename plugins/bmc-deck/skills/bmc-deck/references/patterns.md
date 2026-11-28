# Pattern library

The handles, trim geometry and update steps for the 27 pattern slides in `assets/BMC_Template_Shell.pptx`. Read it when claiming a pattern. The last section is for maintainers of the skill only.

The shell's 27 pattern slides are a reference library and a parts bin. Look at them after the design pass, never before it, for three things: proportions and spacing to borrow, parts to lift with `lift()` such as icons and art, and the rare case where a pattern already is the slide you designed. Claim one whole only when its composition is what the design pass arrived at independently and the content fills it without a point being split, merged, padded or cut short. Two or three claimed patterns in a deck is plenty, apart from the cover, which every deck uses.

The shell's 27 slides are finished corporate slides. The first 11 come from the 2026 overview deck and the other 16 from the 2026 Control-M CAB, including the cover. All 27 are dark, so every light slide is built. Claim one with `use("name")`, rewrite its text, and `save()` deletes every pattern left unclaimed. Because a pattern is a real slide in the same file, its pictures, icons and gradients are already correct and nothing is being copied across packages.

| Pattern | Units | What it does |
|---|---|---|
| `hero-three-statements` | 3, fixed | Big two-line statement with an orange second line, three icon columns divided by rules |
| `stat-row-4` | 4, trims | Four figures, each with a label above and a supporting sentence below, footnote row |
| `layer-stack` | fixed | Labelled layers: outcomes band, two solution boxes, infrastructure chips |
| `two-columns-icons` | 2, trims | Two icon columns and a full-width takeaway under a rule |
| `card-row-4-icons` | 4, trims | Four icon cards and an accent callout pill beneath |
| `flow-three-panels` | fixed | List panel, centre grid with a foundation bar, list panel |
| `two-panels-nested` | 2, trims | Two panels, each with an eyebrow, icon, heading and sub-cards, plus a takeaway |
| `card-row-4-numbered` | 4, trims | 01 to 04 cards with bullets and a proof bar |
| `customer-story` | 3 figures, trims | Logo, challenges, quote, three figures |
| `stats-photo` | 2 figures, trims | Two figures and bullets against a half-bleed photo |
| `card-row-5-numbered` | 5, trims | Five numbered cards on a timeline rule |
| `topic-bubbles` | 5, fixed | Five icon bubbles in a loose cluster, for an agenda or a set of topics |
| `hub-wheel` | 6 segments, fixed | Centre statement in a six-segment wheel, a labelled statement on each side |
| `persona-rows` | 3 rows, fixed | Persona icon, heading and sentence, an arrow, then four chips per row |
| `outcomes-callout` | 3, trims | Three icon outcomes and a gradient callout card showing a before and after |
| `icon-flow-4` | 4, trims | Four icon steps joined by chevrons, a labelled bar of three focus items beneath |
| `timeline-4` | 4, fixed | Dated milestones above a rule with a TODAY marker and two phase arrows |
| `three-orbs` | 3, fixed | Three large glowing orbs, an icon and a label in each |
| `icon-list-graphic` | 3, fixed | Three icon bullets beside a 3D layered graphic |
| `venn-3` | 3, fixed | Three overlapping circles, an icon and a label in each |
| `feature-screenshot` | fixed | Bullets and a three-icon row beside a product screenshot, a badge top right |
| `persona-columns` | 3, trims | Three header cards with icons, each over a stack of role chips |
| `evolution-arc` | 4 stages, fixed | Rising arc with four labelled stages over a full-width span arrow |
| `step-row-5-chips` | 5, trims | Five numbered step cards joined by arrows, a row of four chips beneath |
| `two-panels-chips` | 2, fixed | Two gradient panels, each with an icon, a heading and columns of chips |
| `stat-bubbles` | 2 figures, fixed | Statement on the left, two overlapping stat bubbles on the right |
| `cover` | fixed | Title slide: BMC logo, title and subtitle over the purple wave art. Every deck opens with it |

## Addressing a pattern's fields

Patterns are hand-built compositions, so shape indices mean nothing and change if anyone regroups a shape. Address every field by the words it currently carries: `retext(find(s, "Operate Reliably"), "Today")`. The opening words below are the handles.

- **hero-three-statements** - eyebrow `BMC POSITIONING`, statement `BMC is the` (two lines on a soft break, second line orange), columns `Orchestrate the enterprise`, `Trust the`, `Execute`. The infinity artwork and the icon group are pictures. Three columns is the design, so do not trim it.
- **stat-row-4** - eyebrow `MARKET CONTEXT`, title `Technological`, footnote `1 Equinix`. The four figures are groups: use `statfields()`, which returns the label, the number and the sentence for each. The number's `%` is its own run, so set it with `setruns(num, 0, ["29", "%"])` and drop the second element when there is no unit.
- **layer-stack** - eyebrow `PLATFORM OVERVIEW`, title `BMC Orchestrates`, band `Powering Automation`, outcomes `Scalability`, `Operational Efficiency`, `Technological Adaptability`, solutions `Enterprise Orchestration` with `Control-M` under it and `Mainframe Transformation` with `Automated Mainframe`, row labels `BUSINESS`, `OUTCOMES`, `CORE SOLUTIONS`, `INFRASTRUCTURE`, chips `MAINFRAME`, `PRIVATE CLOUD`, `PUBLIC CLOUD`, `DATA CENTER`. The diagram is fixed. Only the chip row trims, at lefts 1.82, 4.51, 7.20 and 9.89.
- **two-columns-icons** - eyebrow `UNIVERSAL ORCHESTRATION`, statement `Enterprises should not`, headings `Operate Reliably` and `Modernize Confidently`, bodies `Ensure mission-critical` and `Bring cloud`, takeaway `Extend the orchestration`. The best two-way comparison in the set.
- **card-row-4-icons** - eyebrow `UNIVERSAL ORCHESTRATION`, title `One platform`, standfirst `Mission-critical`, card headings `Intelligent`, `Trusted Data`, `Ecosystem`, `Hybrid` (two paragraphs each), bodies `GenAI-powered`, `Ensures trusted`, `Connects and`, `Automates business`, callout `AGENTIC AI` with `AI-powered workflow` beside it.
- **flow-three-panels** - title `Capabilities every`, standfirst `A broad set`, left panel `STAKEHOLDERS` and `Who depends on it` over 12 rows, centre `KEY CAPABILITIES` and `What the platform does` over 6 cells, foundation `PLATFORM FOUNDATION` with `End-to-End` and `Support for`, right panel `OUTCOMES` and `Business value delivered` over 12 rows. Each list row is a text box with its own bullet dot at a 0.293" pitch, so shortening a list means deleting both shapes for that row and nothing else moves.
- **two-panels-nested** - eyebrow `AI ORCHESTRATION`, title `Two AI motions`, standfirst `AI inside`, panel headings `MOTION ONE` and `MOTION TWO` (two paragraphs, eyebrow then heading), intros `Making the platform` and `Making AI work`, sub-cards `AI Pilot & Jett`, `Expansion to Self-Hosted` and `AI Ecosystem Orchestration`, takeaway `One orchestration layer`. The left panel holds two sub-cards and the right holds one tall one.
- **card-row-4-numbered** - eyebrow `PLATFORM INNOVATION`, title `Innovation delivered`, cards `01` to `04`, proof bar `70+ integrations`. Each card is a single text box whose paragraphs are the number, the heading, then the bullets, so `retext(find(s, "01"), ["01", "Planning cadence", "One quarterly cycle", "Priorities lock first"])` fills it in one call.
- **customer-story** - solution set `Control-M`, title `Data pipeline`, challenges `Complex workflow` (one paragraph per challenge), quote `“We've`, attribution `Deepti Soni`, figures `20K+`, `3K`, `1000s` with their labels beneath, link `To access`. The logo is a picture, so replace it or delete it.
- **stats-photo** - eyebrow `MAINFRAME MODERNIZATION`, title `Reimagine processes`, two figure groups, heading `Innovate faster`, bullets `Agile DevOps` (one paragraph each), source `"The Total Economic`. The photo is a picture on the right with a freeform mask over it, so swap the picture rather than moving it.
- **card-row-5-numbered** - eyebrow `12 MONTHS`, title `AI for Mainframe`, card headings `Code explanation`, `Code documentation`, `Cobol`, `Program requirements`, `Application analysis`, each with its body below. The timeline rule runs full width and the dots sit above each card.

The CAB patterns' titles are anchored to the top of their box, so a second line grows downward. Where a standfirst sits directly under the title (`hub-wheel`, `outcomes-callout`, `icon-flow-4`, `three-orbs`, `feature-screenshot`, `persona-columns`, `persona-rows`) a second line runs into it, so keep those titles to one line, about 40 characters. `two-panels-chips`, `step-row-5-chips`, `venn-3` and `stat-bubbles` have room for two lines. Their source deck anchored titles to the bottom of a 0.63" box, which made a two-line title grow upward into the eyebrow in PowerPoint while LibreOffice rendered it clean, and `tidy.py` fixed that when the shell was built. Where a handle is a prefix of another field, `find()` takes `exact=True`, and where a figure sits behind a glyph run it takes `contains=True`. `findall()` returns every match, for fields that repeat.

- **topic-bubbles** - title `Your Interests`, bubbles `AI` (use `exact=True`), `Product Roadmap`, `Peer Knowledge`, `Cloud &`, `Platform Optimization`. Each label is one paragraph with a soft break, so pass `"Sandbox\nscheduling"`. Icons are vector groups, so delete or keep them.
- **hub-wheel** - title `Run Today`, standfirst `The intelligent`, side statements `RUN` and `TRANSFORM` (three paragraphs each: coloured word, word, sentence), centre `ONE SYSTEM` (three paragraphs), segments `Unified`, `Enterprise-grade`, `Productivity`, `Cloud`, `Data`, `AI adoption` (two paragraphs each, two short words). The wheel is fixed at six.
- **persona-rows** - title `Turn Control-M` (two lines at 40pt), standfirst `What recurring`, row headings `CREATORS`, `OPERATORS`, `ADMINISTRATORS`, sentences `Get workflows`, `Keep critical`, `Keep the Control-M`, chips `Workflow Creation`, `Workflow Migration`, `Test & Validation`, `Change Impact`, `Failure Triage`, `Autonomous Recovery`, `SLA Guardian`, `Anomaly`, `Health Guardian`, `Agent Fleet`, `Performance`, `Upgrade`. Each row is one top-level group, so deleting a row leaves a gap. For two personas use `persona-columns`.
- **outcomes-callout** - title `BNY Data Exchange`, standfirst `Transform Bank` (its bold second run is dropped by `retext()`), outcomes `Simplify Partner`, `Accelerate Partner`, `Improve Operational` (two paragraphs: heading, body), callout `1 MONTH`, `1 DAY`, `A new data exchange`. The callout is the before, an arrow and the after, so keep both values short.
- **icon-flow-4** - title `Achieving the`, standfirst `Built on`, steps `Intelligent`, `Self-service`, `AI-Guided`, `Enterprise` (soft breaks inside; `AI-Guided` and `Enterprise` hold two paragraphs), bar label `MVP Focus`, bar items `Ease business`, `Simplify file`, `Monitor and audit`. Keep each step label to two short lines because the boxes are 1.5" wide, and keep the bar label to two words.
- **timeline-4** - title `Timeline`, milestones `Aug 2026`, `Sep 2026`, `Dec 2026`, `Apr 2027` (paragraphs: date, name, then one bullet per paragraph), marker `TODAY`, phase arrows found with `findall(s, "Evaluation & Validation")`. Four bullets at most per milestone, or the list runs into the phase arrows. The TODAY marker and the arrows are fixed in place, so move them by hand if the dates call for it.
- **three-orbs** - title `Intelligent Orchestration`, standfirst `Toward adaptive`, labels `AI Orchestration`, `Governance`, `Modernization`. One or two words per orb.
- **icon-list-graphic** - title `Root Cause`, label `Run` (use `exact=True`), list `Identify root` (three paragraphs, one per icon). Keep each item under about 30 characters so it stays on one line and lines up with its icon and rule.
- **venn-3** - title `Visibility, Integrations`, circles `New Dashboard`, `Expanded Connectivity`, `Event-driven`. Two short lines at most per circle, because the centre label sits where the circles overlap.
- **feature-screenshot** - title `Agentless Support`, standfirst `Run Windows` (7.4" wide, clear of the screenshot), bullets `No installation` (one paragraph each), icon labels `Simplified operations`, `Scale reliably`, `Faster onboarding`, badge `Control-M SaaS`. The screenshot is a picture, so swap the picture or delete it and the badge.
- **persona-columns** - title `We design agents`, standfirst `Builders, operators`, headers `Creators`, `Operators`, `Admins` (two paragraphs: heading, sentence), chips `Workflow developer`, `Data engineer`, `Application owner`, `Scheduler`, `Operator` (use `exact=True`, because `Operators` comes first), `Control-M admin`, `Platform or SRE`. Delete a chip to shorten a stack.
- **evolution-arc** - eyebrow `30 Years`, title `Control-M Evolution`, stages `Basic Scheduling`, `Cross-App`, `Workload Automation`, `AI & Agentic` (paragraphs: heading, then one bullet per paragraph), span arrow `Universal Orchestration`. The stages climb the arc left to right, so the last one has the least room under it. Keep it to three bullets.
- **step-row-5-chips** - eyebrow `ECOSYSTEM READINESS`, title `ServiceNow integration`, steps `01` to `05` (paragraphs: number, heading, body, so `retext(find(s, "01"), ["01", "Contract signed", "One sentence."])`), chips `ServiceNow  (proposed)` (two spaces), `Connection profile`, `Incident field`, `ServiceNow incident`. The chip row is fixed at four and does not trim with the steps.
- **two-panels-chips** - eyebrow `INTELLIGENT ORCHESTRATION`, title `AI that explains`, panels `Monitoring AI` and `Planning AI`, column heads `Workflow-Level RCA`, `Execution Insights`, `One AI & Workflow`, chips `Chain Analysis`, `Investigation Triggers`, `Slack Collaboration`, `ServiceNow Resolution`, `Execution Summary`, `Failure Detection`, `SLA Insights`, `AI Recommendations`, `Unified AI`, `Guided Productivity`, `Proactive Cleanup`, `On-Prem AI`.
- **cover** - title `Welcome`, subtitle `Abhijit`. Set the title with `cover_title(s, text)`, which sizes it by length, and the subtitle with `retext()`. The title box is anchored to its bottom edge just above the subtitle, so a long title grows upward toward the logo. Keep it to two lines, about 40 characters. The subtitle takes one line, such as the team or the meeting and date.
- **stat-bubbles** - title `Everyone is building` (two lines on a soft break), eyebrow `THE PRODUCTION GAP` (it sits under the title), statement `The space between`, figures `7%` and the large one found with `find(s, "88%", contains=True)`, whose first run is a down-arrow glyph, so leave that run alone and set only the figure run: `fig.text_frame.paragraphs[0].runs[1].text = "64%"`. Sentences `of enterprises say` and `of enterprise AI` (two paragraphs: sentence, then the source on a soft break). Three characters per figure.

## Trimming a pattern

A pattern with more slots than you have content is trimmed, never padded with filler. `trim(s, "card-row-4-numbered", 3)` deletes the fourth unit and respreads the remaining three across the same band, and the result looks native.

Trimming works from the declared geometry in `PATTERNS` in `bmc.py`, not from anything inferred at run time. A generic detector that clusters shapes by position trims `card-row-4-numbered` perfectly and destroys `card-row-5-numbered` and `card-row-4-icons`, whose icons and nested groups sit differently, so the geometry for each pattern is measured once and written down. If a pattern is not in the table below it does not trim.

| Pattern | Unit lefts | Unit width | Row band |
|---|---|---|---|
| `stat-row-4` | 0.57, 3.54, 6.65, 9.61 | 3.37 | 2.30 - 5.20 |
| `two-columns-icons` | 0.92, 7.17 | 5.25 | 2.30 - 5.00 |
| `card-row-4-icons` | 0.67, 3.74, 6.82, 9.89 | 2.78 | 2.00 - 5.60 |
| `two-panels-nested` | 0.67, 6.82 | 5.85 | 2.05 - 6.15 |
| `card-row-4-numbered` | 0.67, 3.73, 6.79, 9.85 | 2.81 | 1.75 - 5.60 |
| `customer-story` | 4.42, 7.37, 9.67 | 2.66 | 4.40 - 6.10 |
| `stats-photo` | 0.57, 3.74 | 2.89 | 1.70 - 3.80 |
| `card-row-5-numbered` | 0.55, 2.92, 5.23, 7.60, 9.92 | 2.30 | 2.85 - 5.65 |
| `outcomes-callout` | 0.56, 3.25, 6.16 | 2.24 | 3.00 - 5.20 |
| `icon-flow-4` | 0.75, 4.02, 7.43, 10.81 | 1.52 | 2.55 - 4.60 |
| `persona-columns` | 0.67, 4.77, 8.87 | 3.79 | 2.40 - 6.00 |
| `step-row-5-chips` | 0.67, 3.13, 5.59, 8.05, 10.51 | 2.15 | 1.90 - 5.20 |

Groups are moved and never resized, because scaling a group's frame does not scale what is inside it. Everything else in a unit widens with the unit. Any full-width element, such as a proof bar or a timeline rule, sits outside the row band or is wider than a unit, so it stays where it is.

Two keys in `PATTERNS` change that. `spread` keeps every unit at its own size and re-centres the units at even spacing, which is right for `icon-flow-4`, whose steps are small icon groups that would sit off-centre in a widened unit. `links` names the shapes that join one unit to the next, the chevrons in `icon-flow-4` and the triangles in `step-row-5-chips`. They are left out of the units, re-centred in each new gap and the spare one deleted, so a trimmed flow never ends on an arrow pointing at nothing.

When a pattern has fewer slots than you have content, build the slide. Never shrink type to fit or merge two points into one slot.

## Updating the patterns

Maintainers only. This work happens in a checkout of the bmc-pm-tools repo, because it rewrites the shell in place. Paths below are from the repo root. The skill is `plugins/bmc-deck/skills/bmc-deck/` (`<skill>` below), and the tools and source decks are in `maintainer/bmc-deck/`.

The patterns live in three places that change together: the slides in `<skill>/assets/BMC_Template_Shell.pptx`, their `PATTERNS` entry in `<skill>/scripts/bmc.py`, and their entries in this file and in the pattern names in SKILL.md. A slide added to the shell without those entries is never claimed, and an entry left behind for a removed slide breaks every build that uses it. `tests/test_bmc_deck.py` checks that the four agree.

To add slides from another deck:

1. Render the source deck and agree with the owner which slides to bring in. Leave out any slide that repeats an existing pattern or whose composition only works for its own content. Add the source deck to `maintainer/bmc-deck/sources/`.
2. Work on a branch. Git history is the way back to the old shell.
3. Run `python3 -W error::UserWarning maintainer/bmc-deck/tools/import_cab.py <shell> <source> <out> <slide numbers>`, with the source slide numbers as a comma list such as `2,4,5`. A fifth argument of any value brings the layouts in without the slides, which is useful for isolating a problem. It appends the slides after the existing patterns, so no existing `idx` moves. It also brings each slide's layout onto the shell master as a new `CAB `-prefixed layout appended after the existing ones, so no layout index moves either, along with any background art the layout carries. Change that prefix in the script for a different source. Media gets fresh part names, and every `r:` id is remapped and checked for dangling references. `-W error::UserWarning` stops the run on a duplicate part name. A source deck whose master differs from the shell's needs its layouts brought along this way, because putting its slides on the nearest shell layout moves their titles and drops their footers.
4. Check every incoming title's anchor and box height. A title anchored to the bottom of a short box grows upward when it wraps, and only PowerPoint shows it. Run `maintainer/bmc-deck/tools/restyle.py <in> <out>` on any incoming slide that still has flat navy cards or solid outlines, adjusting its slide range, so it matches the house style. Then run `tidy.py`, or a copy of it adapted to the new slides, to remove empty placeholders (they show prompt text in PowerPoint's edit view), stray shapes and eyebrows that sit on the title line. It ends by running `prune_anim()` from `prune_anim.py` on every new slide, because deleting a shape that an animation targets makes PowerPoint report the file as damaged. `cover.py` did the same job for the cover.
5. Render the source slides and the rehosted ones side by side with `<skill>/scripts/render.sh` and check that they match. If PowerPoint later reports the file as damaged, build test files that each add one piece (the layouts alone, then half the slides, then the other half) and open each one, which isolates the step at fault.
6. Dump every new slide's text shapes with their positions, and write each handle from the opening words of its field. Note any handle that prefixes another field. Measure unit lefts, unit width and the row band for any pattern that should trim, and decide whether it needs `spread` or `links`.
7. Add the `PATTERNS` entry to `bmc.py`, the pattern to the tables and handles in this file, and its name to the pattern names in SKILL.md.
8. Run `python3 -m unittest discover -s tests -v`. `test_every_pattern_claims_and_trims` builds a deck that claims every pattern and trims every pattern that trims, and it has to pass `save()`'s lint. Then open the new shell and that test deck in PowerPoint and confirm neither asks to repair the file, because LibreOffice and the XML schema check both miss problems PowerPoint refuses.
9. Bump the version in `plugins/bmc-deck/.claude-plugin/plugin.json` and release, as described in CLAUDE.md.
