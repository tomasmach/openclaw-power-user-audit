from pathlib import Path

from openclaw_power_user_audit.audit import run_audit


def test_run_audit_minimal_workspace(tmp_path: Path):
    (tmp_path / "AGENTS.md").write_text("x", encoding="utf-8")
    (tmp_path / "SOUL.md").write_text("x", encoding="utf-8")
    (tmp_path / "USER.md").write_text("x", encoding="utf-8")
    (tmp_path / "TOOLS.md").write_text("x", encoding="utf-8")
    (tmp_path / "HEARTBEAT.md").write_text("x", encoding="utf-8")
    (tmp_path / "MEMORY.md").write_text("x", encoding="utf-8")
    (tmp_path / "memory").mkdir()

    result = run_audit(str(tmp_path))

    assert result.max_score == 100
    assert 0 <= result.score <= 100
    assert len(result.checks) >= 10
