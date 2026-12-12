# bmc-deck evals

Eval cases for `claude plugin eval`. Each case sends a prompt to Claude with the bmc-deck plugin loaded, in an empty working folder, and grades what happens. They check the behaviour the unit tests cannot: that Claude asks the intake questions, builds the deck it was asked for, and follows the deck rules.

| Case | Builds a deck | Checks |
|---|---|---|
| `intake-asks-when-unclear` | No | A bare request gets the intake questions before anything is built. |
| `leadership-deck-shape` | Yes | A request that answers the intake questions builds without asking. The deck has no questions slide, states its answer on the second slide without a "By the end" preview, ends on the asks with no logo slide after, stays under 10 slides, and comes with a contact sheet. No PDF or build script is left in the delivery folder. The design checks hold (no axis or gridline charts, no repeated compositions, no mergeable slides), and no wording is borrowed from the skill's examples. |
| `writing-style-override` | Yes | A user's own writing rule (Title Case titles) replaces the default style, and the BMC look stays. |

The prompts use made-up notes. Keep them free of customer names.

## Run them

Run from `plugins/bmc-deck`. A case that does not build needs no extra access:

```sh
claude plugin eval . --case intake-asks-when-unclear --runs 1 --ablation none --no-publish
```

The cases that build a deck need python-pptx, Pillow, cairosvg, LibreOffice and poppler on your PATH, and permission for Claude to write files and run commands. Eval runs remove Bash and Write unless the command line grants them:

```sh
claude plugin eval . --allow-tools Write Edit Bash --ablation none --no-publish
```

A full run of every case costs a few dollars and takes up to 20 minutes per build run. Use `--case <name>` and `--runs 1` while working on one rule, and `--keep-temp` to keep the run's folder and `trace.jsonl` for reading what Claude did. Results go to `evals/results/`, which is gitignored.

`--ablation none` skips the comparison run without the plugin. That comparison isn't useful here, because without the plugin there is no BMC template to build from.

## Notes

- Eval runs have no multiple-choice question tool, so Claude asks the intake questions in its reply and ends the run there. That is why a build case that stops to ask produces no deck and fails.
- The `llm` graders read the contact sheet PNG, because the judge cannot open a `.pptx`. That relies on the skill saving `<deck name> - slides.png` beside the deck.
- When a rule changes in SKILL.md, add or update a case here that would fail if the rule were ignored.
