# Tests

Run the tests from the repo root:

```sh
python3 -m unittest discover -s tests -v
```

They need only Python 3 and its standard library. The regression tests in `test_real_pipeline.py` skip themselves unless the real-run fixture is saved on your machine (see below).

## What they cover

`test_build.py` tests `scripts/build.py` in the skill folder:

- Scores and states (Ready, Not ready, Waiting) for each sample feature, including checks left out when blocked or not applicable.
- The lighter PRD rules for Internal items, and full rules for a mistyped Internal item.
- The to-do list for each feature.
- The engineering review score and verdict, including the downgrade rules, and that the preview never changes the score.
- Defaults: fields left out of a record get their default values, and a missing required field stops the build with a message naming the feature and field. DEMO-101 in the fixture is written in this lean form.
- Builds without the engineering review preview (`--no-eng`).
- Aha! links: the right path per record type, the record type added once, other prefixes such as ISO-27001 left as text, and HTML escaped.
- The command line: the printed summary, a page with every placeholder filled, `data.json`, and short PM names when 2 PMs share a first name.

`test_scripts.py` tests the other scripts on small made-up records, for rules the real fixture does not exercise:

- `prepare.py`: goals closed by status Abandoned or Achieved, by progress 100, and by a Deprecated or ended time frame (fiscal years, quarters, halves, and months); time frames it cannot date; goals with no status; initiatives that are done or will-not-do; the catalog; feature goals, an out-of-range Value, and no product area.
- `extract.py`: a missing field stops it and names the record, partial requirement lists fail, records Aha! did not find and unused record types are listed, and a hand-written master feature list works.
- `build.py` merge: Claude's values win, `mf_target` rewrites the master feature note, a blocked initiative blocks the goal check, and the feature lists must match.

`test_real_pipeline.py` runs the whole pipeline on the real-run fixture:

- a. Mechanical parity: every rule-based field `prepare.py` computes matches `expected_mechanical.json`, which was written by hand from the raw records. Names, PMs, statuses, and types match the report rows.
- b. Score parity: the same judgment fields give an identical `data.json` through the old full `judged.json` path and the new merged path.
- c. Condenser completeness: every raw line with content is in the condensed text, or is boilerplate by the more-than-half rule, which the test checks independently. A unique single-cell table row is kept.
- d. Template change: with the template's labels renamed, the condenser still strips the repeated rows and keeps everything else.
- e. Determinism: two full runs give byte-identical files.

## Fixtures

`fixtures/judged.json` and `fixtures/meta.json` are made-up sample input in the shape SKILL.md Step 4 describes. They use the `DEMO` prefix and no real customer names. Keep them that way.

| Feature | Covers | Score | State |
|---|---|---|---|
| DEMO-101 | Every check passes | 100 | Ready |
| DEMO-102 | Wrong initiative, closed goal, no Value, weak PRD | 45 | Not ready |
| DEMO-103 | Initiative waiting on a decision | 87 | Waiting |
| DEMO-104 | Internal item, workspace with no Value field | 93 | Ready |
| DEMO-105 | Mistyped Internal item, master feature mismatch, goal on the feature, no product area | 55 | Not ready |

If you change scoring or field names, update the fixtures and the expected values in `test_build.py` in the same change.

## Real-run fixture

The regression fixture holds real Aha! records, with customer and staff names, so it is never committed. It lives in `tests/fixtures/real/`, which git ignores:

- `raw/report.json`: the `get_report_data` result.
- `raw/features-*.json`, `raw/initiatives.json`, `raw/master_features.json`, `raw/goals-*.json`: `read_records` results, as Aha! saved them.
- `expected_mechanical.json`: the rule-based fields for each feature, written by hand from the raw records by applying SKILL.md Step 3. Never generate it from `prepare.py`.

The current fixture is the Control-M SaaS April 2027 release report (46 features), saved on November 27, 2026. `test_real_pipeline.py` sets `AREA_COLUMN` to that report's product area column and `TODAY` to that date. To use a different report, save its raw results under those names, write a new expected file by hand, and update both constants.

## See the page

To build the sample page and open it:

```sh
python3 plugins/aha-feature-readiness/skills/aha-feature-readiness/scripts/build.py \
  --features tests/fixtures/judged.json --meta tests/fixtures/meta.json \
  --host https://example.aha.io --prefixes DEMO --out tests/out/readiness.html
open tests/out/readiness.html
```

`tests/out/` is in `.gitignore`.
