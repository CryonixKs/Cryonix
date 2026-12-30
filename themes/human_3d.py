"""HUMAN 3D — procedural cyber-human eye renderer for Cryonix.

This renderer is deliberately isolated from the original glitchcore scene.
It uses layered shaded geometry and perspective cues in Pygame, so it does
not require a second window or an OpenGL context.
"""
from __future__ import annotations

import math
import random
import pygame


def _clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def _mix(a, b, t: float):
    t = _clamp(t, 0.0, 1.0)
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


class Human3DEye:
    """Procedural eye with a red iris, soft eyelids and natural gaze motion."""

    def __init__(self, size: tuple[int, int]):
        self.resize(*size)
        self.gaze_x = 0.0
        self.gaze_y = 0.0
        self.blink = 0.0
        self.blink_target = 0.0
        self.next_blink = 2.0
        self.time = 0.0
        self._fiber_seed = 90210
        self._fibers = self._make_fibers()

    def resize(self, width: int, height: int):
        self.width, self.height = max(1, width), max(1, height)
        self.center = (self.width * 0.5, self.height * 0.5)
        self.radius = min(self.width * 0.255, self.height * 0.36)
        self._eye_layer = pygame.Surface((self.width, self.height), pygame.SRCALPHA)

    def _make_fibers(self):
        rng = random.Random(self._fiber_seed)
        fibers = []
        for i in range(220):
            angle = i * math.tau / 220 + rng.uniform(-0.025, 0.025)
            inner = rng.uniform(0.30, 0.48)
            outer = rng.uniform(0.78, 0.98)
            width = rng.choice((1, 1, 1, 2))
            shade = rng.uniform(0.55, 1.0)
            fibers.append((angle, inner, outer, width, shade))
        return fibers

    def update(self, dt: float, target_x: float, target_y: float, now: float | None = None):
        """Smoothly follow a normalized target in [-1, 1] and blink naturally."""
        dt = _clamp(dt, 0.0, 0.05)
        self.time += dt
        ease = 1.0 - math.exp(-dt * 7.5)
        self.gaze_x += (_clamp(target_x, -1, 1) - self.gaze_x) * ease
        self.gaze_y += (_clamp(target_y, -1, 1) - self.gaze_y) * ease

        if self.blink_target == 0.0 and self.time >= self.next_blink:
            self.blink_target = 1.0
        blink_speed = 17.0 if self.blink_target else 11.0
        self.blink += (self.blink_target - self.blink) * min(1.0, dt * blink_speed)
        if self.blink_target and self.blink > 0.94:
            self.blink_target = 0.0
            self.next_blink = self.time + random.uniform(2.2, 5.0)

    def trigger_blink(self):
        self.blink_target = 1.0

    def draw(self, surface: pygame.Surface):
        """Draw a shaded, perspective-styled eye into an existing Pygame surface."""
        w, h = surface.get_size()
        if (w, h) != (self.width, self.height):
            self.resize(w, h)

        surface.fill((5, 3, 9))
        cx, cy = self.center
        r = self.radius
        ix = cx + self.gaze_x * r * 0.30
        iy = cy + self.gaze_y * r * 0.19

        # Ambient vignette and subtle red cybernetic backlight.
        for ring in range(18, 0, -1):
            k = ring / 18
            col = _mix((5, 3, 10), (34, 5, 13), (1 - k) ** 1.8)
            pygame.draw.circle(surface, col, (int(cx), int(cy)), int(max(w, h) * k * 0.72))

        glow = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.ellipse(glow, (120, 8, 20, 34), (cx-r*1.65, cy-r*1.12, r*3.3, r*2.24))
        surface.blit(glow, (0, 0), special_flags=pygame.BLEND_RGBA_ADD)

        # Eyeball silhouette and sclera: elliptical perspective, soft edge shading.
        sclera_rect = pygame.Rect(0, 0, int(r*3.0), int(r*1.68))
        sclera_rect.center = (int(cx), int(cy))
        pygame.draw.ellipse(surface, (48, 27, 31), sclera_rect.inflate(16, 14))
        pygame.draw.ellipse(surface, (174, 158, 155), sclera_rect.inflate(8, 7))
        pygame.draw.ellipse(surface, (226, 216, 207), sclera_rect)

        # Sclera shadow gradients create the rounded eyeball volume.
        shade = pygame.Surface((w, h), pygame.SRCALPHA)
        for i in range(15):
            inset = i * 3
            alpha = max(3, 23 - i)
            rect = sclera_rect.inflate(-inset*2, -inset)
            if rect.width > 0 and rect.height > 0:
                pygame.draw.ellipse(shade, (48, 20, 24, alpha), rect, 3)
        surface.blit(shade, (0, 0))

        # Iris: layered dark limbal ring, crimson radial fibers and inner amber-red ring.
        iris_r = r * 0.59
        pygame.draw.circle(surface, (35, 5, 11), (int(ix), int(iy)), int(iris_r*1.09))
        pygame.draw.circle(surface, (105, 8, 20), (int(ix), int(iy)), int(iris_r))
        for layer in range(30, 0, -1):
            k = layer / 30
            color = _mix((28, 2, 9), (205, 24, 39), k)
            pygame.draw.circle(surface, color, (int(ix), int(iy)), int(iris_r*k))

        for angle, inner, outer, width, shade_value in self._fibers:
            a = angle + self.time * 0.012
            p1 = (ix + math.cos(a)*iris_r*inner, iy + math.sin(a)*iris_r*inner)
            p2 = (ix + math.cos(a)*iris_r*outer, iy + math.sin(a)*iris_r*outer)
            red = int(70 + 135*shade_value)
            color = (red, int(8 + 20*shade_value), int(18 + 22*shade_value))
            pygame.draw.line(surface, color, p1, p2, width)

        pygame.draw.circle(surface, (242, 66, 69), (int(ix), int(iy)), int(iris_r*0.36), 2)
        pupil_r = iris_r * (0.27 + 0.035 * (0.5 + 0.5 * math.sin(self.time * 0.8)))
        pygame.draw.circle(surface, (12, 2, 5), (int(ix), int(iy)), int(pupil_r*1.12))
        pygame.draw.circle(surface, (1, 1, 3), (int(ix), int(iy)), int(pupil_r))

        # Corneal highlights: offset white reflections with soft bloom.
        highlights = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.ellipse(highlights, (255, 244, 237, 105),
                            (ix-iris_r*0.56, iy-iris_r*0.68, iris_r*0.34, iris_r*0.16))
        pygame.draw.ellipse(highlights, (255, 255, 255, 220),
                            (ix-iris_r*0.49, iy-iris_r*0.62, iris_r*0.20, iris_r*0.075))
        pygame.draw.circle(highlights, (255, 255, 255, 185),
                           (int(ix+iris_r*0.43), int(iy+iris_r*0.40)), max(2, int(r*0.025)))
        surface.blit(highlights, (0, 0))

        # Cybernetic detail stays subtle: fine red sensor marks around the iris.
        for i in range(8):
            a = i * math.tau / 8 + 0.12
            p1 = (ix + math.cos(a)*iris_r*1.12, iy + math.sin(a)*iris_r*1.12)
            p2 = (ix + math.cos(a)*iris_r*1.22, iy + math.sin(a)*iris_r*1.22)
            pygame.draw.line(surface, (155, 22, 39), p1, p2, 2)

        # Eyelid aperture closes vertically during blink; skin rims sit above the eyeball.
        close = _clamp(self.blink, 0.0, 1.0)
        half_open = max(0.025, 1.0 - close)
        lid_h = r * 0.91
        upper_y = cy - lid_h * half_open
        lower_y = cy + lid_h * half_open

        skin = pygame.Surface((w, h), pygame.SRCALPHA)
        upper_points = [(cx-r*1.55, cy), (cx-r*1.35, cy-r*0.82*half_open),
                        (cx-r*0.70, upper_y-r*0.12), (cx, upper_y-r*0.16),
                        (cx+r*0.75, upper_y-r*0.10), (cx+r*1.42, cy-r*0.72*half_open),
                        (cx+r*1.55, cy)]
        lower_points = [(cx-r*1.55, cy), (cx-r*1.30, cy+r*0.60*half_open),
                        (cx-r*0.65, lower_y+r*0.12), (cx, lower_y+r*0.15),
                        (cx+r*0.75, lower_y+r*0.10), (cx+r*1.40, cy+r*0.58*half_open),
                        (cx+r*1.55, cy)]
        pygame.draw.polygon(skin, (8, 4, 10, 255), upper_points)
        pygame.draw.polygon(skin, (8, 4, 10, 255), lower_points)
        pygame.draw.lines(skin, (102, 39, 48, 255), False, upper_points[1:-1], max(2, int(r*0.025)))
        pygame.draw.lines(skin, (78, 30, 39, 255), False, lower_points[1:-1], max(2, int(r*0.018)))
        surface.blit(skin, (0, 0))

        # Tiny catchlight on the lower tear line.
        pygame.draw.arc(surface, (151, 73, 79), sclera_rect.inflate(-8, -8),
                        math.radians(12), math.radians(168), 2)
