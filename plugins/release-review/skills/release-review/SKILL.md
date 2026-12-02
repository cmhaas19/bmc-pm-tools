---
name: release-review
description: Build a BMC release review deck from an Aha! report. The deck ladders Vision > Goals > Initiatives > Features so the VP of Product Management can stack-rank every initiative. Use this whenever someone shares an Aha! report link (aha.io/bookmarks/custom_pivots/...) and asks for a release review, a release review deck, or release review slides. Load it before calling any Aha! tool. Needs the BMC Aha! connector and the bmc-deck skill.
---

# Release review

A product leader presents the plans for an upcoming release to the VP of Product Management, who should leave able to stack-rank everyone's initiatives. This skill reads an Aha! report, normalizes it into `release.json`, and builds the approved deck design with `scripts/build_review.py`.

Every word and number on a slide comes from Aha!. Summarize to fit the slide, and never add a claim the record does not make. A missing field shows on the slide as missing and goes into the gap report. Never fill a gap with a guess.

## The deck

1. Cover: "<product area> release review", the release and its month.
2. Strategy: the vision sentence across the top and one card per goal in priority order, with its outcome and measure. The PM writes the vision, so the banner keeps a placeholder unless `release.json` carries it.
3. How we score value and effort: what each Value from 5 to 1 and each Engineering size from XL to XS means, so the audience knows both scales before a slide uses them.
4. Initiative ranking: every ranked initiative grouped by goal, with its rank, feature count and average Value. It continues onto more slides past 12 initiatives.
5. Every sized feature on one 2x2: a circle per feature that has a Value and an Engineering size, colored by goal, with the count of features the chart leaves out.
6. One page per ranked initiative, in rank order: outcome, rank, average Value, its features, a small 2x2 of all its features and the goal's measure. By default a feature with Value 4 or 5 gets a card (3 to a page), and every other feature gets a compact row under the cards with its number, name, Value and size. With `low_value_display` set to "cards", every feature gets a card. An initiative with more than fits on one page runs to "PART 2 OF 3" pages.
7. The ranking again, as the place to return to.
8. Aha! fix list, only when something is missing: initiatives with no current goal (not ranked), missing scores by PM owner, and every feature that is not on the 2x2 yet.
9. One slide per feature, in initiative rank order and then feature rank: problem, solution, evidence, 2x2, facts. Every feature gets one, whether it has a card or a row. Features of unranked initiatives come last.
10. How the 2x2 and the ranking work.

Initiatives rank by goal priority, then by the average Value of their features (higher first), then report order. The average counts only the features that have a Value. Nobody sets the order by hand. An initiative with no current goal is not ranked and gets no page of its own: it goes on the fix list, and its feature slides come last.

Names link between slides: ranking to initiative page to feature slide, with a link back on each. The script handles the layout: goal colors, the 2x2 rank, features with the same score, continuations, missing-field marks, links and speaker notes. Do not edit its geometry for one deck.

## Step 1: Read the report

1. Take the report ID from the link, the last number in `aha.io/bookmarks/custom_pivots/.../<id>`. Call `get_report_data` with it.
2. The report needs the **feature reference number** column (`features_reference_num`). If it is missing, stop and tell the user to add the "Feature reference number" column to the report. Every other field comes from the records, so no other column is required.
3. Note the report name, which usually holds the product area and release (for example "Control-M SaaS April 2027 Release"). Note the product column if the report has one: a custom field holding values such as "SaaS Platform" or "Control-M Agent". Feature records carry the product only as an ID, so the report column is where the product name comes from. If no column holds it, the product is missing.

## Step 2: Read the records

1. **Features.** Call `read_records` with the reference numbers in batches of 10 to 15, `fields: "detailed"`. From each feature take:
   - `name`, `url`, and `assigned_to_user.name` as the PM owner.
   - `custom_fields` named **Value** (1 to 5) and **Engineering size** (XS to XL). Copy them as they are. Do not convert or guess them.
   - The initiative: `initiative_reference_num`, or none.
   - The release name and `release_date`, for the cover.
   - The PRD in `description`. Two templates are in use, as a table or as headings:

     | Deck field | Current template | Older template |
     |---|---|---|
     | problem | Problem Being Solved | Why is it a priority? (or "Currently") |
     | solution | Feature Description and Scope / Use Cases | What is the feature? plus the use cases |
     | evidence | Customer Evidence, plus figures from Business Value | Who are the customers? |
     | persona | Persona Solving For | The role in a user story ("As a migrating customer"), if there is one |

     A section that holds only the template's prompt text, "TBD" or nothing counts as missing.

   For a report of more than about 15 features, and when the Agent tool is available, give each batch to a subagent. Pass it the reference numbers with their products, the PRD mapping below and the rules in Step 4. Have it write its feature entries, with each feature's initiative, to a JSON file and reply with only the path and what was missing. That keeps the long PRDs out of the main context.
2. **Initiatives.** Call `read_records` on the initiative reference numbers with `include: ["goal"]` and `association_fields: "minimal"`. From each initiative take `name` (trim the whitespace), `url`, its goal's `id`, and the **Outcome:** line in its description. If there is no Outcome: line, use the description's own sentence about what the initiative delivers, trimmed. If there is no such sentence, the outcome is missing.
3. **Goals.** Call `read_records` on the current goal IDs with `record_type: "goal"` and `fields: "detailed"`. The standard fields leave out the measure. Take `name`, `description` (the goal's outcome, trimmed to its first sentence when long), `success_metric.name` (the measure), `position` and `url`.
4. **Goals that are not current.** A goal whose name starts with "[DEPRECATED]", or an initiative with no goal, is not current. Set that initiative's `goal` to null, and put the name of the goal it has in Aha!, if any, in `goal_name`. The deck does not rank such initiatives: it lists them on the fix list, and the gap report names them. Features with no initiative go into one entry with `name` null.

## Step 3: Ask the PM

Ask once, in one message, before writing `release.json`:

1. **Goal priority.** List the current goals found, in Aha! `position` order, as the proposed priority. Ask the PM to confirm or reorder them. The deck has colors for 6 goals. With more, ask which 6 to show, and set the initiatives of the others to `goal: null`.
2. **Cover.** Confirm the product area name and the release month, for example "Control-M SaaS" and "April 2027", proposed from the report name and the release date.
3. **Features below Value 4.** Ask: "Should features scored below Value 4 get full cards on the initiative pages, or compact rows under the cards? (default: compact rows)". Set `low_value_display` to "rows" or "cards" from the answer. If the PM does not answer, or the run is unattended, use "rows".

Then state, without asking, that:

- The strategy slide keeps a placeholder for the vision sentence, for the PM to write in PowerPoint. If the PM gives the vision without being asked, put it in `vision.sentence`.
- The script ranks the initiatives: goal priority, then the average Value of each initiative's features.

## Step 4: Write release.json

Write it in the working folder, never inside a code repository. The fields are in [references/release-json.md](references/release-json.md). The rules for filling them:

- **Goal outcome** is one short sentence of at most about 70 characters, from the goal description. It sits in a narrow card.
- **Initiative outcome** is at most about 150 characters, taken from the record's own outcome sentence and trimmed. Drop owner and metric detail that does not fit. The slide cuts anything past two lines.
- **Measure** is the goal's success metric as written, trimmed to about 70 characters if needed.
- **Problem** and **solution** are each one to three sentences of at most about 200 characters. The problem comes from Problem Being Solved, and the solution from Feature Description and Scope. Keep the record's facts and numbers, and drop the rest. The solution is also the feature's description on its initiative page.
- **Evidence** is at most about 180 characters. It comes from Customer Evidence, plus deal or revenue figures from Business Value. If the PRD says there is no evidence ("N/A", "none"), write what it says, for example "No direct customer interviews; committed to leadership."
- **Persona** is the primary persona's role in at most about 24 characters, for example "BMC Solution Engineer".
- **Title** is needed for any initiative name over about 45 characters and any feature name over about 100 characters. Shorten it, using the record's own words. Shorter names need none: the script sizes the title to the name.
- A field the record does not have is `null`. Write nothing in its place.
- **low_value_display** is the PM's answer in Step 3: "rows" or "cards".
- **value_key** and **size_key** are only for a team that gives its own definitions of the Value scores or the Engineering sizes. Leave them out otherwise, and the scales slide shows the standard definitions.
- List the initiatives and features in report order. The script ranks them.

## Step 5: Build and check

```sh
python3 <skill>/scripts/build_review.py --data release.json --out-dir <folder> --render
```

`<skill>` is the folder holding this file. The script finds bmc-deck beside this skill or in the plugin cache. If it cannot, it says so, so pass `--bmc-deck /path/to/bmc-deck/scripts`. It writes `<name>_vN.pptx` and `<name>_vN_gaps.md`, and with `--render` also the PDF and contact sheets (`_sheet1.png` and so on). Every build is a new version, and none is overwritten.

Then:

1. Fix every layout warning the script prints. A warning means text that may overflow. Shorten that field in `release.json` and build again. A cut title means the feature needs a `title`.
2. Read every contact sheet. Check each slide for text overflow, empty placeholders other than the vision, and initiative titles on more than one line. The scales slide sits right after the strategy slide, with the highest Value and size on top.
3. Check one initiative page and one feature slide against the design: the goal band down the left edge of the initiative page, 3 feature cards at most, the 2x2 and the goal measure on the right, and the links in the bottom corners. On a page with compact rows, the row circles line up with the card circles, the row names start where the card titles start, and no row touches the links at the bottom.
4. Check that the feature counts on the ranking slide add up to the feature slides, less the features of unranked initiatives. The script asserts this.

Without LibreOffice there is no PDF or contact sheet. Say so in the reply, and have the user export the PDF from PowerPoint.

## Step 6: Reply

Deliver the `.pptx` and the PDF. Then write a short gap report from `_gaps.md`, grouped by what the PM does about it:

- **Edit the slides:** the vision sentence on the strategy slide.
- **Fix in Aha!:** missing Value or size (those features are not on the 2x2, and a feature with no Value is left out of its initiative's average, which sets its rank), initiatives without a current goal (not ranked), features without an initiative, and missing PRD sections. The fix list slide shows the first three, so say that it is there.

Name counts, not every feature, when a gap repeats, for example "14 features have no Customer Evidence". Point to `_gaps.md` for the full list. Do not name anyone in the reply except as a PM owner.
