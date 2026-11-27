# CLAUDE.md

This repo distributes one Claude skill, aha-feature-readiness, as a Claude Code plugin marketplace and as a zip for upload in the Claude app. The skill reads an Aha! report through the BMC Aha! connector, judges every feature for release readiness, and builds an interactive web page. README.md is for the PMs who install it. This file is for maintaining it.

## Layout

- `.claude-plugin/marketplace.json`: the marketplace manifest. Claude Code reads it on `claude plugin marketplace add cmhaas19/bmc-pm-tools`. It names the marketplace `bmc-pm-tools` and lists the one plugin.
- `plugins/aha-feature-readiness/.claude-plugin/plugin.json`: the plugin manifest. Its `version` is the release version.
- `plugins/aha-feature-readiness/skills/aha-feature-readiness/`: the skill. This folder is what goes in the zip.
  - `SKILL.md`: the instructions Claude follows. It covers what to ask, what to fetch from Aha!, how the scripts and Claude split the checks, the judging rules, the `judged.json` and `meta.json` fields, and what to reply.
  - `scripts/extract.py`: pulls the needed fields out of Aha! `read_records` results (saved files or JSON) into one compact file per record type. Fails with the record ID when an expected field is missing.
  - `scripts/prepare.py`: applies the rule-based checks (open-goal rollup, master feature, Value, product area) and writes `mechanical.json`, plus a catalog of initiatives under open goals for judging initiative fit.
  - `scripts/condense.py`: shortens each feature's PRD text without truncating. It strips only lines that appear in more than half the features, flags features that lose too much, and lists copied requirements.
  - `scripts/build.py`: merges `mechanical.json` with Claude's `judged.json` (`--prepared`), scores each feature, turns Aha! references into typed links, and writes one self-contained `readiness.html` plus `data.json` beside it. `score()` documents the input fields in a comment.
  - `assets/page.html`, `assets/app.css`, `assets/app.js`: the page design. `build.py` inlines all three into the HTML. `app.js` also holds the "How scoring works" text shown on the page.
  - `references/engineering-prd-quality-guide.md`: the engineering team's PRD quality guide. The engineering review preview follows it.
  - `references/condense-hints.json`: phrases `condense.py` counts as hints for Claude. Hints never set a score. Edit this file, not the script, when the PRD template changes.
- `scripts/package.sh`: builds `dist/aha-feature-readiness.zip` from the skill folder.
- `tests/`: unit tests, made-up `DEMO` fixtures, and regression tests that run on a real-run fixture kept only on your machine. See `tests/README.md`.
- `dist/`, `tests/out/`, and `tests/fixtures/real/`: build output and the local-only fixture. All are in `.gitignore`.

## Rules

- **Change SKILL.md and the scripts together.** They must agree on field names and scoring. The field list is in SKILL.md Step 4 and in the comment in `score()`. Scoring is stated in SKILL.md Step 4 and computed in `build.py`. The open-goal, master feature, Value, and product area rules are stated in SKILL.md Step 3 and applied in `prepare.py`. The README scoring table and the "How scoring works" section in `assets/app.js` also state the weights, so a scoring change touches those too. Update the tests to match.
- **Speed changes never change scoring.** Make a run faster by moving rule-based work into scripts or cutting what Claude reads and writes, never by relaxing a check or having Claude read less of the PRD. The regression tests must pass. Never edit a test or fixture to make a change pass.
- **Change assets/ only when asked.** It holds the page design.
- **Never put customer data, real judged.json output, or API keys in the repo.** The repo is public. Committed fixtures use made-up feature IDs (prefix `DEMO`) and no real customer names. The real-run fixture stays in `tests/fixtures/real/`, which git ignores.
- **Ask before committing, pushing, or creating a release.**

## Test a change

1. Run the tests from the repo root:

   ```sh
   python3 -m unittest discover -s tests -v
   ```

2. Build the sample page and open it in a browser:

   ```sh
   python3 plugins/aha-feature-readiness/skills/aha-feature-readiness/scripts/build.py \
     --features tests/fixtures/judged.json --meta tests/fixtures/meta.json \
     --host https://example.aha.io --prefixes DEMO --out tests/out/readiness.html
   open tests/out/readiness.html
   ```

   Check the counts in the header, the PM chart, the filters, and an open feature card.

3. Validate both manifests:

   ```sh
   claude plugin validate .
   claude plugin validate ./plugins/aha-feature-readiness
   ```

   The plugin validate reports a missing LICENSE and icon. Those matter only for a submission to the Claude plugin directory, and the result still passes.

## Release

1. Bump `version` in `plugins/aha-feature-readiness/.claude-plugin/plugin.json`.
2. Commit and push.
3. Build the zip:

   ```sh
   sh scripts/package.sh
   ```

4. Create the GitHub release with the zip attached:

   ```sh
   gh release create vX.Y.Z dist/aha-feature-readiness.zip --title "vX.Y.Z" --notes "<what changed>"
   ```

   If `gh` is not available, use the website: open the repo on GitHub, select **Releases**, then **Draft a new release**. Create the tag `vX.Y.Z`, set the title to `vX.Y.Z`, describe what changed, attach `dist/aha-feature-readiness.zip`, and select **Publish release**.

Claude app users update by uploading the new zip. Claude Code users update with `claude plugin marketplace update bmc-pm-tools`.
