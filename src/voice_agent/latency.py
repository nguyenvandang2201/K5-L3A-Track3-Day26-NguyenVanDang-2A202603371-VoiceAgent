"""Đo thời gian từ lượt nói của người dùng đến lúc transport phát tiếng bot."""

from __future__ import annotations

from pipecat.frames.frames import (
    BotStartedSpeakingFrame,
    BotStoppedSpeakingFrame,
    InterruptionFrame,
    UserStartedSpeakingFrame,
    UserStoppedSpeakingFrame,
    VADUserStartedSpeakingFrame,
    VADUserStoppedSpeakingFrame,
)
from pipecat.observers.base_observer import BaseObserver, FramePushed
from pipecat.processors.frame_processor import FrameDirection

from .transcript import TranscriptLogger

NS_PER_MS = 1_000_000
NS_PER_SECOND = 1_000_000_000


class TurnLatencyObserver(BaseObserver):
    """Đo từng lượt trên đồng hồ pipeline, giới hạn đến đầu ra phía server."""

    def __init__(self, transcript: TranscriptLogger) -> None:
        super().__init__(observe_every_push=False)
        self._transcript = transcript
        self._speech_end_ns: int | None = None
        self._turn_end_ns: int | None = None
        self._bot_speaking = False

    async def on_push_frame(self, data: FramePushed) -> None:
        # Mỗi sự kiện nói được gửi theo cả hai hướng. Chỉ đọc bản xuôi pipeline.
        if data.direction != FrameDirection.DOWNSTREAM:
            return

        frame = data.frame
        if isinstance(frame, VADUserStartedSpeakingFrame):
            self._speech_end_ns = self._turn_end_ns = None
        elif isinstance(frame, UserStartedSpeakingFrame) and self._turn_end_ns is not None:
            # Với STT theo đoạn, lượt mới có thể được xác nhận sau khi VAD đã dừng.
            self._speech_end_ns = self._turn_end_ns = None
        elif isinstance(frame, VADUserStoppedSpeakingFrame):
            silence_ns = round(frame.stop_secs * NS_PER_SECOND)
            self._speech_end_ns = data.timestamp - silence_ns
        elif isinstance(frame, UserStoppedSpeakingFrame):
            self._turn_end_ns = data.timestamp
        elif isinstance(frame, BotStartedSpeakingFrame):
            self._bot_speaking = True
            self._record_response(data.timestamp)
        elif isinstance(frame, InterruptionFrame) and self._bot_speaking:
            self._bot_speaking = False
            self._transcript.write_barge_in()
        elif isinstance(frame, BotStoppedSpeakingFrame):
            self._bot_speaking = False

    def _record_response(self, output_ns: int) -> None:
        turn_end_ns = self._turn_end_ns
        speech_end_ns = self._speech_end_ns
        self._turn_end_ns = self._speech_end_ns = None

        # Lời chào và lần phát lại trong cùng lượt không có mốc kết thúc lượt mới.
        if turn_end_ns is None or output_ns < turn_end_ns:
            return
        speech_ms = None
        if speech_end_ns is not None and speech_end_ns <= turn_end_ns:
            speech_ms = (output_ns - speech_end_ns) / NS_PER_MS
        self._transcript.write_turn_latency((output_ns - turn_end_ns) / NS_PER_MS, speech_ms)
