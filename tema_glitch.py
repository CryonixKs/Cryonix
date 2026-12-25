"""Tema GLITCH: ojo digital de código. Al despertar, la señal se rompe."""
import math, random
import pygame


def _luz(radio, color):
    """Resplandor radial para sumar con BLEND_RGB_ADD."""
    s = pygame.Surface((radio*2, radio*2))
    for i in range(40, 0, -1):
        f = (1 - i/41)**2
        pygame.draw.circle(s, [int(v*f) for v in color], (radio, radio), radio*i/40)
    return s


class TemaGlitch:
    def __init__(self, escala_iris=0.84):
        self.tam = None
        self.inicio, self.proxima = -99.0, None

    def despertar(self, ahora):
        self.inicio = ahora

    def _preparar(self, W, H):
        self.tam = (W, H)
        self.cx, self.cy = W//2, H//2
        self.a = min(W*0.38, H*0.64)
        self.paso = max(8, int(self.a/22))
        fuente = pygame.font.SysFont("consolas,monospace", self.paso + 2, bold=True)
        self.ui = pygame.font.SysFont("consolas,monospace", 13, bold=True)
        colores = ((0, 255, 200), (0, 170, 255), (255, 40, 170), (225, 255, 250), (30, 80, 90))
        self.glifos = [[fuente.render(ch, True, col) for ch in "01<>/#$%&*+=XZ"] for col in colores]
        a = self.a
        self.fondo = pygame.Surface((W, H))
        self.fondo.fill((5, 6, 16))
        for x, color in ((self.cx - a*0.5, (0, 60, 66)), (self.cx + a*0.5, (66, 0, 52))):
            self.fondo.blit(_luz(int(a), color), (int(x - a), int(self.cy - a)), special_flags=pygame.BLEND_RGB_ADD)
        for x in range(0, W, 40):
            pygame.draw.line(self.fondo, (16, 24, 44), (x, 0), (x, H))
        for y in range(0, H, 40):
            pygame.draw.line(self.fondo, (16, 24, 44), (0, y), (W, y))
        self.lluvia = [fuente.render(ch, True, (20, 92, 96)) for ch in "01<>/#$%&*+=XZ"]
        self.aura = _luz(int(a*0.55), (70, 20, 90))

    def _ancho(self, x, abre):
        u = (x - self.cx)/self.a
        return max(0.0, 1 - u*u)**0.8 * self.a * abre

    def dibujar(self, pantalla, mx, my, abre, pupila, ahora, audio=0.0):
        if pantalla.get_size() != self.tam:
            self._preparar(*pantalla.get_size())
        W, H = self.tam
        a, cx, cy, paso = self.a, self.cx, self.cy, self.paso
        abre = max(0.02, min(1.0, abre))
        if self.proxima is None:
            self.proxima = ahora + 18
        if ahora >= self.proxima:
            self.despertar(ahora)
            self.proxima = ahora + random.uniform(28, 42)
        roto = 0 <= ahora - self.inicio <= 4
        s_anim = ahora - self.inicio
        self.animation_power = max(0.0, min(1.0, s_anim / 0.25, (4.0 - s_anim) / 0.5)) if roto else 0.0

        pantalla.blit(self.fondo, (0, 0))
        for col, x in enumerate(range(6, W, paso*3)):
            cae = (ahora*(50 + col*37 % 90) + col*131) % (H + 200)
            for j in range(7):
                pantalla.blit(self.lluvia[(col*5 + j + int(ahora*3)) % 14], (x, cae - j*paso*1.2))
        ix, iy = cx + mx*a*0.16, cy + my*a*0.09
        ir = a*0.40
        pr = ir*0.36*max(0.4, min(1.25, pupila))
        cuadro = int(ahora*8)
        pantalla.blit(self.aura, self.aura.get_rect(center=(ix, iy)), special_flags=pygame.BLEND_RGB_ADD)
        # HUD giratorio
        for r, vel, partes, color in ((0.66, 0.5, 3, (0, 220, 200)), (0.74, -0.3, 5, (255, 40, 170)),
                                      (0.83, 0.15, 8, (40, 130, 220))):
            caja = pygame.Rect(0, 0, a*r*2, a*r*2)
            caja.center = (cx, cy)
            for i in range(partes):
                ini = ahora*vel*(4 if roto else 1) + i*math.tau/partes
                pygame.draw.arc(pantalla, color, caja, ini, ini + math.tau/partes*0.55, 2)
        for x in range(int(cx - a), int(cx + a), paso):
            arriba = cy - self._ancho(x, abre)*0.52
            abajo = cy + self._ancho(x, abre)*0.42
            for y in range(int(cy - a*0.55), int(cy + a*0.45), paso):
                if not arriba <= y <= abajo:
                    continue
                d = math.hypot(x - ix, y - iy)
                if d < pr:
                    continue
                n = (x*73 + y*151 + cuadro*(7 if (x + y) % 5 == 0 else 0)) % 997
                if d < pr + paso*1.3:
                    col = 3
                elif d < ir:
                    onda = math.sin(d*0.09 - ahora*4 + math.atan2(y - iy, x - ix)*6)
                    col = 2 if onda > 0.6 + (-0.5 if roto else 0) - audio else (0 if n % 3 else 1)
                else:
                    col = 4
                pantalla.blit(self.glifos[col][n % 14], (x, y))
        for signo, k in ((-1, 0.52), (1, 0.42)):
            borde = [(x, cy + signo*self._ancho(x, abre)*k) for x in
                     [cx - a + a*i/30 for i in range(61)]]
            pygame.draw.lines(pantalla, (255, 40, 170), False, [(x - 3, y) for x, y in borde], 2)
            pygame.draw.lines(pantalla, (0, 255, 220), False, [(x + 3, y) for x, y in borde], 2)
        for i in range(2, 59, 2):  # pestañas de datos
            u = i/30 - 1
            x = cx + u*a
            y = cy - self._ancho(x, abre)*0.52
            largo = a*(0.05 + 0.09*abs(math.sin(i*1.7 + ahora*2)) + 0.15*audio)
            color = (0, 255, 220) if i % 4 else (255, 40, 170)
            fin = (x + u*largo*0.8, y - largo)
            pygame.draw.aaline(pantalla, color, (x, y - 4), fin)
            pygame.draw.rect(pantalla, color, (fin[0] - 2, fin[1] - 2, 4, 4))
        for r, color in ((ir, (0, 255, 220)), (pr + 3, (255, 60, 190))):
            if abre > 0.85:
                pygame.draw.circle(pantalla, color, (ix, iy), r, 2)
        pygame.draw.rect(pantalla, (225, 255, 250), (ix - paso, iy - paso/4, paso*2, paso/2)
                         if int(ahora*2) % 2 else (ix - paso/4, iy - paso, paso/2, paso*2))

        chico = pygame.transform.smoothscale(pantalla, (W//8, H//8))
        chico.fill((60, 60, 60), special_flags=pygame.BLEND_RGB_SUB)
        pantalla.blit(pygame.transform.smoothscale(chico, (W, H)), (0, 0), special_flags=pygame.BLEND_RGB_ADD)
        for y in range(0, H, 4):
            pygame.draw.line(pantalla, (0, 0, 0), (0, y), (W, y))
        # fallos de señal: franjas desplazadas
        fallos = 9 if roto else (1 if random.random() < 0.04 else 0)
        for _ in range(fallos):
            alto = random.randint(3, max(4, H//18))
            y = random.randint(0, H - alto)
            franja = pantalla.subsurface((0, y, W, alto)).copy()
            pantalla.blit(franja, (random.randint(-40, 40), y))
            if roto:
                franja.fill(random.choice(((255, 0, 140), (0, 255, 200))), special_flags=pygame.BLEND_RGB_MULT)
                pantalla.blit(franja, (random.randint(-12, 12), y), special_flags=pygame.BLEND_RGB_ADD)
        estado = "SEÑAL CORRUPTA" if roto else "OBSERVANDO"
        pantalla.blit(self.ui.render("GLITCH  //  " + estado, True, (0, 255, 200)), (14, H - 24))
