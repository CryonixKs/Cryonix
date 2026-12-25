"""Tema ANGEL: ojo perlado con paleta marfil/lavanda/oro y animaciones propias.
Renderer ligero: fondo cacheado, partículas limitadas y efectos dibujados con primitivas.
"""
import math
import random
import pygame


class TemaAngel:
    def __init__(self):
        self.particles = []
        self.last_spawn = 0.0
        self._size = None
        self._background = None
        self._font = None
        self._last_blink = 0.0
        self._blink_phase = 0.0
        self._glint_phase = random.random() * math.tau
        self._orbit_phase = random.random() * math.tau
        self._flare_start = -99.0
        self._next_flare = None

    def despertar(self, ahora):
        """Activa el evento visual exclusivo ANGEL: Resplandor."""
        self._flare_start = ahora
        self._next_flare = ahora + random.uniform(28.0, 42.0)

    def _flare_power(self, ahora):
        if self._next_flare is None:
            self._next_flare = ahora + random.uniform(16.0, 25.0)
        if ahora >= self._next_flare:
            self.despertar(ahora)
        elapsed = ahora - self._flare_start
        if not 0 <= elapsed <= 5.2:
            return 0.0
        return max(0.0, min(1.0, elapsed / .65, (5.2 - elapsed) / .9))

    def _prepare_background(self, size):
        if self._size == size:
            return
        self._size = size
        w, h = size
        bg = pygame.Surface(size).convert()
        # Gradiente malva oscuro en las esquinas -> perla cálida en el centro.
        for y in range(h):
            t = y / max(1, h - 1)
            col = (
                int(49 + 25 * t),
                int(37 + 18 * t),
                int(76 + 10 * t),
            )
            pygame.draw.line(bg, col, (0, y), (w, y))
        cx, cy = w // 2, h // 2
        # Placas de luz suaves y anillos de halo estáticos.
        pygame.draw.ellipse(bg, (78, 61, 105), (cx-w*.39, cy-h*.31, w*.78, h*.62))
        pygame.draw.ellipse(bg, (104, 82, 125), (cx-w*.32, cy-h*.24, w*.64, h*.48), 2)
        pygame.draw.ellipse(bg, (133, 107, 143), (cx-w*.27, cy-h*.19, w*.54, h*.38), 1)
        self._background = bg
        self._font = pygame.font.SysFont("segoe ui", max(12, min(16, w // 65)), bold=True)

    @staticmethod
    def _spark(screen, x, y, size, color=(255, 232, 183)):
        s = max(2, int(size))
        pygame.draw.line(screen, color, (x-s*2, y), (x+s*2, y), 1)
        pygame.draw.line(screen, color, (x, y-s*2), (x, y+s*2), 1)
        pygame.draw.circle(screen, (255, 250, 232), (x, y), max(1, s//2))

    def _spawn_particles(self, cx, cy, r, ahora):
        if ahora - self.last_spawn >= .22 and len(self.particles) < 12:
            self.last_spawn = ahora
            side = random.choice((-1, 1))
            self.particles.append([
                cx + side * random.uniform(r*1.35, r*1.9),
                cy + random.uniform(-r*.75, r*.72),
                random.uniform(.25, .65),
                random.uniform(1.4, 2.6),
                random.uniform(0, math.tau),
                side,
            ])

    def dibujar(self, screen, mx, my, abre, pupila, ahora, audio=0.0):
        w, h = screen.get_size()
        self._prepare_background((w, h))
        screen.blit(self._background, (0, 0))
        cx, cy = w // 2, int(h * .48)
        r = min(w * .255, h * .325)
        pulse = .5 + .5 * math.sin(ahora * 1.25)
        flare = self._flare_power(ahora)
        breathe = 1.0 + .012 * math.sin(ahora * 1.7)
        open_factor = max(.035, min(1.0, float(abre)))
        eye_w = r * 1.52 * breathe
        eye_h = r * .70 * open_factor

        # Halo animado: dos órbitas finas y cuatro pequeñas estrellas.
        halo_alpha = int(105 + 45 * pulse + 75 * flare)
        halo_col = (min(255, 167 + int(28*pulse)), min(255, 139 + int(28*pulse)), 205)
        pygame.draw.ellipse(screen, (89, 70, 119), (cx-eye_w*1.22, cy-eye_h*1.72, eye_w*2.44, eye_h*3.44), 2)
        pygame.draw.ellipse(screen, halo_col, (cx-eye_w*1.14, cy-eye_h*1.52, eye_w*2.28, eye_h*3.04), 1)
        if flare > 0:
            # Evento propio: corona de luz que se abre y se desvanece alrededor del ojo.
            radius_x = eye_w * (1.20 + .34 * (1.0 - flare))
            radius_y = eye_h * (1.58 + .42 * (1.0 - flare))
            flare_color = (int(177 + 65*flare), int(143 + 65*flare), int(207 + 38*flare))
            pygame.draw.ellipse(
                screen, flare_color,
                (cx-radius_x, cy-radius_y, radius_x*2, radius_y*2),
                max(1, int(1 + 3*flare))
            )
            for ray in range(12):
                angle = ray * math.tau / 12 + ahora * .18
                inner = eye_w * 1.28
                outer = inner + eye_w * (.10 + .20*flare)
                p1 = (int(cx + math.cos(angle)*inner), int(cy + math.sin(angle)*inner*.70))
                p2 = (int(cx + math.cos(angle)*outer), int(cy + math.sin(angle)*outer*.70))
                pygame.draw.line(screen, (235, 205, 160), p1, p2, 1)
        for i in range(4):
            a = ahora*.24 + i*math.tau/4
            sx = int(cx + math.cos(a)*eye_w*1.27)
            sy = int(cy + math.sin(a)*eye_h*1.62)
            if i % 2 == 0 or pulse > .78:
                self._spark(screen, sx, sy, 2.0 + pulse*1.2)

        # Ojo almendrado con sombra lavanda, esclerótica marfil y borde dorado.
        top, bottom = [], []
        for i in range(81):
            u = -1 + 2*i/80
            curve = max(0.0, 1-u*u)
            top.append((int(cx+u*eye_w), int(cy-eye_h*curve**.78)))
            bottom.append((int(cx+u*eye_w), int(cy+eye_h*.77*curve**.86)))
        shape = top + bottom[::-1]
        shadow = [(int(x), int(y+r*.055)) for x, y in shape]
        pygame.draw.polygon(screen, (35, 25, 53), shadow)
        pygame.draw.polygon(screen, (111, 85, 129), shape)
        pygame.draw.polygon(screen, (239, 224, 211), shape, 0)
        pygame.draw.aalines(screen, (196, 157, 104), False, top)
        pygame.draw.aalines(screen, (164, 127, 92), False, bottom)
        pygame.draw.lines(screen, (119, 87, 112), False, top, max(2, int(r*.022)))
        pygame.draw.lines(screen, (173, 137, 101), False, bottom, max(1, int(r*.012)))
        crease = [(x, int(y-r*.105)) for x, y in top[7:-7]]
        pygame.draw.lines(screen, (174, 145, 166), False, crease, max(1, int(r*.012)))

        # Sombra de párpado superior: aporta volumen y evita el efecto de hoja blanca.
        lid = [(x, int(y+r*.105)) for x, y in top]
        pygame.draw.lines(screen, (190, 163, 176), False, lid, max(2, int(r*.075)))
        pygame.draw.lines(screen, (255, 241, 218), False, top, max(1, int(r*.009)))

        # Iris dorado con anillo exterior, fibras y reflejo móvil.
        ix = int(cx + max(-1, min(1, mx))*r*.30)
        iy = int(cy + max(-1, min(1, my))*r*.10)
        ir = max(14, int(r*.405))
        pygame.draw.circle(screen, (79, 54, 76), (ix, iy), ir+4)
        pygame.draw.circle(screen, (139, 91, 48), (ix, iy), ir)
        pygame.draw.circle(screen, (190, 139, 66), (ix, iy), int(ir*.91))
        pygame.draw.circle(screen, (224, 183, 108), (ix, iy), int(ir*.77))
        for i in range(64):
            ang = i*math.tau/64
            inner = ir*.43
            outer = ir*(.84 + .045*math.sin(i*1.63))
            p1 = (int(ix+math.cos(ang)*inner), int(iy+math.sin(ang)*inner))
            p2 = (int(ix+math.cos(ang)*outer), int(iy+math.sin(ang)*outer))
            color = (255, 224, 157) if i % 4 else (139, 91, 49)
            pygame.draw.line(screen, color, p1, p2, 1)
        # Anillo interior que pulsa como una respiración lenta.
        ring_r = int(ir*(.52 + .018*math.sin(ahora*2.0)))
        pygame.draw.circle(screen, (244, 207, 132), (ix, iy), ring_r, 1)
        pupil_r = max(4, int(ir*(.20 + .13*max(0, min(1, pupila)))))
        pupil_r = int(pupil_r * (1 + .035*math.sin(ahora*2.1)))
        pygame.draw.circle(screen, (64, 43, 39), (ix, iy), pupil_r+2)
        pygame.draw.circle(screen, (20, 17, 25), (ix, iy), pupil_r)
        pygame.draw.circle(screen, (255, 251, 231), (ix-int(ir*.27), iy-int(ir*.30)), max(3, int(ir*.11)))
        pygame.draw.circle(screen, (255, 255, 250), (ix+int(ir*.21), iy+int(ir*.17)), max(2, int(ir*.045)))

        # Reflejo que cruza lentamente el iris: animación exclusiva ANGEL.
        sweep = (ahora*.34 + self._glint_phase) % math.tau
        gx = int(ix + math.cos(sweep)*ir*.68)
        gy = int(iy + math.sin(sweep)*ir*.68)
        if math.hypot(gx-ix, gy-iy) < ir*.9:
            self._spark(screen, gx, gy, 2.2 + pulse, (255, 238, 194))

        # Pestañas pequeñas en tono ciruela, no negras.
        for i in range(17):
            u = -.92 + i*.115
            idx = min(79, max(0, int((u+1)*40)))
            x, y = top[idx]
            length = max(3, int(r*(.025 + .032*(1-abs(u)))))
            pygame.draw.line(screen, (86, 61, 83), (x, y), (x+int(u*length*.35), y-length), 2)

        # Partículas cálidas que suben en espiral, con límite estricto de cantidad.
        self._spawn_particles(cx, cy, r, ahora)
        alive = []
        for p in self.particles:
            p[1] -= p[2]
            p[4] += .035
            p[0] += math.sin(p[4])*.22
            x, y = int(p[0]), int(p[1])
            twinkle = .5 + .5*math.sin(ahora*2.7+p[4])
            if y > -8:
                alive.append(p)
                if twinkle > .70:
                    self._spark(screen, x, y, p[3]*twinkle)
                else:
                    pygame.draw.circle(screen, (203, 166, 119), (x, y), 1)
        self.particles = alive

        # Halo musical sutil: solo aumenta cuando Spotify está sonando.
        if audio > .02:
            music_r = 1 + int(min(5, audio*12))
            pygame.draw.ellipse(screen, (194, 157, 105), (cx-eye_w*1.20, cy-eye_h*1.62, eye_w*2.40, eye_h*3.24), music_r)

        # Etiqueta pequeña con identidad de tema.
        label_text = "✧  RESPLANDOR  ✧" if flare > .08 else "✧  A N G E L  ✧"
        label = self._font.render(label_text, True, (235, 207, 157))
        screen.blit(label, label.get_rect(center=(cx, h-24)))
