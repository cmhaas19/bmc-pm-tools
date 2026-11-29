---
name: aha-feature-readiness
description: Check every feature in an Aha! report for release readiness and publish the results as an interactive web page with a score and to-do list per feature (initiative and open-goal rollup, master feature, Value, product area, PRD quality, engineering review preview). Use this whenever someone shares an Aha! report link (aha.io/bookmarks/custom_pivots/...) and asks about feature readiness, release readiness, whether features are ready, or a readiness check, audit, or review. Load it before calling any Aha! tool, instead of answering from the Aha! connector alone.
---

# Aha! feature readiness

Use this when someone gives an Aha! report link (bmc.aha.io/bookmarks/custom_pivots/...) and wants each feature checked for release readiness, or asks to run the feature readiness audit. It works for any team and any workspace. The output is a published web page with a summary, readiness by PM, filters, and one card per feature with a to-do list and an engineering review preview.

## What you need

- The BMC Aha! connector (tools named like `get_report_data` and `read_records`). If it is not connected, stop and ask the person to connect it.
- Code execution, to parse Aha! output, run `scripts/build.py`, and write the page.
- A way to publish an HTML page as an artifact. If there is none, deliver the HTML file instead.

This skill's folder holds everything else: `scripts/build.py` does the score math and builds the page, `scripts/names.py` checks feature names against the rules a script can apply (its word lists are in `references/naming-terms.json`), and `assets/` holds the page's design (`page.html`, `app.css`, `app.js`). Do not rewrite or restyle them.

## Ground rules

- Read-only. Never change anything in Aha!. Every recommendation is text for the feature's PM to act on.
- Never recommend clearing a feature's initiative, editing a master feature (epic), or linking a feature directly to a goal. The one exception: when a master feature is under the feature's own initiative but also links to a different goal, recommend clearing that goal from the master feature (Step 3).
- Nothing invented. Feedback names what is or is not in the PRD. Never guess an account, a number, or a quote. If a field is missing, say it is missing.
- Every Aha! reference in text is a link, names its record type, and is followed by the record's name: "initiative CTM-S-12 (Get new customers live in days)". Write only the type and reference, such as "feature CTM-2289", "initiative CTM-S-12", "master feature CTM-E-190", "goal CONTM-G-10", or "requirement CTM-2380-4"; the script adds the link and, from `records` in `meta.json`, the name. Paths: features `/features/`, initiatives `/initiatives/`, master features `/epics/`, goals `/strategic_imperatives/`, requirements `/requirements/`, all under the account's aha.io host. Jira keys link to the team's Jira site if the feature shows one.
- Plain words, sentence case, no em-dashes or en-dashes, serial comma. Each feedback item is one or two sentences the PM can act on without asking what you meant. "Strengthen evidence" is not acceptable; "Name the accounts behind this ask (the PRD mentions 'several banks' but names none)" is.
- Record when data was pulled, in the person's time zone, and put it on the page.

## Step 1: Ask before starting

Ask the person, in one message, before fetching anything:
1. Any features whose initiative is waiting on a decision outside the team (for example, an initiative or goal that is not set up yet). Those get the initiative check marked Waiting with the note they give, and it is left out of the score.
2. A short label for the page header, such as "Control-M SaaS · April 2027 release". Default to the report's name.
3. Whether to include the engineering review preview. Say it is included by default, never changes the score, and that leaving it out makes the run noticeably faster.

If they don't answer, go ahead with no Waiting items, the report name, and the engineering review preview included, and say so in the final reply.

## Step 2: Fetch from Aha!

Speed matters: a report can hold 50 or more features. Fetch in at most 4 rounds. Within a round, send every call in the same turn so they run in parallel. Each `read_records` call takes a list in `record_ids`; read many records per call instead of one at a time. Large results may be saved to a file; parse those with code instead of reading them whole.

1. Report: the report ID is the first long number after `custom_pivots/` in the link. Call `get_report_data` with it. Collect every feature reference number in the rows (pattern like `ABC-123`, not `-S-`, `-E-`, `-G-`, or `-R-` records). Keep the report's name and URL.
2. Features: `read_records` with `fields: "detailed"`, `include: ["requirement"]`, and `association_fields: "detailed"`, about 20 features per call, all calls in one turn. For each feature keep: name (exactly as stored, copied with code so stray spaces, line breaks, and invisible characters survive), workspace (product) name, description, requirements (name and description), workflow status, workflow kind (type), assignee (PM), `updated_at`, initiative reference, master feature reference, goals, custom field `Value`, custom object link `Product area`, and Jira links if present.
3. In one turn, in parallel:
   - Initiatives: every distinct initiative in one call (`fields: "detailed"`), for its name, description, workflow status, and goals.
   - Master features: every distinct master feature in one call (`fields: "standard"`, `include: ["goal"]`), for its initiative and goals.
   - Product area names: every distinct `Product area` record ID in one call (`record_type: "custom_table_record"`, `fields: "minimal"`). If that fails, show "Product area set" without the name.
4. Goals: every distinct goal from the initiatives in one call (`fields: "detailed"`, `include: ["initiative"]`, `association_fields: "standard"`). The goal record lists its initiatives with their descriptions; use that list for initiative fit (Step 3).
5. Note the time you finished fetching.

## Step 3: Judge each feature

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

### Initiative fit (20 points)

Compare the feature (name, description, requirements, product area) with the initiatives under the open goals in the same workspace, using each initiative's outcome. Pass when the current initiative is the one whose outcome the feature serves and it rolls up to an open goal. Otherwise fail, with a one-sentence action naming the target initiative. A feature that serves two outcomes gets a split recommendation naming both. If the person marked the feature as waiting, the check is Waiting with their note.

### Master feature (7 points)

Pass if the feature has no master feature, or its master feature links to no initiative and no goal, or every initiative and goal the master feature links to is the feature's own: its initiative, and the goals that initiative links to. Fail only when the master feature links to a different initiative or a different goal. The action depends on which:
- A different initiative: remove master feature X, which links to initiative Y, and pick one under initiative Z if one exists, or leave it empty.
- Only a different goal, while its initiative is the feature's own or it has none: clear goal Y from master feature X. Name every such goal. A feature with no initiative fails when its master feature links to any initiative or goal. If the initiative check is Waiting, still judge the master feature.

### Value (15 points) and product area (8 points)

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

### Feature name (10 points)

A feature name says what the customer, operator, or engineering team can do once the feature ships, and does not describe how the feature is built. The description holds the user story, the mechanism, and the rationale.

1. Capability first. Start with a present-tense verb, then the object, then a qualifier if one is needed: "Attach job output to email alerts", "Fail over EMEA tenants to a second region".
2. Short. Aim for 2 to 6 words, and allow up to 8 when a qualifier such as a region, object, or limit is needed. Anything over 8 words fails.
3. No prefix that repeats a field. Do not prefix the name with the product, product group, product area, or a category the record already carries ("SaaS -", "Control-M SaaS –", "Data Assurance -", "SaaS Migration -", "Usage Analytics - SaaS -", "Platform Availability -", "SaaS Compliance -"). Product names stay in the name only when the feature spans two products ("Single sign-on between Control-M SaaS and Beacon").
4. One capability per feature. No "&", no "/" joining alternatives, and no lists of 3 or more items. "Control-M/Server" is a product name and does not count as a slash.
5. Customer and domain language. No parameter names (ALL_CAPS_WITH_UNDERSCORES), no internal shorthand ("CCP", or "pod" when an outcome exists), and no deck or marketing words ("Hyper-Scale", "Actionable Insights", "Enhancement", "hardening").
6. No filler. No "Ability to", "Support for", "Support", "Enhancement", "New", "Improvements", or "-ing" openers ("Managing", "Tracking", "storing").
7. No status or notes in the name. No "placeholder", "WIP", "TBD", "[DEPRECATED]", and no explanation in parentheses. A short term of up to 3 words in parentheses at the very end is fine and does not count toward rule 2, such as "Lock SaaS backups against change or deletion (immutable backup)".
8. Consistent terms. Use one term per concept across the report: "Unified View", not "Hybrid view" or "Unified view"; "Australia", not "AUS". Use vendor spelling ("Db2", not "DB2"). Use sentence case, not Title Case.
9. Matches the record. The name describes the same work as the description and requirements, a deployment word in the name matches the product area ("SaaS" in the name of a Self-Hosted product area fails), and no two features in the report have names that are the same or nearly the same for different work.

`scripts/names.py` applies rules 2, 3, 4, 6, and 7, the parameter-name part of rule 5, and the Title Case part of rule 8. Before judging names, write `names.json` with code (a list of `id`, `name`, `area`, and `group`, the workspace name) and run `python3 <this skill's folder>/scripts/names.py names.json`. It prints each feature's flags as `[rule, reason]` pairs. Then judge, from the name, the description, and every other name in the report: rule 1, the rest of rule 5, the rest of rule 8 (terms across the report and vendor spelling), and rule 9. Keep each script flag that is right for this feature. Drop one that is wrong, such as a slash inside a product name the word list does not know, by leaving it out of `name_issues`.

For every failing name, recommend a new name that passes every rule, and check it with `python3 <this skill's folder>/scripts/names.py --name "<new name>" --area "<area>" --group "<workspace>"`. When a name joins several capabilities, recommend one name for the capability the feature as a whole delivers. Never recommend splitting the feature. Never rename anything in Aha!. The recommended name only appears on the page. The name is scored all or nothing: 10 points when `name_s` is "pass", and a failing name keeps the feature from Ready.

## Step 4: Score and build the page

Write `judged.json`: a list with one record per feature. Put all action and feedback text in plain text; the script escapes it and turns Aha! references into typed links.

Writing this file is the slowest part of a run, so keep it lean:
- Leave out any field whose value is its default (shown in brackets below). The script fills it in.
- Keep each note, feedback item, and blocker to one sentence.
- Write `fb` only for PRD categories below 2.

Fields:

- `id`, `name`, `pm` (full name), `status`, `kind` (the Aha! type), `area` (product area name) [empty]
- `internal`: true only for items typed Internal that you did not flag [false]; `mistyped`: the one-sentence reason for a flagged Internal item [empty]
- `ini_id`, `ini_name` [empty], `ini_s` ("pass", "fail", or "blocked"), `ini_note` (the action, or the person's note when blocked) [empty]
- `goal_id`, `goal_name` (the open goal, or the closed one) [empty], `goal_s` ("pass", "fail", or "blocked" when the initiative is blocked), `goal_note` (the action when failing) [empty]
- `mf_s` ("pass", "fail", or "na" when there is no master feature) ["na"], `mf_note` [empty]
- `value` (the 1 to 5 value as text) [null], `value_na` (true if the workspace has no Value field) [false], `pa` (true if a product area is linked) [false], `pa_na` (true if the workspace has no product area link) [false]
- `feature_goals`: true if the feature itself lists goals [false]
- `prd`: `{"Problem": 0-2, "Persona": 0-2, "Evidence": 0-2, "Scope": 0-2}`, and `fb`: the action text for each category below 2 [none]
- `group`: the workspace (product) name, used for the rule 3 prefix check [empty]
- `name_s`: "pass" or "fail" ["pass" when `names.py` finds nothing, otherwise "fail"]; `name_issues`: `[rule number, one-sentence reason]` pairs for the script flags you keep plus your own judgment [the script flags]; `name_new`: the recommended name, required when `name_s` is "fail", and it must pass every rule; `name_mismatch`: one sentence when rule 9 finds that the name, product area, or description disagree, or that two features' names collide (name the other feature) [empty]
- Only with the engineering review preview: `intake`: 9 true or false values in the Step 3 order; `d`: 8 values from 0 to 4; `blockers`: up to 3 `[dimension index 0-7, text]` pairs [none]

Write `meta.json`:

```json
{
  "title": "<label> feature readiness",
  "eyebrow": "<label>",
  "report_url": "<the report link>",
  "pulled": "Pulled from Aha! on <date> at <time and zone>.",
  "source": "Source: Aha! report <report name>, with each feature's description, requirements, initiative, goal, master feature, Value, and product area.",
  "records": {"CTM-S-12": "Get new customers live in days", "CTM-2380-4": "New API: Place a new public key"}
}
```

Build `records` with code from everything you fetched: every feature, requirement, initiative (including those listed under each goal), master feature, and goal, mapped from its reference to its name. The script adds each name after the first mention of that reference in a note, so a reader knows the record without opening it.

Run, from the working folder, with the reference prefixes of the records you fetched (for example CTM,CONTM):

```
python3 <this skill's folder>/scripts/build.py --features judged.json --meta meta.json --host https://bmc.aha.io --prefixes CTM,CONTM --out readiness.html
```

Add `--no-eng` if the person chose to leave out the engineering review preview; the page then leaves it out too. If a record is missing a required field, or a recommended name fails a script rule, the script stops and names the feature and the field; fix that record and run it again.

It prints the counts and writes `readiness.html` (one self-contained page) and `data.json`. Ready means the initiative fits and rolls up to an open goal, the PRD states the problem, a Value is entered, a product area is linked, and the name passes. Waiting means the initiative is blocked and the rest is met. The score is points earned over points available: PRD 40, initiative and open goal 20, Value 15, name 10, product area 8, master feature 7, leaving out checks that are blocked or not applicable. The name is not a to-do: the page shows the recommended name in its own Name section on the card, and counts the names to fix.

## Step 5: Publish the page

Publish `readiness.html` as an HTML artifact titled "<label> feature readiness", using the artifact tool this session has. Publish the file as it is; do not retype or edit it. If no artifact tool is available, send the person `readiness.html` as a file.

To re-run the same report later, rebuild and republish to the same artifact.

## Step 6: Reply

Lead with the counts: how many are Ready, Not ready, and Waiting, and the average score. Then name, in one or two sentences each: features on closed goals or with no goal, mistyped Internal items, and anything you could not read. Add one sentence with the number of feature names that fail the naming standard and the feature IDs of any rule 9 mismatches. Say the page is private until they share it, and that sharing it publicly exposes customer names in the PRDs. Do not restate every feature; the page carries them.
