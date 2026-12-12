# BMC PM tools

This repo distributes three skills for Claude, built by Chris Haas, Senior Director, Control-M SaaS PM at BMC:

- **aha-feature-readiness** checks every feature in an Aha! report for release readiness. Most of this page covers it.
- **bmc-deck** builds BMC-branded PowerPoint decks from the corporate template. See [bmc-deck](#bmc-deck).
- **release-review** builds a release review deck from an Aha! report. See [release-review](#release-review).

This repo is private, because bmc-deck carries BMC internal files. Do not share the repo or its release zips outside BMC.

## What aha-feature-readiness does

Paste an Aha! report link, and Claude checks every feature in the report for release readiness. For each feature it checks initiative fit and rollup to an open goal, the master feature, Value, product area, and PRD quality. It also adds an engineering review preview based on the engineering team's PRD quality guide. You get back an interactive web page with a score and a to-do list for every feature, plus a short summary in the chat.

It works for any team and any Aha! workspace. It only reads from Aha! and never changes anything there.

## Requirements

You need 3 things before you install the skill: the BMC Aha! connector, code execution, and a Claude app or Claude Code.

### Connect the BMC Aha! connector

The skill reads Aha! through this connector. You see only the Aha! data your own Aha! access allows.

1. In Claude, select **Plugins** in the sidebar, then the **Connectors** tab.
2. If **BMC Aha!** is listed under **Your plugins**, it is already connected. Skip to step 4.
3. Otherwise, search for **BMC Aha!**, select it, and select **Connect**. Sign in to Aha! when asked, and allow access.
4. In the chat where you run the skill, select **+** at the lower left, then **Connectors**, and check that **BMC Aha!** is turned on.

If BMC Aha! is not in the list, your Claude organization does not have it yet. Ask your Claude organization owner to add it under **Organization settings > Connectors**.

### Turn on code execution

The skill uses code execution to read Aha! data and build the page. Skills do not run without it.

1. In Claude, go to **Settings > Capabilities**.
2. Turn on **Code execution and file creation**. In newer versions of Claude it is called **Create and edit files**.

If the setting is missing or you cannot turn it on, your organization owner controls it. Ask them to turn it on under **Organization settings > Capabilities**.

### Use a Claude app or Claude Code

The Claude web, desktop, and mobile apps all work. To use the skill in Claude Code, see [Install in Claude Code](#install-in-claude-code).

## Install in the Claude app

1. Download `aha-feature-readiness.zip` from the [latest release](https://github.com/cmhaas19/bmc-pm-tools/releases/latest).
2. In Claude, select **Plugins** in the sidebar, then **Add**, and upload the zip.
3. Check that **aha-feature-readiness** now shows on the **Skills** tab.

Use this repo to share the skill with people in other Claude organizations. Skill sharing inside Claude works only within one organization.

## Install in Claude Code

Run:

```sh
claude plugin marketplace add cmhaas19/bmc-pm-tools
claude plugin install aha-feature-readiness@bmc-pm-tools
```

Before you run it:

- If this repo is private, you need read access to it on GitHub.
- The BMC Aha! connector must be available in Claude Code. Sign in to Claude Code with the Claude account that has the connector, and run `/mcp` to check that it is listed.

Claude Code usually writes the page to `readiness.html` in your working folder instead of publishing it. Open that file in a browser.

## Run it

1. Paste the report link and ask for a readiness check, for example: "Check feature readiness for https://bmc.aha.io/bookmarks/custom_pivots/1234567890".
2. Answer the 5 questions Claude asks before it reads Aha!:
   - **Strict or optional names.** Strict, the default, means a feature needs a name that meets the naming standard to be Ready. Optional means a failing name gets a warning and a recommended name, but is left out of the score and does not block Ready.
   - **Strict or optional Engineering size.** Strict, the default, means a feature needs an Engineering size to be Ready. Strict also splits Value's 15 points evenly between Value and Engineering size. Optional means a missing size is a to-do but does not block Ready, and Value keeps all 15 points.
   - **A page label**, such as "Control-M SaaS · April 2027 release". It defaults to the report's name.
   - **Whether to include the engineering review preview.** It is included by default and never changes the score. Leave it out for a faster run.
   - **Whether to include the Goals and initiatives tab.** It is included by default. Leave it out for a faster run.
3. Open the page Claude publishes.

If you skip the questions, Claude goes ahead with strict names and strict Engineering size, uses the report's name, and includes the engineering review preview and the Goals and initiatives tab.

The page shows:

- How many features are Ready and Not ready, the average score, how many feature names need fixing, and when the data was pulled from Aha!.
- Readiness by PM, with a bar per PM, fewest ready first. Select a PM to filter the board.
- Filters for search, PM, a missed check, and sort order.
- Where points are lost: the share of features that pass each check.
- One card per feature with its checks, score, PRD rating by category, and a to-do list for its PM. Every Aha! reference links to the record.
- A name check on each card, separate from the to-do list: when the name misses the naming standard, a recommended name, and an info tip that shows the current name and the rules it misses. Claude never renames anything in Aha!.
- Unless you left it out, an engineering review preview on each card: intake basics, a technical review readiness score, a verdict, and the biggest gaps.
- Unless you left it out, a Goals and initiatives tab. It checks every open goal on the report's workspace line and the initiatives under them, whether or not the report touches them, and marks which ones the report reaches. It shows readiness by team, filters, where points are lost, a card per goal with its initiatives nested inside, and the initiatives under closed goals that still hold report features.

**Before you share the page, check who will see it.** The page starts private to you. It can show customer names taken from PRDs, so do not share it publicly.

## How scoring works

Each feature earns up to 100 points:

| Check | Points | Passes when |
|---|---|---|
| PRD | 40 | Problem, persona, evidence, and scope and use cases each earn 10 when complete, 5 when partial, and 0 when missing. Internal items count problem and scope only. |
| Initiative and open goal | 20 | The feature's initiative is the one whose outcome it serves, and that initiative links to an open goal. |
| Value | 15, or 7.5 with strict size | The Value field holds 1 to 5. |
| Name | 10 with strict names, otherwise 0 | The name meets the naming standard. All or nothing. Needed for Ready when names are strict. |
| Product area | 8 | At least one product area is linked. |
| Master feature | 7 | The feature has no master feature, or its master feature links to no initiative or goal other than the feature's own. |
| Engineering size | 7.5 with strict size, otherwise 0 | The Engineering size field holds a value. Needed for Ready when size is strict. |

- **Score** is points earned over points available. Checks that are not applicable are left out.
- **Ready** means the initiative fits under an open goal, the PRD states the problem, a Value is entered, a product area is linked, and, when each is strict, an Engineering size is entered and the name meets the naming standard.
- **Value check.** Claude also reads each feature under an open goal and works out the Value it supports, from 1 to 5, against that goal's metric. A Value that differs gets a ⚠ on the page and a to-do with the reason, and a feature with no Value gets the supported Value as a suggestion. When one action would raise a feature a level, such as logging a deal or migration blocker and linking it, the to-do list names it. This is never scored and never changes Ready. The levels:
  - 5: directly moves the goal metric and is required to reach it, backed by named accounts or ACV. Examples are a logged deal or migration blocker, or a residency or certification requirement on a named pursuit.
  - 4: a large contribution to the metric, backed by a specific source such as named accounts, a VoC finding, a cluster of support tickets, or Pendo usage data.
  - 3: a real contribution to the goal, but the evidence is indirect or the impact on the metric is not traceable.
  - 2: enabling or adjacent work that helps the goal through something else.
  - 1: a marginal effect on the goal metric.
- **Open goal.** A goal is closed when its status is Abandoned or Achieved, its progress is 100, or its time frame is Deprecated or has ended. Every other goal is open.
- **Internal items.** An item typed Internal that customers see, buy, or ask for gets a to-do to change its type to Feature, and is scored as a Feature.
- **Engineering review preview** is shown on each card but never changes the score.

Goals and initiatives each earn up to 100 points, and Ready means every check passes:

| Record | Check | Points | Passes when |
|---|---|---|---|
| Goal | Metric | 40 | The metric has one measure, a target, a baseline or plan anchor, a period, and measures an outcome rather than a count of work done, at 8 each. |
| Goal | Required fields | 25 | The goal has a description, a success metric, and a success metric status. |
| Goal | Structure | 20 | The goal has open initiatives, and no features link straight to it. |
| Goal | Name | 15 | The name has a team prefix (SaaS:, Self-Hosted:, PX:, or Jett:), starts with an outcome, uses sentence case, and has 10 words or fewer. |
| Initiative | Required fields | 40 | The initiative has an owner in Assigned to, a description, and a workflow status. |
| Initiative | Structure | 40 | The initiative links to exactly one goal, the goal is open, and the initiative is active. |
| Initiative | Name | 20 | The name starts with an outcome, uses sentence case, has 10 words or fewer, and names one idea. A team prefix is optional but must match the goal's team. |

An Outcome line and a "How we know it worked" line in an initiative's description are recommended but not scored. An initiative with no linked features in any release, created more than 45 days before the pull, gets a No linked features warning, also not scored. Only standard Aha! fields are checked, so goal owners, scope, and time frames are not.
- **Feature name** is checked against the naming standard in the skill and earns its 10 points only when it passes every rule. With optional names it earns no points, and a failing name shows a ⚠ instead of a ✕. A name should say what the user can do once the feature ships, in 2 to 6 words and at most 10, with no prefix that repeats a field such as "SaaS -", one capability, no filler such as "Ability to", and no status or notes. A failing name gets a recommended name in its own section of the card, apart from the to-do list.

## Update aha-feature-readiness

- **Claude app:** download `aha-feature-readiness.zip` from the [latest release](https://github.com/cmhaas19/bmc-pm-tools/releases/latest) and upload it again from **Plugins > Add**.
- **Claude Code:** run `claude plugin marketplace update bmc-pm-tools`.

## bmc-deck

Ask Claude for a BMC deck, such as "Build a BMC deck for our Q3 roadmap review from these notes," and it builds a PowerPoint file from the BMC corporate template. It designs each slide for its content, following the BMC brand guide for color, type, graphics, and charts, and checks a render of every slide before it hands you the file. It suits exec and QBR reviews, roadmaps, customer briefings, and enablement.

### Install in the Claude app

1. Turn on code execution, as described in [Turn on code execution](#turn-on-code-execution).
2. Download `bmc-deck.zip` from the [latest release](https://github.com/cmhaas19/bmc-pm-tools/releases/latest). You need read access to this repo.
3. In Claude, select **Plugins** in the sidebar, then **Add**, and upload the zip.
4. Check that **bmc-deck** now shows on the **Skills** tab.

### Install in Claude Code

```sh
claude plugin marketplace add cmhaas19/bmc-pm-tools
claude plugin install bmc-deck@bmc-pm-tools
```

Claude Code builds and renders on your own machine, so it also needs:

```sh
pip3 install python-pptx Pillow cairosvg
brew install --cask libreoffice
brew install poppler
```

### Run it

Ask for a BMC deck, and give Claude the content: notes, a document, or an existing deck to redesign. Unless your request already says, Claude asks 3 questions before it starts:

- **Who the deck is for:** your leadership or the ELT, engineering or product leaders, customers or the field, or an enablement session. This sets the deck's structure, and only a customer or field deck uses photos.
- **How long:** under 10 slides, 10 to 20, or a time slot such as "30 minutes". Detail that does not fit goes in an appendix.
- **What the audience should do afterward:** approve an ask, agree on a direction, or just be informed. This sets the second slide, which states the deck's answer up front, and the last slide, which comes back to it with the asks or the takeaway.

Each question has a default, so you can skip any of them. To skip the questions entirely, answer them in your request, for example: "Build a BMC deck for my leadership team, under 10 slides, to get the two headcount asks approved."

Claude then names the one idea the deck exists to land, outlines the slides, builds the deck, and checks the render. The deck ends on its last content slide, such as the asks, because that slide stays on screen while people respond. Ask for a BMC logo closing slide if you want one. You get the `.pptx` file and a contact sheet image of every slide, so you can review the whole deck at a glance and ask for changes by slide number. Open the `.pptx` in PowerPoint for the final look, since renders substitute a font for Tenorite.

Decks come with quiet motion. Every slide fades in, a few slides that walk through a sequence reveal it one click at a time, and one or two slides can use Morph to show something changing. Every slide is complete without the motion, so the deck still works printed. If the deck is a pre-read or a handout, say so and Claude leaves the motion out.

Slide text follows a default writing style: sentence case titles, plain words, no semicolons or em-dashes. If your team writes differently, say so, for example "use Title Case for titles," and your rules replace the defaults. The BMC brand rules for color, type and layout stay the same.

### Update

- **Claude app:** download `bmc-deck.zip` from the [latest release](https://github.com/cmhaas19/bmc-pm-tools/releases/latest) and upload it again from **Plugins > Add**.
- **Claude Code:** run `claude plugin marketplace update bmc-pm-tools`.

## release-review

Paste an Aha! report link and ask for a release review deck, such as "Build my release review from https://bmc.aha.io/bookmarks/custom_pivots/1234567890". Claude reads every feature in the report and builds a BMC deck that ladders your vision to your goals, your goals to initiatives, and your initiatives to features. The VP of Product Management uses it to stack-rank initiatives across teams.

The deck has:

- A cover and a strategy slide with your vision and one card per goal in priority order, each with its outcome and measure.
- A slide on how Value and Engineering size are scored: what each Value from 5 to 1 and each size from XL to XS means.
- A ranking of every initiative, grouped by goal, with its feature count and the average Value of its features. It appears again after the initiative pages.
- A 2x2 of every feature that has a Value and an Engineering size, by value and effort, colored by goal.
- A page for each initiative with its outcome, its rank, a card for each feature with Value 4 or 5 (3 to a page), a compact row for each other feature, a value and effort 2x2 of its features, and the goal's measure.
- An Aha! fix list, when something is missing: initiatives with no current goal, features that are not on the 2x2 yet, and missing scores by PM owner.
- One slide per feature with its problem, solution, evidence, product, persona, PM owner, Value, and Engineering size.
- A slide on how the 2x2 and the ranking work.

Initiatives rank by goal priority, then by the average Value of their features. Names on the slides link to each other, so in a slideshow you can go from the ranking to an initiative, on to a feature, and back.

Everything on the slides comes from Aha!. Where Aha! has nothing, the slide says so, and Claude lists every gap after the build.

### What Aha! needs

- The report must include the **Feature reference number** column. Claude reads everything else from the records.
- **Value** (1 to 5) and **Engineering size** (XS to XL) on each feature place it on the 2x2. A feature missing either is marked "Not on the 2x2 yet" and listed on the fix list. A feature with no Value is left out of its initiative's average Value.
- The feature's PRD supplies the problem (Problem Being Solved), the solution (Feature Description and Scope), the evidence (Customer Evidence and Business Value), and the persona (Persona Solving For).
- Each initiative needs a goal, and an **Outcome:** line in its description. Each goal needs a description and a success metric. Goals marked [DEPRECATED] count as no goal, and an initiative with no current goal is not ranked.

### What you add

Claude asks you to put your goals in priority order, to confirm the product area and release month, and whether features below Value 4 get full cards or compact rows on the initiative pages (compact rows by default). After the build, you write one thing in the deck, because Aha! does not hold it: **the vision sentence** on the strategy slide. To change an initiative's rank, change the goal priority or the Value of its features in Aha!, and build again.

### Install

release-review uses bmc-deck's template, so install both.

- **Claude app:** turn on code execution, download `release-review.zip` and `bmc-deck.zip` from the [latest release](https://github.com/cmhaas19/bmc-pm-tools/releases/latest), and upload each from **Plugins > Add**. The BMC Aha! connector must be connected, as described in [Connect the BMC Aha! connector](#connect-the-bmc-aha-connector).
- **Claude Code:**

  ```sh
  claude plugin marketplace add cmhaas19/bmc-pm-tools
  claude plugin install bmc-deck@bmc-pm-tools
  claude plugin install release-review@bmc-pm-tools
  pip3 install python-pptx Pillow cairosvg
  brew install --cask libreoffice
  brew install poppler
  ```

You get the `.pptx`, a PDF of it, and a list of the gaps. Each new build is saved as a new version (`_v1`, `_v2`), so nothing is overwritten.

### Update

- **Claude app:** download `release-review.zip` from the [latest release](https://github.com/cmhaas19/bmc-pm-tools/releases/latest) and upload it again from **Plugins > Add**.
- **Claude Code:** run `claude plugin marketplace update bmc-pm-tools`.
