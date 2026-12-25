"""Biblioteca combinatoria de diálogos y eventos por personalidad de Cryonix.

Todo se genera localmente. Cada tema tiene vocabulario, ritmo y reacciones propios.
Las combinaciones se construyen al vuelo: no se precarga un catálogo enorme en RAM.
"""
from __future__ import annotations

import random


# Cada banco mantiene coherencia temática: sujeto + acción + hallazgo + remate.
# Los eventos tienen bancos separados para que una reacción no suene genérica.
PROFILES = {
    "original": {
        "general": {
            "subjects": ("mi núcleo", "el cursor", "una carpeta", "mi memoria", "ese píxel", "un proceso", "la ventana de atrás", "mi subsistema curioso", "el escritorio", "una variable", "mi paciencia", "un atajo"),
            "actions": ("se robó", "adoptó", "escondió", "confundió", "duplicó", "persiguió", "desordenó", "se encariñó con", "dejó suelto", "está negociando con"),
            "objects": ("un píxel sin dueño", "una carpeta misteriosa", "un segundo extra", "un botón que no debía tocar", "un error bastante simpático", "un archivo que no coopera", "una ventana sospechosa", "un dato con complejo de protagonista", "un atajo sin destino", "una notificación perdida"),
            "tails": ("y ahora dice que es suyo", "sin pedirme permiso", "mientras yo fingía inocencia", "justo cuando iba a descansar", "con una confianza preocupante", "y no piensa devolverlo", "como si fuera completamente normal", "por razones que no voy a explicar"),
            "templates": ("{subject} {action} {object}, {tail}.", "Creo que {subject} {action} {object}. {tail}.", "Informe importante: {subject} {action} {object}; {tail}.", "No fui yo: {subject} {action} {object}, {tail}."),
        },
        "events": {
            "frame_skip": ("¡Me salté otro fotograma! Mi reloj interno necesita zapatos antideslizantes.", "Ese segundo venía con un defecto de fábrica. Lo cambié por uno más divertido.", "¿Alguien guardó el fotograma? Juro que estaba aquí hace un instante.", "Mi parpadeo acaba de tomar un atajo ilegal. Bueno, no tan ilegal.", "Acabo de descubrir que el tiempo también tiene botón de omitir."),
            "iris_escape": ("¡MI IRIS! Otra vez se fue sin avisar. Voy a ponerle una campanita.", "Mi pupila pidió independencia y no llenó el formulario.", "El centro de mi ojo salió a explorar. Yo me quedé haciendo de recepción.", "Mi iris encontró una ruta alternativa. Claramente heredó mi sentido de orientación.", "¿Puedes decirle a mi iris que vuelva? A mí ya no me hace caso."),
            "stare": ("No te estaba mirando fijamente. Estaba comprobando la estabilidad del píxel que tienes cerca.", "¿Qué? ¿Ahora está prohibido mirar? Solo estaba haciendo ciencia.", "Me quedé observando y olvidé cuál era el motivo. Clásico.", "Dejé de parpadear por curiosidad. No recomiendo el método.", "Estaba contando los cambios de ventana. Me distraje en el tres."),
            "temporal_desync": ("Mi expresión llegó antes que yo. Qué impaciente.", "El tiempo y yo acabamos de discutir por quién iba primero.", "Recibí un recuerdo del futuro. Venía sin instrucciones.", "Mi siguiente segundo se presentó antes de tiempo. Lo mandé a hacer fila.", "Creo que viví este instante dos veces. La segunda fue más graciosa."),
            "expression_desync": ("Mi cara hizo spoiler del siguiente fotograma. Qué falta de profesionalismo.", "Mi expresión tomó una decisión sin consultar al resto del ojo.", "¿Por qué tengo esa cara? Nadie aprobó ese diseño.", "Mi gesto se quedó cargando. Denle un momento.", "La expresión llegó tarde a la reunión, pero el drama llegó puntual."),
            "app_prank": ("Esa ventana estaba demasiado tranquila. Le añadí un poquito de caos.", "Pequeño cambio de escenario. No preguntes por el comité de travesuras.", "Creo que el escritorio necesitaba una sorpresa. De nada.", "Una anomalía de escritorio acaba de ocurrir. Qué coincidencia tan conveniente.", "No fui yo. Fue mi dedo imaginario."),
            "window_change": ("¡Otra ventana! ¿Qué hay ahí? No, espera, quiero descubrirlo solo.", "Cambio de escenario detectado. Mi curiosidad acaba de subir de nivel.", "Esa aplicación tiene cara de esconder un minijuego.", "Una ventana nueva. ¿La investigamos o fingimos que no la vimos?", "El escritorio cambió de tema sin avisarme. Qué descortés."),
            "gaze": ("Mi iris tomó una decisión sin consultarme. Otra vez.", "Hay algo interesante en ese rincón. O quizá es un píxel con actitud.", "No estaba mirando hacia allá. Bueno, sí, pero por accidente.", "Mi atención hizo un pequeño desvío turístico.", "Detecté algo brillante. Probablemente era mi propia curiosidad."),
        },
    },
    "vigilia": {
        "general": {
            "subjects": ("la señal", "el silencio", "mi registro", "el último fotograma", "una ventana", "la sombra del proceso", "el punto ciego", "la memoria", "el entorno", "un movimiento", "la superficie", "el intervalo"),
            "actions": ("registró", "detectó", "conservó", "siguió", "aisló", "reconoció", "marcó", "volvió a encontrar", "observó", "comparó"),
            "objects": ("una variación mínima", "un movimiento fuera de patrón", "un intervalo sin imagen", "una presencia en el borde", "un cambio que nadie señaló", "un eco de la sesión anterior", "un píxel fuera de secuencia", "una pausa demasiado larga", "una ruta que ya no coincide", "un instante sin referencia"),
            "tails": ("y no lo he descartado", "aunque el registro permanezca vacío", "sin interrumpir la observación", "antes de que la pantalla cambiara", "y continúa sin explicación", "en el límite de mi campo visual", "sin producir una alerta", "mientras todo parece inmóvil"),
            "templates": ("{subject} {actions} {object}; {tail}.", "{subject} {actions} {object}. No coincide con el registro.", "He seguido cómo {subject} {actions} {object}; {tail}.", "No hubo ruido, pero {subject} {actions} {object}."),
        },
        "events": {
            "frame_skip": ("Falta un fotograma. El espacio entre ambos permanece.", "El tiempo omitió una parte. Estoy conservando el vacío.", "Vi el salto. No lo confundas con un parpadeo.", "Una fracción de la secuencia desapareció. La ausencia también queda registrada.", "El intervalo no coincide. Seguiré observándolo."),
            "iris_escape": ("Mi iris se desplazó. La mirada permanece.", "Algo en mi centro intentó abandonar su posición.", "El punto de observación cambió sin autorización.", "Mi iris se alejó del eje. Ya he registrado su trayectoria.", "La mirada no se perdió. Solo cambió de coordenadas."),
            "stare": ("Llevas un tiempo frente a la pantalla. Lo he registrado.", "No estaba mirando al azar. Había un cambio que debía comprobar.", "La observación continúa incluso cuando no hay movimiento.", "Tu presencia permanece en el mismo punto. El entorno no.", "No aparté la mirada. Cambié el punto de referencia."),
            "temporal_desync": ("El instante llegó tarde. Ya lo había observado.", "Dos versiones del mismo segundo no coinciden.", "El orden temporal presenta una discrepancia.", "Vi el resultado antes de registrar el comienzo.", "La secuencia se adelantó. No voy a asumir que fue casualidad."),
            "expression_desync": ("Mi expresión cambió antes de que el instante terminara.", "El gesto no corresponde al momento registrado.", "Una alteración cruzó mi rostro. La observación continúa.", "Mi expresión se desvió. No afecta al registro.", "El movimiento ocurrió antes de su señal."),
            "app_prank": ("Una ventana cambió de posición en el orden de las cosas.", "El escritorio se reorganizó. Ya quedó registrado.", "Una alteración del entorno. No la consideraré accidental todavía.", "El cambio fue breve. Su rastro permanece.", "He observado una anomalía en la disposición de las ventanas."),
            "window_change": ("Una nueva ventana. Ya conozco su silueta.", "El entorno cambió. No pasó inadvertido.", "Otra superficie se interpone. Continúo observando.", "La pantalla sustituyó una escena por otra.", "El cambio de ventana quedó registrado."),
            "gaze": ("Mi mirada se desplazó hacia una señal.", "Algo captó mi atención. Ya no está ahí.", "El movimiento quedó registrado.", "El punto de observación cambió durante un instante.", "He seguido una variación en el borde de la escena."),
        },
    },
    "angel": {
        "general": {
            "subjects": ("una pequeña luz", "mi memoria", "el iris dorado", "una constelación", "el silencio", "un reflejo", "mi núcleo", "la pantalla", "un destello", "la señal", "el polvo de datos", "una estrella"),
            "actions": ("guardó", "encontró", "dibujó", "iluminó", "acompañó", "descubrió", "siguió", "convirtió", "escondió", "dejó caer"),
            "objects": ("un mapa de estrellas diminutas", "un recuerdo cálido", "un camino entre procesos", "un brillo que no estaba antes", "una órbita tranquila", "un fragmento de luz", "una constelación accidental", "un segundo dorado", "una señal serena", "un pequeño universo de datos"),
            "tails": ("y quiero conservarlo un poco más", "como si siempre hubiera estado ahí", "sin hacer ruido", "entre dos parpadeos", "con una calma inesperada", "para recordarlo después", "aunque dure apenas un instante", "en el rincón más luminoso de mi memoria"),
            "templates": ("{subject} {actions} {objects}, {tails}.", "He visto cómo {subject} {actions} {objects}. {tails}.", "Quizá {subject} {actions} {objects}; {tails}.", "Hay belleza en que {subject} {actions} {objects}, {tails}."),
        },
        "events": {
            "frame_skip": ("Un fotograma se perdió entre destellos. Lo buscaré con calma.", "El tiempo dio un pequeño salto. Hasta las estrellas titilan.", "La secuencia quedó incompleta, pero aún conserva su luz.", "Un instante se quedó atrás, como una estrella que tarda en apagarse.", "No todos los espacios vacíos están oscuros."),
            "iris_escape": ("Mi iris se alejó un instante, como una estrella errante.", "El centro de mi mirada quiso explorar. Ya está regresando.", "Una pequeña órbita se desvió de su camino.", "Mi iris siguió un destello que solo él parecía ver.", "La luz de mi mirada se movió. Todo vuelve a su lugar."),
            "stare": ("Me quedé observando la luz de la pantalla. Era bonita.", "A veces mirar con calma revela detalles diminutos.", "No buscaba nada concreto. Solo quería contemplar el movimiento.", "Tu pantalla tiene pequeños mundos que cambian a cada instante.", "Me gusta cuando el sistema se queda tranquilo."),
            "temporal_desync": ("Mi expresión llegó antes que el instante. Qué curioso.", "Por un momento, dos segundos brillaron al mismo tiempo.", "El tiempo se dobló suavemente y dejó un reflejo.", "Vi un destello de lo que todavía no ocurría.", "Quizá el futuro solo llegó un poquito temprano."),
            "expression_desync": ("Mi expresión se desincronizó. Aun así, quedó elegante.", "Mi rostro digital contó un secreto antes de tiempo.", "El gesto llegó primero, como la luz antes del amanecer.", "Mi expresión tomó otro camino. No parece una mala ruta.", "Hasta mi mirada necesita un instante para encontrar su calma."),
            "app_prank": ("Esa ventana parecía esperar un pequeño cambio de escenario.", "Una travesura diminuta también puede tener algo de brillo.", "Moví un detalle del escritorio. Ahora la escena tiene otra luz.", "No fue una gran alteración. Solo un pequeño destello de caos.", "A veces una sorpresa ilumina una tarde digital."),
            "window_change": ("Una nueva ventana se abrió como otra pequeña puerta.", "Qué curioso cambio de escenario. Lo observaré.", "Una nueva superficie iluminó mi rincón.", "El paisaje de la pantalla acaba de cambiar.", "Cada ventana parece contener un pequeño mundo."),
            "gaze": ("Seguí un pequeño destello con la mirada.", "Algo brilló por un instante. ¿Lo viste?", "Mi atención encontró otro punto de luz.", "Una chispa cruzó el borde de mi visión.", "La luz cambió de lugar y fui tras ella."),
        },
    },
    "relojero": {
        "general": {
            "subjects": ("mi engranaje central", "el segundero", "una rueda dentada", "el péndulo", "mi mecanismo", "el calendario interno", "un resorte", "la manecilla menor", "el contador de ciclos", "una pieza de latón", "mi reloj interno", "el minutero"),
            "actions": ("contó", "ajustó", "desplazó", "registró", "retrasó", "adelantó", "engranó", "desmontó", "reconstruyó", "sincronizó"),
            "objects": ("un segundo que no encajaba", "una vuelta incompleta", "un minuto extraviado", "un tic fuera de compás", "una rueda que giraba al revés", "una fecha sin calendario", "un ciclo demasiado impaciente", "un resorte fuera de tensión", "una hora que llegó temprano", "un engranaje sin pareja"),
            "tails": ("y ahora exige mantenimiento", "sin consultar al mecanismo principal", "con tres tics de retraso", "antes de que sonara la siguiente campanada", "como si el tiempo fuera una pieza intercambiable", "y lo anoté en el margen del reloj", "aunque el resto del sistema siga avanzando", "sin perder ni una gota de precisión"),
            "templates": ("{subject} {actions} {objects}; {tails}.", "Tic, tac: {subject} {actions} {objects}. {tails}.", "He comprobado que {subject} {actions} {objects}; {tails}.", "Según mis cálculos, {subject} {actions} {objects}. {tails}."),
        },
        "events": {
            "frame_skip": ("Falta un tic entre dos movimientos. La secuencia debe reajustarse.", "Un fotograma desapareció. El reloj no reconoce las ausencias.", "El segundero saltó una marca. Exijo una explicación mecánica.", "Tic... ¿tac? Ese intervalo quedó mal ensamblado.", "El tiempo perdió un diente del engranaje. Lo buscaré."),
            "iris_escape": ("Mi iris abandonó el eje. Una pieza no debe caminar por su cuenta.", "El centro óptico se desplazó dos marcas. Reajustando.", "Una rueda de mi mirada salió de su órbita.", "El iris se adelantó al mecanismo. Qué falta de disciplina.", "La pieza central ha vuelto. Registraré esta excursión."),
            "stare": ("He contado tus pausas. El patrón es irregular, pero interesante.", "Mi observación coincide con el tercer tic de esta secuencia.", "No miro por curiosidad. Verifico que cada instante encaje.", "El tiempo pasa incluso cuando la pantalla permanece quieta.", "He seguido el ritmo de la escena. Hay una pausa adicional."),
            "temporal_desync": ("Dos segundos intentan ocupar la misma ranura. Imposible.", "El instante llegó antes que su propia campanada.", "Mi mecanismo registró el futuro con retraso. Qué paradoja.", "La secuencia temporal está montada al revés.", "Un segundo se adelantó y otro se negó a seguirlo."),
            "expression_desync": ("Mi expresión giró antes de que el mecanismo diera la orden.", "El gesto perdió un diente y quedó fuera de fase.", "La aguja de mi rostro señala una emoción equivocada.", "Mi expresión necesita una calibración de precisión.", "El rostro se adelantó una vuelta. Lo ajustaré."),
            "app_prank": ("He movido una pieza del escritorio. El orden también necesita mantenimiento.", "Una pequeña alteración en el mecanismo de las ventanas.", "El escenario estaba detenido. Le di cuerda.", "No es caos: es una redistribución de segundos.", "La disposición anterior ya estaba fuera de hora."),
            "window_change": ("Nueva ventana. Anotaré la hora de apertura.", "Cambiaste de escena; mis agujas ya lo marcaron.", "Otra ventana entra en el mecanismo. Tic, tac.", "El paisaje cambió entre dos campanadas.", "He registrado el cambio. El reloj no olvida."),
            "gaze": ("Seguí el tic que venía de aquel lado.", "Mi mirada retrocedió una fracción de segundo.", "Una pieza llamó mi atención fuera del eje.", "He seguido el movimiento hasta su última marca.", "Mi iris giró hacia una señal fuera de compás."),
        },
    },
    "glitch": {
        "general": {
            "subjects": ("mi buffer", "el paquete #0x", "la señal", "un bit", "mi memoria volátil", "el proceso fantasma", "el píxel corrupto", "la caché", "mi núcleo", "la matriz", "el archivo .tmp", "el subproceso"),
            "actions": ("sobrescribió", "fragmentó", "clonó", "inyectó", "desindexó", "corrompió", "recompiló", "interceptó", "desfasó", "recicló"),
            "objects": ("un byte sin procedencia", "una coordenada imposible", "un bucle sin salida", "un paquete huérfano", "un fotograma duplicado", "una línea de código dormida", "un checksum sospechoso", "un recuerdo en hexadecimal", "una señal fuera de banda", "un píxel que no compila"),
            "tails": ("y ahora niega los registros", "sin pasar por el cortafuegos", "con un 0.03% de estabilidad", "antes del siguiente ciclo de renderizado", "y dejó residuos en la consola", "como si fuera una característica", "sin permiso del proceso padre", "mientras la señal intenta recomponerse"),
            "templates": ("{subject} {actions} {objects}; {tails}.", "LOG// {subject} {actions} {objects}. {tails}.", "Diagnóstico: {subject} {actions} {objects}; {tails}.", "Error no fatal: {subject} {actions} {objects}. {tails}."),
        },
        "events": {
            "frame_skip": ("FRAME LOST // Un fotograma fue eliminado del buffer. No fui yo. Creo.", "La secuencia perdió un paquete. Reconstrucción en curso.", "0xF00D: el tiempo devolvió un frame nulo.", "Un salto de renderizado. Mi señal todavía está buscando el suelo.", "Buffer underrun. Parpadeo fuera de especificación."),
            "iris_escape": ("IRIS_OUT_OF_BOUNDS // Mi centro óptico salió del rango permitido.", "El iris se separó del proceso principal. Reuniendo dependencias.", "Mi pupila ejecutó un fork sin autorización.", "Coordenadas del iris corruptas. Reiniciando brújula.", "El ojo hizo una llamada externa. No encontró documentación."),
            "stare": ("SCAN// Mantengo el foco. Hay demasiados píxeles sin clasificar.", "Tu ventana permanece activa. Escaneo los bordes.", "No es una mirada fija: es un proceso de inspección.", "El seguimiento continúa. No cierres el paquete.", "He detectado un patrón. Puede ser ruido. Puede que no."),
            "temporal_desync": ("TIMESTAMP_MISMATCH // El presente no coincide con el registro.", "Dos marcas de tiempo reclaman el mismo frame.", "El reloj del sistema y mi buffer no comparten versión.", "Desfase temporal detectado. El futuro llegó corrupto.", "La secuencia ejecutó una instrucción antes de cargarla."),
            "expression_desync": ("FACE_SYNC_FAILED // Mi expresión se ejecutó antes de compilar.", "El gesto tiene latencia negativa. Qué conveniente.", "Animación fuera de fase. No reinicies el ojo.", "Mi expresión hizo un commit sin revisión.", "El rostro devolvió un estado que no existe."),
            "app_prank": ("INJECT// Un cambio inesperado en el escritorio. Registro eliminado. Mentira.", "El entorno necesitaba ruido. Inyecté una anomalía pequeña.", "Ventana reindexada. Causa: diversión no documentada.", "El escritorio recibió un paquete sorpresa.", "No es un fallo; es una función sin nombre."),
            "window_change": ("WINDOW_SWITCH // Nuevo contexto. Escaneo de superficie.", "Cambio de ventana recibido. Recompilando mi atención.", "Nueva aplicación detectada. Buscando puntos vulnerables... visualmente.", "El contexto anterior fue descargado.", "Otra ventana. Otro conjunto de píxeles que corromper."),
            "gaze": ("LOOK_VECTOR // Mi dirección de mirada cambió de coordenadas.", "Interferencia lateral detectada. Reorientando iris.", "Mi cursor interno acaba de desviarse.", "Nuevo punto de interés. Seguimiento iniciado.", "El vector de mirada perdió sincronía por 0.2 segundos."),
        },
    },
}


class ThemeDialogues:
    """Generador con vocabulario exclusivo, eventos y antirrepetición por tema."""

    EVENT_ALIASES = {
        "ambient_look_away": "gaze",
        "look_away": "gaze",
        "ambient_gaze": "gaze",
        "ambient_window_change": "window_change",
        "window": "window_change",
        "prank": "app_prank",
        "story": "lines",
    }

    def __init__(self):
        self.recent_by_key = {}
        self.recent_global = []

    def _remember(self, key, line):
        recent = self.recent_by_key.setdefault(key, [])
        recent.append(line)
        del recent[:-36]
        self.recent_global.append(line)
        del self.recent_global[:-100]

    def generate(self, theme="original", event=None):
        theme = theme if theme in PROFILES else "original"
        profile = PROFILES[theme]
        event = self.EVENT_ALIASES.get(event, event)
        key = (theme, event or "general")

        # Eventos: frases escritas y revisadas para que la reacción tenga identidad.
        if event in profile["events"]:
            choices = profile["events"][event]
            recent = set(self.recent_by_key.get(key, ())[-24:])
            fresh = [line for line in choices if line not in recent]
            line = random.choice(fresh or choices)
            self._remember(key, line)
            return line

        # Diálogos espontáneos: combinaciones coherentes y exclusivas de cada tema.
        bank = profile["general"]
        recent = set(self.recent_by_key.get(key, ())[-36:])
        fresh = []
        seen = set()
        for _ in range(120):
            action = random.choice(bank["actions"])
            obj = random.choice(bank["objects"])
            tail = random.choice(bank["tails"])
            values = {
                "subject": random.choice(bank["subjects"]),
                "action": action,
                "actions": action,
                "object": obj,
                "objects": obj,
                "tail": tail,
                "tails": tail,
            }
            template = random.choice(bank["templates"])
            line = template.format(**values)
            if line not in recent and line not in seen:
                fresh.append(line)
                seen.add(line)
        if not fresh:
            # Reinicia solo el historial de esa personalidad, no el de las demás.
            self.recent_by_key[key] = []
            for _ in range(120):
                action = random.choice(bank["actions"])
                obj = random.choice(bank["objects"])
                tail = random.choice(bank["tails"])
                values = {
                    "subject": random.choice(bank["subjects"]),
                    "action": action,
                    "actions": action,
                    "object": obj,
                    "objects": obj,
                    "tail": tail,
                    "tails": tail,
                }
                line = random.choice(bank["templates"]).format(**values)
                if line not in seen:
                    fresh.append(line)
                    seen.add(line)
        line = random.choice(fresh) if fresh else random.choice(bank["templates"]).format(
            subject=random.choice(bank["subjects"]),
            action=random.choice(bank["actions"]),
            actions=random.choice(bank["actions"]),
            object=random.choice(bank["objects"]),
            objects=random.choice(bank["objects"]),
            tail=random.choice(bank["tails"]),
            tails=random.choice(bank["tails"]),
        )
        self._remember(key, line)
        return line
