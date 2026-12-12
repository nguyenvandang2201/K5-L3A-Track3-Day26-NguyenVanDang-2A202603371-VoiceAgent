"""Hồi quy cho lỗi CLI học viên có thể gặp khi chạy trên Windows hoặc điền tài liệu."""

from __future__ import annotations

import os
import subprocess
import sys

from voice_agent.cli import count_todos, main

from .conftest import ROOT


def test_count_todos_counts_unfilled_cells_only():
    text = "Fail nếu còn chữ `TODO`.\n| STT | TODO | TODO |\nTODO: viết phần này"
    assert count_todos(text) == 3


def test_count_todos_ignores_explanation_in_backticks():
    assert count_todos("`voice-agent submission-check` fail nếu còn chữ `TODO`.") == 0


def test_templates_only_have_unfilled_cells_not_instruction_todo():
    """Sau khi điền hết ô bảng, câu hướng dẫn không được làm submission-check fail."""
    for rel in ("ARCHITECTURE.md", "docs/EVALUATION.md"):
        text = (ROOT / rel).read_text(encoding="utf-8")
        head = text.split("\n## ", 1)[0]
        assert count_todos(head) == 0, rel


def test_cli_output_survives_non_utf8_console(tmp_path):
    """Redirect/pipe trên Windows (cp1252) không được làm CLI crash vì ký tự ✓ ✗."""
    env = {**os.environ, "PYTHONIOENCODING": "cp1252", "OPENAI_API_KEY": "sk-test-not-a-real-key"}
    env.pop("PYTHONUTF8", None)
    proc = subprocess.run(
        [sys.executable, "-m", "voice_agent.cli", "eval"],
        cwd=ROOT,
        env=env,
        capture_output=True,
    )
    assert b"UnicodeEncodeError" not in proc.stderr, proc.stderr.decode("utf-8", "replace")
    assert proc.returncode == 0


def test_run_passes_utf8_to_the_pipecat_child(monkeypatch):
    for key, value in {"LLM": "openai", "STT": "openai", "TTS": "openai"}.items():
        monkeypatch.setenv(f"{key}_PROVIDER", value)
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test-not-a-real-key")
    monkeypatch.setenv("TTS_VOICE", "marin")
    monkeypatch.setenv("PYTHONIOENCODING", "cp1252")

    def run_child(command, env):
        assert command[2] == "voice_agent.bot"
        assert env["PYTHONIOENCODING"] == "utf-8"
        return 0

    monkeypatch.setattr(subprocess, "call", run_child)
    assert main(["run"]) == 0
