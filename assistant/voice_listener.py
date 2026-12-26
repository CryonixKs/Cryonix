"""Entrada de voz opcional para Cryonix: palabra de activación y pulsar-para-hablar.

El reconocimiento usa SpeechRecognition/Google Web Speech (requiere Internet).
El micrófono solo se abre después de que el usuario active el asistente.
"""
from __future__ import annotations

import queue
import re
import threading
import time
from typing import Callable


_WAKE = re.compile(r"\b(?:cryonix|crionix|crayonix|cryo nix)\b", re.I)


class VoiceListener:
    def __init__(self, on_command: Callable[[str], None], language: str = "es-SV"):
        self.on_command = on_command
        self.language = language
        self.active = False
        self.error = ""
        self._recognizer = None
        self._microphone = None
        self._stop_background = None
        self._lock = threading.Lock()
        self._push_until = 0.0
        self._awaiting_until = 0.0

    def start(self) -> bool:
        if self.active:
            return True
        try:
            import speech_recognition as sr
            self._recognizer = sr.Recognizer()
            self._recognizer.dynamic_energy_threshold = True
            self._recognizer.pause_threshold = 0.65
            devices = sr.Microphone.list_microphone_names()
            print("[Cryonix Mic] Dispositivos detectados:")
            for index, name in enumerate(devices):
                print(f"  [{index}] {name}")
            print("[Cryonix Mic] Usando el dispositivo predeterminado de Windows.")
            self._microphone = sr.Microphone()
            # Calibración breve; el callback y la captura corren fuera del hilo gráfico.
            with self._microphone as source:
                self._recognizer.adjust_for_ambient_noise(source, duration=0.45)
            self._stop_background = self._recognizer.listen_in_background(
                self._microphone, self._on_audio, phrase_time_limit=6
            )
            self.active = True
            self.error = ""
            return True
        except Exception as exc:
            self.error = str(exc)
            self.active = False
            self._stop_background = None
            return False

    def stop(self) -> None:
        self.active = False
        stopper, self._stop_background = self._stop_background, None
        if stopper:
            try:
                stopper(wait_for_stop=False)
            except Exception:
                pass
        with self._lock:
            self._push_until = 0.0
            self._awaiting_until = 0.0

    def request_push_to_talk(self, timeout: float = 10.0) -> None:
        with self._lock:
            self._push_until = time.monotonic() + timeout
            self._awaiting_until = 0.0

    def _on_audio(self, recognizer, audio) -> None:
        if not self.active:
            return
        print("[Cryonix Mic] Audio recibido; intentando reconocer voz...")
        try:
            transcript = recognizer.recognize_google(audio, language=self.language)
        except Exception as exc:
            # No se imprime cada silencio o frase ininteligible, pero sí los
            # fallos de conexión/servicio que impiden transcribir el audio.
            try:
                import speech_recognition as sr
                if isinstance(exc, sr.RequestError):
                    print(f"[Cryonix Mic] Error del servicio de reconocimiento: {exc}")
            except Exception:
                print(f"[Cryonix Mic] Error de reconocimiento: {exc}")
            return
        transcript = " ".join(str(transcript).split()).strip()
        if not transcript:
            return
        print(f"[Cryonix Mic] Texto reconocido: {transcript!r}")

        # Al activar el micrófono con Ctrl+Alt+Space, el usuario ya dio
        # permiso explícito para escuchar comandos. La palabra Cryonix queda
        # como opcional; no descartamos frases como "abre Spotify".
        wake = _WAKE.search(transcript)
        if wake:
            command = (transcript[:wake.start()] + " " + transcript[wake.end():]).strip(" ,.!? ")
            if not command:
                # Si solo dijo el nombre, aceptar el siguiente fragmento.
                with self._lock:
                    self._awaiting_until = time.monotonic() + 8.0
                return
        else:
            command = transcript
            with self._lock:
                if time.monotonic() <= self._awaiting_until:
                    self._awaiting_until = 0.0

        if command:
            print(f"[Cryonix Mic] Enviando comando: {command!r}")
            self.on_command(command)

    def close(self) -> None:
        self.stop()


class AssistantRuntime:
    """Procesa consultas en segundo plano para no congelar Pygame durante búsquedas."""
    def __init__(self, assistant):
        self.assistant = assistant
        self._requests: queue.Queue = queue.Queue()
        self._results: queue.Queue = queue.Queue()
        self._thread = threading.Thread(target=self._worker, name="CryonixAssistant", daemon=True)
        self._thread.start()

    def submit(self, text: str, theme: str) -> None:
        self._requests.put((text, theme))

    def poll(self):
        try:
            return self._results.get_nowait()
        except queue.Empty:
            return None

    def _worker(self):
        while True:
            text, theme = self._requests.get()
            try:
                result = self.assistant.handle(text, theme)
            except Exception as exc:
                from .desktop_assistant import AssistantResult
                result = AssistantResult(f"Tuve un problema al procesar eso: {exc}")
            self._results.put(result)
