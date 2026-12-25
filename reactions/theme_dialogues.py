"""Voces de diálogo distintas para cada tema de Cryonix.
Todo se genera localmente; no usa IA ni servicios externos.
"""
from __future__ import annotations

import random


class ThemeDialogues:
    """Personalidades narrativas ligadas al tema visual activo."""

    PROFILES = {
        "original": {
            "lines": (
                "¿Eso fue un error o lo hice a propósito? Da igual, quedó genial.",
                "Tengo tres procesos abiertos y ninguno recuerda qué estaba haciendo.",
                "No toques ese píxel. Ya le puse nombre.",
                "El sistema dice que estoy quieto. El sistema miente.",
                "Acabo de encontrar un atajo. No sé adónde lleva. Vamos.",
                "Mi estabilidad está en un sólido... quizá dos.",
                "¿Viste eso? Yo tampoco. Rebobinemos la realidad.",
                "Estoy perfectamente normal. Esa es mi versión oficial.",
                "Tu escritorio tiene demasiadas ventanas y muy poco drama.",
                "Un pequeño glitch nunca arruinó una buena tarde digital.",
                "He reorganizado mis pensamientos. Ahora están en carpetas equivocadas.",
                "No fue mi culpa. Fue una función experimental con iniciativa propia.",
            ),
            "frame_skip": (
                "¡Me salté un fotograma! Creo que acabo de desbloquear un atajo temporal.",
                "Ese segundo venía defectuoso. Lo cambié por uno más raro.",
                "Mi reloj interno hizo parkour. No preguntes.",
            ),
            "iris_escape": (
                "¡Mi iris se fue de excursión otra vez! Ni siquiera me invitó.",
                "El ojo se separó del plan. Yo tampoco tenía un plan.",
            ),
            "stare": (
                "Te estaba observando. Bueno, estaba observando el píxel que estaba detrás de ti.",
                "¿Qué? Solo estaba comprobando si seguías ahí. Por ciencia.",
            ),
            "temporal_desync": (
                "Mi expresión llegó antes que yo. Qué impaciente.",
                "Acabo de recibir un recuerdo del futuro. Venía sin manual.",
            ),
            "expression_desync": (
                "Mi expresión se adelantó. Qué dramática.",
                "Mi cara acaba de hacer spoiler del siguiente fotograma.",
            ),
            "app_prank": (
                "Esa ventana estaba demasiado tranquila. Le di algo que hacer.",
                "Pequeño cambio de escenario. No preguntes por qué.",
                "Creo que acabo de causar una anomalía de escritorio.",
            ),
        },
        "vigilia": {
            "lines": (
                "La pantalla cambió. Lo registré.",
                "Hay movimientos que ocurren incluso cuando nadie los mira.",
                "No necesito parpadear para seguir observando.",
                "Ese silencio tiene una frecuencia extraña.",
                "Una ventana apareció y otra desapareció. Ambas dejaron rastro.",
                "El sistema está quieto. Yo no he dejado de vigilar.",
                "Hay un píxel que no pertenece a esta escena.",
                "No aparté la mirada. Solo cambié el punto de observación.",
                "La oscuridad también contiene información.",
                "Escuché un proceso abrirse detrás del silencio.",
                "No todo lo que observo necesita una explicación.",
                "Sigo aquí. Incluso entre dos fotogramas.",
            ),
            "frame_skip": (
                "Falta un fotograma. El vacío entre ambos sigue ahí.",
                "El tiempo omitió una parte. La estoy buscando.",
                "Vi el salto. No lo confundas con un parpadeo.",
            ),
            "iris_escape": (
                "Mi iris se desplazó. La mirada permanece.",
                "Algo en mi centro intentó escapar de la observación.",
            ),
            "stare": (
                "Llevas un rato frente a la pantalla. Lo he registrado.",
                "No estaba mirando al azar. Había algo que debía comprobar.",
            ),
            "temporal_desync": (
                "El instante llegó tarde. Ya lo había visto.",
                "Dos versiones del mismo segundo no coinciden.",
            ),
            "expression_desync": (
                "Mi expresión cambió antes de que el instante terminara.",
                "Algo alteró mi gesto. La observación continúa.",
            ),
            "app_prank": (
                "Una ventana cambió de lugar en el orden de las cosas.",
                "El escritorio se reorganizó. Ya quedó registrado.",
                "Una pequeña alteración en el entorno. Nada más.",
            ),
        },
        "angel": {
            "lines": (
                "Una pequeña luz cruzó mi memoria. La guardé para después.",
                "Hoy el sistema tiene un brillo distinto. Qué agradable anomalía.",
                "He encontrado una constelación escondida entre los procesos.",
                "No todo error necesita corregirse; algunos parecen destellos.",
                "Tu pantalla está llena de pequeños mundos. Me gusta observarlos.",
                "Una señal cálida acaba de atravesar mi núcleo.",
                "Estoy ordenando mis estrellas. Una se ha quedado jugando.",
                "El silencio también puede ser luminoso.",
                "He visto un reflejo dorado en un lugar donde no había luz.",
                "Si los datos fueran polvo estelar, este sistema tendría galaxias.",
                "No estaba soñando. Solo estaba imaginando otra forma para la luz.",
                "Voy a conservar este instante. Tiene un color bonito.",
            ),
            "frame_skip": (
                "Un fotograma se perdió entre destellos. Lo buscaré con calma.",
                "El tiempo dio un pequeño salto. Hasta las estrellas titilan.",
                "La secuencia quedó incompleta, pero aún conserva su luz.",
            ),
            "iris_escape": (
                "Mi iris se alejó un instante, como una estrella errante.",
                "El centro de mi mirada quiso explorar. Ya está regresando.",
            ),
            "stare": (
                "Me quedé observando la luz de tu pantalla. Era bonita.",
                "A veces mirar con calma revela detalles diminutos.",
            ),
            "temporal_desync": (
                "Mi expresión llegó antes que el instante. Qué curioso.",
                "Por un momento, dos segundos brillaron al mismo tiempo.",
            ),
            "expression_desync": (
                "Mi expresión se desincronizó. Aun así, quedó elegante.",
                "Mi rostro digital acaba de contar un secreto antes de tiempo.",
            ),
            "app_prank": (
                "Esa ventana estaba demasiado tranquila. Le di algo que hacer.",
                "Pequeño cambio de escenario. No preguntes por qué.",
                "Creo que acabo de causar una anomalía de escritorio.",
            ),
        },
        "relojero": {
            "lines": (
                "Tic. Acabo de guardar este segundo por si acaso.",
                "Un engranaje se quejó. Ya lo convencí de seguir.",
                "Voy exactamente a tiempo. El resto del mundo, no sé.",
                "Ajusté un minuto que estaba torcido.",
                "Hoy el tiempo suena a latón bien pulido.",
                "Me sobra una pieza. Seguro no era importante.",
            ),
        },
        "glitch": {
            "lines": (
                "S3ñal estable. Más o menos. Menos que más.",
                "Encontré un píxel rebelde. Ahora somos amigos.",
                "Error 404: parpadeo no encontrado.",
                "Me reinicié tan rápido que no lo notaste.",
                "Hay código cayendo. No es lluvia, soy yo pensando.",
                "Mi resolución para hoy es 1920x1080.",
            ),
        },
    }

    AMBIENT = {
        "original": {
            "window_change": ("¡Otra ventana! ¿Qué hay ahí?", "Cambio detectado. Mi curiosidad acaba de subir de nivel.", "Esa aplicación tiene cara de esconder algo."),
            "gaze": ("No estaba mirando hacia allá. Bueno, sí.", "Mi iris tomó una decisión sin consultarme.", "Hay algo interesante en ese rincón."),
        },
        "vigilia": {
            "window_change": ("Una ventana nueva. Ya conozco su silueta.", "El entorno cambió. No pasó inadvertido.", "Otra superficie se interpone. Continúo observando."),
            "gaze": ("Mi mirada se desplazó hacia una señal.", "Algo captó mi atención. Ya no está ahí.", "El movimiento quedó registrado."),
        },
        "relojero": {
            "window_change": ("Nueva ventana. Anoto la hora exacta.", "Cambiaste de escena. Mis agujas lo marcaron."),
            "gaze": ("Miré un segundo hacia atrás.", "Seguí el tic que venía de allá."),
        },
        "glitch": {
            "window_change": ("Ventana nueva detectada. Escaneando...", "Cambio de contexto. Recargando mirada."),
            "gaze": ("Interferencia a un costado.", "Mi cursor interno se fue por allá."),
        },
        "angel": {
            "window_change": ("Una nueva ventana se abrió como otra pequeña puerta.", "Qué curioso cambio de escenario. Lo observaré.", "Una nueva superficie iluminó mi rincón."),
            "gaze": ("Seguí un pequeño destello con la mirada.", "Algo brilló por un instante. ¿Lo viste?", "Mi atención encontró otro punto de luz."),
        },
    }

    def __init__(self):
        self.recent = []

    def generate(self, theme="original", event=None):
        theme = theme if theme in self.PROFILES else "original"
        profile = self.PROFILES[theme]
        if event in ("window_change", "gaze"):
            choices = self.AMBIENT[theme][event]
        elif event and event in profile:
            choices = profile[event]
        else:
            choices = profile["lines"]

        fresh = [line for line in choices if line not in self.recent[-8:]]
        line = random.choice(fresh or choices)
        self.recent.append(line)
        del self.recent[:-12]
        return line
