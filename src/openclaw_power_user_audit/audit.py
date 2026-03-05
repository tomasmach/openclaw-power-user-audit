from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
import os
from pathlib import Path
import shutil
import subprocess
from typing import List


@dataclass
class CheckResult:
    key: str
    status: str  # pass | warn | fail
    points: int
    message: str
    recommendation: str | None = None


@dataclass
class AuditResult:
    workspace: str
    score: int
    max_score: int
    grade: str
    checks: List[CheckResult]

    def to_dict(self) -> dict:
        data = asdict(self)
        data["checks"] = [asdict(c) for c in self.checks]
        return data


def _exists_check(path: Path, key: str, points: int, recommendation: str) -> CheckResult:
    if path.exists():
        return CheckResult(key, "pass", points, f"Found: {path.name}")
    return CheckResult(key, "fail", 0, f"Missing: {path.name}", recommendation)


def _memory_checks(workspace: Path) -> List[CheckResult]:
    checks: List[CheckResult] = []
    memory_dir = workspace / "memory"
    today = datetime.now().date()
    yesterday = today - timedelta(days=1)

    for day, label in [(today, "memory_today"), (yesterday, "memory_yesterday")]:
        p = memory_dir / f"{day.isoformat()}.md"
        if p.exists():
            checks.append(CheckResult(label, "pass", 8, f"Found daily memory: {p.name}"))
        else:
            checks.append(
                CheckResult(
                    label,
                    "warn",
                    3,
                    f"Daily memory missing: {p.name}",
                    "Create daily memory notes consistently to preserve continuity.",
                )
            )

    long_memory = workspace / "MEMORY.md"
    checks.append(
        _exists_check(
            long_memory,
            "memory_long_term",
            8,
            "Add MEMORY.md with curated long-term decisions and preferences.",
        )
    )
    return checks


def _openclaw_check() -> CheckResult:
    binary = shutil.which("openclaw")
    if not binary:
        return CheckResult(
            "openclaw_cli",
            "fail",
            0,
            "openclaw CLI not found in PATH",
            "Install OpenClaw CLI and ensure it is available in PATH.",
        )

    try:
        out = subprocess.check_output([binary, "--version"], text=True, stderr=subprocess.STDOUT, timeout=6)
        version = out.strip().splitlines()[0] if out.strip() else "unknown"
        return CheckResult("openclaw_cli", "pass", 12, f"OpenClaw available: {version}")
    except Exception as exc:
        return CheckResult(
            "openclaw_cli",
            "warn",
            6,
            f"OpenClaw binary found, version check failed: {exc}",
            "Run `openclaw --version` and verify the CLI installation.",
        )


def _obsidian_check() -> List[CheckResult]:
    checks: List[CheckResult] = []
    vault_root = Path("/home/tomas/vaults")
    openclaw_folder = vault_root / "OpenClaw"

    if vault_root.exists() and os.access(vault_root, os.W_OK):
        checks.append(CheckResult("obsidian_vault_root", "pass", 10, f"Writable vault root: {vault_root}"))
    else:
        checks.append(
            CheckResult(
                "obsidian_vault_root",
                "fail",
                0,
                f"Vault root missing or not writable: {vault_root}",
                "Fix vault path or permissions to keep logs and workflow notes reliable.",
            )
        )

    if openclaw_folder.exists():
        checks.append(CheckResult("obsidian_openclaw_folder", "pass", 8, f"Found folder: {openclaw_folder}"))
    else:
        checks.append(
            CheckResult(
                "obsidian_openclaw_folder",
                "warn",
                4,
                f"Missing folder: {openclaw_folder}",
                "Create /OpenClaw folder in the vault for stable note destinations.",
            )
        )

    return checks


def _skills_check(workspace: Path) -> CheckResult:
    skills_dir = workspace / "skills"
    if not skills_dir.exists():
        return CheckResult(
            "skills_folder",
            "warn",
            2,
            "No local skills directory in workspace",
            "Optional: add workspace-local skills for custom automation.",
        )

    count = len(list(skills_dir.glob("*/SKILL.md")))
    if count >= 3:
        return CheckResult("skills_folder", "pass", 10, f"Local skills available: {count}")
    if count > 0:
        return CheckResult(
            "skills_folder",
            "warn",
            6,
            f"Local skills available but limited: {count}",
            "Add focused skills for repeated workflows to reduce prompt overhead.",
        )
    return CheckResult(
        "skills_folder",
        "warn",
        3,
        "Skills directory exists but no SKILL.md entries found",
        "Add at least one custom skill to codify recurring workflows.",
    )


def run_audit(workspace: str) -> AuditResult:
    ws = Path(workspace).expanduser().resolve()
    checks: List[CheckResult] = []

    checks.extend(
        [
            _exists_check(ws / "AGENTS.md", "agents_file", 8, "Add AGENTS.md with operating rules and session protocol."),
            _exists_check(ws / "SOUL.md", "soul_file", 8, "Add SOUL.md to define assistant tone and behavior."),
            _exists_check(ws / "USER.md", "user_file", 8, "Add USER.md with user preferences and communication style."),
            _exists_check(ws / "TOOLS.md", "tools_file", 8, "Add TOOLS.md for environment-specific operational notes."),
            _exists_check(ws / "HEARTBEAT.md", "heartbeat_file", 8, "Add HEARTBEAT.md with lightweight periodic checklist."),
        ]
    )

    checks.extend(_memory_checks(ws))
    checks.append(_skills_check(ws))
    checks.extend(_obsidian_check())
    checks.append(_openclaw_check())

    max_score = sum(c.points for c in checks)
    ideal_max = 100

    raw_score = 0
    for c in checks:
        if c.status == "pass":
            raw_score += c.points
        elif c.status == "warn":
            raw_score += max(1, c.points // 2)

    # normalize to 100
    score = int((raw_score / max(1, max_score)) * ideal_max)

    if score >= 85:
        grade = "Excellent"
    elif score >= 70:
        grade = "Good"
    elif score >= 50:
        grade = "Needs work"
    else:
        grade = "At risk"

    return AuditResult(str(ws), score, ideal_max, grade, checks)
