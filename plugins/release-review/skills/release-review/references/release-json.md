# release.json

The one data file `build_review.py` reads. Write `null` for anything Aha! does not have. The script shows it as missing and lists it in the gap report.

```json
{
  "product_area": "Demo Scheduler",
  "release": "99.01",
  "month": "January 2099",
  "vision": null,
  "low_value_display": "rows",
  "goals": [
    {"id": "DEMO-G-1", "name": "Grow the cloud base",
     "outcome": "Every on-prem customer can move to cloud on their own terms.",
     "measure": "$5M cloud growth ACV, 20 full moves (FY99 plan)",
     "url": "https://example.aha.io/strategic_imperatives/DEMO-G-1"}
  ],
  "initiatives": [
    {"id": "DEMO-S-1", "name": "Qualify migration candidates", "title": null,
     "goal": "DEMO-G-1", "goal_name": null,
     "outcome": "Partners qualify an on-prem estate on their own.",
     "url": "https://example.aha.io/initiatives/DEMO-S-1",
     "features": [
       {"id": "DEMO-101", "name": "Guided scanning tool", "title": null,
        "product": "Migration Tool", "persona": "Solution engineer", "pm": "First Last",
        "value": 3, "size": "L",
        "problem": "...", "solution": "...", "evidence": "...",
        "url": "https://example.aha.io/features/DEMO-101"}
     ]}
  ]
}
```

## Top level

| Field | Meaning |
|---|---|
| `product_area` | Cover title: "<product_area> release review". Confirmed by the PM. |
| `release` | The Aha! release name, such as "99.01". |
| `month` | The release month and year, such as "January 2099". |
| `vision` | `null`, or `{"sentence": "..."}` when the PM gives the vision: one line of at most about 80 characters, shown across the top of the strategy slide. With `null` the slide keeps a placeholder. |
| `low_value_display` | Optional. How the initiative pages show features below Value 4, including those with no Value. `"rows"`, the default, gives each one a compact row under the cards. `"cards"` gives every feature a full card. The PM chooses in Step 3. |
| `value_key` | Optional. The team's own definitions of the Value scores for the scales slide: a list of 5 texts, from Value 5 down to 1, each short enough for two lines. Leave it out for the standard definitions, `VALUE_KEY` in `build_review.py`. |
| `size_key` | Optional. The team's own definitions of the Engineering sizes for the scales slide: a list of 5 texts, from XL down to XS. Leave it out for the standard definitions, `SIZE_KEY` in `build_review.py`. |

## goals

Current goals only, **in priority order**: the first is priority 1. 1 to 6 goals. The goal colors follow this order: Medium Blue, Plum, Lilac, Electric Blue, Orbit, Midnight.

| Field | From |
|---|---|
| `id` | The goal's reference number. Initiatives point to it. |
| `name` | The goal name. |
| `outcome` | The goal description, trimmed to one line. |
| `measure` | `success_metric.name`. |
| `url` | The goal's Aha! link. |

## initiatives

| Field | From |
|---|---|
| `id`, `name`, `url` | The initiative record. `name` null holds the features that have no initiative. |
| `title` | A shorter one-line title when the name is over about 45 characters. The full name stays on the ranking slide and in the notes. |
| `goal` | The `id` of a current goal, or `null` when the goal is missing or not current. |
| `goal_name` | Only with `goal` null: the name of the goal the initiative has in Aha!, such as a deprecated one. The fix list quotes it. |
| `outcome` | The **Outcome:** line of the description, trimmed. |
| `features` | The initiative's features, in report order. The script ranks them. |

## features

| Field | From |
|---|---|
| `id`, `name`, `url` | The feature record. |
| `title` | A shorter title for names over about 100 characters. The full name stays in the notes. |
| `product` | The report's product column. |
| `persona` | The primary persona from the PRD's Persona Solving For. |
| `pm` | `assigned_to_user.name`. |
| `value` | The **Value** custom field, 1 to 5. |
| `size` | The **Engineering size** custom field, XS to XL. |
| `problem` | PRD: Problem Being Solved. |
| `solution` | PRD: Feature Description and Scope / Use Cases. Also the feature's description on its initiative page. |
| `evidence` | PRD: Customer Evidence, plus deal or revenue figures from Business Value. |

## What the script works out

- **Feature rank** within an initiative follows the 2x2. Value 4 or 5 is high and 1 to 3 is low. XS, S and M are low effort, and L and XL are high. The order is quick wins, big bets, fill-ins, then reconsider. Within a quadrant, higher Value comes first, then smaller size, then report order. A feature without a valid Value or size gets no dot and goes last, higher Value first.
- **Initiative pages:** with `low_value_display` "rows", a feature with Value 4 or 5 gets a card, 3 to a page, and the rest get compact rows under the cards of the initiative's last card page. Rows that do not fit continue on another page of the same initiative. Each row carries the feature's number on the initiative's 2x2, and the 2x2 still shows every feature that has a Value and a size. With "cards", every feature gets a card.
- **Initiative rank:** goal priority first. Within a goal, the higher average Value of the initiative's features ranks higher, and equal averages keep report order. The average counts only the features that have a Value, and the ranking shows "4 of 5 scored" when some do not. An initiative with no scored feature goes last in its goal. An initiative with `goal` null is not ranked.
- **The fix list:** initiatives that are not ranked, the features that are not on the 2x2 with what each lacks, and the count of missing Values and sizes per PM owner. The slide is left out when there is nothing to list.
- **Gaps:** every null field, invalid Value or size, goal without outcome or measure, initiative without a goal or outcome, and feature without an initiative.
