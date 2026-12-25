"""Estados de personalidad simulados; no implican consciencia."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class PersonalityState:
    curiosity: float = 0.35
    boredom: float = 0.0
    irritation: float = 0.0
    playfulness: float = 0.35
    mood: str = "NORMAL"


class PersonalityEngine:
    def __init__(self) -> None:
        self.state = PersonalityState()

    def update(self, dt: float, idle: bool = False) -> PersonalityState:
        dt = max(0.0, min(float(dt), 0.25))
        if idle:
            self.state.boredom = min(1.0, self.state.boredom + dt * 0.012)
        else:
            self.state.boredom = max(0.0, self.state.boredom - dt * 0.025)
        self.state.curiosity = max(0.1, min(1.0, self.state.curiosity + dt * 0.001))
        if self.state.irritation >= 0.7:
            self.state.mood = "IRRITATED"
        elif self.state.boredom >= 0.65:
            self.state.mood = "BORED"
        elif self.state.playfulness >= 0.65:
            self.state.mood = "PLAYFUL"
        else:
            self.state.mood = "NORMAL"
        return self.state

    def react_to_glitch(self) -> None:
        self.state.curiosity = min(1.0, self.state.curiosity + 0.12)
        self.state.irritation = min(1.0, self.state.irritation + 0.04)

    def calm_down(self, amount: float = 0.08) -> None:
        self.state.irritation = max(0.0, self.state.irritation - amount)
