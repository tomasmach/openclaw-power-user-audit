from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path

from .audit import run_audit


def render_markdown(result) -> str:
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    lines = [
        "# OpenClaw Power-User Audit Report",
        "",
        f"- Generated: {now}",
        f"- Workspace: `{result.workspace}`",
        f"- Score: **{result.score}/{result.max_score}**",
        f"- Grade: **{result.grade}**",
        "",
        "## Checks",
        "",
    ]

    for check in result.checks:
        emoji = {"pass": "✅", "warn": "⚠️", "fail": "❌"}.get(check.status, "•")
        lines.append(f"- {emoji} **{check.key}** — {check.message}")
        if check.recommendation:
            lines.append(f"  - Recommendation: {check.recommendation}")

    lines.extend(["", "## Next high-impact actions", ""])
    recs = [c for c in result.checks if c.recommendation]
    for c in recs[:5]:
        lines.append(f"1. {c.recommendation}")
    if not recs:
        lines.append("- No critical recommendations. Keep the setup maintained.")

    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit OpenClaw workspace power-user readiness")
    parser.add_argument("--workspace", default=".", help="Path to OpenClaw workspace")
    parser.add_argument("--json", action="store_true", help="Print JSON instead of text summary")
    parser.add_argument("--write-report", help="Write Markdown report to this path")
    args = parser.parse_args()

    result = run_audit(args.workspace)

    if args.write_report:
        report = render_markdown(result)
        path = Path(args.write_report).expanduser().resolve()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(report, encoding="utf-8")

    if args.json:
        print(json.dumps(result.to_dict(), indent=2))
        return

    print(f"Score: {result.score}/{result.max_score} ({result.grade})")
    fails = [c for c in result.checks if c.status == "fail"]
    warns = [c for c in result.checks if c.status == "warn"]
    print(f"Checks: {len(result.checks)} total | {len(fails)} fail | {len(warns)} warn")

    for item in (fails + warns)[:5]:
        print(f"- {item.key}: {item.message}")
        if item.recommendation:
            print(f"  -> {item.recommendation}")


if __name__ == "__main__":
    main()
