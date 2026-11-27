# Document Validation Guide

Review specs, PRDs, design docs, and test plans in three steps:

0. **Intake** — PM self-check for baseline completeness.
1. **Validation** — answer the red-flag questions per dimension.
2. **Scoring** — compute an **Intake Score** (Phase 0) and a **Technical Review Readiness Score** (Phase 2). Verdict is based on Phase 2 only.

**Final deliverable:** see [Output](#output) — a short result block with two scores, one verdict, and up to three blockers.

---

## Phase 0 — Intake Review (PM Self-Check)

**Goal:** Capture baseline completeness as the starting point for the full review.

Work through this checklist first, then continue directly into Phase 1 and Phase 2.

- [ ] Business problem defined
- [ ] Customer value documented
- [ ] User persona identified
- [ ] Success metrics defined
- [ ] Scope / Out-of-Scope documented
- [ ] Requirements numbered
- [ ] Acceptance criteria included
- [ ] Dependencies identified
- [ ] Risks identified

**Intake Score:** `(checked items ÷ 9) × 100` → **0–100** (reported separately; does not drive the release verdict).

---

## Phase 1 — Validation

**Goal:** Surface gaps, risks, and ambiguities through structured red-flag questions before scoring in Phase 2.

Work through each dimension. These questions apply to all document types; for PRDs, also consider the business/customer angle noted in parentheses.

### 1. Scope & Completeness

- What important information is missing that would block confident implementation or testing?
- What assumptions are implied but never stated?
- Which user scenarios or personas are missing or unclear?
- What is explicitly out of scope?

### 2. Risk

- What existing functionality or customer workflows could break?
- What is the worst realistic production outcome if this fails?
- What dependency or business process represents the highest risk?

### 3. Testability

- Can every requirement be verified objectively (not by opinion)?
- Which requirements are ambiguous or open to multiple interpretations?
- How would a customer or QA reviewer tell whether this works?

### 4. Coverage

- Which happy-path, edge, and failure scenarios are not covered?
- Are gaps proportional to risk, or are critical paths missing?

### 5. Acceptance Criteria

- Are acceptance criteria defined for each major capability?
- Can each criterion be judged pass/fail without interpretation?
- Are they strong enough to approve release with confidence?

### 6. Release Readiness

- If this caused a Sev1 tomorrow, what is the most likely root cause?
- What are the release success criteria and production metrics?
- What assumptions have not been validated?

### 7. Regression & Detection

- Which existing workflows or customer journeys could regress?
- How would we detect regression **before** production release?
- Which journeys could break silently?

### 8. Automation Readiness

- Which validations should be automated first to reduce release risk?
- What critical checks remain manual, and what risk does that create?

---

## Phase 2 — Scoring

**Goal:** Turn Phase 1 findings into a measurable technical review readiness score and a clear release verdict.

### Scale (per dimension)

| Score | Label | Meaning |
|---|---|---|
| **4** | Strong | Clear, complete, verifiable — no material gaps. |
| **3** | Adequate | Minor gaps; proceed with documented assumptions. |
| **2** | Weak | Important gaps; rework needed before sign-off. |
| **1** | Poor | Major gaps; risk and test coverage cannot be assessed reliably. |
| **0** | Missing | Dimension is effectively absent. |

**Rules:** Score from document evidence only. Record one finding for any score below 4. Mark N/A if a dimension does not apply (exclude from total). Critical blockers cap a dimension at 1.

### Dimensions & weights

| ID | Dimension | Weight |
|---|---|---|
| D1 | Scope & Completeness | 14% |
| D2 | Risk | 16% |
| D3 | Testability | 14% |
| D4 | Coverage | 12% |
| D5 | Acceptance Criteria | 16% |
| D6 | Release Readiness | 14% |
| D7 | Regression & Detection | 10% |
| D8 | Automation Readiness | 4% |

### Quick rubric

| ID | Score 4 (Strong) | Score 2 (Weak) | Score 0 (Missing) |
|---|---|---|---|
| D1 | Scope, personas, assumptions, and boundaries are explicit | Key context or scenarios missing | Cannot review meaningfully |
| D2 | Risks identified with mitigation or detection | Shallow risk view; worst case unclear | No risk analysis |
| D3 | Requirements are objective and measurable | Multiple ambiguous requirements | Not verifiable |
| D4 | Scenarios and failures covered for the risk level | Gaps that could reach production | No meaningful coverage |
| D5 | Complete, objective AC for major capabilities | Incomplete or subjective AC | No usable AC |
| D6 | Failure modes, success metrics, and assumptions clear | Weak operational or success definition | No release-readiness thinking |
| D7 | Regression paths identified with pre-release detection | Detection mostly post-release | No regression consideration |
| D8 | Automation priorities and manual risk documented | Heavy manual reliance, risk not stated | No validation strategy |

### Scores

**Intake Score (Phase 0)**

```
Intake Score = (checked items ÷ 9) × 100   →   0–100
```

Informational baseline only. A low intake score highlights missing fundamentals; the release verdict still comes from the Technical Review Readiness Score below.

| Intake Score | Signal |
|---|---|
| **90–100** | Fundamentals present |
| **70–89** | Minor intake gaps |
| **50–69** | Notable missing basics |
| **0–49** | Major intake gaps |

**Technical Review Readiness Score (Phase 2)**

```
Technical Review Readiness Score = Σ (dimension score ÷ 4 × weight)   →   0–100
```

### Verdict

Based on **Technical Review Readiness Score** only:

| Score | Verdict | Action |
|---|---|---|
| **85–100** | Ready | Proceed; minor follow-ups only. |
| **70–84** | Ready with conditions | Close or accept named gaps before sign-off. |
| **55–69** | Needs revision | Rework before implementation or release approval. |
| **0–54** | Not ready | Major gaps — not implementation-ready. |

**Downgrade** to the next lower verdict if D2 or D5 scores ≤ 1, two or more dimensions score ≤ 2, or a Sev1-class gap has no mitigation.

---

## Output

Keep the published result short. Use the template below — fill in scores and one to three blockers only.

### Template

```text
DOCUMENT VALIDATION RESULT
==========================
Document:         [name / link]
Type:             [PRD / SRS / Design / Test plan / Other]
Reviewer:         [name]
Date:             [YYYY-MM-DD]

Intake Score:                      [__] / 100   ([_] / 9 checks)
Technical Review Readiness Score:  [__] / 100
Verdict:                           [Ready | Ready with conditions | Needs revision | Not ready]

Top blockers:
1. [most important gap]
2. [optional]
3. [optional]
```

### Example

```text
DOCUMENT VALIDATION RESULT
==========================
Document:         WSI-1234 — Agent install PRD v2.1
Type:             PRD
Reviewer:         Jane Doe
Date:             2026-09-14

Intake Score:                      78 / 100   (7/9 checks)
Technical Review Readiness Score:  74 / 100
Verdict:                           Ready with conditions

Top blockers:
1. Failure scenarios for upgrade path not documented (D4).
2. Success metrics lack production measurement plan (D6).
```

### How scores map to the output

| Field | Source |
|---|---|
| Intake Score | Phase 0 — `(checked ÷ 9) × 100` |
| Technical Review Readiness Score | Phase 2 — weighted average of D1–D8 |
| Verdict | Technical Review Readiness Score only (see verdict table above) |
| Top blockers | Top gaps from Phase 1 validation (reference dimension ID if helpful) |

---

## Working notes (optional)

Use this section while reviewing; do not include in the short output unless needed.

```text
Phase 0 checklist:  [ ] business problem  [ ] customer value  [ ] persona
                    [ ] success metrics   [ ] scope           [ ] numbered reqs
                    [ ] AC                [ ] dependencies    [ ] risks

Phase 1 findings:   D1 ___  D2 ___  D3 ___  D4 ___
                    D5 ___  D6 ___  D7 ___  D8 ___

Phase 2 scores /4:  D1 ___  D2 ___  D3 ___  D4 ___
                    D5 ___  D6 ___  D7 ___  D8 ___
```
