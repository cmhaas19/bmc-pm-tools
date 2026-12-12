# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

This repo distributes three Claude skills. aha-feature-readiness reads an Aha! report through the BMC Aha! connector, judges every feature for release readiness, and builds an interactive web page. bmc-deck builds BMC-branded PowerPoint decks from the corporate template. release-review reads an Aha! report and builds a release review deck with bmc-deck's helpers and template. All three ship as a Claude Code plugin marketplace and as zips on GitHub releases. README.md is for the PMs who install them. This file is for maintaining them.

## Layout

- `.claude-plugin/marketplace.json`: the marketplace manifest. Claude Code reads it on `claude plugin marketplace add cmhaas19/bmc-pm-tools`. It names the marketplace `bmc-pm-tools` and lists all three plugins.
- `plugins/aha-feature-readiness/.claude-plugin/plugin.json`: the plugin manifest. Its `version` is the release version.
- `plugins/aha-feature-readiness/skills/aha-feature-readiness/`: the skill. This folder is what goes in the zip.
  - `SKILL.md`: the instructions Claude follows. It covers what to ask, what to fetch from Aha!, how to judge each check, the `judged.json`, `goals.json`, and `meta.json` fields, how to run `build.py`, and what to reply.
  - `scripts/build.py`: scores each feature, turns Aha! references into typed links, and writes one self-contained `readiness.html` plus `data.json` beside it. `score()` documents the feature fields in a comment. With `--goals`, `build_goals()` scores goals and initiatives for the Goals and initiatives tab; `fill_goal()`, `fill_ini()`, and their defaults list those fields.
  - `scripts/names.py`: the rule-based feature name checks (rules 2, 3, 4, 6, 7, and parts of 5 and 8 of the naming standard in SKILL.md Step 3), and `check_goal()` for goal and initiative names (team prefix, sentence case, length, one outcome). Claude runs it while judging, and `build.py` imports it for the default `name_s` and `name_issues` and to check `name_new`.
  - `references/naming-terms.json`: the product names, acronyms, field prefixes, filler, status words, and goal team prefixes `names.py` uses. Add terms here without code changes.
  - `assets/page.html`, `assets/app.css`, `assets/app.js`: the page design. `build.py` inlines all three into the HTML. `app.js` also holds the "How scoring works" and "How goal and initiative checks work" text shown on the page. The Goals and initiatives tab is drawn only when the data has a `gi` section.
  - `references/engineering-prd-quality-guide.md`: the engineering team's PRD quality guide. The engineering review preview follows it.
- `plugins/bmc-deck/.claude-plugin/plugin.json`: bmc-deck's manifest. Its `version` is bmc-deck's release version.
- `plugins/bmc-deck/skills/bmc-deck/`: the skill. This folder is what goes in the zip.
  - `SKILL.md`: the intake questions, workflow, design rules, deck defaults and arcs, verification and delivery. It loads on every run, so keep it lean and put detail Claude needs only while building in `references/`.
  - `scripts/bmc.py`: every build helper, and `PATTERNS`, the pattern slide index and trim geometry. `scripts/render.sh` builds a deck and renders a contact sheet.
  - `assets/`: `BMC_Template_Shell.pptx` (the template with its 27 pattern slides), `BMC_Layout_Probe.pptx`, `logos/`, and `examples/`, the reference deck's contact sheet and build script.
  - `references/`: `building.md` (the build script and every `bmc.py` helper), `layouts.md` (the layout catalog), `brand.md` (palette, house finish, typography), `writing-style.md` (the default writing style, which a user's own rules override), and `patterns.md` (the handles and trim geometry for each pattern, and the steps to add patterns).
- `plugins/release-review/.claude-plugin/plugin.json`: release-review's manifest. Its `version` is release-review's release version.
- `plugins/release-review/skills/release-review/`: the skill. This folder is what goes in the zip.
  - `SKILL.md`: what to read from Aha!, what to ask the PM, how to write `release.json`, how to build and check, and what to reply.
  - `scripts/build_review.py`: `plan()` checks and orders `release.json` (feature rank on the 2x2, initiative rank by goal priority and then average feature Value, the fix list, gaps) without python-pptx, and `build()` draws the deck with bmc-deck's `bmc.py`, which it finds beside the skill, in this repo or in the plugin cache. It writes a new `_vN` deck and `_gaps.md` on every run, and `--render` adds the PDF and contact sheets.
  - `references/release-json.md`: the `release.json` fields.
- `plugins/bmc-deck/evals/`: `claude plugin eval` cases for bmc-deck. See its README.
- `maintainer/bmc-deck/`: files for changing bmc-deck that do not ship in the zip. `tools/` holds the scripts that built the shell (`import_cab.py`, `restyle.py`, `tidy.py`, `cover.py`, `prune_anim.py`), `sources/` the decks the patterns came from, and `brand/` the BMC brand guides and eps logos.
- `maintainer/release-review/`: `release_review_demo_reference.pptx`, the approved design built from the demo fixture (the design reference for `build_review.py`), and the original handoff spec, which the current design supersedes. They do not ship in the zip.
- `scripts/package.sh`: builds `dist/<plugin>.zip` from a skill folder. `sh scripts/package.sh` builds aha-feature-readiness, `sh scripts/package.sh <plugin>` builds that plugin, and `sh scripts/package.sh all` builds all three.
- `tests/`: unit tests for `build.py`, bmc-deck and `build_review.py`, and sample fixtures. See `tests/README.md`.
- `dist/` and `tests/out/`: build output. Both are in `.gitignore`.

## Rules

- **Change SKILL.md, scripts/build.py and scripts/names.py together.** The naming standard is in SKILL.md Step 3, and the script rules are in `names.py`. They must agree on field names and scoring. The field list is in SKILL.md Step 4 and in the comment in `score()`. Scoring is stated in SKILL.md Step 4 and computed in `build.py`. Goal and initiative checks follow the same rule: SKILL.md Step 3b and Step 4, `build_goals()` in `build.py`, `check_goal()` in `names.py`, the README table, and the "How goal and initiative checks work" section in `app.js` change together. The README scoring table and the "How scoring works" section in `assets/app.js` also state the weights, so a scoring change touches those too. Update the tests to match.
- **Change assets/ only when asked.** It holds the page design.
- **Never put customer data, real judged.json output, or API keys in the repo.** Fixtures use made-up feature IDs (prefix `DEMO`) and no real customer names.
- **The repo is public, and stays public.** Do not check visibility or ask about it before pushing. Everything committed is world-readable, so keep customer data, real decks (such as those in the gitignored `samples/`) and real Aha! output out of commits. bmc-deck's template, source decks, brand guides and `patterns.md` are already in the repo.
- **Change bmc-deck's SKILL.md, scripts/bmc.py and references/patterns.md together** when a pattern or helper changes. The pattern names are listed in SKILL.md, their geometry in `PATTERNS` in `bmc.py`, and their handles and trim geometry in `patterns.md`. `tests/test_bmc_deck.py` checks that they agree. The steps to add patterns are at the end of `patterns.md`.
- **Change release-review's SKILL.md, references/release-json.md and scripts/build_review.py together.** They must agree on the `release.json` fields and the rank rules. Keep the slide geometry in `build_review.py` matched to `maintainer/release-review/release_review_demo_reference.pptx` unless the design itself changes, and rebuild that deck from the demo fixture when it does. The design came from a real deck kept in the gitignored `samples/`. `tests/fixtures/release_demo.json` is made-up data with `DEMO` IDs. Never commit a real `release.json` or a deck built from one.
- **Change the shell only through maintainer/bmc-deck/tools/**, and open the result in PowerPoint before committing. LibreOffice renders files that PowerPoint reports as damaged.
- **Ask before committing, pushing, or creating a release.**

## Test a change

1. Run the tests from the repo root:

   ```sh
   python3 -m unittest discover -s tests -v
   ```

   To run one file, class or test, name it from the repo root, for example `python3 -m unittest discover -s tests -p test_names.py -v` or `cd tests && python3 -m unittest test_build.<Class>.<test_method> -v`.

2. Build the sample page and open it in a browser:

   ```sh
   python3 plugins/aha-feature-readiness/skills/aha-feature-readiness/scripts/build.py \
     --features tests/fixtures/judged.json --meta tests/fixtures/meta.json \
     --host https://example.aha.io --prefixes DEMO --goals tests/fixtures/goals.json --out tests/out/readiness.html
   open tests/out/readiness.html
   ```

   Check the counts in the header, the PM chart, the filters, and an open feature card. Then switch to the Goals and initiatives tab and check its header, the team chart, the Both, Goals, and Initiatives views, and an open goal card.

3. Validate both manifests:

   ```sh
   claude plugin validate .
   claude plugin validate ./plugins/aha-feature-readiness
   ```

   The plugin validate reports a missing LICENSE and icon. Those matter only for a submission to the Claude plugin directory, and the result still passes.

## Test a bmc-deck change

1. Install python-pptx, ideally in a venv: `pip3 install python-pptx Pillow cairosvg`. Without python-pptx, the bmc-deck build tests are skipped and only the consistency tests run. Without cairosvg, which `svg_art()` uses and which needs the cairo library (`brew install cairo`, or it comes with poppler), the `svg_art()` test is skipped.
2. Run the tests from the repo root, as for aha-feature-readiness. `tests/test_bmc_deck.py` builds the reference deck and a deck that claims and trims every pattern, and checks that SKILL.md, `bmc.py` and `patterns.md` agree.
3. Render the reference deck and compare it with `assets/examples/eng_leaders_v2.png`. This needs LibreOffice (`brew install --cask libreoffice`) and poppler (`brew install poppler`):

   ```sh
   mkdir -p tests/out/deck && cd tests/out/deck
   bash ../../../plugins/bmc-deck/skills/bmc-deck/scripts/render.sh ../../../plugins/bmc-deck/skills/bmc-deck/assets/examples/eng_leaders_v2_build.py
   open sheet.png deck.pptx
   ```

4. For a change to the shell, to slide geometry or to the motion helpers, open `deck.pptx` in PowerPoint and confirm it opens without a repair prompt. Renders never show motion, so for a motion change, also play the slideshow in PowerPoint and check the fades, builds and Morph.
5. Run the evals for any change to SKILL.md behaviour, such as the intake questions or a deck rule. See `plugins/bmc-deck/evals/README.md`. The intake case is cheap. The build cases cost a few dollars and need LibreOffice.
6. When a deck shows a new composition worth keeping, add it to "Compositions the reference deck proved" in SKILL.md.

## Test a release-review change

1. Run the tests from the repo root. `tests/test_release_review.py` checks the rank rules, the fix list, gaps and versioning without python-pptx, and with it builds the demo deck and checks its slides, counts, links and notes.
2. Build and render the demo deck, and compare the ranking, an initiative page, the fix list and a feature slide with `maintainer/release-review/release_review_demo_reference.pptx`:

   ```sh
   python3 plugins/release-review/skills/release-review/scripts/build_review.py \
     --data tests/fixtures/release_demo.json --out-dir tests/out/rr --render
   ```

## Release

Every release carries all three zips, because the README sends Claude app users to the latest release for any skill.

1. Bump `version` in the `plugin.json` of each plugin that changed, under `plugins/<plugin>/.claude-plugin/`.
   For aha-feature-readiness, also set `VERSION` in `scripts/build.py` to the same value. The page shows it, and a test checks that the two match.
2. Commit and push.
3. Build the zips:

   ```sh
   sh scripts/package.sh all
   ```

4. Create the GitHub release with all three zips attached. Name the tag after what changed, such as `aha-feature-readiness-v1.0.5`, `bmc-deck-v1.0.1`, or several joined with `+`:

   ```sh
   gh release create <tag> dist/aha-feature-readiness.zip dist/bmc-deck.zip dist/release-review.zip --title "<tag>" --notes "<what changed>"
   ```

   If `gh` is not available, use the website: open the repo on GitHub, select **Releases**, then **Draft a new release**. Create the tag, set the title to the tag, describe what changed, attach all three zips, and select **Publish release**.

Claude app users update by uploading the new zip. Claude Code users update with `claude plugin marketplace update bmc-pm-tools`.
