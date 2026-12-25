"""Autonomía ambiental de Cryonix: mirada errante y observación de ventanas."""
from __future__ import annotations
import ctypes
import random
import sys
import time


class AmbientBehavior:
    """Efectos locales y no invasivos; nunca interactúa con otras ventanas."""
    def __init__(self):
        self.next_look = time.monotonic() + random.uniform(22, 48)
        self.look_until = 0.0
        self.look_started = 0.0
        self.look_target = (0.0, 0.0)
        self.look_from = (0.0, 0.0)
        self.last_window = None
        self.next_window_check = 0.0
        self.last_window_reaction = 0.0
        self.last_kind = ""

    def _foreground_title(self):
        if sys.platform != "win32":
            return ""
        try:
            user32 = ctypes.windll.user32
            hwnd = user32.GetForegroundWindow()
            if not hwnd:
                return ""
            length = user32.GetWindowTextLengthW(hwnd)
            if length <= 0:
                return ""
            title = ctypes.create_unicode_buffer(min(length + 1, 512))
            user32.GetWindowTextW(hwnd, title, len(title))
            value = title.value.strip()
            if not value or "CRYONIX" in value.upper():
                return ""
            return value[:100]
        except Exception:
            return ""

    def update(self, now, focused=True):
        """Devuelve un evento ambiental opcional para los diálogos."""
        if now >= self.next_window_check:
            self.next_window_check = now + 2.0
            title = self._foreground_title()
            if title and title != self.last_window:
                previous = self.last_window
                self.last_window = title
                if previous and now - self.last_window_reaction > 30 and random.random() < 0.42:
                    self.last_window_reaction = now
                    self.last_kind = "window_change"
                    return ("window_change", title)
        if now >= self.next_look:
            self.look_from = self.look_target
            self.look_started = now
            self.look_target = (random.choice((-1.0, 1.0)) * random.uniform(.45, .95),
                                random.uniform(-.65, .65))
            self.look_until = now + random.uniform(1.4, 3.0)
            self.next_look = now + random.uniform(28.0, 68.0)
            self.last_kind = "look_away"
            if random.random() < .75:
                return ("look_away", None)
        return None

    def force_look(self, now):
        self.look_from = (0.0, 0.0)
        self.look_target = (random.choice((-1.0, 1.0)) * .82, random.uniform(-.55, .55))
        self.look_started = now
        self.look_until = now + 2.5
        self.next_look = now + random.uniform(28.0, 55.0)

    def adjust_gaze(self, x, y, now):
        if now >= self.look_until:
            return x, y
        # Curva suave de entrada/salida; nunca mueve el cursor real.
        duration = max(.1, self.look_until - self.look_started)
        phase = max(0.0, min(1.0, (now - self.look_started) / duration))
        blend = min(1.0, phase * 4.0, (1.0 - phase) * 4.0)
        blend = blend * blend * (3.0 - 2.0 * blend)
        return (max(-1.0, min(1.0, x + (self.look_target[0] - x) * blend)),
                max(-1.0, min(1.0, y + (self.look_target[1] - y) * blend)))
