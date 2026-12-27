"""Panel de configuración integrado de Cryonix."""
from __future__ import annotations

import pygame

EVENT_LABELS = (
    ("frame_skip", "FRAME SKIP"),
    ("iris_escape", "IRIS ESCAPE"),
    ("expression_desync", "EXPRESSION DESYNC"),
    ("temporal_desync", "TEMPORAL DESYNC"),
    ("stare", "THE STARE"),
)


class SettingsMenu:
    def __init__(self, settings, behaviors):
        self.settings = settings
        self.behaviors = behaviors
        self.open = False
        self.font = pygame.font.SysFont("consolas,monospace", 17)
        self.small = pygame.font.SysFont("consolas,monospace", 12)
        self.title = pygame.font.SysFont("consolas,monospace", 25, bold=True)
        self.buttons = []

    def toggle(self):
        self.open = not self.open

    def _button(self, surface, rect, label, action, active=False, accent=(0, 220, 235)):
        rect = pygame.Rect(rect)
        color = (35, 20, 66) if active else (15, 10, 34)
        pygame.draw.rect(surface, color, rect, border_radius=6)
        pygame.draw.rect(surface, accent if active else (82, 55, 130), rect, 1, border_radius=6)
        txt = self.small.render(label, True, (235, 230, 255))
        surface.blit(txt, txt.get_rect(center=rect.center))
        self.buttons.append((rect, action))

    def _text(self, surface, text, pos, color=(225, 220, 245), font=None):
        surface.blit((font or self.font).render(text, True, color), pos)

    def handle_event(self, event):
        if not self.open:
            return None
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_TAB):
            self.open = False
            return None
        if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
            return None
        for rect, action in reversed(self.buttons):
            if rect.collidepoint(event.pos):
                kind, key, value = action
                if kind == "close":
                    self.open = False
                elif kind == "toggle":
                    new_value = not bool(self.settings.get(key, False))
                    self.settings.set(key, new_value)
                    if key == "unexpected_behaviors":
                        self.behaviors.enabled = new_value
                    elif key.startswith("event_"):
                        event_id = key[6:]
                        self.behaviors.enabled_events[event_id] = new_value
                    elif key == "camera_enabled":
                        return ("camera", new_value)
                    elif key == "spotify_enabled":
                        return ("spotify", new_value)
                    elif key == "voice_enabled":
                        return ("voice", new_value)
                elif kind == "theme":
                    current = self.settings.get("eye_theme", "vigilia")
                    order = ("anomaly", "vigilia", "angel", "relojero", "glitch")
                    new_value = order[(order.index(current) + 1) % len(order)] if current in order else "original"
                    self.settings.set("eye_theme", new_value)
                    return ("theme", new_value)
                elif kind == "level":
                    new_value = max(0, min(4, int(self.settings.get(key, 1)) + value))
                    self.settings.set(key, new_value)
                    self.behaviors.set_level(new_value)
                    if new_value == 4:
                        return ("level4_warning",)
                elif kind == "frequency":
                    new_value = max(0.1, min(3.0, round(float(self.settings.get(key, 1.0)) + value, 1)))
                    self.settings.set(key, new_value)
                    self.behaviors.frequency = new_value
                elif kind == "visual":
                    new_value = max(0, min(2, int(self.settings.get(key, 1)) + value))
                    self.settings.set(key, new_value)
                return None
        return None

    def draw(self, surface):
        if not self.open:
            return
        self.buttons = []
        w, h = surface.get_size()
        panel = pygame.Rect(max(20, (w - 850)//2), max(20, (h - 620)//2), min(850, w-40), min(620, h-40))
        shade = pygame.Surface((w, h), pygame.SRCALPHA)
        shade.fill((3, 0, 12, 205))
        surface.blit(shade, (0, 0))
        pygame.draw.rect(surface, (10, 6, 27), panel, border_radius=14)
        pygame.draw.rect(surface, (120, 65, 220), panel, 2, border_radius=14)
        pygame.draw.line(surface, (0, 220, 240), (panel.x+20, panel.y+65), (panel.right-20, panel.y+65), 1)
        self._text(surface, "CRYONIX // SETTINGS", (panel.x+26, panel.y+20), (245, 235, 255), self.title)
        self._text(surface, "PERSONALITY & BEHAVIOR CONTROL", (panel.x+29, panel.y+48), (155, 125, 205), self.small)
        self._button(surface, (panel.right-105, panel.y+20, 78, 30), "CERRAR  [TAB]", ("close", "", 0))

        left, right = panel.x+28, panel.x+445
        y0 = panel.y+88
        self._text(surface, "PERSONALIDAD", (left, y0), (0, 225, 240))
        self._text(surface, "COMPORTAMIENTOS IMPREVISTOS", (right, y0), (0, 225, 240))
        y = y0+34
        self._text(surface, "Nivel de travesura", (left, y+5))
        level = int(self.settings.get("mischief_level", 1))
        self._button(surface, (left+190, y, 34, 29), "−", ("level", "mischief_level", -1))
        self._button(surface, (left+230, y, 50, 29), f"{level}/4", ("none", "", 0), True)
        self._button(surface, (left+286, y, 34, 29), "+", ("level", "mischief_level", 1))
        y += 48
        self._text(surface, "Frecuencia de eventos", (left, y+5))
        freq = float(self.settings.get("glitch_frequency", 1.0))
        self._button(surface, (left+190, y, 34, 29), "−", ("frequency", "glitch_frequency", -0.1))
        self._button(surface, (left+230, y, 50, 29), f"{freq:.1f}x", ("none", "", 0), True)
        self._button(surface, (left+286, y, 34, 29), "+", ("frequency", "glitch_frequency", 0.1))
        y += 48
        self._text(surface, "Comportamientos imprevistos", (left, y+5))
        enabled = bool(self.settings.get("unexpected_behaviors", True))
        self._button(surface, (left+250, y, 90, 29), "ACTIVADOS" if enabled else "PAUSADOS",
                     ("toggle", "unexpected_behaviors", 0), enabled)
        y += 48
        self._text(surface, "Diálogos espontáneos", (left, y+5))
        enabled = bool(self.settings.get("dialogues_enabled", True))
        self._button(surface, (left+250, y, 90, 29), "ACTIVOS" if enabled else "OFF",
                     ("toggle", "dialogues_enabled", 0), enabled)
        y += 48
        self._text(surface, "Cámara", (left, y+5))
        enabled = bool(self.settings.get("camera_enabled", False))
        self._button(surface, (left+250, y, 90, 29), "ENCENDIDA" if enabled else "APAGADA",
                     ("toggle", "camera_enabled", 0), enabled, (180, 90, 230))
        y += 48
        self._text(surface, "Intensidad de glitches visuales", (left, y+5))
        visual = int(self.settings.get("visual_glitch_level", 1))
        self._button(surface, (left+190, y, 34, 29), "−", ("visual", "visual_glitch_level", -1))
        self._button(surface, (left+230, y, 50, 29), ("BAJA", "MEDIA", "ALTA")[visual],
                     ("none", "", 0), True)
        self._button(surface, (left+286, y, 34, 29), "+", ("visual", "visual_glitch_level", 1))
        y += 48
        self._text(surface, "Integración Spotify", (left, y+5))
        enabled = bool(self.settings.get("spotify_enabled", True))
        self._button(surface, (left+250, y, 90, 29), "ACTIVA" if enabled else "OFF",
                     ("toggle", "spotify_enabled", 0), enabled, (30, 220, 190))

        y = y0+34
        for event_id, label in EVENT_LABELS:
            key = "event_" + event_id
            active = bool(self.settings.get(key, True))
            self._text(surface, label, (right, y+7), (220, 215, 240))
            self._button(surface, (panel.right-135, y, 105, 29), "ACTIVO" if active else "DESACTIVADO",
                         ("toggle", key, 0), active)
            y += 48
        self._text(surface, "Voz de Cryonix", (right, y+7), (220, 215, 240))
        voice_on = bool(self.settings.get("voice_enabled", False))
        self._button(surface, (panel.right-135, y, 105, 29), "ACTIVADA" if voice_on else "DESACTIVADA",
                     ("toggle", "voice_enabled", 0), voice_on, (255, 80, 190))
        self._text(surface, "Usa voces instaladas en Windows · local", (right, y+34), (150, 130, 180), self.small)
        y += 48
        self._text(surface, "Tema del ojo", (right, y+7), (220, 215, 240))
        eye_theme = self.settings.get("eye_theme", "vigilia")
        theme_label = {"anomaly": "ANOMALY", "original": "ANOMALY", "vigilia": "VIGILIA", "angel": "ANGEL", "relojero": "RELOJERO", "glitch": "GLITCH"}.get(eye_theme, "ANOMALY")
        self._button(surface, (panel.right-135, y, 105, 29), theme_label,
                     ("theme", "eye_theme", 0), True, (225, 185, 90) if eye_theme == "angel" else (190, 90, 255))
        self._text(surface, "Cambia entre estilos visuales · se guarda", (right, y+34), (150, 130, 180), self.small)

        pygame.draw.line(surface, (70, 45, 105), (left, panel.bottom-115), (panel.right-28, panel.bottom-115), 1)
        self._text(surface, "SISTEMAS EN DESARROLLO", (left, panel.bottom-98), (255, 70, 185))
        self._text(surface, "Detección de juegos · Spotify · Reconocimiento de pantalla · Memoria avanzada",
                   (left, panel.bottom-70), (165, 150, 190), self.small)
        self._text(surface, "Los cambios se guardan automáticamente. TAB abre/cierra este panel.",
                   (left, panel.bottom-42), (130, 115, 160), self.small)
