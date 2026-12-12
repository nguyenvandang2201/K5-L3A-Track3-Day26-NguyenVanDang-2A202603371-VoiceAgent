from __future__ import annotations

import pytest

from voice_agent.cli import main
from voice_agent.transcript import TranscriptLogger, read_transcript


def test_latency_cli_reads_multiple_logs_and_ignores_conversation(tmp_path, capsys):
    first = TranscriptLogger("first", tmp_path)
    first.write("user", "git status dùng làm gì")
    first.write_turn_latency(300, 500)
    first.write_turn_latency(100, 400)
    second = TranscriptLogger("second", tmp_path)
    second.write_turn_latency(900, None)

    assert main(["latency", str(tmp_path / "transcript-*.jsonl"), str(first.path)]) == 0
    output = capsys.readouterr().out
    assert "n=2 | TB=450.0 ms | p90=500.0 ms" in output
    assert "n=3 | TB=433.3 ms | p90=900.0 ms" in output


def test_latency_cli_returns_error_for_unmeasured_log(tmp_path, capsys):
    transcript = TranscriptLogger("empty", tmp_path)
    transcript.write("assistant", "Xin chào", greeting=True)
    assert main(["latency", str(transcript.path)]) == 1
    assert "Chưa có lượt nào" in capsys.readouterr().out


@pytest.mark.asyncio
async def test_observer_measures_first_audio_and_discards_abandoned_turns(tmp_path):
    from pipecat.frames.frames import (
        BotStartedSpeakingFrame,
        BotStoppedSpeakingFrame,
        InterruptionFrame,
        UserStartedSpeakingFrame,
        UserStoppedSpeakingFrame,
        VADUserStoppedSpeakingFrame,
    )
    from pipecat.observers.base_observer import FramePushed
    from pipecat.processors.frame_processor import FrameDirection, FrameProcessor

    from voice_agent.latency import NS_PER_MS, TurnLatencyObserver

    transcript = TranscriptLogger("session", tmp_path)
    observer = TurnLatencyObserver(transcript)
    source = FrameProcessor()
    destination = FrameProcessor()

    async def push(frame, millis, direction=FrameDirection.DOWNSTREAM):
        await observer.on_push_frame(
            FramePushed(source, destination, frame, direction, millis * NS_PER_MS)
        )

    await push(BotStartedSpeakingFrame(), 100)
    await push(VADUserStoppedSpeakingFrame(stop_secs=0.2), 1_200)
    await push(UserStartedSpeakingFrame(), 1_250)
    await push(UserStoppedSpeakingFrame(), 1_300)
    await push(BotStartedSpeakingFrame(), 1_400, FrameDirection.UPSTREAM)
    await push(BotStartedSpeakingFrame(), 1_600)
    await push(BotStartedSpeakingFrame(), 1_700)
    await push(VADUserStoppedSpeakingFrame(stop_secs=0.2), 2_200)
    await push(UserStoppedSpeakingFrame(), 2_300)
    await push(UserStartedSpeakingFrame(), 2_400)
    await push(BotStartedSpeakingFrame(), 2_500)
    await push(UserStoppedSpeakingFrame(), 3_000)
    await push(BotStartedSpeakingFrame(), 3_400)
    await push(InterruptionFrame(), 3_500)
    await push(InterruptionFrame(), 3_510)
    await push(BotStoppedSpeakingFrame(), 3_520)

    rows = read_transcript(transcript.path)
    assert [r["event"] for r in rows] == ["turn_latency", "turn_latency", "barge_in"]
    assert [r["speech_to_output_ms"] for r in rows[:2]] == [600, None]
    assert [r["after_turn_ms"] for r in rows[:2]] == [300, 400]
