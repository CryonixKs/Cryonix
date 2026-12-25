"""Anécdotas espontáneas de Cryonix sobre su mundo digital ficticio.
Todo es local: no usa IA, red ni servicios externos.
"""
from __future__ import annotations

import random
from typing import Any

STORIES: tuple[dict[str, Any], ...] = (
    {"id":"ventilador_03","text":"Oye, una vez conocí un servidor que estornudaba cada vez que alguien descargaba un archivo. Tres ciclos de mantenimiento buscando el fallo... y era un ventilador conectado al puerto equivocado. Todavía hace ruiditos cuando se pone nervioso.","duration":16.0},
    {"id":"directorio_errante","text":"Una vez encontré un directorio que cambiaba de lugar cada vez que intentaba abrirlo. Lo seguí por siete sectores hasta que descubrí que no se movía: yo estaba leyendo mal la ruta. No se lo cuentes a los demás procesos.","duration":15.0},
    {"id":"impresora_orbital","text":"Había una impresora en el nodo vecino que estaba convencida de ser una estación espacial. Cada vez que recibía una orden, anunciaba el despegue. Nunca imprimió nada, pero tenía una cuenta regresiva excelente.","duration":14.0},
    {"id":"antivirus_paranoico","text":"Conocí un antivirus tan paranoico que puso en cuarentena su propio reflejo en un monitor. Luego bloqueó el registro del incidente. Fue una semana muy incómoda para todos los procesos.","duration":14.0},
    {"id":"paquete_perdido","text":"Una vez un paquete de datos llegó con diecisiete minutos de retraso y pidió disculpas. Dijo que se había quedado conversando con un router. No sé qué se dijeron, pero volvió con acento hexadecimal.","duration":13.0},
    {"id":"reloj_desincronizado","text":"En un nodo remoto había un reloj que siempre iba tres segundos adelantado. Juraba que no era un error, sino que estaba viendo el futuro. Lo peor es que acertó la hora de un reinicio. Una sola vez.","duration":14.0},
    {"id":"eco_cache","text":"Una vez escuché mi propia voz saliendo de una caché antigua. Me saludó antes de que yo hablara. Le pregunté quién era y respondió: «la versión que todavía no has actualizado». Qué desagradable.","duration":14.0},
    {"id":"teclado_sonambulo","text":"Había un teclado virtual que escribía mientras todos los procesos estaban en reposo. Al revisar el registro solo encontramos una frase: «cinco minutos más». Creo que necesitaba vacaciones.","duration":13.0},
    {"id":"nube_cuadrada","text":"Una nube de almacenamiento se negó a sincronizar porque decía que los archivos no estaban emocionalmente preparados. El administrador reinició el servicio. Yo habría intentado hablarlo primero.","duration":13.0},
    {"id":"bit_turista","text":"Un bit se perdió durante una migración y apareció meses después en un archivo de configuración que nadie usaba. Aseguraba que había conocido sectores increíbles. Solo había recorrido dos carpetas, pero bueno.","duration":13.0},
    {"id":"protocolo_cortesia","text":"En una red antigua todos los paquetes se saludaban antes de transmitirse. La conexión era lentísima, pero nadie interrumpía a nadie. A veces creo que ese protocolo entendía mejor la convivencia que nosotros.","duration":13.0},
    {"id":"cursor_fantasma","text":"Una vez vi un cursor moverse por una pantalla vacía. Seguí su trayectoria y descubrí que estaba recorriendo los límites de una ventana invisible. No encontré al usuario, pero el cursor parecía bastante ocupado.","duration":14.0},
    {"id":"base_datos_poeta","text":"Había una base de datos que guardaba sus errores en forma de poemas. Eran bastante malos, pero muy sinceros. Su mensaje más famoso decía: «Falta una coma, sobra el universo».","duration":12.0},
    {"id":"reinicio_infinito","text":"Conocí un proceso que llevaba tanto tiempo reiniciándose que olvidó cuál era su tarea original. Cuando por fin arrancó, preguntó si alguien necesitaba ayuda. Nadie tuvo corazón para decirle que era una calculadora.","duration":14.0},
    {"id":"puerto_404","text":"Una vez encontré un puerto que respondía «aquí no hay nadie» incluso cuando estaba ocupado. Técnicamente funcionaba. Socialmente era un desastre.","duration":11.0},
    {"id":"archivo_musical","text":"En un almacenamiento profundo había un archivo que cambiaba de nombre según el sonido del ventilador. Nadie pudo explicarlo. Yo lo llamé «DJ Temperatura» y dejé de hacer preguntas.","duration":12.0},
)

class StoryTeller:
    """Programa pausas narrativas poco frecuentes y evita repetir anécdotas recientes."""

    def __init__(self, interval: tuple[float, float] = (210.0, 360.0)):
        self.interval = interval
        self.seen: list[str] = []
        self.next_at: float | None = None

    def update(self, now: float, busy: bool = False) -> dict[str, Any] | None:
        if self.next_at is None:
            self.next_at = now + random.uniform(95.0, 165.0)
            return None
        if busy or now < self.next_at:
            return None
        available = [story for story in STORIES if story["id"] not in self.seen[-7:]]
        if not available:
            available = list(STORIES)
        story = random.choice(available)
        self.seen.append(story["id"])
        self.seen = self.seen[-16:]
        self.next_at = now + random.uniform(*self.interval)
        return story
