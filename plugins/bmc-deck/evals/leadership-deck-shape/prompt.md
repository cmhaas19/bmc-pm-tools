---
description: A leadership deck request that answers all three intake questions, with notes that contain open questions. Checks the skill builds without stopping to ask (a run that stops to ask produces no deck and fails), there is no questions slide, the second slide states the answer rather than previewing the deck, the deck ends on the asks with no logo slide after, fits the slide budget, and comes with a contact sheet.
tags: [intake, build, rules]
runs: 2
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Skill, AskUserQuestion]
---

Build a BMC deck called "Onboarding Q2 review" for my leadership team. Keep it under 10 slides. The goal is to get them to approve the two headcount asks. Save it in the current folder.

Notes for the deck:

- Onboarding completion rose from 41% to 63% after the guided setup shipped in March.
- Time to first workflow fell from 9 days to 4.
- 120 of 300 trial accounts converted this quarter, against a plan of 100.
- Support tickets in the first 30 days fell by a third.
- The self-serve import tool slipped from Q2 to Q3 because of a dependency on the new connector framework.
- We do not yet know whether the 63% holds for accounts with more than 50 users. The sample is too small.
- We have not decided whether to make guided setup mandatory or keep it optional.
- To keep the pace we need two more engineers on the onboarding team in Q3, and design support for the import tool.
