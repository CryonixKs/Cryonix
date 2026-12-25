"""Traduce eventos de comportamiento a pequeños cambios visuales."""
from __future__ import annotations

import random


class GlitchManager:
    def __init__(self) -> None:
        self.event_id: str | None = None
        self.started_at = 0.0
        self.duration = 0.0
        self.frame_skip_value: float | None = None
        self.iris_direction = random.choice((-1.0, 1.0))

    def start(self, event_id: str | None, now: float, duration: float) -> None:
        if not event_id:
            return
        self.event_id = event_id
        self.started_at = now
        self.duration = max(0.05, duration)
        self.frame_skip_value = random.choice((0.03, 1.0)) if event_id == "frame_skip" else None
        self.iris_direction = random.choice((-1.0, 1.0))

    def update(self, now: float) -> None:
        if self.event_id and now >= self.started_at + self.duration:
            self.event_id = None
            self.frame_skip_value = None

    def blink_override(self, now: float) -> float | None:
        if self.event_id != "frame_skip":
            return None
        phase = (now - self.started_at) / self.duration
        first = self.frame_skip_value if self.frame_skip_value is not None else 0.03
        return first if phase < 0.5 else (1.0 if first < 0.5 else 0.03)


    def pupil_offset(self, now: float) -> tuple[float, float]:
        if not self.event_id:
            return 0.0, 0.0
        phase = max(0.0, min(1.0, (now - self.started_at) / self.duration))
        if self.event_id == "iris_escape":
            strength = max(0.0, 1.0 - abs(phase - 0.48) / 0.48)
            return self.iris_direction * 0.38 * strength, -0.12 * strength
        if self.event_id == "expression_desync":
            return 0.0, 0.18 * (1.0 if phase < 0.5 else -1.0)
        if self.event_id == "temporal_desync":
            return 0.12 * (1.0 if phase < 0.5 else -1.0), 0.0
        return 0.0, 0.0
