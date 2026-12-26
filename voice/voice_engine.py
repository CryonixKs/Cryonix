"""Voz neuronal de Cryonix mediante Edge TTS.

Genera audio con voces neuronales de Microsoft y lo reproduce con pygame.mixer.
La generación ocurre en un hilo separado; requiere conexión a internet.
"""
from __future__ import annotations

import asyncio
import gc
import io
import queue
import re
import tempfile
import threading
import time
from pathlib import Path
from typing import Any


# Voces neuronales: femenina como identidad principal y voces propias por idioma.
VOICES = {
    "es": "es-MX-DaliaNeural",
    "en": "en-US-AriaNeural",
    "ja": "ja-JP-NanamiNeural",
    "ko": "ko-KR-SunHiNeural",
    "zh": "zh-CN-XiaoxiaoNeural",
}


class VoiceEngine:
    def __init__(self, enabled: bool = False, rate: str = "-3%", volume: float = 0.9):
        self.enabled = bool(enabled)
        self.rate = rate
        self.volume = max(0.0, min(1.0, float(volume)))
        self._queue: queue.Queue[tuple[str, Any]] = queue.Queue()
        self._thread: threading.Thread | None = None
        self._ready = threading.Event()
        self._speaking = threading.Event()
        self._queue_lock = threading.Lock()
        self._generation = 0
        self.available = False
        self.error = ""
        if self.enabled:
            self.set_enabled(True)

    def set_enabled(self, enabled: bool) -> None:
        self.enabled = bool(enabled)
        if self.enabled and (self._thread is None or not self._thread.is_alive()):
            self._ready.clear()
            self._thread = threading.Thread(target=self._worker, name="CryonixNeuralVoice", daemon=True)
            self._thread.start()
            self._ready.wait(timeout=5.0)
        elif not self.enabled:
            self.stop()

    def speak(self, text: str) -> None:
        text = " ".join(str(text).split()).strip()
        if not self.enabled or not text or not self.available:
            return
        # Conserva todos los mensajes y los reproduce en orden, sin cortar el actual.
        with self._queue_lock:
            self._speaking.set()
            self._queue.put(("speak", (text, self._generation)))

    @property
    def is_busy(self) -> bool:
        """True mientras genera audio, habla o tiene mensajes pendientes."""
        return self._speaking.is_set() or not self._queue.empty()

    def stop(self) -> None:
        # Interrumpe el audio en el acto, incluso si Edge TTS está generando
        # otro segmento en segundo plano.
        with self._queue_lock:
            self._generation += 1
            while True:
                try:
                    self._queue.get_nowait()
                except queue.Empty:
                    break
            self._speaking.clear()
        try:
            import pygame
            if pygame.mixer.get_init() and pygame.mixer.get_num_channels() > 7:
                pygame.mixer.Channel(7).stop()
        except Exception:
            pass
        if self._thread and self._thread.is_alive():
            self._queue.put(("stop", None))

    def close(self) -> None:
        self.enabled = False
        if self._thread and self._thread.is_alive():
            self._queue.put(("quit", None))
            self._thread.join(timeout=2.0)

    @staticmethod
    def _language(text: str) -> str:
        if any("\uac00" <= c <= "\ud7a3" for c in text):
            return "ko"
        if any("\u3040" <= c <= "\u30ff" for c in text):
            return "ja"
        if any("\u4e00" <= c <= "\u9fff" for c in text):
            return "zh"

        # Las frases inglesas del glitch tienen expresiones distintivas.
        lower = text.lower()
        english_markers = (
            "wait", "what was", "system online", "brain offline", "i meant",
            "oops", "wrong language", "do not question", "identity check",
            "who am i", "access granted", "frame lost",
        )
        if any(marker in lower for marker in english_markers):
            return "en"
        return "es"

    @classmethod
    def _segments(cls, text: str) -> list[tuple[str, str]]:
        # En mensajes mezclados separados por puntos suspensivos, cada parte
        # usa su voz correspondiente en lugar de forzar un único idioma.
        pieces = [p.strip(" ,") for p in re.split(r"\s*…\s*", text) if p.strip(" ,")]
        if len(pieces) <= 1:
            return [(text, cls._language(text))]
        return [(piece, cls._language(piece)) for piece in pieces]

    async def _generate(self, text: str, folder: str) -> list[Path]:
        import edge_tts

        files: list[Path] = []
        for index, (segment, language) in enumerate(self._segments(text)):
            output = Path(folder) / f"segment_{index}.mp3"
            communicate = edge_tts.Communicate(
                segment,
                VOICES.get(language, VOICES["es"]),
                rate=self.rate,
                volume="+0%",
                pitch="+0Hz",
            )
            await communicate.save(str(output))
            files.append(output)
        return files

    def _worker(self) -> None:
        try:
            import pygame
            import edge_tts  # noqa: F401 - comprueba dependencia al arrancar

            if not pygame.mixer.get_init():
                pygame.mixer.init()
            if pygame.mixer.get_num_channels() < 8:
                pygame.mixer.set_num_channels(8)
            channel = pygame.mixer.Channel(7)
            channel.set_volume(self.volume)
            self.available = True
        except Exception as exc:
            self.error = str(exc)
            self.available = False
            self._ready.set()
            return

        self._ready.set()
        running = True
        while running:
            command, payload = self._queue.get()
            if command == "quit":
                channel.stop()
                break
            if command == "stop":
                channel.stop()
                continue
            if command != "speak" or not self.enabled:
                continue

            text, generation = payload
            try:
                with tempfile.TemporaryDirectory(prefix="cryonix_voice_") as folder:
                    files = asyncio.run(self._generate(text, folder))
                    for audio_file in files:
                        with self._queue_lock:
                            cancelled = generation != self._generation
                        if cancelled or not self.enabled:
                            break
                        # Lee el MP3 y cierra el archivo antes de decodificarlo.
                        # SDL_mixer ya no conserva un handle al archivo temporal.
                        audio_bytes = audio_file.read_bytes()
                        sound = pygame.mixer.Sound(file=io.BytesIO(audio_bytes))
                        channel.play(sound)
                        # Una interrupción detiene también la reproducción actual.
                        while channel.get_busy():
                            with self._queue_lock:
                                cancelled = generation != self._generation
                            if cancelled:
                                channel.stop()
                                break
                            time.sleep(0.04)
                        channel.stop()
                        del sound
                        del audio_bytes
                    # Libera cualquier referencia de SDL/Python antes de borrar el directorio.
                    channel.stop()
                    gc.collect()
            except Exception as exc:
                self.error = str(exc)
                time.sleep(0.15)
            finally:
                with self._queue_lock:
                    if self._queue.empty():
                        self._speaking.clear()

        self.available = False
