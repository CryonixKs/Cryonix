"""Planificador de anomalías visuales ocasionales."""
from __future__ import annotations

import random
import time

EVENTS = {
    "frame_skip": {"min_level": 0, "cooldown": 35, "duration": 0.22, "weight": 5},
    "iris_escape": {"min_level": 1, "cooldown": 95, "duration": 0.75, "weight": 2},
    "expression_desync": {"min_level": 2, "cooldown": 75, "duration": 1.1, "weight": 2},
    "temporal_desync": {"min_level": 3, "cooldown": 120, "duration": 1.4, "weight": 1},
    "stare": {"min_level": 4, "cooldown": 180, "duration": 2.0, "weight": 1},
}


class BehaviorManager:
    """Selecciona eventos por oportunidades, nunca una probabilidad por fotograma."""

    def __init__(self, level: int = 1, frequency: float = 1.0, enabled: bool = True,
                 memory=None, enabled_events: dict[str, bool] | None = None):
        self.level = max(0, min(4, int(level)))
        self.frequency = max(0.1, min(3.0, float(frequency)))
        self.enabled = bool(enabled)
        self.memory = memory
        self.enabled_events = dict(enabled_events or {event_id: True for event_id in EVENTS})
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

        if self.level >= 4:
            self.next_check = now + random.uniform(5, 9) / self.frequency
        else:
            self.next_check = now + random.uniform(9, 18) / self.frequency
        eligible = []
        for event_id, cfg in EVENTS.items():
            if not self.enabled_events.get(event_id, True):
                continue
            if self.level < cfg["min_level"]:
                continue
            cooldown = cfg["cooldown"] * (0.55 if self.level >= 4 else 1.0)
            if now - self.last_event_at.get(event_id, 0.0) < cooldown:
                continue
            if self.memory and self.memory.recently_seen(event_id, 4):
                continue
            eligible.extend([event_id] * cfg["weight"])

        if not eligible:
            return None, ended

        chance = (0.70 if self.level >= 4 else 0.10 + self.level * 0.055) * self.frequency
        chance_limit = 0.85 if self.level >= 4 else 0.55
        if random.random() > min(chance_limit, chance):
            return None, ended

        event_id = random.choice(eligible)
        self.active_event = event_id
        duration = EVENTS[event_id]["duration"] * (1.5 if self.level >= 4 else 1.0)
        self.active_until = now + duration
        self.last_event_at[event_id] = now
        if self.memory:
            self.memory.record_event(event_id)
        return event_id, ended
