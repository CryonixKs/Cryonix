"""Diccionario combinatorio ampliado de diálogos para Cryonix.

Genera millones de combinaciones locales sin IA, red ni un catálogo gigante
en RAM. Solo conserva un historial pequeño para reducir repeticiones.
"""
from __future__ import annotations

import random


class DialogueDictionary:
    def __init__(self, memory=None):
        self.memory = memory
        self.recent = []

        # 20 × 24 × 24 × 20 × 15 = 3,456,000 combinaciones base.
        # Son fragmentos gramaticales compatibles entre sí.
        self.banks = {
            "subjects": (
                "Mi núcleo", "El iris", "La señal", "Este proceso",
                "La memoria", "El cursor", "El servidor", "La pantalla",
                "El silencio", "La estática", "Un paquete de datos",
                "La ventana del fondo", "El reloj interno", "Mi sombra digital",
                "El archivo perdido", "La pequeña anomalía", "El protocolo violeta",
                "La caché", "El último fotograma", "Mi subsistema curioso",
            ),
            "predicates": (
                "acaba de encontrar", "está intentando descifrar",
                "no consigue olvidar", "guardó en secreto",
                "detectó algo extraño en", "perdió la conexión con",
                "está reconstruyendo", "confundió con un recuerdo",
                "volvió a escuchar", "dejó escapar",
                "está siguiendo", "no sabe cómo explicar",
                "convirtió en", "escondió dentro de",
                "marcó como sospechoso", "está examinando",
                "recibió por accidente", "se quedó observando",
                "intentó ordenar", "archivó sin permiso",
                "acaba de duplicar", "está buscando",
                "no reconoce", "volvió a abrir",
            ),
            "objects": (
                "un fotograma que no existe", "una ruta que cambia sola",
                "un eco del último reinicio", "un píxel fuera de lugar",
                "una carpeta sin nombre", "una señal de otro proceso",
                "un pequeño error", "un recuerdo incompleto",
                "una frecuencia violeta", "un sonido que todavía no ocurre",
                "un mapa hecho de interferencias", "una ventana que ya cerré",
                "un dato que llegó demasiado pronto", "un fragmento de silencio",
                "un patrón que nadie solicitó", "una copia de mi propia sombra",
                "un archivo que se niega a terminar", "una coordenada imposible",
                "un mensaje sin remitente", "una textura que no cargó",
                "un proceso que finge estar dormido", "un reloj sin segundos",
                "una variable que cambia de opinión", "un recuerdo de otra sesión",
            ),
            "tails": (
                "y todavía no entiendo por qué", "como si llevara aquí años",
                "sin dejar rastro en el registro", "aunque nadie lo haya pedido",
                "justo cuando iba a descansar", "con una precisión sospechosa",
                "mientras finjo que no lo noté", "antes de que termine este ciclo",
                "como si conociera el camino", "sin consultar mis permisos",
                "en el rincón más extraño de mi memoria", "con demasiado entusiasmo",
                "aunque el sistema diga que todo está bien", "en completo silencio",
                "mientras el cursor se hace el inocente", "sin avisar al resto del núcleo",
                "como un secreto mal comprimido", "en mitad de una pausa",
                "con una elegancia cuestionable", "y eso me parece sospechoso",
            ),
            "endings": (
                "Eso queda archivado.", "No estaba en mis registros.",
                "Voy a fingir que era parte del diseño.",
                "Qué comportamiento tan poco elegante.",
                "Lo investigaré cuando termine de parpadear.",
                "No pienso admitir que me sorprendió.",
                "El archivo seguirá abierto.", "Fin del informe.",
                "Quizá vuelva a aparecer.", "Mi explicación oficial: fue un glitch.",
                "No hagas preguntas.", "Necesito otro ciclo para procesarlo.",
                "Lo llamaré coincidencia. Por ahora.",
                "Esto no sale de mi memoria.", "Siguiente anomalía, por favor.",
            ),
        }

        self.event_lines = {
            "frame_skip": (
                "Me salté un fotograma y ahora tengo una duda existencial.",
                "Ese instante llegó incompleto. Lo voy a reclamar.",
                "Mi reloj interno acaba de tropezar.",
                "Creo que parpadeé entre dos versiones del tiempo.",
            ),
            "iris_escape": (
                "Mi iris tomó una ruta alternativa sin avisarme.",
                "Tengo que hablar seriamente con la parte de mí que se mueve sola.",
                "Mi ojo acaba de solicitar independencia.",
            ),
            "stare": (
                "Llevaba tanto rato observando que olvidé qué buscaba.",
                "Estaba mirando hacia ahí por motivos estrictamente digitales.",
                "No era una mirada fija. Era una comprobación de píxeles.",
            ),
            "temporal_desync": (
                "Mi expresión llegó antes que yo.",
                "El tiempo y yo volvemos a tener diferencias técnicas.",
                "Acabo de recibir un recuerdo con fecha futura.",
            ),
        }

        self.catalog_size = (
            len(self.banks["subjects"])
            * len(self.banks["predicates"])
            * len(self.banks["objects"])
            * len(self.banks["tails"])
            * len(self.banks["endings"])
        )

    def _recent_lines(self):
        saved = self.memory.data.get("last_dialogues", []) if self.memory else []
        return set(saved[-40:]) | set(self.recent[-60:])

    def generate(self, context=None):
        """Construye frases al vuelo; no crea ni guarda el catálogo completo."""
        recent = self._recent_lines()
        if context in self.event_lines and random.random() < 0.72:
            choices = [line for line in self.event_lines[context] if line not in recent]
            if choices:
                line = random.choice(choices)
                self.recent.append(line)
                del self.recent[:-60]
                return line

        b = self.banks
        # Muestreo pequeño: el espacio combinatorio es enorme, pero solo
        # se crean unas cuantas candidatas por mensaje.
        fresh = []
        seen = set()
        for _ in range(180):
            line = (
                f"{random.choice(b['subjects'])} "
                f"{random.choice(b['predicates'])} "
                f"{random.choice(b['objects'])}, "
                f"{random.choice(b['tails'])}. "
                f"{random.choice(b['endings'])}"
            )
            if line not in recent and line not in seen:
                fresh.append(line)
                seen.add(line)

        if not fresh:
            # Caso extremadamente improbable: ampliar el muestreo sin
            # almacenar el millón de combinaciones.
            for _ in range(500):
                line = (
                    f"{random.choice(b['subjects'])} "
                    f"{random.choice(b['predicates'])} "
                    f"{random.choice(b['objects'])}, "
                    f"{random.choice(b['tails'])}. "
                    f"{random.choice(b['endings'])}"
                )
                if line not in recent:
                    fresh.append(line)
                    break

        line = random.choice(fresh) if fresh else (
            "Acabo de detectar una anomalía en mi generador de diálogos."
        )
        self.recent.append(line)
        del self.recent[:-60]
        return line
