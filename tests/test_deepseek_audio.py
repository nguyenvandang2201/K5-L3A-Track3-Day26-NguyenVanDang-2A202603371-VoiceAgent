from __future__ import annotations

import json

import httpx
from pipecat.frames.frames import ErrorFrame, TranscriptionFrame, TTSAudioRawFrame

from voice_agent import deepseek_audio


class PCMChunks(httpx.AsyncByteStream):
    async def __aiter__(self):
        yield b"abc"
        yield b"def"


async def test_deepseek_asr_uploads_wav_and_yields_transcription(monkeypatch):
    def reply(request):
        assert request.url.path == "/v1/tools/asr"
        assert "multipart/form-data" in request.headers["content-type"]
        assert b"RIFF-fixture" in request.read()
        return httpx.Response(200, json={"text": " Git status. "})

    async with httpx.AsyncClient(
        transport=httpx.MockTransport(reply), base_url=deepseek_audio.DEEPSEEK_BASE_URL
    ) as client:
        monkeypatch.setattr(deepseek_audio, "_audio_client", lambda _: client)
        service = deepseek_audio.DeepSeekSTTService("fixture-key")
        frames = [frame async for frame in service.run_stt(b"RIFF-fixture")]

    assert len(frames) == 1
    assert isinstance(frames[0], TranscriptionFrame)
    assert frames[0].text == "Git status."


async def test_deepseek_tts_yields_aligned_audio_chunks(monkeypatch):
    def reply(request):
        assert request.url.path == "/v1/tools/tts"
        assert json.loads(request.read()) == {
            "text": "Xin chào",
            "voice_id": "tide",
            "format": "pcm",
        }
        return httpx.Response(200, headers={"Content-Type": "audio/pcm"}, stream=PCMChunks())

    async with httpx.AsyncClient(
        transport=httpx.MockTransport(reply), base_url=deepseek_audio.DEEPSEEK_BASE_URL
    ) as client:
        monkeypatch.setattr(deepseek_audio, "_audio_client", lambda _: client)
        service = deepseek_audio.DeepSeekTTSService("fixture-key", "tide")
        frames = [frame async for frame in service.run_tts("Xin chào", "turn")]

    assert all(isinstance(frame, TTSAudioRawFrame) for frame in frames)
    assert [frame.audio for frame in frames] == [b"ab", b"cdef"]
    assert all(frame.sample_rate == 24_000 and frame.context_id == "turn" for frame in frames)


async def test_deepseek_asr_reports_http_error_without_response_contents(monkeypatch):
    def reply(_):
        return httpx.Response(429, json={"detail": "nội dung riêng của lần gọi"})

    async with httpx.AsyncClient(
        transport=httpx.MockTransport(reply), base_url=deepseek_audio.DEEPSEEK_BASE_URL
    ) as client:
        monkeypatch.setattr(deepseek_audio, "_audio_client", lambda _: client)
        service = deepseek_audio.DeepSeekSTTService("fixture-key")
        frames = [frame async for frame in service.run_stt(b"RIFF-fixture")]

    assert len(frames) == 1 and isinstance(frames[0], ErrorFrame)
    assert frames[0].error == "DeepSeek ASR trả HTTP 429."
