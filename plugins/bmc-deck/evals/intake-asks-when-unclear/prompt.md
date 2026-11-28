---
description: A bare request with no audience, length or goal. The skill should ask its intake questions before building.
tags: [intake]
max_turns: 25
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill, AskUserQuestion]
---

Make me a BMC deck about the onboarding work this quarter.

Notes for the deck:

- Onboarding completion rose from 41% to 63% after the guided setup shipped in March.
- Time to first workflow fell from 9 days to 4.
- 120 of 300 trial accounts converted this quarter, against a plan of 100.
- Support tickets in the first 30 days fell by a third.
- The self-serve import tool slipped from Q2 to Q3 because of a dependency on the new connector framework.
- We do not yet know whether the 63% holds for accounts with more than 50 users. The sample is too small.
- We have not decided whether to make guided setup mandatory or keep it optional.
- To keep the pace we need two more engineers on the onboarding team in Q3, and design support for the import tool.
