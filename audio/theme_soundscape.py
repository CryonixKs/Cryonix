"""Audio ambiental procedural para las animaciones especiales de cada tema.

No descarga archivos ni usa servicios externos. Los efectos usan un canal
independiente del canal 7 reservado para la voz de Cryonix.
"""
from __future__ import annotations

import math
import random
from array import array

import pygame


DEFAULT_RATE = 22050
CHANNEL = 6
VOLUME = 0.18


def _sound(samples):
    # El mixer de Pygame suele estar en estéreo: duplica cada muestra en L/R.
    pcm = array("h")
    for value in samples:
        sample = max(-32767, min(32767, int(value * 32767)))
        pcm.extend((sample, sample))
    return pygame.mixer.Sound(buffer=pcm.tobytes())


def _loop(kind, rate, seconds=1.6):
    count = int(rate * seconds)
    rng = random.Random(812 + sum(ord(c) for c in kind))
    out = []
    phases = [rng.random() * math.tau for _ in range(5)]
    for i in range(count):
        t = i / rate
        fade = min(1.0, i / 500, (count - i) / 500)
        noise = rng.uniform(-1.0, 1.0)
        if kind == "angel":
            pulse = max(0.0, math.sin(math.tau * 1.25 * t)) ** 8
            v = (math.sin(math.tau * 660 * t + phases[0]) * 0.10
                 + math.sin(math.tau * 990 * t + phases[1]) * 0.055
                 + math.sin(math.tau * 1320 * t + phases[2]) * 0.025) * (0.18 + pulse)
        elif kind == "vigilia":
            breath = 0.5 + 0.5 * math.sin(math.tau * 0.22 * t)
            v = (math.sin(math.tau * 54 * t) * 0.22
                 + math.sin(math.tau * 81 * t + phases[0]) * 0.12
                 + noise * 0.025) * (0.35 + breath * 0.45)
        elif kind == "glitch":
            gate = 1.0 if int(t * 13) % 5 in (0, 1, 4) else 0.18
            carrier = math.sin(math.tau * (95 + 38 * math.sin(math.tau * 2 * t)) * t)
            v = (carrier * 0.20 + math.sin(math.tau * 740 * t) * 0.07
                 + noise * 0.055) * gate
        else:  # ORIGINAL: beeps juguetones
            step = int(t * 4) % 4
            freq = (440, 554, 659, 494)[step]
            v = math.sin(math.tau * freq * t) * (0.08 if step == 3 else 0.13)
        out.append(v * fade)
    return _sound(out)


def _clock_tick(rate):
    count = int(rate * 0.095)
    out = []
    for i in range(count):
        t = i / rate
        decay = math.exp(-t * 58)
        metal = math.sin(math.tau * 1850 * t) * 0.45 + math.sin(math.tau * 2870 * t) * 0.22
        body = math.sin(math.tau * 420 * t) * 0.25
        out.append((metal + body) * decay)
    return _sound(out)


class ThemeSoundscape:
    def __init__(self, enabled=True, volume=VOLUME):
        self.enabled = bool(enabled)
        self.volume = max(0.0, min(0.35, float(volume)))
        self.channel = None
        self.sounds = {}
        self.current = None
        self.next_tick = 0.0
        self._clock = None
        self.available = False
        self.error = ""
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=DEFAULT_RATE, size=-16, channels=2, buffer=512)
            # El canal 6 es para efectos; el 7 queda disponible para la voz.
            if pygame.mixer.get_num_channels() < 8:
                pygame.mixer.set_num_channels(8)
            self.channel = pygame.mixer.Channel(CHANNEL)
            self.channel.set_volume(self.volume)
            mixer_rate, _, mixer_channels = pygame.mixer.get_init()
            self.sounds = {name: _loop(name, mixer_rate) for name in ("original", "vigilia", "angel", "glitch")}
            self._clock = _clock_tick(mixer_rate)
            self.available = True
        except Exception as exc:
            self.error = str(exc)
            self.available = False

    def set_enabled(self, enabled):
        self.enabled = bool(enabled)
        if not self.enabled:
            self.stop()

    def set_volume(self, volume):
        self.volume = max(0.0, min(0.35, float(volume)))
        if self.channel:
            self.channel.set_volume(self.volume)

    def stop(self):
        if self.channel:
            self.channel.stop()
        self.current = None

    def update(self, theme, intensity, now):
        """Mantiene el sonido activo solo mientras la animación especial lo está."""
        if not self.available or not self.enabled:
            self.stop()
            return
        intensity = max(0.0, min(1.0, float(intensity)))
        if intensity < 0.025 or theme not in ("original", "vigilia", "angel", "relojero", "glitch"):
            self.stop()
            return
        if theme != self.current:
            self.stop()
            self.current = theme
            self.next_tick = 0.0
            if theme != "relojero":
                self.channel.set_volume(self.volume * (0.55 + 0.45 * intensity))
                self.channel.play(self.sounds.get(theme, self.sounds["original"]), loops=-1)
        elif theme != "relojero":
            self.channel.set_volume(self.volume * (0.55 + 0.45 * intensity))
        if theme == "relojero":
            # Los tics se aceleran junto con el retroceso del mecanismo.
            if now >= self.next_tick:
                self.channel.set_volume(self.volume * (0.50 + 0.50 * intensity))
                self.channel.play(self._clock)
                self.next_tick = now + (0.42 - 0.25 * intensity)

    def close(self):
        self.stop()
