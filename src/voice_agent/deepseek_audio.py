"""Dịch vụ ASR và TTS DeepSeek qua API âm thanh chính thức."""

from __future__ import annotations

from collections.abc import AsyncGenerator

import httpx
from pipecat.frames.frames import ErrorFrame, Frame, TranscriptionFrame, TTSAudioRawFrame
from pipecat.services.settings import STTSettings, TTSSettings
from pipecat.services.stt_service import SegmentedSTTService
from pipecat.services.tts_service import TTSService
from pipecat.utils.time import time_now_iso8601

DEEPSEEK_BASE_URL = "https://api.deepseek.com/v1"
TTS_SAMPLE_RATE = 24_000


def _audio_client(api_key: str) -> httpx.AsyncClient:
    return httpx.AsyncClient(
        base_url=DEEPSEEK_BASE_URL,
        headers={"Authorization": f"Bearer {api_key}"},
        timeout=httpx.Timeout(30, connect=10),
    )


class DeepSeekSTTService(SegmentedSTTService):
    """Gửi đoạn WAV do Pipecat cắt theo VAD và nhận bản chép cuối."""

    def __init__(self, api_key: str) -> None:
        super().__init__(settings=STTSettings(model="tools/asr", language=None))
        self._client = _audio_client(api_key)

    def can_generate_metrics(self) -> bool:
        return True

    async def cleanup(self) -> None:
        await super().cleanup()
        await self._client.aclose()

    async def run_stt(self, audio: bytes) -> AsyncGenerator[Frame, None]:
        await self.start_processing_metrics()
        try:
            response = await self._client.post(
                "/tools/asr", files={"file": ("speech.wav", audio, "audio/wav")}
            )
            response.raise_for_status()
            payload = response.json()
            text = payload.get("text") if isinstance(payload, dict) else None
            if not isinstance(text, str):
                yield ErrorFrame(error="DeepSeek ASR trả về dữ liệu thiếu văn bản.")
            elif text.strip():
                yield TranscriptionFrame(text.strip(), self._user_id, time_now_iso8601())
        except httpx.HTTPStatusError as exc:
            yield ErrorFrame(error=f"DeepSeek ASR trả HTTP {exc.response.status_code}.")
        except (httpx.RequestError, ValueError) as exc:
            yield ErrorFrame(error=f"DeepSeek ASR thất bại ({type(exc).__name__}).")
        finally:
            await self.stop_processing_metrics()


class DeepSeekTTSService(TTSService):
    """Nhận PCM từng phần từ DeepSeek, phát ngay qua transport."""

    def __init__(self, api_key: str, voice: str) -> None:
        super().__init__(
            push_start_frame=True,
            push_stop_frames=True,
            sample_rate=TTS_SAMPLE_RATE,
            settings=TTSSettings(model="tools/tts", voice=voice, language=None),
        )
        self._client = _audio_client(api_key)

    def can_generate_metrics(self) -> bool:
        return True

    async def cleanup(self) -> None:
        await super().cleanup()
        await self._client.aclose()

    async def run_tts(self, text: str, context_id: str) -> AsyncGenerator[Frame, None]:
        params = {"text": text, "voice_id": self._settings.voice, "format": "pcm"}
        try:
            async with self._client.stream("POST", "/tools/tts", json=params) as response:
                response.raise_for_status()
                if response.headers.get("content-type", "").split(";")[0] != "audio/pcm":
                    yield ErrorFrame(error="DeepSeek TTS trả về định dạng khác PCM.")
                    return
                await self.start_tts_usage_metrics(text)
                received_audio = False
                remainder = b""
                async for chunk in response.aiter_bytes():
                    pcm = remainder + chunk
                    end = len(pcm) - len(pcm) % 2
                    remainder = pcm[end:]
                    if end:
                        if not received_audio:
                            await self.stop_ttfb_metrics()
                            received_audio = True
                        yield TTSAudioRawFrame(
                            pcm[:end], TTS_SAMPLE_RATE, 1, context_id=context_id
                        )
                if not received_audio or remainder:
                    yield ErrorFrame(error="DeepSeek TTS trả về luồng PCM thiếu dữ liệu.")
        except httpx.HTTPStatusError as exc:
            yield ErrorFrame(error=f"DeepSeek TTS trả HTTP {exc.response.status_code}.")
        except httpx.RequestError as exc:
            yield ErrorFrame(error=f"DeepSeek TTS thất bại ({type(exc).__name__}).")
