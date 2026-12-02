---
name: aha-feature-readiness
description: Check every feature in an Aha! report for release readiness and publish the results as an interactive web page with a score and to-do list per feature (initiative and open-goal rollup, master feature, Value, product area, PRD quality, engineering review preview), plus a Goals and initiatives tab that checks every open goal and initiative on the report's workspace line. Use this whenever someone shares an Aha! report link (aha.io/bookmarks/custom_pivots/...) and asks about feature readiness, release readiness, whether features are ready, or a readiness check, audit, or review. Load it before calling any Aha! tool, instead of answering from the Aha! connector alone.
---

# Aha! feature readiness

Use this when someone gives an Aha! report link (bmc.aha.io/bookmarks/custom_pivots/...) and wants each feature checked for release readiness, or asks to run the feature readiness audit. It works for any team and any workspace. The output is a published web page with a summary, readiness by PM, filters, and one card per feature with a to-do list and an engineering review preview. A second tab checks the goals and initiatives on the report's workspace line.

## What you need

- The BMC Aha! connector (tools named like `get_report_data` and `read_records`). If it is not connected, stop and ask the person to connect it.
- Code execution, to parse Aha! output, run `scripts/build.py`, and write the page.
- A way to publish an HTML page as an artifact. If there is none, deliver the HTML file instead.

This skill's folder holds everything else: `scripts/build.py` does the score math and builds the page, `scripts/names.py` checks feature, goal, and initiative names against the rules a script can apply (its word lists are in `references/naming-terms.json`), and `assets/` holds the page's design (`page.html`, `app.css`, `app.js`). Do not rewrite or restyle them.

## Ground rules

- Read-only. Never change anything in Aha!. Every recommendation is text for the feature's PM to act on.
- Never recommend clearing a feature's initiative, editing a master feature (epic), or linking a feature directly to a goal. The one exception: when a master feature is under the feature's own initiative but also links to a different goal, recommend clearing that goal from the master feature (Step 3).
- Nothing invented. Feedback names what is or is not in the PRD. Never guess an account, a number, or a quote. If a field is missing, say it is missing.
- Every Aha! reference in text is a link, names its record type, and is followed by the record's name: "initiative CTM-S-12 (Get new customers live in days)". Write only the type and reference, such as "feature CTM-2289", "initiative CTM-S-12", "master feature CTM-E-190", "goal CONTM-G-10", or "requirement CTM-2380-4"; the script adds the link and, from `records` in `meta.json`, the name. Paths: features `/features/`, initiatives `/initiatives/`, master features `/epics/`, goals `/strategic_imperatives/`, requirements `/requirements/`, all under the account's aha.io host. Jira keys link to the team's Jira site if the feature shows one.
- Plain words, sentence case, no em-dashes or en-dashes, serial comma. Each feedback item is one or two sentences the PM can act on without asking what you meant. "Strengthen evidence" is not acceptable; "Name the accounts behind this ask (the PRD mentions 'several banks' but names none)" is.
- Record when data was pulled, in the person's time zone, and put it on the page.

## Step 1: Ask before starting

Ask the person, in one message, before fetching anything:
1. Whether a feature needs a name that meets the naming standard to be Ready. Strict (the default): a failing name blocks Ready. Optional: a failing name gets a warning and a recommended name, but is left out of the score and does not block Ready.
2. Whether a feature needs an Engineering size to be Ready. Strict (the default): a missing size blocks Ready. Strict also splits Value's 15 points evenly: 7.5 for Value and 7.5 for Engineering size. Optional: a missing size is a to-do but does not block Ready, Value keeps its 15 points, and size earns none.
3. A short label for the page header, such as "Control-M SaaS · April 2027 release". Default to the report's name.
4. Whether to include the engineering review preview. Say it is included by default, never changes the score, and that leaving it out makes the run noticeably faster.
5. Whether to include the Goals and initiatives tab, which checks every open goal and initiative on the report's workspace line. Say it is included by default and that leaving it out makes the run faster.

If they don't answer, go ahead with strict names, strict Engineering size, the report name, the engineering review preview, and the Goals and initiatives tab, and say so in the final reply.

## Step 2: Fetch from Aha!

Speed matters: a report can hold 50 or more features. Fetch in at most 4 rounds, or 5 with the Goals and initiatives tab. Within a round, send every call in the same turn so they run in parallel. Each `read_records` call takes a list in `record_ids`; read many records per call instead of one at a time. Large results may be saved to a file; parse those with code instead of reading them whole.

1. Report: the report ID is the first long number after `custom_pivots/` in the link. Call `get_report_data` with it. In the same turn, call `find_idea_portals` once and keep the ID of the portal named Deal and Migration Blockers; if there is none, no feature has a logged blocker, and the final reply says so. Collect every feature reference number in the rows (pattern like `ABC-123`, not `-S-`, `-E-`, `-G-`, or `-R-` records). Keep the report's name and URL.
2. Features: `read_records` with `fields: "detailed"`, `include: ["requirement"]`, and `association_fields: "detailed"`, about 20 features per call, all calls in one turn. For each feature keep: name (exactly as stored, copied with code so stray spaces, line breaks, and invisible characters survive), workspace (product) name, description, requirements (name and description), workflow status, workflow kind (type), assignee (PM), `updated_at`, initiative reference, master feature reference, goals, custom fields `Value` and `Engineering size`, custom object link `Product area`, Jira links if present, and, for logged blockers, the feature's `record_links` and `ideas` and each requirement's `ideas`.
3. In one turn, in parallel:
   - Initiatives: every distinct initiative (`fields: "detailed"`), about 20 per call, for its name, description, workflow status, and goals. With the Goals and initiatives tab, add `include: ["feature"]` and `association_fields: "minimal"`, which also gives `created_by_user`, `created_at`, `assigned_to_user` (the owner), and `features.total_count`. Responses get large (one initiative can hold 150 or more features); parse the saved files with code.
   - Master features: every distinct master feature in one call (`fields: "standard"`, `include: ["goal"]`), for its initiative and goals.
   - Logged blockers: every distinct idea linked to a feature, in one call (`fields: "detailed"`). A linked idea is one in the feature's `ideas`, in a requirement's `ideas`, or in the feature's `record_links` (either list) where the other record's type is `idea`. The feature payload names the idea but not its portal, and the workspace prefix does not tell either: Deal and Migration Blockers shares the INIDEAS workspace with the internal ideas portal. The idea record does: it is a logged blocker when its `restricted_idea_portal_ids` holds the portal's ID. If that list is empty on every idea, compare `submitted_idea_portal_record_url` instead, whose domain is the portal's own. For each logged blocker keep its reference, name, workflow status, and the custom fields `Customers Benefiting`, `ARR or opportunity amount`, `Deal type`, `Blocker type`, `How bad`, `Existing Workaround`, and `Opportunity link`. Skip this call when there is no such portal or no feature links an idea. Responses carry every comment; parse the saved file with code.
   - Product area names: every distinct `Product area` record ID in one call (`record_type: "custom_table_record"`, `fields: "minimal"`). If that fails, show "Product area set" without the name.
   - With the Goals and initiatives tab, the workspace line: `find_project` with `include_descendants: true` for each distinct reference prefix on the features and on their initiatives and goals (for example CTM and CONTM). A parent workspace returns its whole line in `workspace_line_scope`; a child returns only itself. The line is every workspace any of these calls returns.
4. Goals: every distinct goal from the initiatives in one call (`fields: "detailed"`, `include: ["initiative"]`, `association_fields: "standard"`). The goal record lists its initiatives with their descriptions; use that list for initiative fit (Step 3). With the Goals and initiatives tab, also read every goal on the line, one call per workspace (`record_type: "goal"`, `project_id`, `fields: "detailed"`, `include: ["initiative"]`), in the same turn. Goals carry name, description, `success_metric` (name and status), `time_frame`, `progress`, `created_at`, and features linked straight to the goal. They carry no creator, owner, or workflow status.
5. With the Goals and initiatives tab: every initiative under an open goal on the line that round 3 did not read, with the same parameters as round 3.
6. Note the time you finished fetching. Both tabs share this pull time.

## Step 3: Judge each feature

### Open-goal rollup

A feature rolls up to an open goal when its initiative links to at least one goal that is open. Do not use goal name prefixes; this works for any team.

A goal is closed if any of these is true, and open otherwise:
- Its time frame is Deprecated or a dated period that has ended (for example FY26 once FY27 has started).
- Its progress is 100.
- Its status is Abandoned or Achieved. The status is the goal's workflow status, not the status of its success metric. The Aha! API returns no workflow status on goals, so in practice the time frame and progress decide.

The Goals and initiatives tab uses this same test. An initiative whose workflow status category is done or will-not-do does not count, whatever its goal.

- Pass: the initiative is open and links to an open goal.
- Fail: no initiative, the initiative has no goal, or all its goals are closed. Action: name the open goal and an initiative under it that fits the feature, or say none fits and name the closest.
- If the feature itself lists goals, add a to-do: "Clear the goal on the feature. Features link to initiatives, never to goals." This is not scored.

### Initiative fit (20 points)

Compare the feature (name, description, requirements, product area) with the initiatives under the open goals in the same workspace, using each initiative's outcome. Pass when the current initiative is the one whose outcome the feature serves and it rolls up to an open goal. Otherwise fail, with a one-sentence action naming the target initiative. A feature that serves two outcomes gets a split recommendation naming both.

### Master feature (7 points)

Pass if the feature has no master feature, or its master feature links to no initiative and no goal, or every initiative and goal the master feature links to is the feature's own: its initiative, and the goals that initiative links to. Fail only when the master feature links to a different initiative or a different goal. The action depends on which:
- A different initiative: remove master feature X, which links to initiative Y, and pick one under initiative Z if one exists, or leave it empty.
- Only a different goal, while its initiative is the feature's own or it has none: clear goal Y from master feature X. Name every such goal. A feature with no initiative fails when its master feature links to any initiative or goal.

### Value (15 points, or 7.5 with strict size) and product area (8 points)

Value passes if the `Value` field holds 1 to 5. Product area passes if at least one is linked. If the workspace has no such field at all, mark the check not applicable and leave it out of the score.

### Value check (shown, never scored)

For each feature that rolls up to an open goal, work out what the Value should be and write it in `value_calc`. Do this whether or not a Value is entered. Read the whole feature first: its description, every requirement, its initiative's outcome, and the open goal's success metric. Rate the feature against that metric:

- 5: directly moves the goal metric and is required to reach it, backed by named accounts or ACV. Examples are a logged deal or migration blocker, or a residency or certification requirement on a named pursuit.
- 4: a large contribution to the metric, backed by a specific source such as named accounts, a VoC finding, a cluster of support tickets, or Pendo usage data.
- 3: a real contribution to the goal, but the evidence is indirect or the impact on the metric is not traceable.
- 2: enabling or adjacent work that helps the goal through something else.
- 1: a marginal effect on the goal metric.

How to apply the scale:

- Pick the highest level whose every condition the feature meets. Judge from what the feature says, not from the Value entered.
- Levels 4 and 5 need the source written in the feature. A claim with no source ("customers want this") stops at 3.
- When the initiative links to several open goals, rate against the one the feature serves best, and name it in the note.
- Skip the check, and leave `value_calc` out, when the feature does not roll up to an open goal (`goal_s` is "fail"), the workspace has no Value field, or the open goal has no success metric to rate against.
- Write `value_note` when `value_calc` differs from the Value entered or no Value is entered: one sentence naming what in the feature sets the level, such as "The PRD names 3 accounts blocked on this, but the goal can be reached without it."

Judgment rules:

- Required means the goal cannot be reached for that account without it and no workaround exists today. A feature that replaces a manual process that works today stops at 4, however many accounts it names.
- A certification or residency requirement reaches 5 only when a named pursuit (a prospect or open opportunity) depends on it. Requirements backed only by existing customers, or by a regulation with no named pursuit, stop at 4. A corporate certification with no named pursuit stops at 3.
- One named account with no ACV and no logged blocker stops at 4. One support case stops at 3.
- These count as 2: re-architecture, CI and CD, repo splits, architecture or rollout definitions, proofs of concept, developer tooling, cost-to-serve or margin work, and run-the-business upkeep such as database version upgrades. They help the goal through something else.
- A legal or compliance gate on a sellable SKU (for example, opt-in selective backup required before the DR SKU can sell in a region) scores with the SKU, not as enabling work.
- Work that directly moves its initiative's stated outcome is at least 3, even with one named account.
- These are not evidence and cannot lift a feature above 3: unfilled PRD template text, a rationale copied from another feature (name that feature in the note), a rationale written for a different product (for example, self-hosted text on a SaaS feature), and category claims with no source, such as "most banks require this".
- Named accounts must fit the feature's scope. Accounts that don't fit (for example, a Canada and Australia DR feature listing customers with no tenants there) do not count, and the note says so.
- Features that are parts of the same offering, such as one DR SKU across regions, get the same level unless their evidence differs. When two such features would land on different levels, say why in the note.
- When a feature's product area belongs to a different product line from the report (for example, a Self-Hosted area on a SaaS release report), say so in the note and name it as an ownership question.

Logged blockers: write the references of the feature's logged blockers (Step 2) in `blocker_ids`. A logged blocker is evidence like any other: read its customers, ARR or opportunity amount, how bad it is, and its existing workaround, and apply the rules above. Features with none leave the field out.

Write `value_raise` when one action would raise the feature one level: one sentence naming that single action, such as "Log Excellus's missing email output attachment as a migration blocker and link it to this feature to reach 5" or "Attach the Santander migration ACV to reach 5". Use only accounts, amounts, and blockers the feature or its linked records already name. Never invent an account, an amount, or a blocker. Leave it out when no single action would do it. The skill only recommends the action; it never writes to Aha!.

The script compares the two. A Value that differs gets a warning symbol on the page and a to-do, and a feature with no Value gets the calculated Value as a suggestion. `value_raise` becomes a to-do labeled Value. None of these changes the score or Ready, and each of these to-dos says so.

### Engineering size (7.5 points with strict size, otherwise none)

Engineering size passes if the `Engineering size` custom field holds any value, such as XS, S, M, L, or XL. When size is strict, it earns 7.5 points, Value earns the other 7.5, and a missing size blocks Ready. When size is optional, it earns no points, Value earns 15, and a missing size does not block Ready. Either way the script adds the to-do. If the workspace has no such field at all, mark it not applicable.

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

### Feature name (10 points, or none with optional names)

A feature name says what the customer, operator, or engineering team can do once the feature ships, and does not describe how the feature is built. The description holds the user story, the mechanism, and the rationale.

1. Capability first. Start with a present-tense verb, then the object, then a qualifier if one is needed: "Attach job output to email alerts", "Fail over EMEA tenants to a second region".
2. Short. Aim for 2 to 6 words, and allow up to 10 when a qualifier such as a region, object, or limit is needed. Anything over 10 words fails.
3. No prefix that repeats a field. Do not prefix the name with the product, product group, product area, or a category the record already carries ("SaaS -", "Control-M SaaS –", "Data Assurance -", "SaaS Migration -", "Usage Analytics - SaaS -", "Platform Availability -", "SaaS Compliance -"). Product names stay in the name only when the feature spans two products ("Single sign-on between Control-M SaaS and Beacon").
4. One capability per feature. No "&", no "/" joining alternatives, and no lists of 3 or more items. "Control-M/Server" is a product name and does not count as a slash.
5. Customer and domain language. No parameter names (ALL_CAPS_WITH_UNDERSCORES), no internal shorthand ("CCP", or "pod" when an outcome exists), and no deck or marketing words ("Hyper-Scale", "Actionable Insights", "Enhancement", "hardening").
6. No filler. No "Ability to", "Support for", "Support", "Enhancement", "New", "Improvements", or "-ing" openers ("Managing", "Tracking", "storing").
7. No status or notes in the name. No "placeholder", "WIP", "TBD", "[DEPRECATED]", and no explanation in parentheses. A short term of up to 3 words in parentheses at the very end is fine and does not count toward rule 2, such as "Lock SaaS backups against change or deletion (immutable backup)".
8. Consistent terms. Use one term per concept across the report: "Unified View", not "Hybrid view" or "Unified view"; "Australia", not "AUS". Use vendor spelling ("Db2", not "DB2"). Use sentence case, not Title Case.
9. Matches the record. The name describes the same work as the description and requirements, a deployment word in the name matches the product area ("SaaS" in the name of a Self-Hosted product area fails), and no two features in the report have names that are the same or nearly the same for different work.

`scripts/names.py` applies rules 2, 3, 4, 6, and 7, the parameter-name part of rule 5, and the Title Case part of rule 8. Before judging names, write `names.json` with code (a list of `id`, `name`, `area`, and `group`, the workspace name) and run `python3 <this skill's folder>/scripts/names.py names.json`. It prints each feature's flags as `[rule, reason]` pairs. Then judge, from the name, the description, and every other name in the report: rule 1, the rest of rule 5, the rest of rule 8 (terms across the report and vendor spelling), and rule 9. Keep each script flag that is right for this feature. Drop one that is wrong, such as a slash inside a product name the word list does not know, by leaving it out of `name_issues`.

For every failing name, recommend a new name that passes every rule, and check it with `python3 <this skill's folder>/scripts/names.py --name "<new name>" --area "<area>" --group "<workspace>"`. When a name joins several capabilities, recommend one name for the capability the feature as a whole delivers. Never recommend splitting the feature. Never rename anything in Aha!. The recommended name only appears on the page. The name is scored all or nothing: 10 points when `name_s` is "pass", and a failing name keeps the feature from Ready.

## Step 3b: Judge goals and initiatives

Skip this step if the person left out the Goals and initiatives tab.

Check every open goal on the workspace line, whether or not the report touches it, and every initiative under those goals. Also include every initiative that holds a report feature but sits under closed goals or no goal; the page lists those under "Report features outside open goals". Leave closed goals out of the checks, but include them in `goals.json` with `open: false` so initiatives can name them. A goal or initiative is in the report when a report feature rolls up to it; the script works this out from `ini_id` in `judged.json`. The same ground rules apply: read-only, nothing invented, and plain words.

Check only what standard Aha! fields support: name, description, success metric and its status, assigned to, workflow status, goal links, linked features, created date, and progress, plus judgment on the text in those fields. Never check or recommend anything that needs a custom field or a field the record does not have, such as a goal owner, scope or out-of-scope sections, or start and end dates. Read the time frame only to tell whether a goal is closed; never score it or show it.

### Goals (100 points)

- Metric (40): 5 checks at 8 each, judged by reading the success metric and the description: one lead measure; a target; a baseline or FY plan figure; a period stated in the metric or description; and an outcome, not output. A growth ACV goal can anchor on the fiscal year plan instead of a baseline, and a count such as accounts or migrations can sit beside the lead metric as supporting detail. Outcome, not output, fails when the measure counts what the team delivers, such as blockers resolved or features started, rather than a change for customers or the business. When any check misses, write one action sentence for the goal (`metric_note`), such as "Add the FY27 GRR target; the metric gives the 93.4% Q1 FY27 baseline only." For an output measure, name it and suggest the kind of outcome to measure, without inventing a number: "The metric counts Web UI blockers resolved, which is work done; measure a change for users instead, such as the share of active users working in the Web UI, with a target and today's figure."
- Required fields (25): description, success metric, and success metric status. The script checks these.
- Structure (20): the goal has open initiatives, and no features are linked straight to it (`direct_features`). The script checks these. When a goal has no initiatives and covers the same work as another goal, write `merge_note` naming the other goal: "This goal has no initiatives and covers the same file validation work as goal CONTM-G-17; merge it into that goal or close it."
- Name (15): a team prefix (SaaS:, Self-Hosted:, PX:, or Jett:), outcome first (starts with a verb), sentence case, and 10 words or fewer. Outcome first applies to every goal, even "SaaS: Foundation". If a goal belongs to a team with no prefix, such as the add-on goals, do not invent one; add a note (`notes`) saying the prefix needs agreeing with that team's product leader.

### Initiatives (100 points)

- Required fields (40): an owner in the standard Assigned to field, a description, and a workflow status, scored equally. The script checks these.
- Structure (40): exactly one goal, the goal is open, and the initiative is active. The script checks these from `goals` and `active` (false when the workflow status category is done or will-not-do).
- Name (20): outcome first, sentence case, 10 words or fewer, and no slash or dash joining two ideas. A team prefix is optional, but when there is one it must match the goal's team (SH: or Self-Hosted:, PX:, Jett:, or SaaS:).
- Recommended, not scored, and never blocking Ready: an Outcome line and a "How we know it worked" line in the description. Judge `outcome` and `measure`: true when the description states the outcome and how success is measured, as the SaaS initiatives do with **Outcome:** and **How we know it worked:** paragraphs. The page lists any that are missing under Recommended.
- Warning, not scored, and never blocking Ready: "No linked features" when the initiative has no features in any release (`features.total_count` is 0) and was created more than 45 days before the pull. The script works this out from `total`, `created_at`, and `as_of`.

Goals are grouped by their name prefix: SaaS, Self-Hosted, Product experience (PX:), Jett (AI), and No team prefix. An initiative belongs to its goal's team. Ready means every scored check passes, and goal and initiative names are always required for Ready, even when feature names are optional.

### Goal and initiative names

`scripts/names.py` applies the mechanical rules: the team prefix, sentence case, length, and a slash or dash joining two ideas. Run it for each name with `python3 <this skill's folder>/scripts/names.py --kind goal --name "<name>"`, or `--kind initiative --team "<goal's team>"`, or write the checks with code using `names.check_goal`. Judge outcome first yourself. When a name fails, recommend a new one only when you can write one that passes, and check it with the same command before using it. Otherwise leave `name_new` empty; the page says there is no recommended name yet.

## Step 4: Score and build the page

Write `judged.json`: a list with one record per feature. Put all action and feedback text in plain text; the script escapes it and turns Aha! references into typed links.

Writing this file is the slowest part of a run, so keep it lean:
- Leave out any field whose value is its default (shown in brackets below). The script fills it in.
- Keep each note, feedback item, and blocker to one sentence.
- Write `fb` only for PRD categories below 2.

Fields:

- `id`, `name`, `pm` (full name), `status`, `kind` (the Aha! type), `area` (product area name) [empty]
- `internal`: true only for items typed Internal that you did not flag [false]; `mistyped`: the one-sentence reason for a flagged Internal item [empty]
- `ini_id`, `ini_name` [empty], `ini_s` ("pass" or "fail"), `ini_note` (the action when failing) [empty]
- `goal_id`, `goal_name` (the open goal, or the closed one) [empty], `goal_s` ("pass" or "fail"), `goal_note` (the action when failing) [empty]
- `mf_s` ("pass", "fail", or "na" when there is no master feature) ["na"], `mf_note` [empty]
- `value` (the 1 to 5 value as text) [null], `value_na` (true if the workspace has no Value field) [false], `value_calc` (the Value the matrix supports, 1 to 5) [null, which skips the Value check], `value_note` (the one-sentence reason, required when `value_calc` differs from `value` or `value` is empty) [empty], `value_raise` (one sentence naming the single action that would raise `value_calc` one level, when one exists) [empty], `blocker_ids` (the references of the logged blockers linked to the feature, such as `["INIDEAS-I-52"]`) [empty list], `size` (the Engineering size value as text) [null], `size_na` (true if the workspace has no Engineering size field) [false], `pa` (true if a product area is linked) [false], `pa_na` (true if the workspace has no product area link) [false]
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
  "source": "Source: Aha! report <report name>, with each feature's description, requirements, initiative, goal, master feature, Value, Engineering size, and product area.",
  "records": {"CTM-S-12": "Get new customers live in days", "CTM-2380-4": "New API: Place a new public key"}
}
```

Build `records` with code from everything you fetched: every feature, requirement, initiative (including those listed under each goal), master feature, and goal, mapped from its reference to its name. The script adds each name after the first mention of that reference in a note, so a reader knows the record without opening it.

With the Goals and initiatives tab, also write `goals.json`: `{"as_of": "<the pull date, YYYY-MM-DD>", "goals": [...], "initiatives": [...]}`. Leave out fields at their defaults (in brackets).

Goals, one record per goal on the line and per goal an initiative links to:
- `id`, `name`, `open` (false for a closed goal; a closed goal needs nothing else)
- `desc`, `metric` (the success metric name), `metric_status`, `created_at` [empty]; `inis`: the IDs of the goal's initiatives [none]; `direct_features`: the number of features linked straight to the goal [0]
- For open goals: `m`: `{"one", "target", "base", "period", "outcome"}` as true or false; `metric_note`: required when any of the five is false; `merge_note` [empty]; `notes`: extra `[label, text]` to-dos [none]
- `name_s` ["pass" when `names.py` finds nothing, otherwise "fail"], `name_issues`: `[label, reason]` pairs [the script flags], `name_new` [empty]

Initiatives, one record per initiative under an open goal and per initiative that holds a report feature:
- `id`, `name`, `goals` (the IDs of every goal it links to), `outcome`, `measure` (true or false)
- `owner` (the assigned user's name), `status`, `desc`, `created_by`, `created_at` [empty]; `active` [true]; `total`: `features.total_count`, which counts every release [0]; `notes` [none]
- `name_s`, `name_issues`, `name_new`, as for goals

The script writes the standard to-dos (missing owner, description, Outcome or measure lines, status, one goal, closed goal, inactive, features on the goal, no initiatives) and links every reference. Only write the judged text: `metric_note`, `merge_note`, `notes`, and name issues.

Run, from the working folder, with the reference prefixes of the records you fetched (for example CTM,CONTM), adding the prefix of any logged blocker you name (for example INIDEAS) so it becomes a link:

```
python3 <this skill's folder>/scripts/build.py --features judged.json --meta meta.json --host https://bmc.aha.io --prefixes CTM,CONTM --goals goals.json --out readiness.html
```

Leave out `--goals` if the person left out the Goals and initiatives tab; the page then has the Features tab only.

Add `--no-eng` if the person chose to leave out the engineering review preview; the page then leaves it out too. Add `--names-optional` if they chose optional names; the name is then left out of the score, and the page shows a failing name with a warning symbol and says it changes neither the score nor Ready. Add `--size-optional` if they chose optional Engineering size; the page then says the size is not required for Ready, and the to-do says it changes neither the score nor Ready. If a record is missing a required field, or a recommended name fails a script rule, the script stops and names the record and the field; fix that record and run it again.

It prints the counts and writes `readiness.html` (one self-contained page) and `data.json`. Ready means the initiative fits and rolls up to an open goal, the PRD states the problem, a Value is entered, a product area is linked, an Engineering size is entered (unless size is optional), and the name passes (unless names are optional). The score is points earned over points available: PRD 40, initiative and open goal 20, Value 15 (or Value 7.5 and Engineering size 7.5 when size is strict), name 10 (none when names are optional), product area 8, master feature 7, leaving out checks that are not applicable. The Value check is never scored: it prints the number of features whose Value differs from the matrix, and on a second line the number of features at each calculated Value and the features calculated at 4 or 5 with no logged blocker. The name is not a to-do: the page shows the recommended name in its own Name section on the card, and counts the names to fix. With `--goals`, it also prints goals ready, initiatives ready, goals in the report, initiatives outside open goals, and report features with no initiative.

## Step 5: Publish the page

Publish `readiness.html` as an HTML artifact titled "<label> feature readiness", using the artifact tool this session has. Publish the file as it is; do not retype or edit it. If no artifact tool is available, send the person `readiness.html` as a file.

To re-run the same report later, rebuild and republish to the same artifact.

## Step 6: Reply

With the Goals and initiatives tab, lead with how many open goals and initiatives are Ready, then name, in one sentence each: goals with features linked straight to them, goals with no initiatives, and initiatives under closed goals that hold report features, with their creators and created dates. Separately from the Ready counts, name the goals whose metric fails outcome, not output, and the initiatives with the No linked features warning. Then give the feature counts: how many are Ready and Not ready, the average score, whether names were strict or optional, and whether Engineering size was strict or optional, with how many features have no size. Then name, in one or two sentences each: features on closed goals or with no goal, mistyped Internal items, and anything you could not read. Add one sentence with the number of features whose Value differs from the Value matrix, and say this does not change the score. Add one sentence with the count of features at each calculated level, from 5 down to 1, and one sentence naming the features calculated at 4 or 5 that have no logged blocker; take both from the script's second line. Add one sentence with the number of feature names that fail the naming standard and the feature IDs of any rule 9 mismatches. Say the page is private until they share it, and that sharing it publicly exposes customer names in the PRDs. Do not restate every feature; the page carries them.
