# openclaw-power-user-audit

A lightweight CLI that audits an OpenClaw workspace and generates a power-user readiness report.

## What it checks

- Core workspace files (`AGENTS.md`, `SOUL.md`, `USER.md`, `TOOLS.md`)
- Memory hygiene (today/yesterday daily memory files and long-term memory)
- Heartbeat setup (`HEARTBEAT.md`)
- Skill inventory availability
- Obsidian vault connectivity and writable paths
- OpenClaw CLI availability/version

## Why this exists

Power-user workflows often degrade quietly (missing memory files, stale heartbeat checklist, broken paths). This tool gives you a deterministic report and a score, so you can spot reliability drift early.

## Installation

```bash
pip install .
```

Or for development:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
```

## Usage

```bash
ocpu-audit --workspace /home/tomas/.openclaw/workspace
```

Output report to markdown:

```bash
ocpu-audit --workspace /home/tomas/.openclaw/workspace --write-report ./audit-report.md
```

JSON output:

```bash
ocpu-audit --workspace /home/tomas/.openclaw/workspace --json
```

## Example summary output

- Score: `82/100`
- Status: `Good`
- 3 warnings, 1 critical issue
- Suggested next actions sorted by impact

## License

MIT
