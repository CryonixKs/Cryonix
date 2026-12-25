"""Tema ANGEL: ojo perlado, iris dorado y destellos celestiales."""
import math
import random
import pygame


class TemaAngel:
    def __init__(self):
        self.particles = []
        self.last_spawn = 0.0
        self.font = pygame.font.SysFont("segoe ui", 12, bold=True)

    def _spark(self, surface, x, y, radius, alpha=180):
        layer = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        color = (255, 224, 151, max(0, min(255, int(alpha))))
        pygame.draw.line(layer, color, (x-radius*2, y), (x+radius*2, y), max(1, int(radius*.3)))
        pygame.draw.line(layer, color, (x, y-radius*2), (x, y+radius*2), max(1, int(radius*.3)))
        pygame.draw.circle(layer, (255, 250, 225, max(0, min(255, int(alpha*.5)))),
                           (int(x), int(y)), max(1, int(radius*.5)))
        surface.blit(layer, (0, 0), special_flags=pygame.BLEND_RGBA_ADD)

    def dibujar(self, screen, mx, my, abre, pupila, ahora, audio=0.0):
        w, h = screen.get_size()
        cx, cy = w/2, h/2
        r = min(w*.30, h*.42)
        screen.fill((250, 247, 238))

        halo = pygame.Surface((w, h), pygame.SRCALPHA)
        pulse = .5 + .5*math.sin(ahora*1.15)
        for k in range(5):
            rad = r*(1.24+k*.105)
            pygame.draw.ellipse(halo, (220, 183, 103, max(5, int((34-k*5)*(.65+.35*pulse)))),
                                (cx-rad*1.55, cy-rad*.58, rad*3.1, rad*1.16), 2)
        screen.blit(halo, (0, 0))

        top, bottom = [], []
        for i in range(81):
            u = -1+2*i/80
            curve = max(0, 1-u*u)
            top.append((cx+u*r*1.35, cy-r*.62*curve**.78*abre))
            bottom.append((cx+u*r*1.35, cy+r*.48*curve**.9*abre))
        shape = top+bottom[::-1]

        eye = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.polygon(eye, (255, 253, 246, 255), shape)
        ix, iy, ir = cx+mx*r*.34, cy+my*r*.14, r*.37
        iris = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.circle(iris, (177, 125, 43, 255), (int(ix), int(iy)), int(ir))
        pygame.draw.circle(iris, (235, 201, 116, 255), (int(ix), int(iy)), int(ir*.83))
        pygame.draw.circle(iris, (255, 231, 166, 255), (int(ix), int(iy)), int(ir*.68), max(1, int(r*.018)))
        for i in range(96):
            ang = i*math.tau/96
            inner = ir*(.48+.07*math.sin(i*2.31))
            outer = ir*(.91+.035*math.sin(i*1.7))
            p1 = (ix+math.cos(ang)*inner, iy+math.sin(ang)*inner)
            p2 = (ix+math.cos(ang)*outer, iy+math.sin(ang)*outer)
            col = (255, 239, 184, 190) if i%3 else (133, 88, 29, 180)
            pygame.draw.line(iris, col, p1, p2, max(1, int(r*.004)))
        pygame.draw.circle(iris, (71, 48, 23, 255), (int(ix), int(iy)), int(ir*(.19+.22*pupila)))
        pygame.draw.circle(iris, (255, 255, 246, 245), (int(ix-ir*.28), int(iy-ir*.32)), max(3, int(ir*.105)))
        pygame.draw.circle(iris, (255, 255, 255, 220), (int(ix+ir*.2), int(iy+ir*.18)), max(2, int(ir*.045)))

        mask = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.polygon(mask, (255, 255, 255, 255), shape)
        iris.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        eye.blit(iris, (0, 0))
        pygame.draw.lines(eye, (183, 143, 73, 255), False, top, max(2, int(r*.018)))
        pygame.draw.lines(eye, (255, 255, 255, 230), False, bottom, max(2, int(r*.012)))
        screen.blit(eye, (0, 0))

        for i in range(17):
            u = -.92+i*.115
            x = cx+u*r*1.35
            curve = max(0, 1-u*u)
            y = cy-r*.62*curve**.78*abre
            length = r*(.035+.035*(1-abs(u)))
            pygame.draw.line(screen, (132, 99, 48), (x, y), (x+u*length*.45, y-length), max(1, int(r*.006)))

        if ahora-self.last_spawn > .075:
            self.last_spawn = ahora
            for _ in range(2):
                self.particles.append([random.uniform(cx-r*1.8, cx+r*1.8),
                                       random.uniform(cy-r, cy+r), random.uniform(.7, 1.8),
                                       random.uniform(1.5, 3.5), random.uniform(0, math.tau)])
        for p in self.particles:
            p[1] -= p[2]*.35
            p[4] += .04
            self._spark(screen, int(p[0]+math.sin(p[4])*3), int(p[1]),
                        p[3]*(.5+.5*math.sin(ahora*3+p[4])), 120)
        self.particles = [p for p in self.particles if p[1] > -10]

        for i in range(5):
            ang = ahora*.38+i*math.tau/5
            self._spark(screen, int(cx+math.cos(ang)*r*1.72),
                        int(cy+math.sin(ang)*r*.76),
                        2.5+1.8*(.5+.5*math.sin(ahora*2+i)), 155)
        if audio > .02:
            pygame.draw.ellipse(screen, (218, 180, 96),
                                (cx-r*1.65, cy-r*.78, r*3.3, r*1.56), max(1, int(1+audio*3)))
        label = self.font.render("✧  ANGEL  ✧", True, (158, 119, 51))
        screen.blit(label, label.get_rect(center=(cx, h-24)))
