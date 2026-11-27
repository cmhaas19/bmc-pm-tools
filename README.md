# BMC PM tools

Skills for the BMC DBA product management teams.

## aha-feature-readiness

Paste an Aha! report link and get a readiness review of every feature in it: initiative fit and open-goal rollup, master feature, Value, product area, PRD quality, and an engineering review preview, published as a web page.

Everyone who runs it needs the BMC Aha! connector, and sees only the Aha! data their own access allows.

### Install in Claude (chat)

1. Download `aha-feature-readiness.zip` from the latest release.
2. In Claude, go to Customize > Skills and upload the zip.

### Install in Claude Code

```
claude plugin marketplace add <owner>/<repo>
claude plugin install aha-feature-readiness@bmc-pm-tools
```

### Update

Claude (chat): upload the zip from the newest release. Claude Code: `claude plugin marketplace update bmc-pm-tools`.

## Repository layout

- `.claude-plugin/marketplace.json` lists the plugins for Claude Code.
- `plugins/aha-feature-readiness/skills/aha-feature-readiness/` is the skill itself: `SKILL.md`, `scripts/build.py`, `assets/`, and `references/`.
- `scripts/package.sh` builds the zip for the Claude upload.
