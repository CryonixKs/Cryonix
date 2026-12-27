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

# Filtro ligero para no convertir cualquier conversación ambiental en una orden.
_APP_NAMES = ("spotify", "bloc de notas", "notepad", "calculadora", "calc",
              "paint", "explorador", "explorador de archivos")
_ACTION_VERBS = ("abre", "abrir", "inicia", "iniciar", "ejecuta", "ejecutar",
                 "cierra", "cerrar", "termina", "terminar")

def _looks_like_command(text: str) -> bool:
    normalized = re.sub(r"[^a-z0-9áéíóúüñ ]", " ", text.casefold())
    normalized = re.sub(r"\s+", " ", normalized).strip()
    for verb in _ACTION_VERBS:
        if normalized.startswith(verb + " "):
            target = normalized[len(verb):].strip()
            if target.startswith("la "):
                target = target[3:]
            return any(target == app or target.startswith(app + " ") for app in _APP_NAMES)
    if re.search(r"\b(qué hora|que hora|hora es|dime la hora)\b", normalized):
        return True
    # Muchas formas naturales de pedir información. Se exige un inicio
    # reconocible para no enviar conversaciones ambientales al asistente.
    info_starts = (
        "qué ", "que ", "quién ", "quien ", "cómo ", "como ",
        "cuándo ", "cuando ", "dónde ", "donde ", "cuál ", "cual ",
        "cuáles ", "cuales ", "cuánto ", "cuanto ", "cuánta ", "cuanta ",
        "por qué ", "porque ", "para qué ", "para que ",
        "explícame ", "explicame ", "explícanos ", "explicanos ",
        "dime ", "dime si ", "me puedes decir ", "puedes decirme ",
        "me explicas ", "puedes explicarme ", "quiero saber ",
        "necesito saber ", "sabes algo de ", "háblame de ", "hablame de ",
        "cuéntame ", "cuentame ", "qué significa ", "que significa ",
        "qué quiere decir ", "que quiere decir ", "para qué sirve ",
        "para que sirve ", "cómo se usa ", "como se usa ",
        "cuál es la diferencia ", "cual es la diferencia ",
        "diferencia entre ", "compara ", "compara la ", "ventajas de ",
        "desventajas de ", "busca ", "búscame ", "buscame ", "buscar ",
        "investiga ", "información sobre ", "informacion sobre ",
        "quiero información sobre ", "quiero informacion sobre ",
    )
    pc_spotify_starts = (
        "cuánta batería", "cuanta bateria", "cuánta carga", "cuanta carga",
        "cuántos procesos", "cuantos procesos", "cuántos programas", "cuantos programas",
        "cuánta ram", "cuanta ram", "cuánta memoria", "cuanta memoria",
        "cuánto cpu", "cuanto cpu", "qué procesador", "que procesador",
        "cuánto espacio", "cuanto espacio", "cuánto almacenamiento", "cuanto almacenamiento",
        "cuánto lleva encendida", "cuanto lleva encendida", "qué sistema operativo",
        "que sistema operativo", "qué windows", "que windows", "cuántos núcleos",
        "cuantos nucleos", "qué proceso consume más ram", "que proceso consume mas ram",
        "qué programa consume más memoria", "que programa consume mas memoria", "qué está usando mi ram",
        "que esta usando mi ram", "qué está pasando con mi pc", "que esta pasando con mi pc", "qué estoy escuchando", "que estoy escuchando",
        "qué canción está sonando", "que cancion esta sonando", "qué canción escucho",
        "que cancion escucho", "qué suena en spotify", "que suena en spotify",
        "qué estoy oyendo", "dime un dato curioso", "dime datos curiosos",
        "cuéntame algo de la canción", "cuentame algo de la cancion",
        "datos de la canción", "datos de la cancion", "información de la canción",
        "informacion de la cancion",
    )
    return normalized.startswith(info_starts) or normalized.startswith(pc_spotify_starts)


class VoiceListener:
    # Se prefieren entradas externas habituales (USB, headsets y micrófonos dedicados).
    # La lista se vuelve a consultar cada vez que se activa el asistente, para detectar
    # auriculares conectados después de iniciar Cryonix.
    _EXTERNAL_HINTS = (
        "usb", "headset", "headphone", "auricular", "earphone", "ch321",
        "senary", "hyperx", "logitech",
        "razer", "corsair", "steelseries", "jbl", "fifine", "blue yeti",
    )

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
            # Enumerar solo dispositivos que realmente tengan canales de entrada.
            import pyaudio
            audio = pyaudio.PyAudio()
            input_devices = []
            try:
                for index in range(audio.get_device_count()):
                    info = audio.get_device_info_by_index(index)
                    if int(info.get("maxInputChannels", 0)) > 0:
                        input_devices.append({
                            "index": index,
                            "name": str(info.get("name", f"Dispositivo {index}")),
                        })
                try:
                    default_index = int(audio.get_default_input_device_info()["index"])
                except Exception:
                    default_index = None
            finally:
                audio.terminate()

            if not input_devices:
                raise RuntimeError(
                    "Windows no muestra ningún micrófono con entrada de audio. "
                    "Conecta el micrófono y revisa Configuración > Sistema > Sonido > Entrada."
                )

            print("[Cryonix Mic] Micrófonos/dispositivos de ENTRADA detectados:")
            for item in input_devices:
                marca = " (predeterminado de Windows)" if item["index"] == default_index else ""
                print(f'  [{item["index"]}] {item["name"]}{marca}')

            # CRYONIX_MIC_INDEX permite elegir un dispositivo concreto sin cambiar el código.
            import os
            requested_index = os.environ.get("CRYONIX_MIC_INDEX", "").strip()
            selected_index = None
            if requested_index:
                try:
                    requested_index = int(requested_index)
                    if any(d["index"] == requested_index for d in input_devices):
                        selected_index = requested_index
                    else:
                        print(f"[Cryonix Mic] El índice {requested_index} no es una entrada válida; se usará selección automática.")
                except ValueError:
                    print("[Cryonix Mic] CRYONIX_MIC_INDEX debe ser un número; se usará selección automática.")

            if selected_index is None:
                external = [
                    d for d in input_devices
                    if any(hint in d["name"].casefold() for hint in self._EXTERNAL_HINTS)
                ]
                # Si Windows ya usa un micrófono externo, respetarlo. Si no, preferir
                # el primer micrófono externo detectado; finalmente usar el predeterminado.
                if default_index is not None and any(
                    d["index"] == default_index and d in external for d in input_devices
                ):
                    selected_index = default_index
                elif external:
                    selected_index = external[0]["index"]
                elif default_index is not None and any(
                    d["index"] == default_index for d in input_devices
                ):
                    selected_index = default_index
                else:
                    selected_index = input_devices[0]["index"]

            selected_name = next(
                d["name"] for d in input_devices if d["index"] == selected_index
            )
            print(f"[Cryonix Mic] Micrófono seleccionado: [{selected_index}] {selected_name}")
            self._microphone = sr.Microphone(device_index=selected_index)
            # Calibración breve; el callback y la captura corren fuera del hilo gráfico.
            with self._microphone as source:
                print("[Cryonix Mic] Calibrando el ruido ambiente; guarda silencio un momento...")
                self._recognizer.adjust_for_ambient_noise(source, duration=0.8)
            print(
                "[Cryonix Mic] Umbral de voz:",
                round(float(self._recognizer.energy_threshold), 1),
            )
            self._stop_background = self._recognizer.listen_in_background(
                self._microphone, self._on_audio, phrase_time_limit=6
            )
            self.active = True
            self.error = ""
            print(
                "[Cryonix Mic] Captura iniciada. Di una frase y deja una pausa "
                "de un segundo para que se procese."
            )
            return True
        except Exception as exc:
            self.error = str(exc)
            self.active = False
            self._stop_background = None
            print(f"[Cryonix Mic] No se pudo iniciar la captura: {exc}")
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
            # Mostrar duración y nivel de la muestra para distinguir voz de silencio.
            try:
                import audioop
                raw = audio.get_raw_data(convert_rate=16000, convert_width=2)
                rms = audioop.rms(raw, 2) if raw else 0
                print(
                    f"[Cryonix Mic] Muestra recibida: {audio.sample_rate} Hz, "
                    f"{audio.sample_width * 8} bits, {len(raw)} bytes, RMS {rms}"
                )
            except Exception as meter_error:
                print(f"[Cryonix Mic] No se pudo medir la muestra: {meter_error}")

            transcript = recognizer.recognize_google(audio, language=self.language)
        except Exception as exc:
            try:
                import speech_recognition as sr
                if isinstance(exc, sr.UnknownValueError):
                    print(
                        "[Cryonix Mic] No se entendió la frase. "
                        "Prueba acercarte al micrófono y hablar con una pausa al final."
                    )
                elif isinstance(exc, sr.RequestError):
                    print(f"[Cryonix Mic] Error del servicio de reconocimiento: {exc}")
                else:
                    print(f"[Cryonix Mic] Error inesperado al reconocer audio: {type(exc).__name__}: {exc}")
            except Exception as diagnostic_error:
                print(
                    f"[Cryonix Mic] Error de reconocimiento: {type(exc).__name__}: {exc}; "
                    f"diagnóstico: {diagnostic_error}"
                )
            return
        transcript = " ".join(str(transcript).split()).strip()
        if not transcript:
            return
        print(f"[Cryonix Mic] Texto reconocido: {transcript!r}")

        # Con palabra de activación o PTT se permiten consultas abiertas.
        # Sin ellas, solo pasan órdenes locales reconocidas.
        wake = _WAKE.search(transcript)
        if wake:
            command = (transcript[:wake.start()] + " " + transcript[wake.end():]).strip(" ,.!? ")
            if not command:
                with self._lock:
                    self._awaiting_until = time.monotonic() + 8.0
                return
            authorized = True
        else:
            with self._lock:
                forced = time.monotonic() <= self._push_until
                if forced:
                    self._push_until = 0.0
                    self._awaiting_until = 0.0
                elif time.monotonic() <= self._awaiting_until:
                    self._awaiting_until = 0.0
                    forced = True
            command = transcript
            authorized = forced or _looks_like_command(command)

        if not authorized or not command:
            print("[Cryonix Mic] Frase ignorada: no parece un comando dirigido a Cryonix.")
            return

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
