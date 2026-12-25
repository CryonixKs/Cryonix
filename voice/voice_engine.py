"""Voz local de Cryonix mediante voces instaladas en Windows (SAPI).
La síntesis se ejecuta en un hilo separado para no bloquear el render de Pygame.
"""
from __future__ import annotations

import queue
import threading
from typing import Any


class VoiceEngine:
    def __init__(self, enabled: bool = False, rate: int = 178, volume: float = 0.9):
        self.enabled = bool(enabled)
        self.rate = max(130, min(220, int(rate)))
        self.volume = max(0.0, min(1.0, float(volume)))
        self._queue: queue.Queue[tuple[str, Any]] = queue.Queue()
        self._thread: threading.Thread | None = None
        self._ready = threading.Event()
        self.available = False
        self.error = ""
        # Si la opción ya estaba activada al iniciar Cryonix, arranca el motor también.
        if self.enabled:
            self.set_enabled(True)

    def set_enabled(self, enabled: bool) -> None:
        self.enabled = bool(enabled)
        if self.enabled and (self._thread is None or not self._thread.is_alive()):
            self._ready.clear()
            self._thread = threading.Thread(target=self._worker, name="CryonixVoice", daemon=True)
            self._thread.start()
            self._ready.wait(timeout=3.0)
        elif not self.enabled:
            self.stop()

    def speak(self, text: str) -> None:
        text = " ".join(str(text).split()).strip()
        if not self.enabled or not text or not self.available:
            return
        # Si llega una frase nueva, descarta lo pendiente para no acumular discursos.
        while True:
            try:
                self._queue.get_nowait()
            except queue.Empty:
                break
        self._queue.put(("speak", text))

    def stop(self) -> None:
        while True:
            try:
                self._queue.get_nowait()
            except queue.Empty:
                break
        if self._thread and self._thread.is_alive():
            self._queue.put(("stop", None))

    def close(self) -> None:
        self.enabled = False
        if self._thread and self._thread.is_alive():
            self._queue.put(("quit", None))
            self._thread.join(timeout=1.5)

    @staticmethod
    def _choose_voice(engine) -> None:
        voices = engine.getProperty("voices") or []
        if not voices:
            return
        female_hints = ("female", "woman", "zira", "aria", "jenny", "susan", "hazel", "helena", "sabina", "laura", "elena", "monica")
        selected = None
        for voice in voices:
            identity = f"{getattr(voice, 'name', '')} {getattr(voice, 'id', '')}".lower()
            if any(hint in identity for hint in female_hints):
                selected = voice
                break
        # Si Windows no tiene una voz femenina instalada, conserva su voz predeterminada.
        if selected is not None:
            engine.setProperty("voice", selected.id)

    def _worker(self) -> None:
        try:
            import time
            import pyttsx3

            engine = pyttsx3.init()
            self._choose_voice(engine)
            engine.setProperty("rate", self.rate)
            engine.setProperty("volume", self.volume)
            # Bucle externo persistente: evita reiniciar runAndWait() por cada frase.
            engine.startLoop(False)
            self.available = True
        except Exception as exc:
            self.error = str(exc)
            self.available = False
            self._ready.set()
            return

        self._ready.set()
        hablando = False
        try:
            while True:
                try:
                    command, payload = self._queue.get(timeout=0.015)
                    if command == "quit":
                        break
                    if command == "stop":
                        engine.stop()
                        hablando = False
                    elif command == "speak" and self.enabled:
                        engine.stop()
                        engine.say(payload)
                        hablando = True
                except queue.Empty:
                    pass

                # Bombea los eventos de SAPI continuamente, incluso entre frases.
                engine.iterate()
                if hablando and not engine.isBusy():
                    hablando = False
        except Exception as exc:
            self.error = str(exc)
            self.available = False
        finally:
            try:
                engine.stop()
                engine.endLoop()
            except Exception:
                pass
