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


    def dibujar_suelto(self, pantalla, ojo, now: float) -> None:
        """Dibuja el iris separado del ojo durante una anomalía breve."""
        if self.event_id != "iris_escape":
            return
        import math
        import pygame

        phase = max(0.0, min(1.0, (now - self.started_at) / self.duration))
        travel = math.sin(math.pi * phase)
        cx, cy = ojo.c
        x = int(cx + self.iris_direction * ojo.r * (1.28 + 0.16 * travel))
        y = int(cy - ojo.r * (0.48 + 0.08 * travel))
        radius = max(8, int(ojo.r * 0.19))
        center = (x, y)

        # Anillo violeta con bordes cian/magenta: parece que el iris se desprendió.
        pygame.draw.circle(pantalla, (0, 245, 255), center, radius + 5, 3)
        pygame.draw.circle(pantalla, (255, 35, 160), center, radius + 2, 2)
        pygame.draw.circle(pantalla, (18, 5, 75), center, radius)
        pygame.draw.circle(pantalla, (105, 45, 235), center, int(radius * 0.72))
        pygame.draw.circle(pantalla, (5, 0, 25), center, int(radius * 0.34))
        pygame.draw.circle(
            pantalla, (255, 255, 255),
            (x - int(radius * 0.32), y - int(radius * 0.34)),
            max(2, int(radius * 0.12))
        )
        if phase > 0.72:
            alpha = int(150 * (phase - 0.72) / 0.28)
            glow = pygame.Surface((radius * 4, radius * 4), pygame.SRCALPHA)
            pygame.draw.circle(glow, (0, 235, 255, alpha), (radius * 2, radius * 2), radius)
            pantalla.blit(glow, glow.get_rect(center=center))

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
