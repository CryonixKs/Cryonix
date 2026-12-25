"""Panel de ajustes y laboratorio manual para la build experimental."""
import pygame
from settings.settings_menu import SettingsMenu

TESTS = (
    ("PROBAR FRAME SKIP", ("trigger_event", "frame_skip")),
    ("IRIS ESCAPE", ("trigger_event", "iris_escape")),
    ("EXPRESSION DESYNC", ("trigger_event", "expression_desync")),
    ("TEMPORAL DESYNC", ("trigger_event", "temporal_desync")),
    ("THE STARE", ("trigger_event", "stare")),
    ("ROTURA DEL OJO", ("visual_break",)),
    ("RÁFAGA GLITCH", ("glitch_burst",)),
    ("HOSTILE TAKEOVER", ("arm_hostile",)),
    ("PEDIR PERDÓN", ("apologize",)),
    ("PROBAR BURBUJA", ("test_notification",)),
    ("PROBAR HACKER MODE", ("test_hacker",)),
    ("PROBAR TRAVESURA APP", ("app_prank_test",)),
    ("DETENER HACKER", ("stop_hacker",)),
    ("PROBAR MIRADA", ("ambient_look_test",)),
    ("CONFUSIÓN DE IDENTIDAD", ("identity_test",)),
    ("PROBAR VOZ", ("voice_test",)),
)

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
        # La zona inferior se convierte en un laboratorio; no altera los controles normales.
        area = pygame.Rect(panel.x + 18, panel.bottom - 132, panel.w - 36, 112)
        pygame.draw.rect(surface, (13, 7, 31), area, border_radius=8)
        pygame.draw.rect(surface, (180, 55, 190), area, 1, border_radius=8)
        title = self.small.render("TEST LAB // EJECUCIÓN MANUAL DE EVENTOS", True, (255, 105, 210))
        surface.blit(title, (area.x + 10, area.y + 5))
        gap, cols = 7, 3
        bw = (area.w - 20 - gap * (cols - 1)) // cols
        # Cuatro filas caben dentro del panel sin recortar el último botón.
        bh, row_step = 19, 21
        for i, (label, action) in enumerate(TESTS):
            row, col = divmod(i, cols)
            rect = pygame.Rect(area.x + 10 + col * (bw + gap), area.y + 25 + row * row_step, bw, bh)
            accent = (255, 65, 155) if action[0] in ("arm_hostile", "apologize") else (120, 75, 220)
            pygame.draw.rect(surface, (35, 13, 53), rect, border_radius=5)
            pygame.draw.rect(surface, accent, rect, 1, border_radius=5)
            txt = self.small.render(label, True, (245, 225, 255))
            surface.blit(txt, txt.get_rect(center=rect.center))
            self.test_buttons.append((rect, action))

    def handle_event(self, event):
        if self.open and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for rect, action in self.test_buttons:
                if rect.collidepoint(event.pos):
                    return action
        return super().handle_event(event)
