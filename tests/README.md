# Tests

Run the tests from the repo root:

```sh
python3 -m unittest discover -s tests -v
```

They need only Python 3 and its standard library, except the bmc-deck build tests, which need python-pptx (`pip3 install python-pptx Pillow cairosvg`) and are skipped without it. The `svg_art()` test also needs cairosvg.

## What they cover

`test_build.py` tests `scripts/build.py` in the skill folder:

- Scores and states (Ready, Not ready) for each sample feature, including checks left out when not applicable, and that a check marked blocked is refused.
- The lighter PRD rules for Internal items, and full rules for a mistyped Internal item.
- The to-do list for each feature.
- The engineering review score and verdict, including the downgrade rules, and that the preview never changes the score.
- Defaults: fields left out of a record get their default values, and a missing required field stops the build with a message naming the feature and field. DEMO-101 in the fixture is written in this lean form.
- The Value check: a Value that differs from the matrix warns and adds a to-do, `value_raise` adds a Value to-do without changing the score or Ready, `blocker_ids` default to empty and must be a list, and the check is skipped without an open goal, a Value field, or a `value_calc`.
- Builds without the engineering review preview (`--no-eng`), and with optional names (`--names-optional`).
- Aha! links: the right path per record type, the record type added once, other prefixes such as ISO-27001 left as text, and HTML escaped.
- The command line: the printed summary, a page with every placeholder filled, `data.json`, and short PM names when 2 PMs share a first name.

- Goals and initiatives (`--goals`): scores and states, the outcome-not-output metric check, time frame never in the output, Outcome and measure lines as unscored recommendations, the no-linked-features warning after 45 days, closed goals left out, in the report from each feature's initiative, initiatives under closed goals grouped outside, the count of features with no initiative, teams from the goal prefix, the standard to-dos, stacked descriptions, and a clear message for a missing field, an unknown reference, or a recommended name that fails.
- Feature names: a clean name passes by default, the script flags are the default issues, Claude can drop a wrong flag, a failing name needs a recommended name that itself passes, renames stay out of the to-do list, and a failing name costs its 10 points and blocks Ready with strict names, and is left out of the score with optional names.
- To-dos that change neither the score nor Ready say so: a Value that differs from the matrix, `value_raise`, and a missing Engineering size when size is optional.

`test_names.py` tests `scripts/names.py`: the names in `fixtures/names.json` fail the expected rules, product names with a slash are not rule 4, each script rule on its own, and the goal and initiative name rules (team prefix, sentence case, length, and one outcome).

`test_bmc_deck.py` tests the bmc-deck skill:

- Every file SKILL.md points to is in the skill folder.
- The pattern names in SKILL.md, `PATTERNS` in `scripts/bmc.py`, and the tables in `references/patterns.md` match, including which patterns trim.
- With python-pptx: the motion helpers write a Fade on every slide, click builds and a Morph pair, drop a pattern's own animations, stop the build when motion goes over budget or a title is animated, and write no motion with `motion=False`.
- With python-pptx: the reference deck builds with 21 slides and a clean lint, the shell holds one slide per pattern, and a deck that claims every pattern and trims every pattern that trims builds clean.
- With python-pptx and cairosvg: `svg_art()` places a PNG at twice its placed size with the SVG stored as its own `image/svg+xml` part and named in the picture's blip, and the slide passes the lint.

`test_release_review.py` tests the release-review skill's `build_review.py`:

- Feature rank on the 2x2, ties in report order, and strict Value and size reading.
- Initiative rank by goal priority and then average feature Value, equal averages in report order, initiatives with no current goal left unranked, the fix list counts, and the gap list for every missing field.
- How an initiative's features split into cards and compact rows, with "rows" the default and "cards" as today, and the Value and size definitions that `release.json` can replace.
- The goal limit (1 to 6), text fitting and shortening, and versions that never overwrite.
- With python-pptx: the demo deck builds clean, with the right slides in order, the scales slide after the strategy slide, the ranking drawn twice, cards for Value 4 and 5 and compact rows for the rest on the initiative pages, a card for every feature with `low_value_display` "cards", ranking counts that match the feature slides, slide-to-slide links that land on the right slides, Aha! links, no record IDs on slides, missing fields marked, full names in the notes, the fix list, and no fix list when nothing is missing.

## Fixtures

`fixtures/release_demo.json` is a made-up `release.json` for release-review, with `DEMO` IDs. It has 5 goals, an initiative with 9 features (3 of them with the same score), 2 initiatives under one goal that rank by total Value, an initiative with no feature on the 2x2, features missing Value, size or PRD sections, an initiative with no current goal, and a feature with no initiative.


`fixtures/judged.json` and `fixtures/meta.json` are made-up sample input in the shape SKILL.md Step 4 describes. They use the `DEMO` prefix and no real customer names. Keep them that way.

| Feature | Covers | Score | State |
|---|---|---|---|
| DEMO-101 | Every check passes | 100 | Ready |
| DEMO-102 | Wrong initiative, closed goal, no Value, weak PRD, a name joining 2 capabilities | 35 | Not ready |
| DEMO-103 | A name to rename, and every other basic met: Ready only with optional names, where it scores 89 | 80 | Not ready |
| DEMO-104 | Internal item, workspace with no Value field | 92 | Ready |
| DEMO-105 | Mistyped Internal item, master feature mismatch, goal on the feature, no product area, a name to rename with a rule 9 mismatch | 55 | Not ready |

`fixtures/goals.json` is made-up goals and initiatives for the same sample features, in the shape SKILL.md Step 4 describes:

| Record | Covers | Score | State |
|---|---|---|---|
| DEMO-G-1 | Every check passes | 100 | Ready |
| DEMO-G-2 | No team prefix, no description, a metric with no target, baseline, or period, features linked straight to it | 43 | Not ready |
| DEMO-G-3 | Title Case name with a recommended name, an output metric (features shipped), no initiatives, a merge note | 51 | Not ready |
| DEMO-G-9 | Closed, so left out | | |
| DEMO-S-1 | Every check passes, with stacked description fields | 100 | Ready |
| DEMO-S-2 | Under the closed goal and holding a report feature, so listed outside open goals | 53 | Not ready |
| DEMO-S-3 | No owner; recommended Outcome and measure lines; no linked features 46 days after creation, so it gets the warning | 87 | Not ready |
| DEMO-S-4 | Two goals, a name that is not outcome first | 67 | Not ready |
| DEMO-S-5 | Done but under an open goal, a prefix from another team | 67 | Not ready |

`fixtures/names.json` holds feature names from a real Control-M SaaS report under made-up `DEMO` IDs, each with the script rules it fails.

If you change scoring or field names, update the fixtures and the expected values in `test_build.py` in the same change.

## See the page

To build the sample page and open it:

```sh
python3 plugins/aha-feature-readiness/skills/aha-feature-readiness/scripts/build.py \
  --features tests/fixtures/judged.json --meta tests/fixtures/meta.json \
  --host https://example.aha.io --prefixes DEMO --out tests/out/readiness.html
open tests/out/readiness.html
```

`tests/out/` is in `.gitignore`.
