"""Ajustes exclusivos de la build experimental."""
import pygame
from settings.settings_menu import SettingsMenu

class TestSettingsMenu(SettingsMenu):
    def __init__(self, settings, behaviors):
        super().__init__(settings, behaviors)
        self.test_buttons = []

    def draw(self, surface):
        super().draw(surface)
        self.test_buttons = []
        if not self.open:
            return
        w, h = surface.get_size()
        panel = pygame.Rect(max(20, (w - 850)//2), max(20, (h - 620)//2), min(850, w-40), min(620, h-40))
        y = panel.bottom - 88
        buttons = [
            (pygame.Rect(panel.x + 28, y, 220, 32), "PROBAR HOSTILE TAKEOVER", ("arm_hostile",)),
            (pygame.Rect(panel.x + 260, y, 170, 32), "PEDIR PERDÓN", ("apologize",)),
        ]
        for rect, label, action in buttons:
            pygame.draw.rect(surface, (45, 12, 52), rect, border_radius=6)
            pygame.draw.rect(surface, (255, 55, 145), rect, 1, border_radius=6)
            txt = self.small.render(label, True, (255, 225, 240))
            surface.blit(txt, txt.get_rect(center=rect.center))
            self.test_buttons.append((rect, action))

    def handle_event(self, event):
        if self.open and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for rect, action in self.test_buttons:
                if rect.collidepoint(event.pos):
                    return action
        return super().handle_event(event)
