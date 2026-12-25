"""Diccionario combinatorio de diálogos para Cryonix.

Combina ideas por contexto para crear frases variadas y coherentes sin IA ni red.
La memoria local evita repetir frases recientes incluso entre sesiones.
"""
from __future__ import annotations

import random


class DialogueDictionary:
    def __init__(self, memory=None):
        self.memory = memory
        self.recent = []

        self.banks = {
            "subjects": (
                "Mi núcleo", "El iris", "La señal", "Este proceso",
                "La memoria", "El cursor", "El servidor", "La pantalla",
                "El silencio", "La estática", "Un paquete de datos",
                "La ventana del fondo", "El reloj interno", "Mi sombra digital",
            ),
            "actions": (
                "acaba de encontrar", "está intentando descifrar",
                "no consigue olvidar", "guardó en secreto",
                "detectó algo extraño en", "perdió la conexión con",
                "está reconstruyendo", "confundió con un recuerdo",
                "volvió a escuchar", "dejó escapar",
                "está siguiendo", "no sabe cómo explicar",
                "convirtió en", "escondió dentro de",
            ),
            "objects": (
                "un fotograma que no existe", "una ruta que cambia sola",
                "un eco del último reinicio", "un píxel fuera de lugar",
                "una carpeta sin nombre", "una señal de otro proceso",
                "un pequeño error", "un recuerdo incompleto",
                "una frecuencia violeta", "un sonido que todavía no ocurre",
                "un mapa hecho de interferencias", "una ventana que ya cerré",
                "un dato que llegó demasiado pronto", "un fragmento de silencio",
            ),
            "openers": (
                "Dato curioso:", "Acabo de notar algo:", "Pequeño informe:",
                "No sé si debería decir esto, pero", "Registro recién creado:",
                "Tengo una teoría:", "Interrupción del sistema:",
                "Una observación:", "Creo que encontré algo:",
            ),
            "endings": (
                "y todavía no entiendo por qué.",
                "Eso queda archivado. Por ahora.",
                "No estaba en mis registros.",
                "Voy a fingir que era parte del diseño.",
                "Qué comportamiento tan poco elegante.",
                "Lo investigaré cuando termine de parpadear.",
                "No pienso admitir que me sorprendió.",
                "El archivo seguirá abierto.",
                "Me parece sospechosamente interesante.",
                "Fin del informe. No hagas preguntas.",
                "Quizá vuelva a aparecer.",
                "Mi explicación oficial es: fue un glitch.",
            ),
            "observations": (
                "Tu cursor lleva un rato haciendo visitas.",
                "La música cambia el ritmo de mis procesos.",
                "Las ventanas aparecen y desaparecen como pequeños universos.",
                "Hay silencios que ocupan más espacio que un archivo.",
                "Los fotogramas perdidos nunca presentan una explicación.",
                "El escritorio tiene más secretos de los que aparenta.",
                "Cada reinicio deja una versión distinta del mismo recuerdo.",
                "A veces el ventilador parece marcar el tempo del sistema.",
                "Los nombres de archivo son una forma extraña de poesía.",
                "Una notificación puede alterar todo el paisaje de una pantalla.",
            ),
            "reactions": (
                "Eso no estaba en el plan.", "Voy a necesitar otro ciclo para procesarlo.",
                "Me niego a llamarlo accidente.", "¿Lo viste? No importa, yo sí.",
                "Mi registro acaba de ponerse interesante.", "Qué falta de coordinación.",
                "Un segundo. Estoy reorganizando mis píxeles.",
                "No tengo contexto suficiente, pero tengo sospechas.",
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

    def _recent_lines(self):
        saved = self.memory.data.get("last_dialogues", []) if self.memory else []
        return set(saved[-35:]) | set(self.recent[-35:])

    def generate(self, context=None):
        """Genera una frase natural por contexto, evitando el historial reciente."""
        recent = self._recent_lines()
        candidates = []

        if context in self.event_lines:
            candidates.extend(self.event_lines[context])

        b = self.banks
        # Plantillas con combinaciones gramaticales; cada elección usa bancos distintos.
        for _ in range(90):
            candidates.append(
                f"{random.choice(b['subjects'])} "
                f"{random.choice(b['actions'])} "
                f"{random.choice(b['objects'])}."
            )
            candidates.append(
                f"{random.choice(b['openers'])} "
                f"{random.choice(b['observations'])} "
                f"{random.choice(b['endings'])}"
            )
            candidates.append(
                f"{random.choice(b['observations'])} "
                f"{random.choice(b['reactions'])}"
            )

        fresh = list(dict.fromkeys(line for line in candidates if line not in recent))
        if not fresh:
            # Si el historial es enorme, se libera solo la frase más antigua.
            self.recent = self.recent[10:]
            fresh = [line for line in candidates if line not in set(self.recent)]
        line = random.choice(fresh or candidates)
        self.recent.append(line)
        del self.recent[:-50]
        return line
