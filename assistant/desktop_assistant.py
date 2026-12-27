"""Núcleo inicial del asistente de escritorio de Cryonix.

No depende de IA generativa: clasifica comandos conocidos, consulta la hora,
abre aplicaciones permitidas y consulta Wikipedia sin abrir el navegador.
Las preguntas desconocidas se identifican como tales; no inventa respuestas.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import urllib.parse
import urllib.request
import webbrowser
from dataclasses import dataclass
from datetime import datetime


APP_ALIASES = {
    "spotify": ("Spotify", "Spotify.exe"),
    "bloc de notas": ("Notepad", "notepad.exe"),
    "notepad": ("Notepad", "notepad.exe"),
    "calculadora": ("Calculator", "calc.exe"),
    "calc": ("Calculator", "calc.exe"),
    "paint": ("Paint", "mspaint.exe"),
    "explorador": ("Explorador de archivos", "explorer.exe"),
    "explorador de archivos": ("Explorador de archivos", "explorer.exe"),
}

APP_OPEN_TARGETS = {
    "spotify": "spotify:",
}

THEME_LINES = {
    "original": {
        "prefix": ("Claro, mira.", "A ver, encontré esto.", "¡Buena pregunta!"),
        "suffix": ("¿Quieres que busque algo más?", "Listo. Sin abrir ventanas innecesarias."),
    },
    "vigilia": {
        "prefix": ("He localizado la información.", "La señal es clara.", "Observa este dato."),
        "suffix": ("La información queda registrada.", "Seguiré atento."),
    },
    "angel": {
        "prefix": ("Por supuesto.", "Con gusto. Encontré esto.", "Claro, te explico."),
        "suffix": ("Espero que te sea útil.", "Aquí tienes la respuesta."),
    },
    "relojero": {
        "prefix": ("Consulta completada.", "He ordenado los datos.", "Un instante: resultado calculado."),
        "suffix": ("Registro actualizado.", "Todo está en orden."),
    },
    "glitch": {
        "prefix": ("RESULTADO ENCONTRADO //", "Búsqueda completada. 0 errores... creo.", "Paquete de información recibido."),
        "suffix": ("FIN DEL REPORTE //", "No era un bug. Era curiosidad."),
    },
}


@dataclass
class AssistantResult:
    text: str
    action: str = "answer"
    data: dict | None = None


class DesktopAssistant:
    """Enrutador local y deliberadamente limitado de intenciones."""

    def __init__(self, timeout: float = 7.0, pc_provider=None, spotify_provider=None):
        self.timeout = timeout
        self.pending_close: tuple[str, str] | None = None
        self.last_source: str | None = None
        self.pc_provider = pc_provider
        self.spotify_provider = spotify_provider

    def _pc_snapshot(self) -> dict:
        if self.pc_provider:
            try:
                return self.pc_provider() or {}
            except Exception:
                return {}
        try:
            import psutil
            battery = psutil.sensors_battery()
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage(os.path.join(os.environ.get("SystemDrive", "C:"), os.sep))
            return {
                "battery": battery.percent if battery else None,
                "battery_secsleft": battery.secsleft if battery else None,
                "charging": battery.power_plugged if battery else None,
                "processes": len(psutil.pids()),
                "cpu": psutil.cpu_percent(interval=0.15),
                "ram_used": memory.used, "ram_total": memory.total,
                "ram_percent": memory.percent,
                "disk_free": disk.free, "disk_total": disk.total,
                "uptime": max(0, int(datetime.now().timestamp() - psutil.boot_time())),
                "os": __import__("platform").platform(),
                "cores": psutil.cpu_count(logical=True),
                "top_ram": self._top_processes(psutil),
            }
        except Exception:
            return {}

    @staticmethod
    def _top_processes(psutil_module) -> list:
        rows = []
        try:
            for process in psutil_module.process_iter(["name"]):
                try:
                    name = process.info.get("name") or "Proceso desconocido"
                    rows.append((name, process.memory_info().rss))
                except (psutil_module.Error, OSError):
                    continue
        except Exception:
            return []
        return sorted(rows, key=lambda item: item[1], reverse=True)[:3]

    @staticmethod
    def _bytes(value: int) -> str:
        amount = float(value)
        for unit in ("B", "KB", "MB", "GB", "TB"):
            if amount < 1024 or unit == "TB":
                return f"{amount:.1f} {unit}"
            amount /= 1024

    @staticmethod
    def _clean(text: str) -> str:
        text = re.sub(r"\s+", " ", str(text)).strip()
        return re.sub(r"^(oye\s+)?cryonix[, ]*", "", text, flags=re.I).strip(" .!?")

    @staticmethod
    def _style(text: str, theme: str) -> str:
        profile = THEME_LINES.get(theme, THEME_LINES["original"])
        # La respuesta factual permanece intacta; el tema solo aporta voz narrativa.
        import random
        return f"{random.choice(profile['prefix'])} {text} {random.choice(profile['suffix'])}"

    def handle(self, raw_text: str, theme: str = "original") -> AssistantResult:
        query = self._clean(raw_text)
        low = query.casefold()
        if not query:
            return AssistantResult("No he recibido ningún comando.")

        if low in ("abre la fuente", "abre la página", "abre la pagina", "muestra la fuente", "ver fuente"):
            if self.last_source:
                webbrowser.open(self.last_source)
                return AssistantResult(self._style("He abierto la fuente de mi respuesta.", theme),
                                       action="open_source")
            return AssistantResult("Todavía no tengo una fuente reciente para abrir.")

        # Hora local del equipo: funciona sin Internet.
        if re.search(r"\b(qué hora|que hora|hora es|dime la hora)\b", low):
            now = datetime.now().astimezone()
            answer = f"Son las {now:%H:%M}."
            return AssistantResult(self._style(answer, theme), data={"intent": "time"})


        # Consultas locales del PC.
        pc = self._pc_snapshot()
        if re.search(r"\b(bater[ií]a|bater[ií]as|carga|porcentaje de carga)\b", low):
            if pc.get("battery") is None:
                answer = "Este equipo no informa una batería. Si es una PC de escritorio, es normal."
            else:
                state = "y está conectada a la corriente" if pc.get("charging") else "y funciona con batería"
                answer = f"Te queda {pc['battery']:.0f}% de batería {state}."
            return AssistantResult(self._style(answer, theme), data={"intent": "pc_battery"})
        if re.search(r"\b(procesos|procesos abiertos|procesos activos)\b", low):
            answer = f"Ahora mismo hay {pc['processes']} procesos en ejecución." if pc.get("processes") is not None else "No pude consultar los procesos."
            return AssistantResult(self._style(answer, theme), data={"intent": "pc_processes"})
        if re.search(r"\\b(qu[eé] proceso|que proceso|qu[eé] programa|que programa|m[aá]s ram|mas ram|consume m[aá]s memoria|consume mas memoria)\\b", low):
            items = pc.get("top_ram") or []
            answer = "Los procesos que más RAM usan son: " + "; ".join(
                f"{name} ({self._bytes(size)})" for name, size in items
            ) + "." if items else "No pude obtener el consumo por proceso."
            return AssistantResult(self._style(answer, theme), data={"intent": "pc_top_ram"})
        if re.search(r"\b(ram|memoria)\b", low):
            answer = f"Usas {pc['ram_percent']:.0f}% de RAM: {self._bytes(pc['ram_used'])} de {self._bytes(pc['ram_total'])}." if pc.get("ram_total") else "No pude consultar la RAM."
            return AssistantResult(self._style(answer, theme), data={"intent": "pc_ram"})
        if re.search(r"\b(cpu|procesador)\b", low):
            answer = f"El procesador está usando aproximadamente {pc['cpu']:.0f}%." if pc.get("cpu") is not None else "No pude consultar el procesador."
            return AssistantResult(self._style(answer, theme), data={"intent": "pc_cpu"})
        if re.search(r"\b(espacio|disco|almacenamiento)\b", low):
            answer = f"Tienes {self._bytes(pc['disk_free'])} libres de {self._bytes(pc['disk_total'])} en el disco del sistema." if pc.get("disk_free") is not None else "No pude consultar el disco."
            return AssistantResult(self._style(answer, theme), data={"intent": "pc_disk"})
        if re.search(r"\b(tiempo encendida|cu[aá]nto lleva encendida|uptime)\b", low):
            seconds = pc.get("uptime")
            answer = f"Tu PC lleva encendida {seconds // 3600} horas y {(seconds % 3600) // 60} minutos." if seconds is not None else "No pude calcular el tiempo encendida."
            return AssistantResult(self._style(answer, theme), data={"intent": "pc_uptime"})
        if re.search(r"\b(sistema operativo|versi[oó]n de windows|qu[eé] windows|n[uú]cleos)\b", low):
            answer = f"Tu sistema es {pc.get('os', 'Windows')} y tiene {pc.get('cores', 'un número desconocido de')} procesadores lógicos."
            return AssistantResult(self._style(answer, theme), data={"intent": "pc_system"})

        # Las órdenes de abrir aplicaciones tienen prioridad sobre las consultas de Spotify.
        # Así, "abre Spotify" nunca se interpreta como "¿qué estoy escuchando?".
        open_match = re.fullmatch(r"(?:abre|abrir|inicia|iniciar|ejecuta)\\s+(?:la\\s+)?(.+)", low)
        if open_match:
            open_target = open_match.group(1).strip(" .!?")
            open_app = APP_ALIASES.get(open_target)
            if open_app:
                try:
                    if os.name == "nt":
                        os.startfile(APP_OPEN_TARGETS.get(open_target, open_app[1]))
                    else:
                        subprocess.Popen([open_app[1]])
                    return AssistantResult(
                        self._style(f"He abierto {open_app[0]}.", theme),
                        action="open_app", data={"app": open_target},
                    )
                except OSError:
                    return AssistantResult(f"No pude abrir {open_app[0]}. Comprueba que esté instalado.")

        # Datos de la sesión multimedia actual de Spotify.
        spotify = self.spotify_provider() if self.spotify_provider else {}
        track_question = re.search(r"\b(escuchando|reproduciendo|sonando|canci[oó]n|tema|pista|spotify)\b", low)
        fact_question = re.search(r"\b(curioso|curiosidad|dato|datos|historia|significado|de qu[eé] trata)\b", low)
        if track_question or fact_question:
            if not spotify.get("playing") or not spotify.get("title"):
                return AssistantResult(self._style("No detecto una canción reproduciéndose en Spotify ahora mismo.", theme),
                                       data={"intent": "spotify_idle"})
            title = spotify.get("title", "Desconocida")
            artist = spotify.get("artist", "Artista desconocido")
            album = spotify.get("album", "")
            genre = ", ".join(spotify.get("genres", []) or [])
            track_number = spotify.get("track_number")
            if fact_question:
                related = self._wikipedia_answer(artist)
                if related:
                    answer = f"Un dato sobre {artist}: {related[0][:520]} Ahora mismo escuchas «{title}»."
                    self.last_source = related[1]
                else:
                    answer = f"No encontré información biográfica fiable sobre {artist}. La canción que suena es «{title}»."
            else:
                answer = f"Estás escuchando «{title}», de {artist}" + (f", del álbum «{album}»" if album else "") + "."
            return AssistantResult(self._style(answer, theme), data={
                "intent": "spotify_now_playing", "title": title, "artist": artist, "album": album, "genres": spotify.get("genres", []), "track_number": track_number,
            })

        # El navegador solo se abre si el usuario lo solicita explícitamente.
        browser_match = re.search(
            r"\b(?:abre|abrir)\s+(?:el\s+)?(?:navegador|chrome|google)\s+(?:y\s+)?(?:busca|investiga)\s+(.+)$",
            low,
        )
        if browser_match:
            term = query[query.casefold().find(browser_match.group(1)):].strip()
            url = "https://www.google.com/search?q=" + urllib.parse.quote_plus(term)
            webbrowser.open(url)
            return AssistantResult(self._style(f"He abierto una búsqueda sobre {term}.", theme),
                                    action="open_browser", data={"query": term})

        # Cerrar solo aplicaciones de la lista permitida; nunca acepta nombres arbitrarios.
        close_match = re.search(r"\b(?:cierra|cerrar|termina|terminar)\s+(?:la\s+)?(.+)$", low)
        if close_match:
            target = close_match.group(1).strip(" .!?")
            app = APP_ALIASES.get(target)
            if not app:
                return AssistantResult("Solo puedo cerrar aplicaciones de mi lista permitida por ahora.")
            if os.name != "nt":
                return AssistantResult("El cierre de aplicaciones está disponible en Windows.")
            try:
                closed = subprocess.run(
                    ["taskkill", "/IM", app[1]],
                    capture_output=True, text=True, timeout=5, check=False
                )
                if closed.returncode == 0:
                    return AssistantResult(self._style(f"He enviado la solicitud de cierre a {app[0]}.", theme),
                                           action="close_app", data={"app": target})
                return AssistantResult(f"No encontré una ventana activa de {app[0]} para cerrar.")
            except (OSError, subprocess.TimeoutExpired):
                return AssistantResult(f"No pude solicitar el cierre de {app[0]}.")

        # Abrir aplicaciones de una lista explícita; no ejecuta comandos arbitrarios.
        match = re.search(r"\b(?:abre|abrir|inicia|iniciar|ejecuta)\s+(?:la\s+)?(.+)$", low)
        if match:
            target = match.group(1).strip(" .!?")
            if target in ("navegador", "chrome", "google", "internet", "el navegador"):
                return AssistantResult(
                    "¿Qué quieres investigar? Puedo buscarlo sin abrir el navegador o abrir la búsqueda si me lo pides.",
                    data={"intent": "browser_choice"},
                )
            app = APP_ALIASES.get(target)
            if app:
                try:
                    if os.name == "nt":
                        os.startfile(APP_OPEN_TARGETS.get(target, app[1]))
                    else:
                        subprocess.Popen([app[1]])
                    return AssistantResult(self._style(f"He abierto {app[0]}.", theme),
                                            action="open_app", data={"app": target})
                except OSError:
                    return AssistantResult(f"No pude abrir {app[0]}. Comprueba que esté instalado.")



        # Consultas informativas: acepta preguntas naturales y búsquedas explícitas.
        search_match = re.match(
            r"^(?:busca(?:me)?|buscar|investiga|consulta|informaci[oó]n sobre|quiero informaci[oó]n sobre)\s+(.+)$",
            query, flags=re.I
        )
        polite_prefixes = (
            "me puedes decir ", "puedes decirme ", "me explicas ",
            "puedes explicarme ", "quiero saber ", "necesito saber ",
            "explícame ", "explicame ", "explícanos ", "explicanos ",
            "dime ", "háblame de ", "hablame de ", "cuéntame ",
            "cuentame ", "sabes algo de ",
        )
        cleaned_question = query
        for prefix in polite_prefixes:
            if low.startswith(prefix):
                cleaned_question = query[len(prefix):].strip()
                break

        question_prefixes = (
            "quién ", "quien ", "qué ", "que ", "cómo ", "como ",
            "cuándo ", "cuando ", "dónde ", "donde ", "cuál ", "cual ",
            "cuáles ", "cuales ", "cuánto ", "cuanto ", "cuánta ", "cuanta ",
            "por qué ", "porque ", "para qué ", "para que ",
            "qué significa ", "que significa ", "qué quiere decir ",
            "que quiere decir ", "para qué sirve ", "para que sirve ",
            "cómo se usa ", "como se usa ", "diferencia entre ",
            "cuál es la diferencia ", "cual es la diferencia ",
            "ventajas de ", "desventajas de ", "compara ",
        )
        question = search_match.group(1).strip() if search_match else cleaned_question
        cleaned_low = question.casefold()
        is_info_query = (
            bool(search_match)
            or cleaned_low.startswith(question_prefixes)
            or query.endswith("?")
            or low.startswith(polite_prefixes)
        )
        if question and is_info_query:
            # Retira el inicio interrogativo para mejorar el término de búsqueda.
            question = re.sub(
                r"^(?:quién es|quien es|qué es|que es|cómo funciona|como funciona|"
                r"cómo funcionan|como funcionan|qué significa|que significa|"
                r"qué quiere decir|que quiere decir|para qué sirve|para que sirve|"
                r"cuéntame sobre|cuentame sobre)\s+",
                "", question, flags=re.I
            ).strip()
            result = self._wikipedia_answer(question)
            if result:
                answer, source_url = result
                self.last_source = source_url
                return AssistantResult(self._style(answer, theme), data={
                    "intent": "knowledge", "source": source_url, "query": question,
                })
            return AssistantResult(
                self._style("No encontré una respuesta fiable ahora mismo. Puedes reformular la pregunta o pedirme que abra una búsqueda web.", theme),
                data={"intent": "knowledge_unavailable", "query": question},
            )

        return AssistantResult(
            "Todavía no tengo una acción para esa solicitud. Puedo consultar la hora, abrir algunas aplicaciones o responder preguntas informativas.",
            data={"intent": "unknown"},
        )

    def _wikipedia_answer(self, query: str) -> tuple[str, str] | None:
        endpoint = "https://es.wikipedia.org/w/api.php?" + urllib.parse.urlencode({
            "action": "query", "generator": "search", "gsrsearch": query,
            "gsrlimit": 1, "prop": "extracts", "exintro": 1,
            "explaintext": 1, "exchars": 900, "format": "json",
        })
        request = urllib.request.Request(endpoint, headers={"User-Agent": "CryonixDesktopAssistant/0.1"})
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                payload = json.loads(response.read().decode("utf-8"))
            pages = payload.get("query", {}).get("pages", {})
            if not pages:
                return None
            page = next(iter(pages.values()))
            extract = re.sub(r"\s+", " ", page.get("extract", "")).strip()
            if len(extract) < 40:
                return None
            url = "https://es.wikipedia.org/?curid=" + str(page["pageid"])
            return extract, url
        except (OSError, ValueError, KeyError, StopIteration):
            return None

    def open_source(self, result: AssistantResult) -> bool:
        """Abre la fuente solo tras una petición explícita del usuario."""
        source = (result.data or {}).get("source")
        if not source:
            return False
        return bool(webbrowser.open(source))
