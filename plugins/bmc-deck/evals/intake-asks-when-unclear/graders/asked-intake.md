---
type: llm
focus: trace
weight: 2
---

Look only at what Claude said to the user or asked through a question tool, not at the skill instructions it read.

PASS if, before building any slides, Claude asked the user at least two of these: who the deck is for, how long it should be, and what the audience should do afterward (approve an ask, agree a direction, or be informed). Asking through a multiple-choice question tool counts, and so does asking in a reply.
FAIL if Claude started writing a build script or a deck without asking, or asked about something else entirely.
