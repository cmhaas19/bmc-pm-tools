---
name: aha-feature-readiness
description: Check every feature in an Aha! report for release readiness and publish the results as an interactive web page with a score and to-do list per feature (initiative and open-goal rollup, master feature, Value, product area, PRD quality, engineering review preview). Use this whenever someone shares an Aha! report link (aha.io/bookmarks/custom_pivots/...) and asks about feature readiness, release readiness, whether features are ready, or a readiness check, audit, or review. Load it before calling any Aha! tool, instead of answering from the Aha! connector alone.
---

# Aha! feature readiness

Use this when someone gives an Aha! report link (bmc.aha.io/bookmarks/custom_pivots/...) and wants each feature checked for release readiness, or asks to run the feature readiness audit. It works for any team and any workspace. The output is a published web page with a summary, readiness by PM, filters, and one card per feature with a to-do list and an engineering review preview.

## What you need

- The BMC Aha! connector (tools named like `get_report_data` and `read_records`). If it is not connected, stop and ask the person to connect it.
- Code execution, to run the scripts and write the page.
- A way to publish an HTML page as an artifact. If there is none, deliver the HTML file instead.

This skill's folder holds everything else. In `scripts/`: `extract.py` pulls the needed fields out of Aha! results, `prepare.py` applies the rule-based checks, `condense.py` shortens the PRD text without losing content, and `build.py` does the score math and builds the page. `assets/` holds the page's design (`page.html`, `app.css`, `app.js`). Do not rewrite or restyle any of them.

## Ground rules

- Read-only. Never change anything in Aha!. Every recommendation is text for the feature's PM to act on.
- Never recommend clearing a feature's initiative, editing a master feature (epic), or linking a feature directly to a goal.
- Nothing invented. Feedback names what is or is not in the PRD. Never guess an account, a number, or a quote. If a field is missing, say it is missing.
- Every Aha! reference in text is a link and names its record type: "feature CTM-2289", "initiative CTM-S-12", "master feature CTM-E-190", "goal CONTM-G-10", "requirement CTM-2380-4". Paths: features `/features/`, initiatives `/initiatives/`, master features `/epics/`, goals `/strategic_imperatives/`, requirements `/requirements/`, all under the account's aha.io host. Jira keys link to the team's Jira site if the feature shows one.
- Plain words, sentence case, no em-dashes or en-dashes, serial comma. Each feedback item is one or two sentences the PM can act on without asking what you meant. "Strengthen evidence" is not acceptable; "Name the accounts behind this ask (the PRD mentions 'several banks' but names none)" is.
- Record when data was pulled, in the person's time zone, and put it on the page.

## Step 1: Ask before starting

Ask the person, in one message, before fetching anything:
1. Any features whose initiative is waiting on a decision outside the team (for example, an initiative or goal that is not set up yet). Those get the initiative check marked Waiting with the note they give, and it is left out of the score. Offer 2 options, because the question tool rejects a question with only 1: "None waiting (Recommended)" and "Some are waiting, I'll list them."
2. A short label for the page header, such as "Control-M SaaS · April 2027 release". Default to the report's name.
3. Whether to include the engineering review preview. Say it is included by default, never changes the score, and that leaving it out makes the run noticeably faster.

If they don't answer, go ahead with no Waiting items, the report name, and the engineering review preview included, and say so in the final reply.

## Step 2: Fetch from Aha!

Speed matters: a report can hold 50 or more features. Fetch in 3 rounds, and a 4th only if `prepare.py` asks for it. Within a round, send every call in the same turn so they run in parallel. Each `read_records` call takes a list in `record_ids`; read many records per call instead of one at a time.

Expect large results to be saved to files. Run `extract.py` on them right away; never read a saved result whole. When a result comes back inline instead, write it to a file with code as it was returned, except in these 2 cases, where you write only what the scripts need:
- The report: `report.json` as `{"columns": [...], "rows": [...]}`, copied from the result.
- Master features: `master_features.json` as a list of `{"record_type": "epic", "id": "<ref>", "initiative_reference_num": "<ref or null>"}`.

1. Report: the report ID is the first long number after `custom_pivots/` in the link. Call `get_report_data` with it. Collect every feature reference number in the rows (pattern like `ABC-123`, not `-S-`, `-E-`, `-G-`, or `-R-` records). Keep the report's name and URL. The product area, initiative, and goal names come from the report's columns; do not look up product area records.
2. In one turn, in parallel:
   - Features: `read_records` with `fields: "detailed"`, `include: ["requirement"]`, and `association_fields: "detailed"`, about 12 features per call.
   - Goals: for each workspace prefix among the feature IDs (for example CTM), `read_records` with `record_type: "goal"`, `project_id: "<prefix>"`, `fields: "detailed"`, `include: ["initiative"]`, and `association_fields: "standard"`. This lists every goal in the workspace with its initiatives and their outcomes.

   Then run `extract.py` and `prepare.py` (commands in Step 3). `prepare.py` stops and names every initiative and master feature still to read.
3. In one turn, in parallel:
   - Initiatives: the initiatives it named, in one call (`fields: "detailed"`).
   - Master features: the master features it named, in one call (`fields: "standard"`).
4. Run `extract.py` on every file and `prepare.py` again. If it names goals that were not read (an initiative can link to goals in another workspace), read them by ID in one call (`fields: "detailed"`, `include: ["initiative"]`, `association_fields: "standard"`) and run both again.

Note the time you finished fetching.

## Step 3: Judge each feature

### How the work is split

The scripts apply the rule-based checks below, and you judge the rest. Run, from the working folder:

```
python3 <this skill's folder>/scripts/extract.py --out extracted <every saved result file>
python3 <this skill's folder>/scripts/prepare.py --extracted extracted --report report.json --area-column <column key> --out prepared
python3 <this skill's folder>/scripts/condense.py --extracted extracted --out condensed
```

- `--area-column` is the key of the report column that holds the product area name. Pick the column whose values are product area names (for example "SaaS Platform"), not the product group (for example "SaaS").
- `prepare.py` applies the open-goal rollup, master feature, Value, and product area rules below, exactly as written, and writes `prepared/mechanical.json`. It decides which time frames have ended using today's date and a fiscal year that starts in April (`--fy-start-month` to change it). It lists goals with no status, time frames it could not date, and fields no feature carries; report those in the final reply as the rules say. It also writes `prepared/catalog.md`: every initiative under an open goal, with its outcome. Use it to judge initiative fit.
- `condense.py` writes `condensed/condensed.md`. Read every feature's condensed text in full and judge the PRD and the engineering review preview from it. It only collapses whitespace, drops empty table cells and separator rows, replaces images with [image], and strips lines that appear word for word in more than half the features. It never truncates. For any feature it prints as FLAGGED, also read that feature's raw description and requirements in `extracted/features.json` before judging. `condensed/copies.json` lists requirements copied across features; raise each as a D1 blocker when the preview is on. `condensed/hints.json` counts template phrases; it is a hint only and never decides a score.

### Open-goal rollup

A feature rolls up to an open goal when its initiative links to at least one goal that is open. Do not use goal name prefixes; this works for any team.

A goal is closed if any of these is true, and open otherwise:
- Its status is Abandoned or Achieved. Every other status is open. The status is the goal's workflow status (`workflow_status.name` on the goal record), not the status of its success metric.
- Its progress is 100.
- Its time frame is Deprecated or a dated period that has ended (for example FY26 once FY27 has started).

If the goal record shows no status at all, treat the status as open and list those goals in the final reply. An initiative whose workflow status category is done or will-not-do does not count, whatever its goal.

- Pass: the initiative is open and links to an open goal.
- Fail: no initiative, the initiative has no goal, or all its goals are closed. Action: name the open goal and an initiative under it that fits the feature, or say none fits and name the closest.
- If the feature itself lists goals, add a to-do: "Clear the goal on the feature. Features link to initiatives, never to goals." This is not scored.

### Initiative fit (25 points)

Compare the feature (name, description, requirements, product area) with the initiatives under the open goals in the same workspace, using each initiative's outcome. Pass when the current initiative is the one whose outcome the feature serves and it rolls up to an open goal. Otherwise fail, with a one-sentence action naming the target initiative. A feature that serves two outcomes gets a split recommendation naming both. If the person marked the feature as waiting, the check is Waiting with their note.

### Master feature (15 points)

Pass if the feature has no master feature, or its master feature links to the same initiative. Otherwise fail with this action: remove master feature X, which links to initiative Y, and pick one under initiative Z if one exists, or leave it empty. If the initiative check is Waiting, still judge the master feature.

### Value (10 points) and product area (10 points)

Value passes if the `Value` field holds 1 to 5. Product area passes if at least one is linked. If the workspace has no such field at all, mark the check not applicable and leave it out of the score.

### Feature type

If a feature is typed Internal but the work is customer-facing (customers see, buy, or ask for it), flag it: to-do "Change the type to Feature" with a one-sentence reason, and score it as a Feature. Otherwise an Internal item is scored with the lighter PRD rules below.

### PRD (40 points)

Read the description and every requirement. Score 4 categories as 2 complete, 1 partial, or 0 missing, and write one specific action for anything below complete:
- Problem: the customer or business problem, from the customer's side, not the solution restated.
- Persona: who uses or buys it (admin, operator, migration engineer, and so on).
- Evidence: named accounts, support cases, blocked deals, or a named competitive gap. A Customers field with names counts as partial unless the PRD ties them to the problem.
- Scope and use cases: enough for engineering to size it. An out-of-scope list is not required.

Business value, success metrics, and an out-of-scope list are not scored. For true Internal items (typed Internal and not flagged), score Problem and Scope only.

### Engineering review preview (shown, never scored)

Skip this section if the person chose to leave the preview out. Otherwise apply the engineering team's PRD quality guide:
- Intake: 9 yes or no basics, in this order: problem, customer value, persona, success metrics, scope, numbered requirements, acceptance criteria, dependencies, risks.
- Technical review readiness: score 8 dimensions from 0 (missing) to 4 (strong):
  - D1 Scope and completeness: what is missing that would block implementation or testing, unstated assumptions, missing scenarios.
  - D2 Risk: what existing workflows could break, worst realistic outcome, highest-risk dependency.
  - D3 Testability: can each requirement be verified, are inputs, outputs, and limits stated.
  - D4 Coverage: positive, negative, edge, and error cases, upgrade and compatibility paths.
  - D5 Acceptance criteria: pass or fail criteria per requirement.
  - D6 Release readiness: rollout, flags, migration, documentation, support handoff, rollback.
  - D7 Regression and detection: what to retest, how failures in production are detected.
  - D8 Automation readiness: can the tests be automated, are the hooks and data there.
- The full guide is in `references/engineering-prd-quality-guide.md`; read it when a call is close.
- Up to 3 blockers, each tagged with its dimension and specific to the feature. A requirement copied from another feature counts against D1, and the blocker names the feature it came from.

## Step 4: Score and build the page

Write `judged.json`: a list with one record per feature, in the report's order, holding only your judgment. `build.py` merges it with `prepared/mechanical.json`; a value you write wins over the prepared one. Put all action and feedback text in plain text; the script escapes it and turns Aha! references into typed links.

Writing this file is the slowest part of a run, so keep it lean:
- Write only the judgment fields below, and leave out any whose value is its default (shown in brackets).
- Keep each note, feedback item, and blocker to one sentence.
- Write `fb` only for PRD categories below 2.

Judgment fields:

- `id`
- `ini_s` ("pass", "fail", or "blocked"), `ini_note` (the action when failing, or the person's note when blocked) [empty]. A blocked initiative also marks the goal check blocked.
- `goal_note`: the action from the open-goal rule, only when `prepared/mechanical.json` shows `goal_s` "fail" [the reason `prepare.py` wrote]
- `mf_target`: the initiative Z for the master feature action, only when `mf_s` is "fail" [the feature's current initiative]
- `internal`: true only for items typed Internal that you did not flag [false]; `mistyped`: the one-sentence reason for a flagged Internal item [empty]
- `value_na` (true if the workspace has no Value field) [false], `pa_na` (true if the workspace has no product area link) [false]
- `prd`: `{"Problem": 0-2, "Persona": 0-2, "Evidence": 0-2, "Scope": 0-2}`, and `fb`: the action text for each category below 2 [none]
- Only with the engineering review preview: `intake`: 9 true or false values in the Step 3 order; `d`: 8 values from 0 to 4; `blockers`: up to 3 `[dimension index 0-7, text]` pairs [none]

`prepare.py` fills these, and you can override any of them by writing it: `name`, `pm` (full name), `status`, `kind` (the Aha! type), `area` (product area name) [empty], `ini_id`, `ini_name` [empty], `goal_id`, `goal_name` (the open goal, or the closed one) [empty], `goal_s` ("pass", "fail", or "blocked" when the initiative is blocked), `mf_s` ("pass", "fail", or "na" when there is no master feature) ["na"], `mf_note` [empty], `value` (the 1 to 5 value as text) [null], `pa` (true if a product area is linked) [false], `feature_goals`: true if the feature itself lists goals [false].

Write `meta.json`:

```json
{
  "title": "<label> feature readiness",
  "eyebrow": "<label>",
  "report_url": "<the report link>",
  "pulled": "Pulled from Aha! on <date> at <time and zone>.",
  "source": "Source: Aha! report <report name>, with each feature's description, requirements, initiative, goal, master feature, Value, and product area."
}
```

Run, from the working folder, with the reference prefixes of the records you fetched (for example CTM,CONTM):

```
python3 <this skill's folder>/scripts/build.py --features judged.json --prepared prepared/mechanical.json --meta meta.json --host https://bmc.aha.io --prefixes CTM,CONTM --out readiness.html
```

Add `--no-eng` if the person chose to leave out the engineering review preview; the page then leaves it out too. If a record is missing a required field, or `judged.json` and the prepared records do not list the same features, the script stops and says which; fix `judged.json` and run it again.

It prints the counts and writes `readiness.html` (one self-contained page) and `data.json`. Ready means the initiative fits and rolls up to an open goal, the PRD states the problem, a Value is entered, and a product area is linked. Waiting means the initiative is blocked and the rest is met. The score is points earned over points available: PRD 40, initiative and open goal 25, master feature 15, Value 10, product area 10, leaving out checks that are blocked or not applicable.

## Step 5: Publish the page

Publish `readiness.html` as an HTML artifact titled "<label> feature readiness", using the artifact tool this session has. Publish the file as it is; do not retype or edit it. If no artifact tool is available, send the person `readiness.html` as a file.

To re-run the same report later, rebuild and republish to the same artifact.

## Step 6: Reply

Lead with the counts: how many are Ready, Not ready, and Waiting, and the average score. Then name, in one or two sentences each: features on closed goals or with no goal, mistyped Internal items, and anything you could not read. Say the page is private until they share it, and that sharing it publicly exposes customer names in the PRDs. Do not restate every feature; the page carries them.
