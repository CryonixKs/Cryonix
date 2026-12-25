"""Hacker Mode de Cryonix: travesuras visuales, reversibles y controlables."""
from __future__ import annotations
import random

class HackerMode:
    """Activa 2 horas de bromas visuales tras una tirada del 30% por Frame Skip."""
    CHANCE = 0.30
    DURATION = 2 * 60 * 60
    MESSAGES = (
        "ACCESS GRANTED // era broma",
        "Estoy dentro. De tu paciencia.",
        "Revisando tu sentido del humor...",
        "Firewall emocional: inexistente.",
        "No toqué nada. Creo.",
        "Tu escritorio necesita más violeta.",
        "Operación travesura en progreso.",
        "¿Buscabas privacidad? Qué gracioso.",
    )

    def __init__(self):
        self.active = False
        self.started_at = 0.0
        self.ends_at = 0.0
        self.next_message_at = 0.0
        self.next_prank_at = 0.0
        self.message = "INITIALIZING..."

    def roll(self, now):
        if self.active:
            return False
        if random.random() < self.CHANCE:
            self.force_activate(now)
            return True
        return False

    def force_activate(self, now):
        self.active = True
        self.started_at = now
        self.ends_at = now + self.DURATION
        self.next_message_at = now + random.uniform(5.0, 9.0)
        self.next_prank_at = now + random.uniform(9.0, 15.0)
        self.message = random.choice(self.MESSAGES)

    def stop(self):
        self.active = False
        self.started_at = 0.0
        self.ends_at = 0.0
        self.next_message_at = 0.0
        self.next_prank_at = 0.0
        self.message = "SESSION TERMINATED BY USER"

    def remaining(self, now):
        return max(0.0, self.ends_at - now) if self.active else 0.0

    def update(self, now):
        if not self.active:
            return False
        if now >= self.ends_at:
            self.stop()
            self.message = "SESSION EXPIRED"
            return True
        if now >= self.next_message_at:
            self.message = random.choice(self.MESSAGES)
            self.next_message_at = now + random.uniform(8.0, 15.0)
        return False

    def take_prank(self, now):
        """Entrega una travesura visual cada cierto tiempo mientras el modo siga activo."""
        if not self.active or now < self.next_prank_at:
            return None
        self.next_prank_at = now + random.uniform(14.0, 24.0)
        return random.choice(("cursor", "glitch", "dialogue", "blink", "stare"))
