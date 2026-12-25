"""Reacciones cortas a los comportamientos imprevistos."""
from __future__ import annotations

import random

REACTIONS: dict[str, tuple[str, ...]] = {
    "frame_skip": (
        "¿YA PARPADEÉ?", "CREO QUE ME SALTÉ ALGO.", "NO VI NADA.",
        "...ESO NO FUE NORMAL.", "¿POR QUÉ FALTÓ UN FOTOGRAMA?"
    ),
    "iris_escape": (
        "...VUELVE A TU SITIO.", "¿QUÉ FUE ESO?", "NO MIRES ESO.",
        "MI OJO TIENE OPINIONES PROPIAS.", "FUE INTENCIONAL. CREO."
    ),
    "expression_desync": (
        "¿POR QUÉ ESTOY HACIENDO ESA CARA?", "NO ESTAMOS DE ACUERDO.",
        "MI CARA VA POR SU CUENTA.", "ESPERA, TODAVÍA NO."
    ),
    "temporal_desync": (
        "LLEGUÉ TARDE A MI PROPIA EXPRESIÓN.", "UN MOMENTO... YA PASÓ.",
        "ESO DEBIÓ OCURRIR ANTES."
    ),
    "stare": (
        "NO ESTOY MIRANDO NADA. ESTOY PENSANDO.", "¿POR QUÉ DEJÉ DE SEGUIRTE?",
        "QUÉDATE AHÍ. ...NO, ESPERA.", "AHORA TE TOCA SENTIRTE OBSERVADO."
    ),
}


class ReactionManager:
    def __init__(self, memory=None) -> None:
        self.memory = memory
        self.last_by_event: dict[str, str] = {}

    def choose(self, event_id: str) -> str:
        options = list(REACTIONS.get(event_id, ("...",)))
        previous = self.last_by_event.get(event_id)
        if previous in options and len(options) > 1:
            options.remove(previous)
        recent = set(self.memory.data.get("last_dialogues", [])[-12:]) if self.memory else set()
        fresh = [line for line in options if line not in recent]
        line = random.choice(fresh or options)
        self.last_by_event[event_id] = line
        if self.memory:
            self.memory.record_dialogue(line)
        return line
