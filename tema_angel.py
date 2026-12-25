"""Tema ANGEL optimizado: ojo perlado, iris dorado y destellos ligeros."""
import math
import random
import pygame


class TemaAngel:
    def __init__(self):
        self.particles = []
        self.last_spawn = 0.0
        self.font = pygame.font.SysFont("segoe ui", 14, bold=True)
        self._size = None
        self._background = None

    def _prepare_background(self, size):
        if self._size == size:
            return
        self._size = size
        w, h = size
        bg = pygame.Surface(size).convert()
        bg.fill((245, 240, 229))
        cx, cy = w // 2, h // 2
        radius = int(min(w * .31, h * .43))
        for i in range(4):
            pad = int(radius * (.28 + i * .12))
            rect = (cx-radius*1.65-pad, cy-radius*.72-pad*.25,
                    radius*3.3+pad*2, radius*1.44+pad*.5)
            pygame.draw.ellipse(bg, (231-i*3, 218-i*4, 190-i*5), rect, 1)
        self._background = bg

    def _draw_spark(self, screen, x, y, size):
        s = max(2, int(size))
        pygame.draw.line(screen, (255, 229, 169), (x-s*2, y), (x+s*2, y), 1)
        pygame.draw.line(screen, (255, 229, 169), (x, y-s*2), (x, y+s*2), 1)
        pygame.draw.circle(screen, (255, 250, 229), (x, y), max(1, s//2))

    def dibujar(self, screen, mx, my, abre, pupila, ahora, audio=0.0):
        w, h = screen.get_size()
        self._prepare_background((w, h))
        screen.blit(self._background, (0, 0))
        cx, cy = w // 2, h // 2
        r = min(w * .285, h * .36)
        open_factor = max(.35, min(1.0, float(abre)))

        top, bottom = [], []
        for i in range(101):
            u = -1 + 2*i/100
            curve = max(0.0, 1-u*u)
            top.append((int(cx+u*r*1.48), int(cy-r*.69*curve**.78*open_factor)))
            bottom.append((int(cx+u*r*1.48), int(cy+r*.57*curve**.88*open_factor)))
        shape = top + bottom[::-1]
        pygame.draw.polygon(screen, (255, 254, 249), shape)
        pygame.draw.aalines(screen, (151, 119, 66), False, top)
        pygame.draw.aalines(screen, (190, 157, 99), False, bottom)
        pygame.draw.lines(screen, (151, 119, 66), False, top, max(2, int(r*.018)))
        pygame.draw.lines(screen, (190, 157, 99), False, bottom, max(2, int(r*.012)))
        crease = [(int(x), int(y-r*.105)) for x, y in top[8:-8]]
        pygame.draw.lines(screen, (216, 198, 164), False, crease, max(1, int(r*.009)))

        ix = int(cx + max(-1, min(1, mx))*r*.34)
        iy = int(cy + max(-1, min(1, my))*r*.12)
        ir = max(12, int(r*.39))
        pygame.draw.circle(screen, (133, 91, 35), (ix, iy), ir)
        pygame.draw.circle(screen, (190, 139, 57), (ix, iy), int(ir*.91))
        pygame.draw.circle(screen, (229, 190, 104), (ix, iy), int(ir*.78))
        for i in range(72):
            ang = i*math.tau/72
            inner = ir*.48
            outer = ir*(.87 + .035*math.sin(i*1.7))
            p1 = (int(ix+math.cos(ang)*inner), int(iy+math.sin(ang)*inner))
            p2 = (int(ix+math.cos(ang)*outer), int(iy+math.sin(ang)*outer))
            col = (255, 235, 174) if i % 3 else (145, 99, 39)
            pygame.draw.line(screen, col, p1, p2, 1)
        pygame.draw.circle(screen, (74, 48, 25), (ix, iy), int(ir*(.24+.12*max(0, min(1, pupila)))))
        pygame.draw.circle(screen, (255, 255, 247), (ix-int(ir*.28), iy-int(ir*.31)), max(3, int(ir*.105)))
        pygame.draw.circle(screen, (255, 255, 255), (ix+int(ir*.2), iy+int(ir*.18)), max(2, int(ir*.045)))

        for i in range(19):
            u = -.94+i*.104
            idx = min(99, max(0, int((u+1)*50)))
            x, y = top[idx]
            length = max(3, int(r*(.035+.035*(1-abs(u)))))
            pygame.draw.line(screen, (105, 82, 51), (x, y), (x+int(u*length*.5), y-length), 1)

        if ahora-self.last_spawn > .18:
            self.last_spawn = ahora
            if len(self.particles) < 14:
                self.particles.append([random.uniform(cx-r*1.8, cx+r*1.8),
                    random.uniform(cy-r*.9, cy+r*.9), random.uniform(.35, .9),
                    random.uniform(1.5, 3.0), random.uniform(0, math.tau)])
        alive = []
        for p in self.particles:
            p[1] -= p[2]
            p[4] += .045
            x, y = int(p[0]+math.sin(p[4])*2), int(p[1])
            twinkle = .5 + .5*math.sin(ahora*3+p[4])
            if y > -8:
                alive.append(p)
                if twinkle > .72:
                    self._draw_spark(screen, x, y, p[3]*twinkle)
                else:
                    pygame.draw.circle(screen, (218, 183, 116), (x, y), 1)
        self.particles = alive

        for i in range(4):
            ang = ahora*.32 + i*math.tau/4
            sx = int(cx+math.cos(ang)*r*1.82)
            sy = int(cy+math.sin(ang)*r*.84)
            if i % 2 == 0:
                self._draw_spark(screen, sx, sy, 2.5 + math.sin(ahora*2+i)*.8)

        if audio > .02:
            pygame.draw.ellipse(screen, (218, 180, 96),
                (int(cx-r*1.72), int(cy-r*.82), int(r*3.44), int(r*1.64)), 1)
        label = self.font.render("✧  ANGEL  ✧", True, (145, 105, 43))
        screen.blit(label, label.get_rect(center=(cx, h-26)))
