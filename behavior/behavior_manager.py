"""Planificador de anomalías visuales ocasionales."""
from __future__ import annotations

import random
import time

EVENTS = {
    "frame_skip": {"min_level": 0, "cooldown": 35, "duration": 0.22, "weight": 5},
    "iris_escape": {"min_level": 1, "cooldown": 95, "duration": 0.75, "weight": 2},
    "expression_desync": {"min_level": 2, "cooldown": 75, "duration": 1.1, "weight": 2},
    "temporal_desync": {"min_level": 3, "cooldown": 120, "duration": 1.4, "weight": 1},
}


class BehaviorManager:
    """Selecciona eventos por oportunidades, nunca una probabilidad por fotograma."""

    def __init__(self, level: int = 1, frequency: float = 1.0, enabled: bool = True, memory=None):
        self.level = max(0, min(4, int(level)))
        self.frequency = max(0.1, min(3.0, float(frequency)))
        self.enabled = bool(enabled)
        self.memory = memory
        self.next_check = time.monotonic() + random.uniform(7, 14)
        self.last_event_at: dict[str, float] = {}
        self.active_event: str | None = None
        self.active_until = 0.0

    def set_level(self, level: int) -> None:
        self.level = max(0, min(4, int(level)))

    def update(self, now: float | None = None) -> tuple[str | None, bool]:
        now = time.monotonic() if now is None else now
        ended = False
        if self.active_event and now >= self.active_until:
            self.active_event = None
            ended = True
        if not self.enabled or self.level == 0 or self.active_event or now < self.next_check:
            return self.active_event, ended

        self.next_check = now + random.uniform(9, 18) / self.frequency
        eligible = []
        for event_id, cfg in EVENTS.items():
            if self.level < cfg["min_level"]:
                continue
            last = self.last_event_at.get(event_id, 0.0)
            if now - last < cfg["cooldown"]:
                continue
            # Evita repetir una anomalía recién vista.
            if self.memory and self.memory.recently_seen(event_id, 4):
                continue
            eligible.extend([event_id] * cfg["weight"])

        if not eligible:
            return None, ended

        # Las oportunidades son deliberadamente escasas en niveles bajos.
        chance = (0.10 + self.level * 0.055) * self.frequency
        if random.random() > min(0.55, chance):
            return None, ended

        event_id = random.choice(eligible)
        self.active_event = event_id
        self.active_until = now + EVENTS[event_id]["duration"]
        self.last_event_at[event_id] = now
        if self.memory:
            self.memory.record_event(event_id)
        return event_id, ended
